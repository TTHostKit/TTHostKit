"""Browse: a real TikTok web browser (Chromium via QtWebEngine) with a rail of
your watched accounts. Sessions persist, so you can sign in here if you want."""
from __future__ import annotations

import webbrowser

from PySide6.QtCore import QSize, Qt, QUrl
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QProgressBar, QVBoxLayout,
                               QWidget)

from ...logic import human_count
from .. import icons, theme
from ..widgets import Avatar, Card, Pill, SearchBox, Segmented, button, flatten, label, set_icon
from .base import Page

HOME = "https://www.tiktok.com/"
_PROFILE = None


def web_profile(storage_dir: str):
    """One persistent Chromium profile (cookies, cache) shared by every browser view."""
    global _PROFILE
    if _PROFILE is None:
        from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings
        p = QWebEngineProfile("TikTokWatch")
        p.setPersistentStoragePath(storage_dir)
        p.setCachePath(storage_dir + "/cache")
        p.setPersistentCookiesPolicy(QWebEngineProfile.PersistentCookiesPolicy.AllowPersistentCookies)
        s = p.settings()
        for attr in ("PlaybackRequiresUserGesture",):
            if hasattr(QWebEngineSettings.WebAttribute, attr):
                s.setAttribute(getattr(QWebEngineSettings.WebAttribute, attr), False)
        s.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)
        _PROFILE = p
    return _PROFILE


class RailItem(QWidget):
    def __init__(self, a: dict):
        super().__init__()
        h = QHBoxLayout(self)
        h.setContentsMargins(6, 6, 6, 6)
        h.setSpacing(10)
        av = Avatar(34)
        av.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        h.addWidget(av)
        v = QVBoxLayout()
        v.setSpacing(0)
        n = label(flatten(a.get("nickname") or a["handle"])[:26], "h3")
        n.setTextFormat(Qt.PlainText)
        v.addWidget(n)
        v.addWidget(label(f"@{a['handle']}", "small"))
        h.addLayout(v, 1)


class BrowsePage(Page):
    def __init__(self, win):
        super().__init__(win, "Browse", "TikTok, inside the app", scroll=False)
        self.view = None
        self.handle: str | None = None
        self.mode = "profile"
        h = QHBoxLayout()
        h.setSpacing(16)

        rail = Card(pad=10, spacing=8)
        rail.setFixedWidth(270)
        self.search = SearchBox("Find account")
        self.search.textChanged.connect(self._fill_rail)
        rail.add(self.search)
        home = button("TikTok home", "globe", "ghost")
        home.clicked.connect(lambda: self._open(None))
        rail.add(home)
        self.rail = QListWidget()
        self.rail.itemClicked.connect(lambda it: self._open(it.data(Qt.UserRole)))
        rail.add(self.rail, 1)
        h.addWidget(rail)

        right = QVBoxLayout()
        right.setSpacing(12)
        # profile strip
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
        self.tabs = Segmented([("profile", "Profile"), ("live", "Live")], "profile")
        self.tabs.changed.connect(self._set_mode)
        sh.addWidget(self.tabs)
        self.watch_btn = button("Watch in app", "play", "live")
        self.watch_btn.clicked.connect(lambda: self.handle and self.win.watch(self.handle))
        sh.addWidget(self.watch_btn)
        self.strip.add(sh)
        right.addWidget(self.strip)

        # browser card
        bc = QFrame()
        bc.setProperty("card", "true")
        bv = QVBoxLayout(bc)
        bv.setContentsMargins(0, 0, 0, 0)
        bv.setSpacing(0)
        bar = QHBoxLayout()
        bar.setContentsMargins(10, 8, 10, 8)
        bar.setSpacing(4)
        self.b_back = button("", "chevron-left", "ghost", "Back")
        self.b_fwd = button("", "chevron-right", "ghost", "Forward")
        self.b_reload = button("", "refresh-cw", "ghost", "Reload")
        for b in (self.b_back, self.b_fwd, self.b_reload):
            bar.addWidget(b)
        self.url = label("", "small")
        self.url.setTextInteractionFlags(Qt.TextSelectableByMouse)
        bar.addSpacing(6)
        bar.addWidget(self.url, 1)
        ext = button("", "external-link", "ghost", "Open in your web browser")
        ext.clicked.connect(lambda: self.view and webbrowser.open(self.view.url().toString()))
        bar.addWidget(ext)
        bv.addLayout(bar)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(2)
        self.progress.setRange(0, 100)
        bv.addWidget(self.progress)
        self.host = QVBoxLayout()
        self.host.setContentsMargins(0, 0, 0, 0)
        bv.addLayout(self.host, 1)
        self.placeholder = QLabel("Pick an account on the left")
        self.placeholder.setAlignment(Qt.AlignCenter)
        self.placeholder.setProperty("role", "muted")
        self.host.addWidget(self.placeholder, 1)
        right.addWidget(bc, 1)
        h.addLayout(right, 1)
        self.body.addLayout(h, 1)
        self._sig = None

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
        self.view.urlChanged.connect(lambda u: self.url.setText(u.toString()[:120]))
        self.view.loadProgress.connect(self.progress.setValue)
        self.view.loadFinished.connect(lambda _ok: self.progress.setValue(0))
        self.b_back.clicked.connect(self.view.back)
        self.b_fwd.clicked.connect(self.view.forward)
        self.b_reload.clicked.connect(self.view.reload)
        self.placeholder.hide()
        self.host.addWidget(self.view, 1)

    def _url(self) -> str:
        if not self.handle:
            return HOME
        return f"https://www.tiktok.com/@{self.handle}" + ("/live" if self.mode == "live" else "")

    def _open(self, handle: str | None):
        self.handle = handle
        self.mode = "profile"
        self.tabs.set("profile")
        self._strip()
        self._ensure_view()
        self.view.setUrl(QUrl(self._url()))

    def open_url(self, url: str):
        """Open any tiktok.com URL (post, profile, live) in the in-app browser."""
        import re
        m = re.search(r"tiktok\.com/@([^/?#]+)", url)
        self.handle = m.group(1).lower() if m and self.db.account(handle=m.group(1)) else None
        self.mode = "live" if url.rstrip("/").endswith("/live") else "profile"
        self.tabs.set(self.mode)
        self._strip()
        self._ensure_view()
        self.view.setUrl(QUrl(url))

    def open_handle(self, handle: str, mode: str = "profile"):
        self._open(handle)
        if mode == "live":
            self._set_mode("live")

    def _set_mode(self, mode: str):
        self.mode = mode
        self.tabs.set(mode)
        if self.view is not None and self.handle:
            self.view.setUrl(QUrl(self._url()))

    def _strip(self):
        a = self.db.account(handle=self.handle) if self.handle else None
        self.strip.setVisible(a is not None)
        if not a:
            return
        self.s_avatar.set(a.get("avatar_path"), a["handle"], bool(a["is_live"]), a.get("nickname") or a["handle"])
        self.s_name.setText(flatten(a.get("nickname") or a["handle"]))
        self.s_live.set("LIVE" if a["is_live"] else "", "live")
        bits = [f"@{a['handle']}"]
        for k, n in (("followers", "followers"), ("hearts", "likes"), ("videos", "posts")):
            if a.get(k) is not None:
                bits.append(f"{human_count(a[k])} {n}")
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
            it.setSizeHint(QSize(100, 50))
            self.rail.addItem(it)
            self.rail.setItemWidget(it, RailItem(a))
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
        # stop video/audio when the user leaves the page
        if self.view is not None:
            self.view.page().runJavaScript("document.querySelectorAll('video,audio').forEach(m=>m.pause())")
        super().hideEvent(e)

    def shutdown(self):
        if self.view is not None:
            self.view.setUrl(QUrl("about:blank"))
