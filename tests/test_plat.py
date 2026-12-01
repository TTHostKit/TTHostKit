"""The one place that knows Windows from the Mac."""
import sys
from pathlib import Path

from tthostkit import paths, plat


def test_flags_are_zero_off_windows():
    if plat.IS_WIN:
        assert plat.NO_WINDOW == 0x08000000 and plat.EXE == ".exe"
    else:                                   # subprocess refuses any creation flag away from Windows
        assert plat.NO_WINDOW == plat.DETACHED == plat.BELOW_NORMAL == 0 and plat.EXE == ""


def test_folders_follow_the_system():
    base = str(plat.settings_base())
    if plat.IS_MAC:
        assert base.endswith("Library/Application Support")
        assert str(paths.DEFAULT_DATA_ROOT).endswith("Library/Application Support/TTHostKit/Data")
        assert str(paths.DataPaths().logs).endswith("Library/Logs/TTHostKit")
    assert paths.DataPaths("somewhere").logs == Path("somewhere") / "Logs"      # a chosen data folder keeps its logs inside
    assert paths.venv_script("yt-dlp").name == "yt-dlp" + plat.EXE
    assert all(c.name == "ffmpeg" + plat.EXE for c in paths.FFMPEG_CANDIDATES)


def test_mac_alert_text_is_quoted():
    b = chr(92)                             # one backslash
    s = plat.mac_notify_script('Nova "the host" is live', "line one" + chr(10) + "line two " + b + " end", "Glass")
    assert s == ('display notification "line one line two ' + b + b + ' end" with title "Nova ' + b + '"the host' + b + '" is live" sound name "Glass"')
    assert "sound name" not in plat.mac_notify_script("a", "b")


def test_launch_command(tmp_path):
    args = plat.launch_args(tmp_path, ["--minimized"])
    assert args[-1] == "--minimized" and str(tmp_path / "launch.pyw") in args and args[0] == str(plat.python(windowed=True))
    assert plat.app_bundle(tmp_path) is None
    if plat.IS_MAC:
        inside = tmp_path / "TT HostKit.app" / "Contents" / "Resources" / "app"
        inside.mkdir(parents=True)
        got = plat.launch_args(inside, ["--minimized"])
        assert got[:2] == ["/usr/bin/open", "-n"] and got[2].endswith("TT HostKit.app") and got[3:] == ["--args", "--minimized"]


def test_start_at_login_on_a_mac(tmp_path, monkeypatch):
    if not plat.IS_MAC:
        return
    monkeypatch.setattr(plat, "mac_agent_file", lambda: tmp_path / "agent.plist")
    assert not plat.autostart_enabled("TTHostKit")
    plat.set_autostart(True, "TTHostKit", "", [sys.executable, "launch.pyw", "--minimized"])
    import plistlib
    d = plistlib.loads((tmp_path / "agent.plist").read_bytes())
    assert d["RunAtLoad"] is True and d["ProgramArguments"][-1] == "--minimized" and plat.autostart_enabled("TTHostKit")
    plat.set_autostart(False, "TTHostKit", "", [])
    assert not plat.autostart_enabled("TTHostKit")
