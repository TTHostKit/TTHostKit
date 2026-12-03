from __future__ import annotations

import subprocess
from importlib import metadata
from pathlib import Path

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPixmap
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QVBoxLayout

from ... import APP_NAME, AUTHOR, AUTHOR_HANDLE, WEBSITE, __version__, paths, plat
from ..widgets import ElideLabel, FlowLayout, Card, CardHeader, button, hsep, label
from .base import Page
from ...i18n import tr, N_

LIMITS = [
    (N_("No login, public data only"), N_("Private accounts show profile stats only; posts and lives of private or "
     "age-restricted accounts cannot be read.")),
    (N_("Polling, not push"), N_("Lives and posts are found by checking on a timer, so an alert can lag by up to one "
     "interval (plus jitter). Very short lives can be missed.")),
    (N_("TikTok changes things"), N_("Profile parsing, yt-dlp, gallery-dl and TikTokLive depend on TikTok's web pages "
     "and APIs. When TikTok changes them, checks fail until the tools are updated (auto-update helps).")),
    (N_("Rate limits"), N_("Checking many accounts too often can get the IP throttled or served a bot check. "
     "Keep intervals sensible; backoff slows down automatically on errors.")),
    (N_("Guests are best-effort"), N_("Multi-guest slots arrive as internal IDs. Names are shown only when the guest also "
     "appears in chat, gifts or top viewers, or in a link event that carries their profile.")),
    (N_("Audience spotting sees only active viewers"), N_("Silent viewers are invisible; a person is spotted only when "
     "they comment, gift, like, follow, share, join (if join logging is on) or rank as a top viewer.")),
    (N_("A VPN where TikTok is blocked"), N_("In countries that block TikTok, everything works only while a VPN (or the configured proxy) is up. "
     "The app pauses checks while TikTok is unreachable.")),
    (N_("Stream links expire"), N_("The live stream URL is signed and short-lived; recording and the viewer reconnect "
     "with a fresh URL if the stream drops.")),
    (N_("Respect people"), N_("Use this for accounts you have a legitimate reason to follow. Downloaded content belongs to "
     "its creators.")),
]


def ver(pkg: str) -> str:
    try:
        return metadata.version(pkg)
    except metadata.PackageNotFoundError:
        return tr("not installed")


class AboutPage(Page):
    def __init__(self, win):
        super().__init__(win, tr("About"), "")
        hero = Card(pad=26)
        h = QHBoxLayout()
        h.setSpacing(10)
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
        by.addWidget(label(tr("by {author} (@{handle}) · Version {version}", author=AUTHOR, handle=AUTHOR_HANDLE, version=__version__), "muted"))
        follow = button(f"@{AUTHOR_HANDLE}", "user", "ghost", tr("{author} on TikTok", author=AUTHOR))
        follow.clicked.connect(lambda: self.win.browse(AUTHOR_HANDLE) if self.db.account(handle=AUTHOR_HANDLE)
                               else self.win.open_url(f"https://www.tiktok.com/@{AUTHOR_HANDLE}"))
        by.addWidget(follow)
        by.addStretch(1)
        v.addLayout(by)
        v.addSpacing(6)
        v.addWidget(label(tr("The live host's toolkit: watches public TikTok accounts from your tray. No login needed."), "", wrap=True))
        v.addWidget(label(tr("Not affiliated with, endorsed by or sponsored by TikTok. Called TikTok Watch before version 2.0.0."), "small", wrap=True))
        if plat.IS_MAC:
            v.addWidget(label(tr("Mac version: beta, untested on a real Mac. Alerts have no buttons, and recordings of the app carry the sound of its own players only. "
                              "If something looks wrong, please report it on the website."), "small", wrap=True))
        bh = FlowLayout(spacing=8)
        self.app_chk = button(tr("Check for updates"), "refresh-cw", "primary", tr("Look on GitHub for a newer version of TT HostKit"))
        self.app_chk.clicked.connect(self._check_app)
        self.app_inst = button(tr("Install update"), "download", "live", tr("Download the new version, install it and restart. Your data is kept."))
        self.app_inst.clicked.connect(lambda: (self.app_inst.setEnabled(False),
                                               self.engine.submit(self.engine.install_app_update())))
        self.app_inst.setVisible(self.engine.app_update is not None)
        self.upd = button(tr("Update download tools"), "refresh-cw", "", tr("Update yt-dlp, gallery-dl and TikTokLive now - fixes most problems after TikTok changes its site"))
        self.upd.clicked.connect(self._update)
        data = button(tr("Open data folder"), "folder-open", "", tr("Open the folder with your downloads, recordings, chat logs and database"))
        data.clicked.connect(lambda: self.win.open_path(self.engine.dp.root))
        sett = button(tr("Settings"), "settings", "", tr("Change how TT HostKit works - every option is explained"))
        sett.clicked.connect(lambda: self.win.go("settings"))
        manage = button(tr("Manage data"), "trash", "", tr("See what is stored and remove old recordings, chats, posts and more - "
                        "by hand or automatically"))
        manage.clicked.connect(self.win.open_data_manager)
        web = button(tr("Website"), "compass", "", tr("Open the website in your browser: how-to answers, downloads and what the app does"))
        web.clicked.connect(lambda: self.win.open_url(WEBSITE))
        for b in (self.app_chk, self.app_inst, self.upd, data, manage, sett, web):
            bh.addWidget(b)
        bh2 = QHBoxLayout()
        bh2.setSpacing(8)
        self.test_btn = button(tr("Test with TikTok"), "check", "", tr("Check that everything works against real TikTok: every "
                               "account, a live connection and a short recording. Needs your VPN on. Takes a few minutes."))
        self.test_btn.clicked.connect(self._self_test)
        self.test_msg = label("", "small", wrap=True)
        bh2.addWidget(self.test_btn)
        bh2.addWidget(self.test_msg, 1)
        v.addLayout(bh)
        bh = bh2
        v.addSpacing(8)
        v.addLayout(bh)
        self.app_msg = label(self.engine.app_update_status
                             or (tr("Updates come from the Microsoft Store") if plat.PACKAGED else
                                 tr("Updates come from the {app_name} releases on GitHub. Website: {website}", app_name=APP_NAME, website=WEBSITE.split('//')[1].rstrip('/'))),
                             "small", wrap=True)
        v.addWidget(self.app_msg)
        self.upd_msg = label("", "small", wrap=True)
        v.addWidget(self.upd_msg)
        self.engine.app_update_state.connect(self._app_state)
        h.addLayout(v, 1)
        hero.add(h)
        self.body.addWidget(hero)

        logs = Card()
        self.logs_btn = button(tr("Open logs"), "logs", "", tr("See what the app is doing, line by line, with a filter for warnings and errors"))
        self.logs_btn.setAccessibleName(tr("Open logs"))
        self.logs_btn.clicked.connect(lambda: self.win.go("logs"))
        self.log_folder_btn = button(tr("Open log folder"), "folder-open", "ghost", tr("Open the log files - useful when reporting a problem"))
        self.log_folder_btn.setAccessibleName(tr("Open log folder"))
        self.log_folder_btn.clicked.connect(lambda: self.win.open_path(self.engine.dp.logs))
        logs.add(CardHeader(tr("Logs"), "logs", tr("What the app is doing behind the scenes - useful when something goes wrong"),
                            [self.logs_btn, self.log_folder_btn]))
        self.body.addWidget(logs)

        row = QHBoxLayout()
        row.setSpacing(10)
        comp = Card()
        comp.add(CardHeader(tr("Components"), "sliders"))
        self.comp_grid = QGridLayout()
        self.comp_grid.setHorizontalSpacing(20)
        self.comp_grid.setVerticalSpacing(8)
        comp.add(self.comp_grid)
        comp.lay.addStretch(1)
        row.addWidget(comp, 1)
        loc = Card()
        loc.add(CardHeader(tr("Locations"), "hard-drive"))
        self.loc_grid = QGridLayout()
        self.loc_grid.setHorizontalSpacing(20)
        self.loc_grid.setVerticalSpacing(8)
        loc.add(self.loc_grid)
        loc.lay.addStretch(1)
        row.addWidget(loc, 1)
        self.body.addLayout(row)

        lim = Card()
        lim.add(CardHeader(tr("Limitations"), "alert", tr("Plainly stated")))
        for i, (t, d) in enumerate(LIMITS):
            if i:
                lim.add(hsep())
            w = QVBoxLayout()
            w.setSpacing(2)
            w.addWidget(label(tr(t), "h3"))
            w.addWidget(label(tr(d), "muted", wrap=True))
            lim.add(w)
        self.body.addWidget(lim)
        self.body.addStretch(1)
        self._filled = False

    def _ffmpeg_version(self) -> str:
        ff = paths.find_ffmpeg(self.settings.get("live.ffmpeg_path"))
        if not Path(ff).exists():
            return tr("not found")
        try:
            out = subprocess.run([ff, "-version"], capture_output=True, text=True, timeout=5,
                                 creationflags=plat.NO_WINDOW).stdout
            return out.split("\n", 1)[0].replace("ffmpeg version ", "").split(" ")[0]
        except Exception:
            return tr("unknown")   # i18n: the version of ffmpeg could not be read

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
            val = ElideLabel("…", "mono")
            self.comp_grid.addWidget(val, r, 1)
            values.append(val)
        # version lookups scan installed packages and start ffmpeg: keep them off the UI thread
        import threading

        def probe():
            found = [ver(pkg) if pkg else self._ffmpeg_version() for _k, pkg in names]

            def show():
                self._probing = False
                try:
                    for lab, v in zip(values, found):
                        lab.setText(v)
                except RuntimeError:
                    pass  # page was rebuilt meanwhile
            try:
                QTimer.singleShot(0, self, show)
            except RuntimeError:
                pass
        self._probing = True   # until the versions are on show (a screenshot run waits for them)
        QTimer.singleShot(350, self, lambda: threading.Thread(target=probe, daemon=True).start())
        self.comp_grid.setColumnStretch(1, 1)
        dp = self.engine.dp
        # i18n: names of the places on the disk where the app keeps things
        locs = [(tr("Data"), dp.root), (tr("Database"), dp.db), (tr("Downloads"), dp.downloads), (tr("Recordings"), dp.recordings),
                (tr("Chat logs"), dp.chatlogs), (tr("Logs"), dp.logs), (tr("Settings"), paths.settings_file())]
        for r, (k, v) in enumerate(locs):
            self.loc_grid.addWidget(label(k, "muted"), r, 0)
            l = ElideLabel(str(v), "mono")
            self.loc_grid.addWidget(l, r, 1)
        self.loc_grid.setColumnStretch(1, 1)
        if self.engine.update_log:
            self.upd_msg.setText(tr("Last update: {text}", text=self.engine.update_log[-1]))

    # -- self-test against real TikTok ---------------------------------------------------
    def _self_test(self):
        from ... import selftest
        self.test_btn.setEnabled(False)
        self.test_msg.setText(tr("Testing against TikTok… this takes a few minutes. You can keep using the app."))
        fut = self.engine.submit(selftest.run(self.engine))

        def done(f):
            try:
                res = f.result()
            except Exception as e:  # noqa: BLE001
                res = {"tiktok_reachable": {"ok": False, "result": False}, "stopped": tr("Test crashed: {error}", error=e)}
            QTimer.singleShot(0, self.win, lambda: self._self_test_login(res))
        fut.add_done_callback(done)

    def _self_test_login(self, res: dict):
        """Last step, on the UI thread: does TikTok's sign-in page open in the in-app browser engine?"""
        if res.get("stopped"):
            return self._self_test_done(res)
        try:
            from PySide6.QtCore import QUrl
            from PySide6.QtWebEngineCore import QWebEnginePage
            from .browse import web_profile
            page = QWebEnginePage(web_profile(str(self.engine.dp.cache / "web")), self.win)
            self._test_page = page
            page.load(QUrl("https://www.tiktok.com/login"))

            def finish():
                title = page.title() or ""
                url = page.url().toString()
                res["login_page"] = {"ok": "tiktok.com" in url and bool(title.strip()), "title": title, "url": url}
                page.deleteLater()
                self._self_test_done(res)
            QTimer.singleShot(15000, self.win, finish)
        except Exception as e:  # noqa: BLE001
            res["login_page"] = {"ok": False, "error": str(e)[:200]}
            self._self_test_done(res)

    def _self_test_done(self, res: dict):
        from ... import selftest
        dest = selftest.save(self.engine, res)
        rows = selftest.lines(res)
        failed = [r for r in rows if r[1] is False]
        text = "\n".join(("✓  " if ok else "–  " if ok is None else "✗  ") + name + (f"   ({detail})" if detail else "")
                         for name, ok, detail in rows)
        try:
            self.test_btn.setEnabled(True)
            self.test_msg.setText(tr("All checks passed. Result saved to Logs.") if not failed
                                  else tr("{count} check(s) failed. Result saved to Logs.", count=len(failed)))
        except RuntimeError:
            pass
        from PySide6.QtWidgets import QMessageBox
        box = QMessageBox(self.win)
        box.setWindowTitle(tr("Test with TikTok"))
        box.setIcon(QMessageBox.Information if not failed else QMessageBox.Warning)
        box.setText(tr("Everything works.") if not failed else tr("{count} check(s) failed.", count=len(failed)))
        box.setInformativeText(text[:1800] + "\n\n" + tr("Saved to {path}", path=dest))
        self.win._test_box = box  # keep it alive: a window with no reference closes itself
        box.show()

    def _check_app(self):
        self.app_chk.setEnabled(False)
        self.app_msg.setText(tr("Checking GitHub…"))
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
        self.upd_msg.setText(tr("Updating yt-dlp, gallery-dl and TikTokLive… this can take a minute."))
        fut = self.engine.submit(self.engine.run_updates())

        def done(f):
            try:
                msg = f.result()
            except Exception as e:
                msg = tr("Update failed: {error}", error=e)
            try:   # i18n: {message} says what was updated; TikTokLive is the name of a component
                QTimer.singleShot(0, self, lambda: (self.upd_msg.setText(tr("{message}  ·  restart the app to load a new TikTokLive", message=msg)),
                                                    self.upd.setEnabled(True)))
            except RuntimeError:
                pass  # the page was rebuilt while the update ran
        fut.add_done_callback(done)
