"""Entry point: single instance, logging, autostart, theme, engine, window."""
from __future__ import annotations

import argparse
import ctypes
import logging
import logging.handlers
import os
import sys
import winreg
from pathlib import Path

from . import APP_ID, APP_NAME, AUMID, OLD_APP_ID, __version__, paths

log = logging.getLogger("tiktokwatch")
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
SERVER_NAME = f"{APP_ID}-{os.environ.get('USERNAME', 'user')}"
OLD_SERVER_NAME = f"{OLD_APP_ID}-{os.environ.get('USERNAME', 'user')}"  # a copy from before 2.0.0 still running


def launch_command(minimized: bool = True) -> str:
    pyw = paths.venv_python(windowed=True)
    launcher = paths.PROJECT_DIR / "launch.pyw"
    return f'"{pyw}" -X utf8 "{launcher}"' + (" --minimized" if minimized else "")


def set_autostart(on: bool) -> None:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE | winreg.KEY_QUERY_VALUE) as k:
        if on:
            winreg.SetValueEx(k, APP_ID, 0, winreg.REG_SZ, launch_command(True))
        else:
            try:
                winreg.DeleteValue(k, APP_ID)
            except FileNotFoundError:
                pass


def autostart_enabled() -> bool:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, APP_ID)
            return True
    except FileNotFoundError:
        return False


def setup_logging(dp: paths.DataPaths, level: str) -> None:
    dp.logs.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger("tiktokwatch")
    root.setLevel(level)
    fh = logging.handlers.RotatingFileHandler(dp.log_file, maxBytes=5_000_000, backupCount=5, encoding="utf-8")
    fh.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s", "%Y-%m-%d %H:%M:%S"))
    root.addHandler(fh)
    if sys.stderr and not sys.executable.lower().endswith("pythonw.exe"):
        sh = logging.StreamHandler()
        sh.setFormatter(logging.Formatter("%(levelname)s %(name)s: %(message)s"))
        root.addHandler(sh)
    for noisy in ("TikTokLive", "httpx", "websockets", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)

    def hook(t, v, tb):
        log.critical("unhandled exception", exc_info=(t, v, tb))
    sys.excepthook = hook


def _watch_for_hangs(app, folder):
    """If the window stops responding for 30 seconds, write what every thread was doing to
    Logs/hang_<time>.txt, once per freeze. That file is what tells us why it froze."""
    import faulthandler
    import threading
    import time
    from PySide6.QtCore import QTimer
    beat = {"t": time.time()}
    timer = QTimer(app)
    timer.setInterval(2000)
    timer.timeout.connect(lambda: beat.__setitem__("t", time.time()))
    timer.start()

    def watch() -> None:
        dumped = 0.0
        while True:
            time.sleep(5)
            last = beat["t"]
            if time.time() - last > 30 and dumped != last:
                dumped = last
                try:
                    path = Path(folder) / f"hang_{time.strftime('%Y-%m-%d_%H-%M-%S')}.txt"
                    with open(path, "w", encoding="utf-8") as f:
                        f.write(f"The window stopped responding at {time.strftime('%H:%M:%S', time.localtime(last))}." + os.linesep * 2)
                        f.flush()
                        faulthandler.dump_traceback(file=f, all_threads=True)
                    log.error("the window has not responded for 30 s; thread states saved to %s", path.name)
                except Exception:  # noqa: BLE001 - a watchdog must never be the thing that fails
                    pass

    threading.Thread(target=watch, name="hang-watch", daemon=True).start()
    return timer


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tthostkit")
    ap.add_argument("--minimized", action="store_true", help="start hidden in the tray")
    ap.add_argument("--screenshots", metavar="DIR", help="render every page to PNGs in DIR, then exit")
    ap.add_argument("--theme", choices=["dark", "light"], help="override theme (screenshots)")
    ap.add_argument("--no-engine", action="store_true", help="do not start monitoring (UI testing)")
    ap.add_argument("--wait", type=int, default=0, help="screenshots: seconds to let monitoring run first")
    ap.add_argument("--wait-pid", type=int, default=0, help=argparse.SUPPRESS)
    ap.add_argument("--restart", action="store_true",
                    help=f"ask the running {APP_NAME} to finish its recordings and start again")
    args = ap.parse_args(argv)
    if args.wait_pid:  # relaunch after an update: let the old process exit first
        from .updater import wait_for_pid
        wait_for_pid(args.wait_pid, 60)

    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(AUMID)
    except Exception:
        pass
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")

    from PySide6.QtCore import Qt
    from PySide6.QtGui import QIcon
    from PySide6.QtNetwork import QLocalServer, QLocalSocket
    from PySide6.QtWidgets import QApplication

    from PySide6 import QtWebEngineWidgets  # noqa: F401 - must load before QApplication
    QApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    app = QApplication(sys.argv[:1])
    app.setApplicationName(APP_NAME)
    app.setApplicationVersion(__version__)
    app.setOrganizationName(APP_ID)
    app.setWindowIcon(QIcon(str(paths.APP_ICON)))
    app.setQuitOnLastWindowClosed(False)
    from .ui.widgets import SmoothScroll
    app._smooth_scroll = SmoothScroll(app)  # one natural wheel feel everywhere
    from .ui.export import ExportHook
    app._export_hook = ExportHook(app)  # every list can be exported from its right-click menu

    # -- single instance --------------------------------------------------------
    server = None
    if not args.screenshots:
        for name in (SERVER_NAME, OLD_SERVER_NAME):  # this version, or one from before the rename
            sock = QLocalSocket()
            sock.connectToServer(name)
            if sock.waitForConnected(400):
                sock.write(b"restart" if args.restart else b"show")
                sock.flush()
                sock.waitForBytesWritten(400)
                sock.disconnectFromServer()
                return 0
        QLocalServer.removeServer(SERVER_NAME)
        server = QLocalServer()
        server.listen(SERVER_NAME)

    from .db import Database
    from .settings import Settings
    from .ui import theme

    moved: list[str] = []
    if not args.screenshots:  # what a version from before the rename left behind: settings, autostart, shortcuts
        from . import migrate
        moved = migrate.run(Path(os.environ.get("APPDATA", str(Path.home()))), paths.OLD_DATA_ROOT, paths.DEFAULT_DATA_ROOT,
                            paths.PROJECT_DIR, launch_command(True), env_override=bool(paths.env("SETTINGS_DIR")))
    settings = Settings()
    dp = settings.data_paths().ensure()
    setup_logging(dp, settings.get("general.log_level"))
    for line in moved:
        log.info("rename to %s: %s", APP_NAME, line)
    log.info("%s %s starting (python %s)", APP_NAME, __version__, sys.version.split()[0])
    try:
        set_autostart(bool(settings.get("general.start_with_windows")))
    except OSError as e:
        log.warning("autostart: %s", e)

    theme.apply(app, args.theme or settings.get("general.theme"))
    db = Database(dp.db)

    from .engine import Engine
    from .ui.main_window import MainWindow
    engine = Engine(settings, db, dp)
    from .updater import finish_note
    note = finish_note()
    if note:
        db.add_event("update", f"Updated to {APP_NAME} {note.get('to')}", f"from {note.get('from')}")
    win = MainWindow(app, settings, db, engine)
    app._export_hook.win = win
    if not args.screenshots:
        app._hang_watch = _watch_for_hangs(app, dp.logs)

    if server is not None:
        def on_conn():
            c = server.nextPendingConnection()
            if c:
                c.waitForReadyRead(300)
                if bytes(c.readAll()).strip() == b"restart":
                    log.info("restart requested from the command line")
                    win.restart_app()  # recordings are finalised first
                else:
                    win.show_window()
        server.newConnection.connect(on_conn)

    if not args.no_engine:
        engine.start()
    if args.screenshots:
        from .screens import ScreenshotRunner
        runner = ScreenshotRunner(app, win, Path(args.screenshots), args.wait)
        runner.start()
    elif not (args.minimized and settings.get("general.start_minimized")):
        win.show_window()
    rc = app.exec()
    log.info("exit %s", rc)
    return rc


if __name__ == "__main__":
    sys.exit(main())
