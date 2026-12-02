"""Self-update from GitHub releases.

Flow: check the latest release -> compare with __version__ -> download the
release zip -> check it against the release's SHA256SUMS.txt -> back up the
current code -> copy the new code over (the .venv, user data and settings are
never touched) -> pip install the requirements -> restart. A git checkout is
updated with `git pull --ff-only` instead. Any failure rolls back to the backup,
and so does a new version that cannot start (see launch.pyw).

The checksum catches a damaged or swapped download. It comes from the same
release as the zip, so on its own it proves nothing about who made the release.
That is what the signature is for: the build signs the checksum list with the
project's key, and once this copy carries the public half (update_key.py) it
installs nothing whose list is not signed with it. The key is a secret of the
GitHub repository, so this stops a release whose files were swapped by anyone
who cannot run the project's own build; it cannot stop someone who can.
"""
from __future__ import annotations

import base64
import binascii
import hashlib
import io
import json
import logging
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path

from . import __version__, ed25519, paths, plat, update_key
from .i18n import tr

log = logging.getLogger("tthostkit.updater")

REPO = "tthostkit/tthostkit"
API = f"https://api.github.com/repos/{REPO}"
CREATE_NO_WINDOW = plat.NO_WINDOW
# Paths inside the project that an update may replace.
MANAGED = ["tthostkit", "assets", "scripts", "tests", "docs", ".github", "LICENSE", "launch.pyw", "install.ps1", "run.ps1", "get.ps1", "get.sh", "mac",
           "requirements.txt", "README.md", "CHANGELOG.md", "pytest.ini"]
KEEP = {".venv", ".git", "docs/screenshots"}
# Top-level names an update never writes or removes, whatever a download holds.
NEVER = {".venv", ".git", ".claude", "dist", "work-orders", ".update.json", ".update-failed.json"}
MARKER, FAILED = ".update.json", ".update-failed.json"
SIG_NAME = "SHA256SUMS.txt.sig"


def parse_version(v: str) -> tuple[int, ...]:
    v = (v or "").strip().lstrip("vV").split("-")[0].split("+")[0]
    parts = []
    for p in v.split("."):
        num = "".join(ch for ch in p if ch.isdigit())
        parts.append(int(num) if num else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:4])


def is_newer(remote: str, local: str = __version__) -> bool:
    return parse_version(remote) > parse_version(local)


@dataclass
class Release:
    tag: str
    name: str
    notes: str
    zip_url: str
    html_url: str
    published: str
    sums_url: str = ""      # the release's SHA256SUMS.txt
    zip_name: str = ""      # the zip's name, as that file lists it
    sig_url: str = ""       # SHA256SUMS.txt.sig: the project's signature of that file

    @property
    def version(self) -> str:
        return self.tag.lstrip("vV")


def _client(proxy: str = ""):
    import httpx
    return httpx.Client(timeout=30, follow_redirects=True, proxy=proxy or None,
                        headers={"Accept": "application/vnd.github+json", "User-Agent": "TTHostKit-updater"})


def latest_release(proxy: str = "", include_prerelease: bool = False) -> Release | None:
    with _client(proxy) as c:
        if include_prerelease:
            r = c.get(f"{API}/releases", params={"per_page": 10})
            r.raise_for_status()
            items = [x for x in r.json() if not x.get("draft")]
            data = items[0] if items else None
        else:
            r = c.get(f"{API}/releases/latest")
            if r.status_code == 404:
                return None
            r.raise_for_status()
            data = r.json()
    if not data:
        return None
    assets = data.get("assets", [])
    pick = next((a for a in assets if a["name"].lower().endswith(".zip") and a["name"].lower().startswith("tthostkit")), None)
    sums = next((a["browser_download_url"] for a in assets if a["name"] == "SHA256SUMS.txt"), "")
    sig = next((a["browser_download_url"] for a in assets if a["name"] == SIG_NAME), "")
    # Only the zip the release itself publishes is ever installed. GitHub's automatic "source code" zip has no
    # checksum to check it against, so it is not used as a stand-in.
    return Release(tag=data["tag_name"], name=data.get("name") or data["tag_name"], notes=data.get("body") or "",
                   zip_url=pick["browser_download_url"] if pick else "", html_url=data["html_url"],
                   published=data.get("published_at") or "", sums_url=sums, zip_name=pick["name"] if pick else "", sig_url=sig)


def check(proxy: str = "", include_prerelease: bool = False) -> tuple[bool, Release | None]:
    rel = latest_release(proxy, include_prerelease)
    return (bool(rel and is_newer(rel.tag)), rel)


def _is_git_checkout(root: Path) -> bool:
    return (root / ".git").exists() and shutil.which("git") is not None


def _run(args: list[str], cwd: Path | None = None, timeout: int = 900) -> tuple[int, str]:
    p = subprocess.run(args, cwd=str(cwd) if cwd else None, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, creationflags=CREATE_NO_WINDOW)
    return p.returncode, (p.stdout or "") + (p.stderr or "")


def _extract_root(zf: zipfile.ZipFile) -> str:
    """GitHub zipballs wrap everything in '<owner>-<repo>-<sha>/'. Find the folder holding the package."""
    for n in zf.namelist():
        if n.endswith("tthostkit/__init__.py"):
            return n[: -len("tthostkit/__init__.py")]
    raise RuntimeError(tr("downloaded archive does not contain the tthostkit package"))


def expected_sha256(sums_text: str, name: str) -> str:
    """The checksum SHA256SUMS.txt gives for `name`, or "" when it does not list it."""
    for line in sums_text.splitlines():
        m = re.match(r"^([0-9a-fA-F]{64})\s+\*?(.+?)\s*$", line.strip())
        if m and m.group(2) == name:
            return m.group(1).lower()
    return ""


def verify(blob: bytes, sums_text: str, name: str) -> None:
    """Raise unless `blob` is the file the release's checksum list says `name` is."""
    want = expected_sha256(sums_text, name)
    if not want:
        raise RuntimeError(tr("the release's checksum list does not name {name}, so the download cannot be checked", name=name))
    got = hashlib.sha256(blob).hexdigest()
    if got != want:
        raise RuntimeError(tr("the download does not match the release's checksum (expected {want}…, got {got}…)", want=want[:12], got=got[:12]))


def _keys(keys: tuple[str, ...] | None = None) -> list[bytes]:
    out = []
    for k in (update_key.PUBLIC_KEYS if keys is None else keys):
        try:
            raw = base64.b64decode(k, validate=True)
        except (binascii.Error, ValueError):
            continue
        if len(raw) == 32:
            out.append(raw)
    return out


def signing_on(keys: tuple[str, ...] | None = None) -> bool:
    """Whether this copy carries the project's key, and so insists on signed releases."""
    listed = update_key.PUBLIC_KEYS if keys is None else keys
    return bool(listed)


def check_signature(sums: bytes, sig_text: str, keys: tuple[str, ...] | None = None) -> None:
    """Raise unless `sig_text` (base64) is a signature of the checksum list, byte for byte, made with one of
    the project's keys. With no key in this copy there is nothing to check against, and nothing is checked."""
    if not signing_on(keys):
        return
    usable = _keys(keys)
    if not usable:  # a key is listed but unreadable: refusing is the safe reading, not "no key"
        raise RuntimeError(tr("this copy's update key cannot be read, so the release cannot be checked; install it from the website instead"))
    sigs = []
    for line in sig_text.split()[:8]:  # one signature a line; two while one key replaces another
        try:
            sigs.append(base64.b64decode(line, validate=True))
        except (binascii.Error, ValueError):
            continue
    if not any(ed25519.verify(k, sums, sig) for k in usable for sig in sigs):
        raise RuntimeError(tr("the release's checksum list is not signed with the project's key; nothing was installed"))


def extract(blob: bytes, stage: Path) -> None:
    """Unpack the app's files into `stage`. An entry that would land outside it is left out."""
    inside = stage.resolve()
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        root = _extract_root(zf)
        for n in zf.namelist():
            if not n.startswith(root) or n.endswith("/"):
                continue
            rel_path = n[len(root):]
            if not rel_path or ".." in Path(rel_path).parts:
                continue
            dest = (stage / rel_path).resolve()
            if not dest.is_relative_to(inside):               # an absolute or drive path hidden in the name
                continue
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(zf.read(n))


def download_and_stage(rel: Release, proxy: str = "") -> Path:
    if not rel.zip_url or not rel.sums_url or not rel.zip_name:
        raise RuntimeError(tr("this release has no download that can be checked; install it from the website instead"))
    if signing_on() and not rel.sig_url:
        raise RuntimeError(tr("this release is not signed with the project's key; nothing was installed"))
    with _client(proxy) as c:
        r = c.get(rel.sums_url)
        r.raise_for_status()
        sums_raw = r.content
        if signing_on():
            r = c.get(rel.sig_url)
            r.raise_for_status()
            check_signature(sums_raw, r.text)                # the list itself, before it is believed
        sums = sums_raw.decode("utf-8", "replace")
        r = c.get(rel.zip_url)
        r.raise_for_status()
        blob = r.content
    verify(blob, sums, rel.zip_name)                         # before a single file of it is unpacked
    stage = Path(tempfile.mkdtemp(prefix="tthostkit-update-"))
    try:
        extract(blob, stage)
        init = (stage / "tthostkit" / "__init__.py").read_text(encoding="utf-8")
        if f'__version__ = "{rel.version}"' not in init:
            # installing it would leave the app still "older" than the release, and it would update again for ever
            raise RuntimeError(tr("release {tag} holds a different version than its tag says", tag=rel.tag))
    except Exception:
        shutil.rmtree(stage, ignore_errors=True)
        raise
    return stage


def managed_names(*trees: Path) -> list[str]:
    """What an update replaces: the known list, plus anything else at the top of the given trees. A file or folder
    that a newer version adds is installed too, though this (older) version has never heard of it."""
    names = set(MANAGED)
    for t in trees:
        if t.is_dir():
            names |= {p.name for p in t.iterdir()}
    return sorted(names - NEVER)


def _copy_tree(src: Path, dst: Path, names: list[str] | None = None) -> None:
    for name in (names if names is not None else MANAGED):
        if name in NEVER:
            continue
        s = src / name
        if not s.exists():
            continue
        d = dst / name
        if s.is_dir():
            if d.exists():
                for child in d.iterdir():
                    relp = f"{name}/{child.name}"
                    if relp in KEEP:
                        continue
                    if child.is_dir():
                        shutil.rmtree(child)
                    else:
                        child.unlink()
            shutil.copytree(s, d, dirs_exist_ok=True)
        else:
            shutil.copy2(s, d)


def apply(rel: Release, proxy: str = "", root: Path | None = None) -> str:
    """Install `rel` over the running copy. Returns a summary. Raises on failure (after rollback)."""
    root = root or paths.PROJECT_DIR
    py = str(paths.venv_python())
    if _is_git_checkout(root):
        code, out = _run(["git", "pull", "--ff-only"], cwd=root)
        if code != 0:
            raise RuntimeError(tr("git pull failed: {output}", output=out.strip()[-300:]))
        code, out = _run([py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(root / "requirements.txt")])
        if code != 0:
            raise RuntimeError(tr("pip install failed: {output}", output=out.strip()[-300:]))
        return tr("updated with git pull")
    stage = download_and_stage(rel, proxy)
    names = managed_names(stage)
    backup = Path(tempfile.mkdtemp(prefix="tthostkit-backup-"))
    try:
        _copy_tree(root, backup, names)
        _copy_tree(stage, root, names)
        args = [py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(root / "requirements.txt")]
        if proxy:
            args += ["--proxy", proxy]
        code, out = _run(args)
        if code != 0:
            raise RuntimeError(tr("pip install failed: {output}", output=out.strip()[-300:]))
        code, out = _run([py, "-X", "utf8", "-c", "import tthostkit.app, tthostkit.engine, tthostkit.ui.main_window"],
                         cwd=root, timeout=120)
        if code != 0:
            raise RuntimeError(tr("new version failed its import check: {output}", output=out.strip()[-300:]))
    except Exception:
        log.exception("update failed - rolling back")
        _copy_tree(backup, root, names)
        shutil.rmtree(backup, ignore_errors=True)
        raise
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    # The marker stays until the new version has started (confirm_started). If it cannot start, launch.pyw
    # uses the marker to put the old version back.
    (root / MARKER).write_text(json.dumps({"from": __version__, "to": rel.version, "ts": time.time(),
                                           "backup": str(backup), "names": names}), encoding="utf-8")
    return tr("updated {old} -> {new}", old=__version__, new=rel.version)


def undo_update(root: Path, why: str = "") -> bool:
    """Put back the version an update replaced, from the backup its marker names. True when it was put back.
    launch.pyw carries its own copy of this, because it must work when this package is the thing that is broken."""
    marker = root / MARKER
    try:
        d = json.loads(marker.read_text(encoding="utf-8"))
        backup = Path(d["backup"])
        if not backup.is_dir():
            return False
        _copy_tree(backup, root, [n for n in d.get("names") or MANAGED if isinstance(n, str)])
        (root / FAILED).write_text(json.dumps({"to": d.get("to"), "from": d.get("from"), "ts": time.time(), "why": why[:500]}),
                                   encoding="utf-8")
        marker.unlink(missing_ok=True)
        return True
    except (OSError, ValueError, KeyError, TypeError):
        return False


def failed_version(root: Path | None = None, within: float = 7 * 86400) -> str:
    """The version whose update was undone because it could not start, if that happened in the last week. The app
    does not install that version again by itself; the person can still choose to."""
    try:
        d = json.loads(((root or paths.PROJECT_DIR) / FAILED).read_text(encoding="utf-8"))
        return str(d.get("to") or "") if time.time() - float(d.get("ts") or 0) < within else ""
    except (OSError, ValueError, TypeError):
        return ""


def confirm_started(root: Path | None = None) -> None:
    """The new version is up: the update is final. Clears the marker and the older backups; the newest backup is
    kept until the next update, as a way back by hand."""
    root = root or paths.PROJECT_DIR
    marker = root / MARKER
    try:
        d = json.loads(marker.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    marker.unlink(missing_ok=True)
    (root / FAILED).unlink(missing_ok=True)
    keep = str(d.get("backup") or "")
    try:
        for old in Path(tempfile.gettempdir()).glob("tthostkit-backup-*"):
            if old.is_dir() and str(old) != keep:
                shutil.rmtree(old, ignore_errors=True)
    except OSError:
        pass


def restart_command() -> list[str]:
    """Relaunch after this process exits (the new instance waits for our PID)."""
    return plat.launch_args(paths.PROJECT_DIR, ["--wait-pid", str(os.getpid())])


def spawn_restart() -> None:
    subprocess.Popen(restart_command(), cwd=str(paths.PROJECT_DIR), creationflags=CREATE_NO_WINDOW | plat.DETACHED,
                     start_new_session=not plat.IS_WIN)


def wait_for_pid(pid: int, timeout: float = 60) -> None:
    plat.wait_for_pid(pid, timeout)


def finish_note() -> dict | None:
    """Read the marker left by apply(), so the UI can say 'Updated to x'. It is cleared by confirm_started(), once
    the new version is really up."""
    f = paths.PROJECT_DIR / MARKER
    if not f.exists():
        return None
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else None
    except (OSError, ValueError):
        f.unlink(missing_ok=True)
        return None
