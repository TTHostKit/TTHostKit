"""Self-update from GitHub releases.

Flow: check the latest release -> compare with __version__ -> download the
release zip -> verify it -> back up the current code -> copy the new code over
(the .venv, user data and settings are never touched) -> pip install the
requirements -> restart. A git checkout is updated with `git pull --ff-only`
instead. Any failure rolls back to the backup.
"""
from __future__ import annotations

import io
import json
import logging
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile
from dataclasses import dataclass
from pathlib import Path

from . import __version__, paths

log = logging.getLogger("tiktokwatch.updater")

REPO = "tthostkit/tthostkit"
API = f"https://api.github.com/repos/{REPO}"
CREATE_NO_WINDOW = 0x08000000
# Paths inside the project that an update may replace.
MANAGED = ["tiktokwatch", "assets", "scripts", "tests", "docs", ".github", "LICENSE", "launch.pyw", "install.ps1", "run.ps1", "get.ps1",
           "requirements.txt", "README.md", "CHANGELOG.md", "pytest.ini"]
KEEP = {".venv", ".git", "docs/screenshots"}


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
    zips = [a for a in data.get("assets", []) if a["name"].lower().endswith(".zip")]
    asset = next((a["browser_download_url"] for want in ("tthostkit", "tiktokwatch")  # the new name first, then the old
                  for a in zips if a["name"].lower().startswith(want)), None)
    return Release(tag=data["tag_name"], name=data.get("name") or data["tag_name"], notes=data.get("body") or "",
                   zip_url=asset or data["zipball_url"], html_url=data["html_url"],
                   published=data.get("published_at") or "")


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
        if n.endswith("tiktokwatch/__init__.py"):
            return n[: -len("tiktokwatch/__init__.py")]
    raise RuntimeError("downloaded archive does not contain the tiktokwatch package")


def download_and_stage(rel: Release, proxy: str = "") -> Path:
    stage = Path(tempfile.mkdtemp(prefix="tiktokwatch-update-"))
    with _client(proxy) as c:
        r = c.get(rel.zip_url)
        r.raise_for_status()
        blob = r.content
    with zipfile.ZipFile(io.BytesIO(blob)) as zf:
        root = _extract_root(zf)
        for n in zf.namelist():
            if not n.startswith(root) or n.endswith("/"):
                continue
            rel_path = n[len(root):]
            if not rel_path or ".." in Path(rel_path).parts:
                continue
            dest = stage / rel_path
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(zf.read(n))
    init = (stage / "tiktokwatch" / "__init__.py").read_text(encoding="utf-8")
    if f'__version__ = "{rel.version}"' not in init:
        log.warning("release %s: package version line does not match tag", rel.tag)
    return stage


def _copy_tree(src: Path, dst: Path) -> None:
    for name in MANAGED:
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
            raise RuntimeError("git pull failed: " + out.strip()[-300:])
        _run([py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(root / "requirements.txt")])
        return "updated with git pull"
    stage = download_and_stage(rel, proxy)
    backup = Path(tempfile.mkdtemp(prefix="tiktokwatch-backup-"))
    try:
        _copy_tree(root, backup)
        _copy_tree(stage, root)
        args = [py, "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(root / "requirements.txt")]
        if proxy:
            args += ["--proxy", proxy]
        code, out = _run(args)
        if code != 0:
            raise RuntimeError("pip install failed: " + out.strip()[-300:])
        code, out = _run([py, "-X", "utf8", "-c", "import tiktokwatch.app, tiktokwatch.engine, tiktokwatch.ui.main_window"],
                         cwd=root, timeout=120)
        if code != 0:
            raise RuntimeError("new version failed its import check: " + out.strip()[-300:])
    except Exception:
        log.exception("update failed - rolling back")
        _copy_tree(backup, root)
        raise
    finally:
        shutil.rmtree(stage, ignore_errors=True)
    (root / ".update.json").write_text(json.dumps({"from": __version__, "to": rel.version, "ts": time.time(),
                                                    "backup": str(backup)}), encoding="utf-8")
    return f"updated {__version__} -> {rel.version}"


def restart_command() -> list[str]:
    """Relaunch after this process exits (the new instance waits for our PID)."""
    return [str(paths.venv_python(windowed=True)), "-X", "utf8", str(paths.PROJECT_DIR / "launch.pyw"),
            "--wait-pid", str(os.getpid())]


def spawn_restart() -> None:
    subprocess.Popen(restart_command(), cwd=str(paths.PROJECT_DIR), creationflags=CREATE_NO_WINDOW | 0x00000008)


def wait_for_pid(pid: int, timeout: float = 60) -> None:
    import ctypes
    SYNCHRONIZE = 0x00100000
    h = ctypes.windll.kernel32.OpenProcess(SYNCHRONIZE, False, int(pid))
    if h:
        ctypes.windll.kernel32.WaitForSingleObject(h, int(timeout * 1000))
        ctypes.windll.kernel32.CloseHandle(h)


def finish_note() -> dict | None:
    """Read and clear the marker left by apply(), so the UI can say 'Updated to x'."""
    f = paths.PROJECT_DIR / ".update.json"
    if not f.exists():
        return None
    try:
        d = json.loads(f.read_text(encoding="utf-8"))
    except ValueError:
        d = None
    f.unlink(missing_ok=True)
    return d
