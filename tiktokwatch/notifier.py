"""Notifications: Windows toasts (registered AUMID, action buttons) and ntfy.
`plan()` is pure policy (DND, mute, quiet hours, per-event toggles) and is unit tested."""
from __future__ import annotations

import datetime as dt
import logging
import threading
import time
import winreg
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import AUMID, APP_NAME
from .settings import Settings

log = logging.getLogger("tiktokwatch.notify")

LIVE_KINDS = {"live_start", "guest_watched"}


def parse_hm(s: str) -> dt.time:
    h, m = s.split(":")
    return dt.time(int(h), int(m))


def in_quiet_hours(start: str, end: str, now: dt.datetime) -> bool:
    a, b, t = parse_hm(start), parse_hm(end), now.time()
    if a == b:
        return False
    if a < b:
        return a <= t < b
    return t >= a or t < b  # spans midnight


@dataclass
class Plan:
    toast: bool
    ntfy: bool
    silent: bool
    priority: int
    reason: str = ""


def plan(settings: Settings, kind: str, overrides: dict | None = None, now: dt.datetime | None = None,
         muted_until: float = 0.0) -> Plan:
    now = now or dt.datetime.now()
    pr = int(settings.get(f"notify.ev.{kind}.priority") or 3)
    toast = bool(settings.get("notify.toast_enabled")) and bool(settings.get(f"notify.ev.{kind}.toast", overrides))
    ntfy = bool(settings.get("notify.ntfy_enabled")) and bool(settings.get(f"notify.ev.{kind}.ntfy", overrides))
    silent = not settings.get("notify.toast_sound")
    if settings.get("notify.dnd"):
        return Plan(False, False, True, pr, "do not disturb")
    if muted_until and now.timestamp() < muted_until:
        return Plan(False, False, True, pr, "muted")
    if settings.get("notify.quiet_enabled") and in_quiet_hours(settings.get("notify.quiet_start"),
                                                               settings.get("notify.quiet_end"), now):
        mode = settings.get("notify.quiet_mode")
        if mode == "suppress" or (mode == "live_only" and kind not in LIVE_KINDS):
            return Plan(False, False, True, pr, "quiet hours")
        if mode == "silent":
            return Plan(toast, ntfy, True, min(pr, 2), "quiet hours (silent)")
    return Plan(toast, ntfy, silent, pr)


def register_aumid(icon_png: Path) -> None:
    """Register the AUMID under HKCU so toasts show our name and icon."""
    key = rf"Software\Classes\AppUserModelId\{AUMID}"
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, key) as k:
        winreg.SetValueEx(k, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(k, "IconUri", 0, winreg.REG_SZ, str(icon_png))
        winreg.SetValueEx(k, "IconBackgroundColor", 0, winreg.REG_SZ, "FF111827")


class Notifier:
    def __init__(self, settings: Settings, icon_png: Path, on_action: Callable[[str], None]):
        self.settings = settings
        self.icon_png = icon_png
        self.on_action = on_action
        self.muted_until = 0.0
        self._toaster = None
        try:
            register_aumid(icon_png)
        except OSError as e:
            log.warning("AUMID registration failed: %s", e)

    def _get_toaster(self):
        if self._toaster is None:
            from windows_toasts import InteractableWindowsToaster
            self._toaster = InteractableWindowsToaster(APP_NAME, notifierAUMID=AUMID)
        return self._toaster

    def notify(self, kind: str, title: str, body: str, *, url: str = "", image: str = "", image_url: str = "",
               overrides: dict | None = None, buttons: list[tuple[str, str]] | None = None, force: bool = False) -> str:
        p = plan(self.settings, kind, overrides, muted_until=self.muted_until)
        if force:
            p = Plan(True, bool(self.settings.get("notify.ntfy_enabled")), False, p.priority)
        sent = []
        if p.toast:
            try:
                self.toast(title, body, image=image, silent=p.silent, buttons=buttons, launch=url)
                sent.append("toast")
            except Exception as e:
                log.warning("toast failed: %s", e)
        if p.ntfy:
            threading.Thread(target=self._ntfy_safe, args=(title, body, url, p.priority, image_url, kind),
                             daemon=True).start()
            sent.append("ntfy")
        if not sent and p.reason:
            log.info("notification '%s' held: %s", title, p.reason)
        return ",".join(sent)

    def toast(self, title: str, body: str, image: str = "", silent: bool = False,
              buttons: list[tuple[str, str]] | None = None, launch: str = "") -> None:
        from windows_toasts import (Toast, ToastAudio, ToastButton, ToastDisplayImage,
                                    ToastImagePosition)
        t = Toast([title, body])
        if image and Path(image).exists():
            t.AddImage(ToastDisplayImage.fromPath(image, position=ToastImagePosition.AppLogo, circleCrop=True))
        for label, arg in (buttons or [])[:3]:
            t.AddAction(ToastButton(label, arg))
        if launch:
            t.launch_action = "open:" + launch
        if silent:
            t.audio = ToastAudio(silent=True)
        t.on_activated = self._activated
        self._get_toaster().show_toast(t)

    def _activated(self, args) -> None:
        arg = getattr(args, "arguments", "") or ""
        if arg.startswith("mute"):
            self.muted_until = time.time() + 60 * int(self.settings.get("notify.mute_minutes"))
        try:
            self.on_action(arg)
        except Exception as e:
            log.warning("toast action failed: %s", e)

    def _ntfy_safe(self, *a) -> None:
        try:
            self.ntfy(*a)
        except Exception as e:
            log.warning("ntfy failed: %s", e)

    def ntfy(self, title: str, body: str, url: str = "", priority: int = 3, image_url: str = "", kind: str = "") -> int:
        import httpx
        # JSON publishing keeps emoji/unicode titles intact (headers are latin-1 only)
        server = self.settings.get("notify.ntfy_server").rstrip("/")
        topic = self.settings.get("notify.ntfy_topic")
        token = self.settings.get("notify.ntfy_token")
        payload = {"topic": topic, "title": title, "message": body or title, "priority": priority,
                   "tags": [TAGS.get(kind, "bell")]}
        if url:
            payload["click"] = url
            payload["actions"] = [{"action": "view", "label": "Open", "url": url}]
        if image_url and self.settings.get("notify.ntfy_attach_images"):
            payload["attach"] = image_url
            payload["filename"] = "image.jpg"
        h = {"Authorization": f"Bearer {token}"} if token else {}
        proxy = self.settings.get("network.proxy") or None
        with httpx.Client(timeout=15, proxy=proxy) as c:
            r = c.post(server, json=payload, headers=h)
        if r.status_code >= 300:
            raise RuntimeError(f"ntfy HTTP {r.status_code}: {r.text[:200]}")
        return r.status_code


TAGS = {"live_start": "red_circle", "live_end": "black_circle", "new_post": "movie_camera",
        "guest_join": "busts_in_silhouette", "guest_watched": "star", "audience_spotted": "eyes",
        "profile_nickname": "pencil2", "profile_bio": "memo", "profile_avatar": "frame_with_picture",
        "followers_milestone": "chart_with_upwards_trend", "recording_done": "film_projector",
        "download_done": "inbox_tray", "error": "warning"}
