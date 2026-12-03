"""The Microsoft Store copy (MSIX): it starts through its own stable name, leaves updating to the Store, and its
manifest carries the identity Partner Center gave the product."""
from __future__ import annotations

import asyncio
import xml.etree.ElementTree as ET
from pathlib import Path

from tthostkit import app, engine_services, plat

ROOT = Path(__file__).resolve().parent.parent
NS = {"m": "http://schemas.microsoft.com/appx/manifest/foundation/windows10",
      "uap": "http://schemas.microsoft.com/appx/manifest/uap/windows10"}


def test_not_packaged_when_run_from_source():
    assert plat.PACKAGED is False


def test_store_copy_starts_through_its_alias(monkeypatch):
    monkeypatch.setattr(plat, "PACKAGED", True)
    assert plat.launch_args(ROOT, ["--minimized"]) == [str(plat.STORE_ALIAS), "--minimized"]
    assert app.launch_command(True) == f'"{plat.STORE_ALIAS}" --minimized'
    assert app.launch_command(False) == f'"{plat.STORE_ALIAS}"'


class _Fake:
    """Just enough of the engine for the update methods to answer before they touch anything."""
    def __init__(self):
        self.app_update_status = ""
        self.sent = []
        self.app_update_state = type("S", (), {"emit": lambda _s, v: self.sent.append(v)})()

    def __getattr__(self, name):  # anything else means the method went further than it should
        raise AssertionError(f"the Store copy touched {name}")


def test_store_copy_leaves_updates_to_the_store(monkeypatch):
    monkeypatch.setattr(plat, "PACKAGED", True)
    f = _Fake()
    msg = "Updates come from the Microsoft Store"
    assert asyncio.run(engine_services.ServicesMixin.check_app_update(f)) == msg
    assert f.sent == [msg]
    assert asyncio.run(engine_services.ServicesMixin._install_app_update(f)) == msg
    assert asyncio.run(engine_services.ServicesMixin.run_updates(f)) == msg


def test_manifest_identity_and_images():
    root = ET.parse(ROOT / "msix" / "AppxManifest.xml").getroot()
    ident = root.find("m:Identity", NS)
    assert ident.get("Name") == "JayminPatel.TTHostKit"
    assert ident.get("Publisher") == "CN=C8FE42D9-79E8-4116-BE11-7DE6CF87A40F"
    assert ident.get("Version") == "@VERSION4@"
    from scripts.build_msix import ICONS  # noqa: PLC0415
    used = {root.find("m:Properties/m:Logo", NS).text}
    ve = root.find("m:Applications/m:Application/uap:VisualElements", NS)
    used |= {ve.get("Square150x150Logo"), ve.get("Square44x44Logo")}
    assert {u.split("\\", 1)[1] for u in used} <= set(ICONS)
    assert all(u.startswith("Images\\") for u in used)


def _pe(cert_offset: int, cert_size: int, length: int = 1024) -> bytes:
    """A minimal 64-bit Windows program header whose certificate entry says (offset, size)."""
    import struct  # noqa: PLC0415
    data = bytearray(length)
    data[:2] = b"MZ"
    struct.pack_into("<I", data, 0x3C, 0x80)
    data[0x80:0x84] = b"PE\0\0"
    struct.pack_into("<H", data, 0x80 + 24, 0x20B)
    struct.pack_into("<II", data, 0x80 + 24 + 112 + 32, cert_offset, cert_size)
    return bytes(data)


def test_a_cut_off_signature_is_cleared_so_the_package_can_be_signed(tmp_path):
    from scripts.build_msix import broken_signature, drop_broken_signatures  # noqa: PLC0415
    cut = tmp_path / "python" / "DLLs" / "tcl86t.dll"
    cut.parent.mkdir(parents=True)
    cut.write_bytes(_pe(1024, 7408))          # the signature would start at the end of the file
    whole = tmp_path / "python" / "ok.dll"
    whole.write_bytes(_pe(512, 256))          # a signature that is really there is left alone
    text = tmp_path / "python" / "notes.dll"
    text.write_bytes(b"not a program")
    assert broken_signature(cut.read_bytes()) and not broken_signature(whole.read_bytes())
    assert drop_broken_signatures(tmp_path) == [cut]
    assert not broken_signature(cut.read_bytes())
    assert len(cut.read_bytes()) == 1024 and whole.read_bytes() == _pe(512, 256)
