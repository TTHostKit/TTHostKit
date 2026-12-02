"""Make the key that signs releases. Run once, by the project's owner, on their own PC:

    python scripts/make_update_key.py

It makes a new Ed25519 key, hands the private half straight to GitHub as the repository secret
UPDATE_SIGNING_KEY (through the `gh` tool, which must be signed in with rights to the repository), and writes
the public half into tthostkit/update_key.py. The private half is never written to a file and never shown.
Commit update_key.py; from the next release on, the build signs the checksum list and the app checks it.

To replace a key later without stranding anyone:

    python scripts/make_update_key.py --next

That adds a second public key and stores its private half as UPDATE_SIGNING_KEY_NEXT. The next release is
signed with both, so copies that know only the old key still accept it and learn the new one. A few releases
later, take the old key out of update_key.py and delete the old secret; the build signs with whichever of the
two secrets exist.
"""
from __future__ import annotations

import argparse
import base64
import importlib.util
import secrets
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KEY_FILE = ROOT / "tthostkit" / "update_key.py"
REPO = "tthostkit/tthostkit"
PKCS8 = bytes.fromhex("302e020100300506032b657004220420")  # what comes before the 32 key bytes in the standard file form


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tthostkit" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def pem(seed: bytes) -> str:
    body = base64.b64encode(PKCS8 + seed).decode()
    return f"-----BEGIN PRIVATE KEY-----\n{body}\n-----END PRIVATE KEY-----\n"


def write_keys(keys: tuple[str, ...]) -> None:
    text = KEY_FILE.read_text(encoding="utf-8")
    head = text[: text.index("PUBLIC_KEYS")]
    if keys:
        body = "PUBLIC_KEYS: tuple[str, ...] = (\n" + "".join(f'    "{k}",\n' for k in keys) + ")\n"
    else:
        body = "PUBLIC_KEYS: tuple[str, ...] = ()\n"
    KEY_FILE.write_text(head + body, encoding="utf-8", newline="\n")


def main() -> int:
    ap = argparse.ArgumentParser(description="Make the key that signs releases and store it as a GitHub secret.")
    ap.add_argument("--next", action="store_true", help="add a second key, to replace the first one later")
    ap.add_argument("--repo", default=REPO)
    args = ap.parse_args()

    ed = load("ed25519")
    have = tuple(load("update_key").PUBLIC_KEYS)
    if have and not args.next:
        print("This project already has an update key. To replace it safely, run this again with --next.")
        return 1
    if not have and args.next:
        print("There is no key yet. Run this without --next first.")
        return 1

    seed = secrets.token_bytes(32)
    public = ed.public_key(seed)
    if not ed.verify(public, b"TT HostKit", ed.sign(seed, b"TT HostKit")):
        print("The new key failed its own check. Nothing was changed.")
        return 1
    secret = "UPDATE_SIGNING_KEY_NEXT" if args.next else "UPDATE_SIGNING_KEY"
    try:
        done = subprocess.run(["gh", "secret", "set", secret, "--repo", args.repo], input=pem(seed), text=True,
                              capture_output=True, timeout=120)
    except FileNotFoundError:
        print("The GitHub tool `gh` is not installed. Nothing was changed.")
        return 1
    finally:
        seed = b""
    if done.returncode != 0:
        print("GitHub did not take the secret. Nothing was changed.\n" + (done.stderr or "").strip()[-400:])
        return 1
    key = base64.b64encode(public).decode()
    write_keys(have + (key,))
    print(f"Stored the private half on GitHub as {secret}.")
    print(f"Wrote the public half to tthostkit/update_key.py: {key}")
    print("Commit that file. The next release will be signed, and the app will check it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
