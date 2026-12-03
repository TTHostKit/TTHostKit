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
