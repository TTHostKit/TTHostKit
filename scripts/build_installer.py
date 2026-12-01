"""Build the release files into dist/:

    TTHostKit-<version>.zip    the app's files (what the command-line installer and the updater download)
    TTHostKit-Setup.exe        the double-click installer, with that zip packed inside
    SHA256SUMS.txt             a checksum for each, to publish with the release

Free tools only: the zip is made here, and the installer is compiled from installer/Setup.cs with
the C# compiler that ships with Windows (.NET Framework 4). Nothing is downloaded and nothing is
signed.

    .venv\\Scripts\\python scripts\\build_installer.py            from the files git tracks
    .venv\\Scripts\\python scripts\\build_installer.py --untracked  also files not yet added (a test build)
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
NEVER = ("work-orders/", "dist/", ".venv/", ".claude/")  # never shipped, tracked or not
CSC = [Path(os.environ.get("WINDIR", r"C:\Windows")) / "Microsoft.NET" / f / "v4.0.30319" / "csc.exe" for f in ("Framework64", "Framework")]


def version() -> str:
    for line in (ROOT / "tiktokwatch" / "__init__.py").read_text(encoding="utf-8").splitlines():
        if line.startswith("__version__"):
            return line.split('"')[1]
    raise SystemExit("no __version__ in tiktokwatch/__init__.py")


def files(untracked: bool) -> list[str]:
    args = ["git", "ls-files", "--cached"] + (["--others", "--exclude-standard"] if untracked else [])
    out = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, check=True).stdout.splitlines()
    return sorted({f for f in out if f and not f.startswith(NEVER) and (ROOT / f).is_file()})


def make_zip(ver: str, names: list[str]) -> Path:
    path = DIST / f"TTHostKit-{ver}.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for n in names:
            z.write(ROOT / n, f"TTHostKit-{ver}/{n}")
    return path


def make_setup(ver: str, payload: Path) -> Path:
    csc = next((c for c in CSC if c.exists()), None)
    if csc is None:
        raise SystemExit("The C# compiler of .NET Framework 4 was not found (it ships with Windows 10 and 11).")
    parts = (ver.split("-")[0].split(".") + ["0", "0", "0"])[:4]
    src = (ROOT / "installer" / "Setup.cs").read_text(encoding="utf-8").replace("@VERSION4@", ".".join(parts)).replace("@VERSION@", ver)
    tmp = DIST / "Setup.build.cs"
    tmp.write_text(src, encoding="utf-8-sig")
    out = DIST / "TTHostKit-Setup.exe"
    cmd = [str(csc), "/nologo", "/target:winexe", "/optimize+", "/platform:anycpu", f"/out:{out}", f"/win32icon:{ROOT / 'assets' / 'app.ico'}",
           f"/resource:{payload},payload.zip", "/r:System.dll", "/r:System.Core.dll", "/r:System.Drawing.dll", "/r:System.Windows.Forms.dll",
           "/r:System.IO.Compression.dll", "/r:System.IO.Compression.FileSystem.dll", str(tmp)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    tmp.unlink(missing_ok=True)
    if r.returncode:
        raise SystemExit("The installer did not compile:\n" + r.stdout + r.stderr)
    return out


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    untracked = "--untracked" in sys.argv
    DIST.mkdir(exist_ok=True)
    ver = version()
    names = files(untracked)
    dirty = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    if dirty:
        print("note: the folder has changes that are not committed; a release should be built from a clean one")
    z = make_zip(ver, names)
    exe = make_setup(ver, z)
    sums = DIST / "SHA256SUMS.txt"
    sums.write_text("".join(f"{sha256(p)}  {p.name}\n" for p in (exe, z)), encoding="utf-8")
    for p in (z, exe, sums):
        print(f"{p.relative_to(ROOT)}  {p.stat().st_size:,} bytes")
    print(sums.read_text(encoding="utf-8"), end="")


if __name__ == "__main__":
    main()
