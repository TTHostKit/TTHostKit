"""Tracks the TikTok sign-in held by the in-app browser profile (Qt side)."""
from __future__ import annotations

import logging

from PySide6.QtCore import QObject, QTimer, Signal

from .. import session

log = logging.getLogger("tthostkit.session")
_INSTANCE = None


class TikTokSession(QObject):
    changed = Signal(bool)  # signed in?

    def __init__(self, settings, dp):
        super().__init__()
        from .pages.browse import web_profile
        self.settings = settings
        self.dp = dp
        self.profile = web_profile(str(dp.cache / "web"))
        self.cookies: dict[tuple, dict] = {}
        self._signed_in = False
        self._flush = QTimer(self)
        self._flush.setSingleShot(True)
        self._flush.timeout.connect(self._apply)
        store = self.profile.cookieStore()
        store.cookieAdded.connect(self._added)
        store.cookieRemoved.connect(self._removed)
        store.loadAllCookies()
        # what the browser saved before this run: Qt only reports those once a page uses them
        from pathlib import Path
        for d in session.read_profile_cookies(Path(self.profile.persistentStoragePath()) / "Cookies"):
            self.cookies.setdefault((d["domain"], d["path"], d["name"]), d)
        QTimer.singleShot(0, self, self._apply)
        settings.on_change(lambda keys: "account.use_login" in keys and QTimer.singleShot(0, self, self._apply))

    @staticmethod
    def _as_dict(c) -> dict:
        exp = c.expirationDate()
        return {"domain": c.domain(), "path": c.path(), "name": bytes(c.name()).decode("utf-8", "replace"),
                "value": bytes(c.value()).decode("utf-8", "replace"), "secure": c.isSecure(),
                "http_only": c.isHttpOnly(), "expires": exp.toSecsSinceEpoch() if exp.isValid() else 0}

    def _added(self, c):
        d = self._as_dict(c)
        if session.is_tiktok_domain(d["domain"]):
            self.cookies[(d["domain"], d["path"], d["name"])] = d
            self._flush.start(500)

    def _removed(self, c):
        d = self._as_dict(c)
        if self.cookies.pop((d["domain"], d["path"], d["name"]), None) is not None:
            self._flush.start(500)

    @property
    def signed_in(self) -> bool:
        return self._signed_in

    def _apply(self):
        cookies = list(self.cookies.values())
        now = session.signed_in(cookies)
        f = session.cookie_file(self.dp.cache)
        try:
            if now and self.settings.get("account.use_login"):
                session.write_cookie_file(cookies, f)
            elif f.exists():
                f.unlink()  # never leave the sign-in on disk for tools when it is not wanted
        except OSError as e:
            log.warning("cookie file: %s", e)
        if now != self._signed_in:
            self._signed_in = now
            log.info("TikTok sign-in: %s", "signed in" if now else "signed out")
            self.changed.emit(now)

    def sign_out(self):
        """Forget the sign-in on this PC (cookies only; nothing changes on TikTok's side)."""
        store = self.profile.cookieStore()
        store.deleteAllCookies()
        self.cookies.clear()
        self._apply()


def get_session(settings, dp) -> TikTokSession:
    global _INSTANCE
    if _INSTANCE is None:
        _INSTANCE = TikTokSession(settings, dp)
    return _INSTANCE
