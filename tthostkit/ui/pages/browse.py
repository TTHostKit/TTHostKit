"""Browse: a real TikTok browser (Chromium via QtWebEngine) with a rail of your
watched accounts. Sessions persist, so you can sign in here if you want.

Qt's web engine ships without H.264, the codec TikTok uses, so videos can't play
inside the web page. Opening a video therefore plays it in a native player panel
(Qt Multimedia + FFmpeg), and lives open in the in-app live viewer."""
from __future__ import annotations

import re
import time
import webbrowser
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, QUrl
from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QProgressBar, QSlider,
                               QVBoxLayout, QWidget)

from ...logic import human_count, who
from .. import rtl, theme
from ..viewer import VideoSurface
from ..widgets import AutoList, Avatar, Card, Pill, SearchBox, button, flatten, label, set_icon
from .base import Page
from ... import i18n
from ...i18n import tr

HOME = "https://www.tiktok.com/"
VIDEO_RE = re.compile(r"tiktok\.com/@([^/?#]+)/video/(\d+)")
LIVE_RE = re.compile(r"tiktok\.com/@([^/?#]+)/live")
_PROFILE = None


def plain_chrome(agent: str) -> str:
    """The browser's name as Chrome itself gives it: Qt's own "QtWebEngine/6.x" word taken out."""
    return re.sub(r"\s*QtWebEngine/\S+", "", agent or "").strip()


def web_profile(storage_dir: str):
    """One persistent Chromium profile (cookies, cache) shared by every browser view."""
    global _PROFILE
    if _PROFILE is None:
        from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
        p = QWebEngineProfile("TikTokWatch")
        p.setPersistentStoragePath(storage_dir)
        p.setCachePath(storage_dir + "/cache")
        p.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.AllowPersistentCookies)
        # say "Chrome" as Chrome does, without the "QtWebEngine/6.x" word Qt adds; the person still answers
        # any check TikTok shows, nothing here answers or skips one
        p.setHttpUserAgent(plain_chrome(p.httpUserAgent()))
        s = p.settings()
        s.setAttribute(QWebEngineSettings.WebAttribute.PlaybackRequiresUserGesture, False)
        s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        _PROFILE = p
    return _PROFILE


def fmt_ms(ms: int) -> str:
    s = max(0, int(ms // 1000))
    return f"{s // 60}:{s % 60:02d}"


class PlayerPanel(QFrame):
    """Native player for TikTok videos opened in Browse."""

    def __init__(self, page: "BrowsePage"):
        super().__init__()
        self.page = page
        self.setProperty("card", "true")
        self.setFixedWidth(420)
        self.url = ""
        self.post_id = ""
        self.handle = ""
        v = QVBoxLayout(self)
        v.setContentsMargins(12, 12, 12, 12)
        v.setSpacing(10)
        top = QHBoxLayout()
        self.title = label("", "h3")
        self.title.setTextFormat(Qt.PlainText)
        self.title.setWordWrap(True)
        top.addWidget(self.title, 1)
        close = button("", "x", "ghost", tr("Close player (Esc)"))
        close.clicked.connect(self.close_player)
        top.addWidget(close)
        v.addLayout(top)
        self.video = VideoSurface()
        self.video.setMinimumSize(260, 420)
        self.video.set_message("")
        v.addWidget(self.video, 1)
        self.seek = QSlider(Qt.Horizontal)
        self.seek.setRange(0, 0)
        rtl.keep_ltr(self.seek)   # a video's own time line: left to right in every language
        self.seek.sliderMoved.connect(lambda p: self.player.setPosition(p))
        v.addWidget(self.seek)
        ctl = QHBoxLayout()
        ctl.setSpacing(6)
        self.play_btn = button("", "pause", "ghost", tr("Play / pause (Space)"))
        self.play_btn.clicked.connect(self.toggle)
        self.mute_btn = button("", "volume", "ghost", tr("Mute / unmute"))
        self.mute_btn.clicked.connect(self._mute)
        self.time = label("0:00 / 0:00", "small")
        ctl.addWidget(self.play_btn)
        ctl.addWidget(self.mute_btn)
        ctl.addWidget(self.time)
        ctl.addStretch(1)
        self.save_btn = button(tr("Save"), "download", "", tr("Save to your Library"))
        self.save_btn.clicked.connect(self._save)
        ctl.addWidget(self.save_btn)
        ext = button("", "external-link", "ghost", tr("Open in your web browser"))
        ext.clicked.connect(lambda: self.url and webbrowser.open(self.url))
        ctl.addWidget(ext)
        v.addLayout(ctl)
        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.audio.setVolume(0.8)
        self.player.setAudioOutput(self.audio)
        from .. import screenrec
        screenrec.register_player(self.player, self.audio)   # so a Mac recording can carry this player's sound
        self.player.setVideoSink(self.video.sink)
        self.player.setLoops(QMediaPlayer.Infinite)
        self.player.positionChanged.connect(self._pos)
        self.player.durationChanged.connect(lambda d: self.seek.setRange(0, d))
        self.player.playbackStateChanged.connect(self._state)
        self.player.errorOccurred.connect(lambda _e, m: self.video.set_message(tr("Can't play this video: {m}", m=m)))
        self._req = 0
        self.hide()

    def open(self, url: str, handle: str, post_id: str):
        if post_id == self.post_id and self.isVisible():
            return
        self.url, self.handle, self.post_id = url, handle, post_id
        self._req += 1
        req = self._req
        a = self.page.db.account(handle=handle)
        self.title.setText(who(a.get("nickname") if a else None, handle))
        row = self.page.db.one("SELECT title, downloaded FROM posts WHERE id=?", (post_id,))
        if row and row["title"]:
            self.title.setText(self.title.text() + "  ·  " + flatten(row["title"])[:50] + ("…" if len(flatten(row["title"])) > 50 else ""))
        self.save_btn.setVisible(bool(a) and not (row and row["downloaded"]))
        self.player.stop()
        self.video.clear()
        self.video.set_message(tr("Loading video…"))
        self.show()
        fut = self.page.engine.submit(self.page.engine.playable_file(url, post_id))

        def done(f):
            try:
                path = f.result()
                err = None
            except Exception as e:  # noqa: BLE001
                path, err = None, str(e)
            QTimer.singleShot(0, self, lambda: self._ready(req, path, err))
        fut.add_done_callback(done)

    def _ready(self, req: int, path: str | None, err: str | None):
        if req != self._req or not self.isVisible():
            return
        if not path:
            self.video.set_message(tr("Couldn't load this video.\n{error}", error=(err or "")[:160]))
            return
        self.video.set_message("")
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()

    def toggle(self):
        if self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()
        else:
            self.player.play()

    def _state(self, st):
        set_icon(self.play_btn, "pause" if st == QMediaPlayer.PlayingState else "play")

    def _mute(self):
        self.audio.setMuted(not self.audio.isMuted())
        set_icon(self.mute_btn, "volume-x" if self.audio.isMuted() else "volume")

    def _pos(self, p: int):
        if not self.seek.isSliderDown():
            self.seek.setValue(p)
        self.time.setText(f"{fmt_ms(p)} / {fmt_ms(self.player.duration())}")

    def _save(self):
        a = self.page.db.account(handle=self.handle)
        if not a:
            return
        if not self.page.db.one("SELECT 1 FROM posts WHERE account_id=? AND id=?", (a["id"], self.post_id)):
            self.page.db.add_post(a["id"], {"id": self.post_id, "url": self.url, "created_ts": None}, baseline=True)
        self.page.engine.download_post(a["id"], self.post_id)
        self.save_btn.hide()
        self.page.win.toast(tr("Saving to your Library…"))

    def close_player(self):
        self.player.stop()
        self.player.setSource(QUrl())
        self.post_id = ""
        self.hide()

    def pause(self):
        if self.player.playbackState() == QMediaPlayer.PlayingState:
            self.player.pause()


class RailItem(QWidget):
    def __init__(self, a: dict):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 1, 6, 1)
        h.setSpacing(8)
        av = Avatar(24, dense=True)
        av.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(0)
        n = label(flatten(a.get("nickname") or a["handle"])[:26], "h3")
        n.setTextFormat(Qt.PlainText)
        v.addWidget(n)
        v.addWidget(label(f"@{a['handle']}", "small"))
        h.addLayout(v, 1)
        if a["is_live"]:
            h.addWidget(Pill(tr("LIVE"), "live"))   # i18n: a badge on an account that is live now


class BrowsePage(Page):
    def __init__(self, win):
        super().__init__(win, tr("Browse"), tr("TikTok, inside the app"), scroll=False)
        self.view = None
        self.handle: str | None = None
        self._load_failed = False
        h = QHBoxLayout()
        h.setSpacing(10)

        rail = Card(pad=10, spacing=8)
        rail.setFixedWidth(270)
        self.search = SearchBox(tr("Find account"))
        self.search.textChanged.connect(self._fill_rail)
        rail.add(self.search)
        home = button("  " + tr("TikTok home"), "globe", "ghost", tr("Open the TikTok home page"))
        side = "left"   # the start of the line in every language: Qt reads "left" as "right" when right to left
        home.setStyleSheet(f"text-align: {side}; padding-{side}: 10px;")
        home.clicked.connect(lambda: self._open(None))
        rail.add(home)
        self.rail = AutoList()
        self.rail.setProperty("noExport", True)
        self.rail.itemClicked.connect(lambda it: self._open(it.data(Qt.UserRole)))
        rail.add(self.rail)
        self.sign_btn = button("  " + tr("Sign in to TikTok"), "user", "ghost",
                               tr("Optional: sign in on TikTok's own page. Your password is never seen by this app."))
        self.sign_btn.setStyleSheet(f"text-align: {side}; padding-{side}: 10px;")
        # 270 fits the English words; a language with longer ones gets the room its longest button needs
        fm = self.sign_btn.fontMetrics()
        rail.setFixedWidth(max(270, max(fm.horizontalAdvance("  " + s) for s in (
            tr("TikTok home"), tr("Sign in to TikTok"), tr("Signed in · Sign out"))) + 90))
        self.sign_btn.clicked.connect(self._sign_clicked)
        rail.add(self.sign_btn)
        rw = QVBoxLayout()
        rw.setSpacing(0)
        rw.addWidget(rail)
        rw.addStretch(1)
        h.addLayout(rw)

        right = QVBoxLayout()
        right.setSpacing(12)
        self.strip = Card(pad=14, spacing=6)
        sh = QHBoxLayout()
        sh.setSpacing(12)
        self.s_avatar = Avatar(46)
        sh.addWidget(self.s_avatar)
        sv = QVBoxLayout()
        sv.setSpacing(1)
        nm = QHBoxLayout()
        nm.setSpacing(8)
        self.s_name = label("", "h2")
        self.s_name.setTextFormat(Qt.PlainText)
        nm.addWidget(self.s_name)
        self.s_live = Pill(dot=True)
        nm.addWidget(self.s_live)
        nm.addStretch(1)
        sv.addLayout(nm)
        self.s_meta = label("", "small")
        sv.addWidget(self.s_meta)
        self.s_bio = label("", "muted")
        self.s_bio.setTextFormat(Qt.PlainText)
        sv.addWidget(self.s_bio)
        sh.addLayout(sv, 1)
        self.watch_btn = button(tr("Watch live"), "play", "live", tr("Open the live in the in-app viewer"))
        self.watch_btn.clicked.connect(lambda: self.handle and self.win.watch(self.handle))
        sh.addWidget(self.watch_btn)
        self.strip.add(sh)
        right.addWidget(self.strip)

        content = QHBoxLayout()
        content.setSpacing(12)
        bc = QFrame()
        bc.setProperty("card", "true")
        bv = QVBoxLayout(bc)
        bv.setContentsMargins(0, 0, 0, 0)
        bv.setSpacing(0)
        bar = QHBoxLayout()
        bar.setContentsMargins(10, 8, 10, 8)
        bar.setSpacing(4)
        self.b_back = button("", rtl.icon_name("chevron-left"), "ghost", tr("Back"))
        self.b_fwd = button("", rtl.icon_name("chevron-right"), "ghost", tr("Forward"))
        self.b_reload = button("", "refresh-cw", "ghost", tr("Reload"))
        for b in (self.b_back, self.b_fwd, self.b_reload):
            bar.addWidget(b)
        self.url = label("", "small")
        self.url.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bar.addSpacing(6)
        bar.addWidget(self.url, 1)
        ext = button("", "external-link", "ghost", tr("Open in your web browser"))
        ext.clicked.connect(lambda: self.view and webbrowser.open(self.view.url().toString()))
        bar.addWidget(ext)
        bv.addLayout(bar)
        self.notice = QLabel()
        self.notice.setWordWrap(True)
        self.notice.hide()
        bv.addWidget(self.notice)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(2)
        self.progress.setRange(0, 100)
        bv.addWidget(self.progress)
        self.host = QVBoxLayout()
        self.host.setContentsMargins(0, 0, 0, 0)
        bv.addLayout(self.host, 1)
        self.placeholder = QLabel(tr("Pick an account on the left"))
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setProperty("role", "muted")
        self.host.addWidget(self.placeholder, 1)
        content.addWidget(bc, 1)
        self.player = PlayerPanel(self)
        content.addWidget(self.player)
        right.addLayout(content, 1)
        h.addLayout(right, 1)
        self.body.addLayout(h, 1)
        self._sig = None
        esc = QShortcut(QKeySequence(Qt.Key_Escape), self, activated=self.player.close_player)
        # only while this page has the keyboard, and still answered when presentation mode also listens for Esc
        esc.setContext(Qt.WidgetWithChildrenShortcut)
        esc.activatedAmbiguously.connect(self.player.close_player)
        QShortcut(QKeySequence(Qt.Key_Space), self.player, activated=self.player.toggle)

    # -- optional sign-in ---------------------------------------------------------
    def _session(self):
        from ..tiktok_session import get_session
        sess = get_session(self.settings, self.engine.dp)
        if not getattr(self, "_sess_wired", False):
            self._sess_wired = True
            sess.changed.connect(self._sign_state)
            self._sign_state(sess.signed_in)
        return sess

    def _sign_state(self, signed: bool):
        try:
            self.sign_btn.setText("  " + (tr("Signed in · Sign out") if signed else tr("Sign in to TikTok")))
            set_icon(self.sign_btn, "check" if signed else "user")
            if signed and self.view is not None and "/login" in self.view.url().toString():
                self.view.setUrl(QUrl(self._url()))  # leave the login page once it worked
        except RuntimeError:
            pass

    def _sign_clicked(self):
        sess = self._session()
        if sess.signed_in:
            from PySide6.QtWidgets import QMessageBox
            if QMessageBox.question(self, tr("Sign out of TikTok"), tr("Forget your TikTok sign-in on this PC?"))                     == QMessageBox.Yes:
                sess.sign_out()
                if self.view is not None:
                    self.view.reload()
        else:
            self.win.sign_in()

    # -- browser ---------------------------------------------------------------
    def _ensure_view(self):
        if self.view is not None:
            return
        from PySide6.QtWebEngineCore import QWebEnginePage
        from PySide6.QtWebEngineWidgets import QWebEngineView
        prof = web_profile(str(self.engine.dp.cache / "web"))
        self.view = QWebEngineView()
        page = QWebEnginePage(prof, self.view)
        self.view.setPage(page)
        page.fullScreenRequested.connect(lambda req: req.accept())
        self.view.urlChanged.connect(self._url_changed)
        self.view.loadProgress.connect(self.progress.setValue)
        self.view.loadFinished.connect(self._load_finished)
        self.b_back.clicked.connect(self.view.back)
        self.b_fwd.clicked.connect(self.view.forward)
        self.b_reload.clicked.connect(self.view.reload)
        self.placeholder.hide()
        self.host.addWidget(self.view, 1)
        self._session()

    def _url_changed(self, u: QUrl):
        s = u.toString()
        if self.isVisible():
            self.engine.note_browsing(True)   # other checks than live wait while the person browses
        self.url.setText(s[:120])
        m = VIDEO_RE.search(s)
        if m:
            # TikTok's web player can't decode H.264 here: play it natively
            self.view.page().runJavaScript("document.querySelectorAll('video,audio').forEach(m=>{m.muted=true;m.pause()})")
            self.player.open(s, m.group(1).lower(), m.group(2))
        lm = LIVE_RE.search(s)
        self._show_notice(bool(lm), lm.group(1) if lm else "")

    def _load_finished(self, ok: bool):
        self.progress.setValue(0)
        if ok:
            if self._load_failed:
                self._load_failed = False
                self.notice.hide()
            return
        # a blank white page explains nothing: say what is wrong and how to fix it
        self._load_failed = True
        t = theme.current()
        # i18n: keep <a href='retry:'> and </a> as they are, round the words of the link
        self.notice.setText(tr("TikTok can't be reached. Check that your VPN is connected, then "
                               "<a href='retry:'>try again</a>.")
                            .replace("href='retry:'", f"href='retry:' style='color:{t.accent}'"))
        self.notice.setStyleSheet(f"background: {t.warning_soft}; color: {t.text}; padding: 8px 14px;")
        try:
            self.notice.linkActivated.disconnect()
        except (RuntimeError, TypeError):
            pass
        self.notice.linkActivated.connect(lambda _l: self.view.reload())
        self.notice.show()

    def _show_notice(self, on: bool, handle: str = ""):
        if getattr(self, "_load_failed", False) and not on:
            return
        if not on:
            self.notice.hide()
            return
        t = theme.current()
        # i18n: keep <a href='watch:'> and </a> as they are, round the words of the link
        self.notice.setText(tr("Live video can't play in this embedded browser. "
                               "<a href='watch:'>Watch @{handle} in the live viewer →</a>", handle=handle)
                            .replace("href='watch:'", f"href='watch:{handle}' style='color:{t.accent}'"))
        self.notice.setStyleSheet(f"background: {t.warning_soft}; color: {t.text}; padding: 8px 14px;")
        try:
            self.notice.linkActivated.disconnect()
        except (RuntimeError, TypeError):
            pass
        self.notice.linkActivated.connect(lambda link: self.win.watch(link.split(":", 1)[1]))
        self.notice.show()

    def _url(self) -> str:
        return f"https://www.tiktok.com/@{self.handle}" if self.handle else HOME

    def _open(self, handle: str | None):
        self.handle = handle
        self._strip()
        self._ensure_view()
        self.view.setUrl(QUrl(self._url()))

    def open_url(self, url: str):
        """Open any tiktok.com URL (post, profile, live) in the in-app browser."""
        m = re.search(r"tiktok\.com/@([^/?#]+)", url)
        self.handle = m.group(1).lower() if m and self.db.account(handle=m.group(1)) else None
        self._strip()
        self._ensure_view()
        self.view.setUrl(QUrl(url))

    def open_handle(self, handle: str, mode: str = "profile"):
        if mode == "live":
            self.win.watch(handle)
            return
        self._open(handle)

    def _strip(self):
        a = self.db.account(handle=self.handle) if self.handle else None
        self.strip.setVisible(a is not None)
        if not a:
            return
        self.s_avatar.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        self.s_name.setText(flatten(a.get("nickname") or a["handle"]))
        self.s_live.set(tr("LIVE") if a["is_live"] else "", "live")
        bits = [i18n.isolate(f"@{a['handle']}")]
        # i18n: under an account's name: "12.3K followers  ·  1.2M likes  ·  48 posts"
        for k, n in (("followers", tr("{n} followers", n=human_count(a.get("followers")))),
                     ("hearts", tr("{n} likes", n=human_count(a.get("hearts")))),
                     ("videos", tr("{n} posts", n=human_count(a.get("videos"))))):
            if a.get(k) is not None:
                bits.append(n)
        self.s_meta.setText("  ·  ".join(bits))
        bio = flatten(a.get("signature") or "")
        self.s_bio.setText(bio[:90] + ("…" if len(bio) > 90 else ""))
        self.s_bio.setToolTip(a.get("signature") or "")
        self.s_bio.setVisible(bool(bio))
        self.watch_btn.setVisible(bool(a["is_live"]))

    def _fill_rail(self):
        q = self.search.text().strip().lower().lstrip("@")
        accs = self.db.accounts()
        self.rail.clear()
        for a in sorted(accs, key=lambda x: (not x["is_live"], x["handle"])):
            if q and q not in a["handle"] and q not in (a.get("nickname") or "").lower():
                continue
            it = QListWidgetItem()
            it.setData(Qt.UserRole, a["handle"])
            row = RailItem(a)
            it.setSizeHint(QSize(100, row.sizeHint().height()))
            self.rail.addItem(it)
            self.rail.setItemWidget(it, row)
            if a["handle"] == self.handle:
                it.setSelected(True)

    def refresh(self):
        sig = tuple((a["handle"], a["is_live"], a.get("nickname"), a.get("avatar_path")) for a in self.db.accounts())
        if sig != self._sig:
            self._sig = sig
            self._fill_rail()
            self._strip()
        if self.view is None:
            accs = self.db.accounts()
            if accs:
                self._open(accs[0]["handle"])
            else:
                self.strip.hide()

    def hideEvent(self, e):
        # stop sound when the user leaves the page
        self.engine.note_browsing(False)
        self.player.pause()
        if self.view is not None:
            self.view.page().runJavaScript("document.querySelectorAll('video,audio').forEach(m=>m.pause())")
        super().hideEvent(e)

    def shutdown(self):
        self.player.close_player()
        if self.view is not None:
            self.view.setUrl(QUrl("about:blank"))
