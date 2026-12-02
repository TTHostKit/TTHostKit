"""The build's own check of a signed checksum list, with the same code the app uses:

    python scripts/check_release_sig.py SHA256SUMS.txt [SHA256SUMS.txt.sig]

Exit 0: the app would accept this release (signed with a key in tthostkit/update_key.py, or no key yet and
no signature expected). Exit 1: it would refuse it, so the release must not go out. Standard library only.
"""
from __future__ import annotations

import base64
import binascii
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tthostkit" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def accepted(sums: bytes, sig_text: str, keys: tuple[str, ...]) -> bool:
    """Whether any line of the signature file is a signature of `sums` under any of `keys`."""
    ed = load("ed25519")
    for line in sig_text.split():
        try:
            sig = base64.b64decode(line, validate=True)
        except (binascii.Error, ValueError):
            continue
        for k in keys:
            try:
                if ed.verify(base64.b64decode(k, validate=True), sums, sig):
                    return True
            except (binascii.Error, ValueError):
                continue
    return False


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 1
    keys = tuple(load("update_key").PUBLIC_KEYS)
    sig_file = Path(argv[1]) if len(argv) > 1 else None
    if not keys:
        print("No update key in this version yet: the release goes out with checksums only.")
        return 0
    if sig_file is None or not sig_file.is_file():
        print("This version expects signed releases, and there is no signature. Is the UPDATE_SIGNING_KEY secret set?")
        return 1
    if not accepted(Path(argv[0]).read_bytes(), sig_file.read_text(encoding="utf-8"), keys):
        print("The signature does not match the key in tthostkit/update_key.py. The app would refuse this release.")
        return 1
    print("Signed, and the signature matches the app's key.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
