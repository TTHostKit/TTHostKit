from __future__ import annotations

import subprocess
from importlib import metadata
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout

from ... import APP_NAME, AUTHOR, AUTHOR_HANDLE, BYLINE, __version__, paths
from ..widgets import Card, CardHeader, button, hsep, label
from .base import Page

LIMITS = [
    ("No login, public data only", "Private accounts show profile stats only; posts and lives of private or "
     "age-restricted accounts cannot be read."),
    ("Polling, not push", "Lives and posts are found by checking on a timer, so an alert can lag by up to one "
     "interval (plus jitter). Very short lives can be missed."),
    ("TikTok changes things", "Profile parsing, yt-dlp, gallery-dl and TikTokLive depend on TikTok's web pages "
     "and APIs. When TikTok changes them, checks fail until the tools are updated (auto-update helps)."),
    ("Rate limits", "Checking many accounts too often can get the IP throttled or served a bot check. "
     "Keep intervals sensible; backoff slows down automatically on errors."),
    ("Guests are best-effort", "Multi-guest slots arrive as internal IDs. Names are shown only when the guest also "
     "appears in chat, gifts or top viewers, or in a link event that carries their profile."),
    ("Audience spotting sees only active viewers", "Silent viewers are invisible; a person is spotted only when "
     "they comment, gift, like, follow, share, join (if join logging is on) or rank as a top viewer."),
    ("VPN required in India", "TikTok is blocked; everything works only while NordVPN (or the configured proxy) is up. "
     "The app pauses checks while TikTok is unreachable."),
    ("Stream links expire", "The live stream URL is signed and short-lived; recording and the viewer reconnect "
     "with a fresh URL if the stream drops."),
    ("Respect people", "Use this for accounts you have a legitimate reason to follow. Downloaded content belongs to "
     "its creators."),
]


def ver(pkg: str) -> str:
    try:
        return metadata.version(pkg)
    except metadata.PackageNotFoundError:
        return "not installed"


class AboutPage(Page):
    def __init__(self, win):
        super().__init__(win, "About", "")
        hero = Card(pad=26)
        h = QHBoxLayout()
        h.setSpacing(22)
        logo = QLabel()
        pm = QPixmap(str(paths.APP_PNG)).scaled(192, 192, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        pm.setDevicePixelRatio(2)
        logo.setPixmap(pm)
        h.addWidget(logo, 0, Qt.AlignTop)
        v = QVBoxLayout()
        v.setSpacing(4)
        v.addWidget(label(APP_NAME, "title"))
        by = QHBoxLayout()
        by.setSpacing(8)
        by.addWidget(label(f"{BYLINE} · Version {__version__}", "muted"))
        follow = button(f"@{AUTHOR_HANDLE}", "user", "ghost", f"{AUTHOR} on TikTok")
        follow.clicked.connect(lambda: self.win.browse(AUTHOR_HANDLE) if self.db.account(handle=AUTHOR_HANDLE)
                               else self.win.open_url(f"https://www.tiktok.com/@{AUTHOR_HANDLE}"))
        by.addWidget(follow)
        by.addStretch(1)
        v.addLayout(by)
        v.addSpacing(6)
        v.addWidget(label("Watches public TikTok accounts from your tray. No login needed.", "", wrap=True))
        bh = QHBoxLayout()
        bh.setSpacing(8)
        self.app_chk = button("Check for updates", "refresh-cw", "primary", "Look on GitHub for a newer version of TikTok Watch")
        self.app_chk.clicked.connect(self._check_app)
        self.app_inst = button("Install update", "download", "live", "Download the new version, install it and restart. Your data is kept.")
        self.app_inst.clicked.connect(lambda: (self.app_inst.setEnabled(False),
                                               self.engine.submit(self.engine.install_app_update())))
        self.app_inst.setVisible(self.engine.app_update is not None)
        self.upd = button("Update download tools", "refresh-cw", "", "Update yt-dlp, gallery-dl and TikTokLive now - fixes most problems after TikTok changes its site")
        self.upd.clicked.connect(self._update)
        data = button("Open data folder", "folder-open", "", "Open the folder with your downloads, recordings, chat logs and database")
        data.clicked.connect(lambda: self.win.open_path(self.engine.dp.root))
        sett = button("Settings", "settings", "", "Change how TikTok Watch works - every option is explained")
        sett.clicked.connect(lambda: self.win.go("settings"))
        for b in (self.app_chk, self.app_inst, self.upd, data, sett):
            bh.addWidget(b)
        bh.addStretch(1)
        v.addSpacing(8)
        v.addLayout(bh)
        self.app_msg = label(self.engine.app_update_status or "Updates come from github.com/tthostkit/tthostkit releases.",
                             "small", wrap=True)
        v.addWidget(self.app_msg)
        self.upd_msg = label("", "small", wrap=True)
        v.addWidget(self.upd_msg)
        self.engine.app_update_state.connect(self._app_state)
        h.addLayout(v, 1)
        hero.add(h)
        self.body.addWidget(hero)

        row = QHBoxLayout()
        row.setSpacing(16)
        comp = Card()
        comp.add(CardHeader("Components", "sliders"))
        self.comp_grid = QGridLayout()
        self.comp_grid.setHorizontalSpacing(20)
        self.comp_grid.setVerticalSpacing(8)
        comp.add(self.comp_grid)
        comp.lay.addStretch(1)
        row.addWidget(comp, 1)
        loc = Card()
        loc.add(CardHeader("Locations", "hard-drive"))
        self.loc_grid = QGridLayout()
        self.loc_grid.setHorizontalSpacing(20)
        self.loc_grid.setVerticalSpacing(8)
        loc.add(self.loc_grid)
        loc.lay.addStretch(1)
        row.addWidget(loc, 1)
        self.body.addLayout(row)

        lim = Card()
        lim.add(CardHeader("Limitations", "alert", "Plainly stated"))
        for i, (t, d) in enumerate(LIMITS):
            if i:
                lim.add(hsep())
            w = QVBoxLayout()
            w.setSpacing(2)
            w.addWidget(label(t, "h3"))
            w.addWidget(label(d, "muted", wrap=True))
            lim.add(w)
        self.body.addWidget(lim)
        self.body.addStretch(1)
        self._filled = False

    def _ffmpeg_version(self) -> str:
        ff = paths.find_ffmpeg(self.settings.get("live.ffmpeg_path"))
        if not Path(ff).exists():
            return "not found"
        try:
            out = subprocess.run([ff, "-version"], capture_output=True, text=True, timeout=5,
                                 creationflags=0x08000000).stdout
            return out.split("\n", 1)[0].replace("ffmpeg version ", "").split(" ")[0]
        except Exception:
            return "unknown"

    def refresh(self):
        if self._filled:
            return
        self._filled = True
        names = [("yt-dlp", "yt-dlp"), ("TikTokLive", "TikTokLive"), ("gallery-dl", "gallery_dl"),
                 ("curl_cffi", "curl_cffi"), ("PySide6 / Qt", "PySide6"), ("Windows-Toasts", "Windows-Toasts"),
                 ("ffmpeg", None)]
        values = []
        for r, (k, _pkg) in enumerate(names):
            self.comp_grid.addWidget(label(k, "muted"), r, 0)
            val = label("…", "mono", sel=True)
            self.comp_grid.addWidget(val, r, 1)
            values.append(val)
        # version lookups scan installed packages and start ffmpeg: keep them off the UI thread
        import threading

        def probe():
            found = [ver(pkg) if pkg else self._ffmpeg_version() for _k, pkg in names]

            def show():
                try:
                    for lab, v in zip(values, found):
                        lab.setText(v)
                except RuntimeError:
                    pass  # page was rebuilt meanwhile
            try:
                QTimer.singleShot(0, self, show)
            except RuntimeError:
                pass
        QTimer.singleShot(350, self, lambda: threading.Thread(target=probe, daemon=True).start())
        self.comp_grid.setColumnStretch(1, 1)
        dp = self.engine.dp
        locs = [("Data", dp.root), ("Database", dp.db), ("Downloads", dp.downloads), ("Recordings", dp.recordings),
                ("Chat logs", dp.chatlogs), ("Logs", dp.logs), ("Settings", paths.settings_file())]
        for r, (k, v) in enumerate(locs):
            self.loc_grid.addWidget(label(k, "muted"), r, 0)
            l = label(str(v), "mono", sel=True)
            self.loc_grid.addWidget(l, r, 1)
        self.loc_grid.setColumnStretch(1, 1)
        if self.engine.update_log:
            self.upd_msg.setText("Last update: " + self.engine.update_log[-1])

    def _check_app(self):
        self.app_chk.setEnabled(False)
        self.app_msg.setText("Checking GitHub…")
        self.engine.submit(self.engine.check_app_update(notify=False))

    def _app_state(self, text: str):
        try:
            self.app_msg.setText(text)
            self.app_chk.setEnabled(True)
            self.app_inst.setVisible(self.engine.app_update is not None)
            self.app_inst.setEnabled(True)
        except RuntimeError:  # page was rebuilt (theme switch)
            pass

    def _update(self):
        self.upd.setEnabled(False)
        self.upd_msg.setText("Updating yt-dlp, gallery-dl and TikTokLive… this can take a minute.")
        fut = self.engine.submit(self.engine.run_updates())

        def done(f):
            try:
                msg = f.result()
            except Exception as e:
                msg = f"Update failed: {e}"
            QTimer.singleShot(0, self, lambda: (self.upd_msg.setText(msg + "  ·  restart the app to load a new "
                                                                     "TikTokLive"), self.upd.setEnabled(True)))
        fut.add_done_callback(done)
