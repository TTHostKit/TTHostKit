"""Signed updates: once this copy carries the project's key, nothing unsigned is installed."""
from __future__ import annotations

import base64
import hashlib
import importlib.util
import io
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from tthostkit import ed25519, update_key, updater

ROOT = Path(__file__).resolve().parent.parent
SEED = bytes(range(32))
PUB = ed25519.public_key(SEED)
KEY = base64.b64encode(PUB).decode()
OTHER = base64.b64encode(ed25519.public_key(bytes(range(1, 33)))).decode()

# RFC 8032, section 7.1: (private key, public key, message, signature)
RFC = [
    ("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60",
     "d75a980182b10ab7d54bfed3c964073a0ee172f3daa62325af021a68f707511a", "",
     "e5564300c360ac729086e2cc806e828a84877f1eb8e5d974d873e06522490155"
     "5fb8821590a33bacc61e39701cf9b46bd25bf5f0595bbe24655141438e7a100b"),
    ("4ccd089b28ff96da9db6c346ec114e0f5b8a319f35aba624da8cf6ed4fb8a6fb",
     "3d4017c3e843895a92b70aa74d1b7ebc9c982ccf2ec4968cc0cd55f12af4660c", "72",
     "92a009a9f0d4cab8720e820b5f642540a2b27b5416503f8fb3762223ebdb69da"
     "085ac1e43e15996e458f3613d0f11d8c387b2eaeb4302aeeb00d291612bb0c00"),
]


def script(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def sig_of(data: bytes, seed: bytes = SEED) -> str:
    return base64.b64encode(ed25519.sign(seed, data)).decode() + "\n"


@pytest.mark.parametrize("seed, pub, msg, sig", RFC)
def test_the_standards_own_examples_check_out(seed, pub, msg, sig):
    s, p, m, g = (bytes.fromhex(x) for x in (seed, pub, msg, sig))
    assert ed25519.public_key(s) == p
    assert ed25519.sign(s, m) == g
    assert ed25519.verify(p, m, g)
    assert not ed25519.verify(p, m + b"x", g)


def test_a_signature_that_was_touched_anywhere_is_refused():
    msg = b"abc  TTHostKit-9.9.9.zip\r\n"
    sig = ed25519.sign(SEED, msg)
    assert ed25519.verify(PUB, msg, sig)
    for i in range(0, 64, 7):
        bad = bytearray(sig)
        bad[i] ^= 1
        assert not ed25519.verify(PUB, msg, bytes(bad))
    assert not ed25519.verify(PUB, msg[:-1], sig)
    assert not ed25519.verify(ed25519.public_key(bytes(32)), msg, sig)


def test_malformed_input_is_simply_refused():
    msg, sig = b"m", ed25519.sign(SEED, b"m")
    assert not ed25519.verify(PUB, msg, sig[:63])
    assert not ed25519.verify(PUB[:31], msg, sig)
    assert not ed25519.verify(b"\xff" * 32, msg, sig)
    assert not ed25519.verify(PUB, msg, b"\xff" * 64)
    # the same signature written a second way (S + L) must not pass
    s = int.from_bytes(sig[32:], "little") + ed25519.L
    assert not ed25519.verify(PUB, msg, sig[:32] + s.to_bytes(32, "little"))


def test_a_signature_made_by_openssl_as_the_build_makes_it_is_accepted(tmp_path):
    if not shutil.which("openssl"):
        pytest.skip("no openssl here")
    maker = script("make_update_key")
    (tmp_path / "k.pem").write_text(maker.pem(SEED), encoding="ascii")
    (tmp_path / "SHA256SUMS.txt").write_bytes(b"00  TTHostKit-Setup.exe\r\n11  TTHostKit-9.9.9.zip\r\n")
    done = subprocess.run(["openssl", "pkeyutl", "-sign", "-inkey", str(tmp_path / "k.pem"), "-rawin",
                           "-in", str(tmp_path / "SHA256SUMS.txt"), "-out", str(tmp_path / "sig.bin")],
                          capture_output=True, text=True)
    if done.returncode != 0:
        pytest.skip("this openssl cannot sign with Ed25519: " + done.stderr.strip()[-120:])
    sig = (tmp_path / "sig.bin").read_bytes()
    data = (tmp_path / "SHA256SUMS.txt").read_bytes()
    assert ed25519.verify(PUB, data, sig)
    assert sig == ed25519.sign(SEED, data)          # Ed25519 signatures are fixed by key and text
    updater.check_signature(data, base64.b64encode(sig).decode(), (KEY,))


def test_with_no_key_in_this_copy_nothing_is_demanded():
    assert not updater.signing_on(())
    updater.check_signature(b"anything", "", ())


def test_with_a_key_only_a_signed_list_passes():
    sums = b"aa  TTHostKit-9.9.9.zip\r\n"
    updater.check_signature(sums, sig_of(sums), (KEY,))
    updater.check_signature(sums, sig_of(sums), (OTHER, KEY))                       # either listed key will do
    updater.check_signature(sums, sig_of(sums, bytes(range(1, 33))) + sig_of(sums), (KEY,))   # two signatures, one ours
    for bad in ("", "not base64 !!", sig_of(sums + b" "), sig_of(sums, bytes(range(1, 33)))):
        with pytest.raises(RuntimeError, match="not signed with the project's key"):
            updater.check_signature(sums, bad, (KEY,))
    with pytest.raises(RuntimeError, match="cannot be read"):
        updater.check_signature(sums, sig_of(sums), ("garbage",))                  # a broken key is not "no key"


class FakeClient:
    def __init__(self, pages: dict[str, bytes]):
        self.pages = pages

    def __enter__(self):
        return self

    def __exit__(self, *_a):
        return False

    def get(self, url, **_k):
        body = self.pages[url]

        class R:
            content = body
            text = body.decode("utf-8", "replace")

            def raise_for_status(self):
                return None
        return R()


def a_release(monkeypatch, sig: bytes | None, keys: tuple[str, ...], tamper: bool = False):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("TTHostKit-9.9.9/tthostkit/__init__.py", '__version__ = "9.9.9"\n')
    blob = buf.getvalue()
    sums = f"{hashlib.sha256(blob).hexdigest()}  TTHostKit-9.9.9.zip\r\n".encode()
    signed = sums
    if tamper:      # someone swaps the zip and rewrites the list to match it, but cannot sign the new list
        blob = blob + b"x"
        sums = f"{hashlib.sha256(blob).hexdigest()}  TTHostKit-9.9.9.zip\r\n".encode()
    pages = {"https://x/zip": blob, "https://x/sums": sums}
    if sig is not None:
        pages["https://x/sig"] = sig or sig_of(signed).encode()
    monkeypatch.setattr(update_key, "PUBLIC_KEYS", keys)
    monkeypatch.setattr(updater, "_client", lambda proxy="": FakeClient(pages))
    return updater.Release(tag="v9.9.9", name="9.9.9", notes="", zip_url="https://x/zip", html_url="", published="",
                           sums_url="https://x/sums", zip_name="TTHostKit-9.9.9.zip",
                           sig_url="https://x/sig" if sig is not None else "")


def test_a_signed_release_is_staged(monkeypatch):
    stage = updater.download_and_stage(a_release(monkeypatch, b"", (KEY,)))
    try:
        assert (stage / "tthostkit" / "__init__.py").is_file()
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def test_an_unsigned_release_is_refused_once_this_copy_has_a_key(monkeypatch):
    with pytest.raises(RuntimeError, match="not signed"):
        updater.download_and_stage(a_release(monkeypatch, None, (KEY,)))


def test_a_swapped_zip_with_a_rewritten_checksum_list_is_refused(monkeypatch):
    with pytest.raises(RuntimeError, match="not signed with the project's key"):
        updater.download_and_stage(a_release(monkeypatch, b"", (KEY,), tamper=True))


def test_before_there_is_a_key_a_release_installs_as_it_always_has(monkeypatch):
    stage = updater.download_and_stage(a_release(monkeypatch, None, ()))
    shutil.rmtree(stage, ignore_errors=True)


def test_the_latest_release_finds_its_signature(monkeypatch):
    data = {"tag_name": "v9.9.9", "html_url": "h", "assets": [
        {"name": "TTHostKit-9.9.9.zip", "browser_download_url": "z"},
        {"name": "SHA256SUMS.txt", "browser_download_url": "s"},
        {"name": "SHA256SUMS.txt.sig", "browser_download_url": "g"}]}

    class C:
        def __enter__(self):
            return self

        def __exit__(self, *_a):
            return False

        def get(self, url, **_k):
            class R:
                status_code = 200

                def raise_for_status(self):
                    return None

                def json(self):
                    return data
            return R()
    monkeypatch.setattr(updater, "_client", lambda proxy="": C())
    rel = updater.latest_release()
    assert (rel.sums_url, rel.sig_url) == ("s", "g")


def test_the_builds_check_agrees_with_the_app(tmp_path, monkeypatch):
    chk = script("check_release_sig")
    sums = b"aa  TTHostKit-9.9.9.zip\r\n"
    assert chk.accepted(sums, sig_of(sums), (KEY,))
    assert chk.accepted(sums, sig_of(sums, bytes(range(1, 33))) + sig_of(sums), (KEY,))
    assert not chk.accepted(sums + b"x", sig_of(sums), (KEY,))
    assert not chk.accepted(sums, "", (KEY,))
    (tmp_path / "s.txt").write_bytes(sums)
    assert chk.main([str(tmp_path / "s.txt"), str(tmp_path / "none.sig")]) == (1 if update_key.PUBLIC_KEYS else 0)


def test_the_key_script_writes_a_file_the_app_can_read(tmp_path, monkeypatch):
    maker = script("make_update_key")
    target = tmp_path / "update_key.py"
    target.write_text((ROOT / "tthostkit" / "update_key.py").read_text(encoding="utf-8"), encoding="utf-8")
    monkeypatch.setattr(maker, "KEY_FILE", target)
    maker.write_keys((KEY, OTHER))
    spec = importlib.util.spec_from_file_location("uk", target)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    assert mod.PUBLIC_KEYS == (KEY, OTHER)
    assert '"""' in target.read_text(encoding="utf-8")      # the explanation at the top is kept
    pem = maker.pem(SEED)
    assert pem.startswith("-----BEGIN PRIVATE KEY-----\n") and len(base64.b64decode(pem.splitlines()[1])) == 48


def test_a_mac_is_held_to_the_same_signed_list_and_its_downloads_are_signed_too():
    """The app's own update takes one path on every system: no branch lets a Mac past the signature. And the
    Mac build signs its checksum list with the same key, as the Windows build signs SHA256SUMS.txt."""
    import inspect
    for fn in (updater.download_and_stage, updater.check_signature, updater.signing_on, updater.latest_release, updater.verify):
        src = inspect.getsource(fn)
        assert "plat." not in src and "IS_MAC" not in src and "IS_WIN" not in src and "sys.platform" not in src, fn.__name__
    flows = ROOT / ".github" / "workflows"
    if not flows.is_dir():
        pytest.skip("an installed copy does not carry the build's workflows")
    win = (flows / "build-installer.yml").read_text(encoding="utf-8")
    mac = (flows / "build-mac.yml").read_text(encoding="utf-8")
    assert 'openssl pkeyutl -sign -inkey "$RUNNER_TEMP/k.pem" -rawin -in out/SHA256SUMS.txt' in win
    assert "check_release_sig.py out/SHA256SUMS.txt out/SHA256SUMS.txt.sig" in win
    assert "for SUMS in out/SHA256SUMS-mac-*.txt; do" in mac
    assert 'openssl pkeyutl -sign -inkey "$RUNNER_TEMP/k.pem" -rawin -in "$SUMS"' in mac
    assert 'check_release_sig.py "$SUMS" "$SUMS.sig"' in mac                       # the release stops if the app's key would refuse it
    assert "UPDATE_SIGNING_KEY: ${{ secrets.UPDATE_SIGNING_KEY }}" in mac
    upload = next(line for line in mac.splitlines() if "gh release upload" in line)
    assert "out/SHA256SUMS-mac-*.txt $SIGS" in upload
