"""Entry point: single instance, logging, autostart, theme, engine, window."""
from __future__ import annotations

import argparse
import logging
import logging.handlers
import os
import shutil
import sys
import threading
import time
from pathlib import Path

from . import APP_ID, APP_NAME, AUMID, OLD_APP_ID, __version__, paths, plat
from .i18n import tr

log = logging.getLogger("tthostkit")
RUN_KEY = plat.RUN_KEY
SERVER_NAME = f"{APP_ID}-{plat.user_name()}"
OLD_SERVER_NAME = f"{OLD_APP_ID}-{plat.user_name()}"  # a copy from before 2.0.0 still running


def launch_command(minimized: bool = True) -> str:
    if plat.PACKAGED:  # the Store copy's folder changes with every version; its start name does not
        return f'"{plat.STORE_ALIAS}"' + (" --minimized" if minimized else "")
    pyw = paths.venv_python(windowed=True)
    launcher = paths.PROJECT_DIR / "launch.pyw"
    return f'"{pyw}" -X utf8 "{launcher}"' + (" --minimized" if minimized else "")


def set_autostart(on: bool) -> None:
    plat.set_autostart(on, APP_ID, launch_command(True), plat.launch_args(paths.PROJECT_DIR, ["--minimized"]))


def autostart_enabled() -> bool:
    return plat.autostart_enabled(APP_ID)


def setup_logging(dp: paths.DataPaths, level: str) -> None:
    dp.logs.mkdir(parents=True, exist_ok=True)
    root = logging.getLogger("tthostkit")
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


def open_database(path: Path, backups: Path, tell=None):
    """Open the database, and deal with a damaged one instead of failing to start.

    A file SQLite cannot read, or one that fails its own check, is moved aside (never deleted) and the newest daily
    backup is put in its place; with no backup the app starts with an empty database. `tell(title, text)` shows the
    person what happened. Returns (database, what_happened), where what_happened is "" when all was well."""
    import sqlite3

    from .db import Database, UpgradeFailed

    aside_wal = paths.set_aside_foreign_wal(path, backups)
    if aside_wal:
        log.warning("side files of another, smaller database lay beside the database; they were moved to %s "
                    "and the database was opened without them", aside_wal)

    def try_open():
        db = Database(path)
        state = db.check()
        if state != "ok":
            db.close()
            raise sqlite3.DatabaseError(state)
        return db
    try:
        return try_open(), ""
    except UpgradeFailed:
        raise                                   # the data is intact and a copy was made; the message says where
    except sqlite3.DatabaseError as e:
        why = str(e)[:200]
    log.error("the database cannot be used (%s)", why)
    stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
    aside = path.with_name(f"{path.stem}.damaged-{stamp}{path.suffix}")
    try:
        path.replace(aside)
        for ext in ("-wal", "-shm"):               # the damaged file's side files must not be applied to its replacement
            side = Path(str(path) + ext)
            if side.exists():
                side.replace(Path(str(aside) + ext))
    except OSError as e:
        raise RuntimeError(f"The database is damaged and could not be moved aside: {e}") from e
    newest = paths.daily_copies(backups)[-1:]
    what = ""
    if newest:
        try:
            shutil.copy2(newest[0], path)
            db = try_open()
            day = newest[0].stem[-10:]
            what = (tr("The database was damaged and could not be read. The backup from {day} was put in its place, so anything saved after that day is missing from the lists. Recordings and chat files are not affected. The damaged file was kept as {name}.", day=day, name=aside.name))
            log.warning("database restored from the backup of %s", day)
            if tell:
                tell(tr("Database restored from a backup"), what)
            return db, what
        except (sqlite3.DatabaseError, OSError) as e:
            log.error("the backup %s could not be used either: %s", newest[0].name, e)
            Path(path).unlink(missing_ok=True)
    db = Database(path)
    what = (tr("The database was damaged and could not be read, and there was no backup to use. The app has started with an empty one. Recordings and chat files are still in the data folder. The damaged file was kept as {name}.", name=aside.name))
    if tell:
        tell(tr("Database could not be read"), what)
    return db, what


def backup_soon(db, backups: Path) -> None:
    """Today's copy of the database, made in the background a minute after starting and then once a day."""
    def work():
        time.sleep(60)
        while True:
            try:
                made = db.daily_backup(backups)
                if made:
                    log.info("database backed up to %s", made.name)
            except Exception as e:  # noqa: BLE001 - a failed backup must never stop the app
                log.warning("the daily database backup failed: %s", e)
            time.sleep(6 * 3600)
    threading.Thread(target=work, name="db-backup", daemon=True).start()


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

    plat.set_app_id(AUMID)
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
    from .ui.wholerows import WholeRows
    app._whole_rows = WholeRows(app)  # no list shows a row cut in half at its edge
    from .ui.export import ExportHook
    app._export_hook = ExportHook(app)  # every list can be exported from its right-click menu

    # -- single instance --------------------------------------------------------
    server = None
    if not args.screenshots:
        # a demo copy (TTHOSTKIT_DEMO) has a name of its own: it runs beside the real app and never talks to it
        own = SERVER_NAME + "-demo" if paths.env("DEMO") else SERVER_NAME
        for name in ((own,) if own != SERVER_NAME else (SERVER_NAME, OLD_SERVER_NAME)):  # this version, or one from before the rename
            sock = QLocalSocket()
            sock.connectToServer(name)
            if sock.waitForConnected(400):
                sock.write(b"restart" if args.restart else b"show")
                sock.flush()
                sock.waitForBytesWritten(400)
                sock.disconnectFromServer()
                return 0
        QLocalServer.removeServer(own)
        server = QLocalServer()
        server.listen(own)

    from .db import Database
    from .settings import Settings
    from .ui import theme

    moved: list[str] = []
    if plat.IS_WIN and not args.screenshots:  # what a version from before the rename left behind: settings, autostart, shortcuts
        from . import migrate
        moved = migrate.run(plat.settings_base(), paths.OLD_DATA_ROOT, paths.DEFAULT_DATA_ROOT,
                            paths.PROJECT_DIR, launch_command(True), env_override=bool(paths.env("SETTINGS_DIR")))
    settings = Settings()
    dp = settings.data_paths().ensure()
    renamed = [] if args.screenshots else paths.adopt_names(dp)   # the database and log of a version up to 2.1
    setup_logging(dp, settings.get("general.log_level"))
    from . import transfer
    transfer.apply_at_start(settings)  # data imported from another PC while the app was running takes its place now, before the database is opened
    for line in moved + renamed:
        log.info("rename to %s: %s", APP_NAME, line)
    log.info("%s %s starting (python %s)", APP_NAME, __version__, sys.version.split()[0])
    from . import hostdata
    hostdata.keep_summaries(dp.cache / "summaries", tidy=True)  # finished lives are not parsed again at every start
    # A screenshot or demo run uses its own settings folder, and its settings say nothing about this PC:
    # it must not switch the real "Start with Windows" entry on or off.
    paths.warm_ffmpeg(str(settings.get("live.ffmpeg_path") or ""))   # ask which ffmpeg runs now, off the window's thread
    if not args.screenshots and not paths.env("SETTINGS_DIR") and not paths.env("DEMO"):
        try:
            set_autostart(bool(settings.get("general.start_with_windows")))
        except OSError as e:
            log.warning("autostart: %s", e)

    from . import i18n
    from .ui import langpick, rtl
    i18n.set_language(langpick.resolve(settings))   # before any text is made and any window is built
    rtl.apply(app)
    theme.apply(app, args.theme or settings.get("general.theme"))

    def tell(title: str, text: str) -> None:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.warning(None, f"{APP_NAME}: {title}", text)
    try:
        db, _restored = open_database(Path(dp.db), dp.root / "Backups", None if args.screenshots else tell)
    except Exception as e:  # noqa: BLE001 - without a database there is nothing to run; say why instead of vanishing
        log.exception("the database could not be opened")
        if (paths.PROJECT_DIR / ".update.json").exists():
            raise                    # an update has just been installed: the launcher puts the old version back
        if not args.screenshots:
            tell(tr("Cannot start"), tr("The database could not be opened.\n\n{e}\n\nThe details are in the log: {logs}", e=e, logs=dp.logs))
        return 1
    if not args.screenshots:
        backup_soon(db, dp.root / "Backups")

    from .engine import Engine
    from .ui.main_window import MainWindow
    engine = Engine(settings, db, dp)
    from .updater import finish_note
    note = finish_note()
    if note:
        db.add_event("update", tr("Updated to {app_name} {to}", app_name=APP_NAME, to=note.get('to')),
                     tr("from {value}", value=note.get('from')))  # i18n: under "Updated to TT HostKit 2.1.1": the version it was before)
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
    if not args.screenshots:
        from .ui import firstrun
        firstrun.maybe_open(win)    # first start with no accounts: a short, skippable setup
    from .updater import confirm_started
    confirm_started()               # an update is final only now that the new version has come up
    rc = app.exec()
    log.info("exit %s", rc)
    return rc


if __name__ == "__main__":
    sys.exit(main())
