"""Build the Microsoft Store package into dist/:

    TTHostKit-<version>-x64.msix    the package uploaded to Partner Center (the Store signs it)

Run on Windows, with the Windows SDK installed (makeappx.exe) and the free tool "uv":

    python scripts/build_msix.py

How the package is put together, as for the Mac app: its own copy of Python (a free, relocatable build fetched by
uv), the packages in requirements.txt installed into that Python, the files git tracks, TTHostKit.exe (compiled
from msix/Launcher.cs) that starts it, the icons made from assets/app_512.png, and msix/AppxManifest.xml.

The package is not signed here. The Store signs it after certification. To install it on a test PC it has to be
signed with a certificate whose subject is the manifest's Publisher; the workflow does that with a throwaway one.
"""
from __future__ import annotations

import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_installer import CSC, NEVER, ROOT, files, version  # noqa: E402

PY_VERSION = os.environ.get("PY_VERSION", "3.12.10")
import tempfile  # noqa: E402

# the layout is a few hundred MB: build it outside the repository (which may sit in a synced folder)
BUILD = Path(os.environ.get("TTHOSTKIT_MSIX_BUILD") or Path(tempfile.gettempdir()) / "tthostkit-msix")
LAYOUT = BUILD / "layout"
DIST = ROOT / "dist"
SKIP = NEVER + ("site/", "msix/", "installer/", "mac/", "tests/")  # not needed by the app inside the package
ICONS = {"Square44x44Logo.png": 44, "Square150x150Logo.png": 150, "StoreLogo.png": 50,
         "Square44x44Logo.targetsize-256_altform-unplated.png": 256}


def run(cmd: list[str], **kw) -> None:
    print("  >", " ".join(str(c) for c in cmd[:6]), "…" if len(cmd) > 6 else "")
    subprocess.run(cmd, check=True, **kw)


def makeappx() -> Path:
    found = sorted((Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / "Windows Kits" / "10" / "bin").glob("10.*/x64/makeappx.exe"))
    if not found:
        raise SystemExit("makeappx.exe was not found: install the Windows SDK.")
    return found[-1]


def _cert_entry(data: bytes) -> int | None:
    """Where in a Windows program file (exe/dll/pyd) its signature entry sits, or None if it is not one."""
    if data[:2] != b"MZ" or len(data) < 0x40:
        return None
    pe = struct.unpack_from("<I", data, 0x3C)[0]
    if data[pe:pe + 4] != b"PE\0\0":
        return None
    opt = pe + 24
    magic = struct.unpack_from("<H", data, opt)[0]
    return opt + (112 if magic == 0x20B else 96) + 8 * 4  # data directory 4: the certificate table


def broken_signature(data: bytes) -> bool:
    """True when the file says it carries a signature that is not there (it would run past the end of the file)."""
    at = _cert_entry(data)
    if at is None:
        return False
    off, size = struct.unpack_from("<II", data, at)
    return size != 0 and off + size > len(data)


def drop_broken_signatures(folder: Path) -> list[Path]:
    """The Python that uv fetches ships some DLLs (vcruntime140, tcl86t, tk86t) whose signature was cut off but
    whose header still points at it. Windows loads them, but signtool cannot sign a package that holds one
    (error 0x800700C1), and the Store signs the package. Clearing the header's pointer makes them plain unsigned
    files, which is what they already are."""
    fixed = []
    for p in folder.rglob("*"):
        if p.suffix.lower() not in (".exe", ".dll", ".pyd") or not p.is_file():
            continue
        data = bytearray(p.read_bytes())
        if broken_signature(data):
            struct.pack_into("<II", data, _cert_entry(data), 0, 0)
            p.chmod(0o666)
            p.write_bytes(bytes(data))
            fixed.append(p)
    return fixed


def python_runtime() -> Path:
    uv = shutil.which("uv")
    if not uv:
        raise SystemExit("uv was not found: python -m pip install uv")
    run([uv, "python", "install", PY_VERSION, "--install-dir", str(BUILD / "py")])
    src = next((p for p in (BUILD / "py").glob(f"cpython-{PY_VERSION}-windows-x86_64-*") if p.is_dir()), None)
    if src is None:
        raise SystemExit(f"the Python build was not found under {BUILD / 'py'}")
    dst = LAYOUT / "python"
    shutil.copytree(src, dst)
    for marker in dst.rglob("EXTERNALLY-MANAGED"):
        marker.unlink()
    return dst / "python.exe"


def main() -> None:
    if sys.platform != "win32":
        raise SystemExit("this script builds the Windows Store package and must run on Windows")
    ver = version()
    ver4 = ".".join((ver.split("-")[0].split(".") + ["0", "0", "0"])[:3] + ["0"])  # the Store wants the 4th part 0
    print(f"== TT HostKit {ver} for the Microsoft Store ({ver4})")
    shutil.rmtree(LAYOUT, ignore_errors=True)  # the downloaded Python under BUILD/py is kept and reused
    if LAYOUT.exists():
        raise SystemExit(f"{LAYOUT} could not be emptied (is a program from it still running?)")
    LAYOUT.mkdir(parents=True)
    DIST.mkdir(exist_ok=True)

    print(f"== Python {PY_VERSION}")
    py = python_runtime()

    print("== packages")
    reqs = [l for l in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
            if l.strip() and not l.lstrip().startswith("#") and not l.lower().startswith("pytest")]
    (BUILD / "requirements.txt").write_text("\n".join(reqs) + "\n", encoding="utf-8")
    # -s: the build PC's own user packages must neither satisfy a requirement nor leak into the package
    run([str(py), "-s", "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "--no-warn-script-location",
         "-r", str(BUILD / "requirements.txt")])

    print("== the app's files")
    for name in files(False):
        if name.startswith(SKIP):
            continue
        dst = LAYOUT / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, dst)
    # the package's files are read-only once installed, so Python cannot cache compiled code: compile it now
    run([str(py), "-s", "-m", "compileall", "-q", "-x", r"[\\/]test[s]?[\\/]", str(LAYOUT / "tthostkit"), str(LAYOUT / "python" / "Lib")])

    print("== launcher")
    csc = next((c for c in CSC if c.exists()), None)
    if csc is None:
        raise SystemExit("The C# compiler of .NET Framework 4 was not found (it ships with Windows 10 and 11).")
    run([str(csc), "/nologo", "/target:winexe", "/optimize+", "/platform:x64", f"/out:{LAYOUT / 'TTHostKit.exe'}",
         f"/win32icon:{ROOT / 'assets' / 'app.ico'}", "/r:System.dll", "/r:System.Windows.Forms.dll",
         str(ROOT / "msix" / "Launcher.cs")])

    print("== icons and manifest")
    (LAYOUT / "Images").mkdir()  # not "Assets": on Windows that is the same folder as the app's own assets/
    sizes = ";".join(f"{n}={s}" for n, s in ICONS.items())
    # Pillow is one of the app's own packages, so the package's Python makes the icons
    run([str(py), "-I", "-c",
         "import sys; from PIL import Image; src = Image.open(sys.argv[1]).convert('RGBA')\n"
         "for item in sys.argv[3].split(';'):\n"
         "    n, s = item.split('='); src.resize((int(s), int(s)), Image.LANCZOS).save(sys.argv[2] + '/' + n)",
         str(ROOT / "assets" / "app_512.png"), str(LAYOUT / "Images"), sizes])
    manifest = (ROOT / "msix" / "AppxManifest.xml").read_text(encoding="utf-8").replace("@VERSION4@", ver4)
    (LAYOUT / "AppxManifest.xml").write_text(manifest, encoding="utf-8")

    print("== program files with a cut-off signature (signing the package would fail)")
    for p in drop_broken_signatures(LAYOUT):
        print("  cleared:", p.relative_to(LAYOUT))
    left = [p for p in LAYOUT.rglob("*") if p.suffix.lower() in (".exe", ".dll", ".pyd") and p.is_file()
            and broken_signature(p.read_bytes())]
    if left:
        raise SystemExit(f"still a cut-off signature in: {left}")

    print("== packing")
    out = DIST / f"TTHostKit-{ver}-x64.msix"
    out.unlink(missing_ok=True)
    run([str(makeappx()), "pack", "/o", "/h", "SHA256", "/d", str(LAYOUT), "/p", str(out)], stdout=subprocess.DEVNULL)
    print(f"{out.relative_to(ROOT)}  {out.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
