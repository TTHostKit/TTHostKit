"""Notifications: Windows toasts (registered AUMID, action buttons) and ntfy.
`plan()` is pure policy (DND, mute, quiet hours, per-event toggles) and is unit tested."""
from __future__ import annotations

import datetime as dt
import logging
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import AUMID, APP_NAME, plat
from .settings import Settings

log = logging.getLogger("tthostkit.notify")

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
    sound: str = "default"      # which sound the pop-up plays; an account can have its own
    sound_file: str = ""        # the .wav to play when sound is "file"


# The choices of notify.sound that are Windows' own notification sounds, by Windows' names for them.
SOUNDS = {"default": "Default", "im": "IM", "mail": "Mail", "reminder": "Reminder", "sms": "SMS", "alarm": "Alarm", "alarm2": "Alarm2",
          "call": "Call", "call2": "Call2"}


def sound_for(sound: str, sound_file: str = "") -> tuple[str, str]:
    """How a pop-up should sound: ("silent", ""), ("file", path), ("windows", Windows' name) or ("default", "").
    A file that is missing falls back to the Windows default, so an alert is never lost to a moved file."""
    sound = (sound or "default").lower()
    if sound == "none":
        return "silent", ""
    if sound == "file":
        return ("file", sound_file) if sound_file and Path(sound_file).is_file() else ("default", "")
    if sound in SOUNDS and sound != "default":
        return "windows", SOUNDS[sound]
    return "default", ""


def plan(settings: Settings, kind: str, overrides: dict | None = None, now: dt.datetime | None = None,
         muted_until: float = 0.0) -> Plan:
    now = now or dt.datetime.now()
    pr = int(settings.get(f"notify.ev.{kind}.priority") or 3)
    toast = bool(settings.get("notify.toast_enabled")) and bool(settings.get(f"notify.ev.{kind}.toast", overrides))
    ntfy = bool(settings.get("notify.ntfy_enabled")) and bool(settings.get(f"notify.ev.{kind}.ntfy", overrides))
    sound = str(settings.get("notify.sound", overrides) or "default")
    sound_file = str(settings.get("notify.sound_file", overrides) or "")
    silent = not settings.get("notify.toast_sound") or sound == "none"
    if not settings.get("notify.enabled", overrides):
        return Plan(False, False, True, pr, "alerts are off" + (" for this account" if overrides and "notify.enabled" in overrides else ""))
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
    return Plan(toast, ntfy, silent, pr, sound=sound, sound_file=sound_file)


def register_aumid(icon_png: Path) -> None:
    """Register the AUMID under HKCU so toasts show our name and icon."""
    if not plat.IS_WIN:
        return
    import winreg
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
        # Windows ties a pop-up's machinery to the thread that made it. Alerts come from many threads
        # (one per account), and one of those ending used to break pop-ups for the rest, so every
        # pop-up is shown from one thread that lives as long as the app.
        import queue
        self._jobs: "queue.Queue" = queue.Queue()
        self._worker: threading.Thread | None = None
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
            p = Plan(True, bool(self.settings.get("notify.ntfy_enabled")), False, p.priority, sound=p.sound, sound_file=p.sound_file)
        sent = []
        if p.toast:
            try:
                self.toast(title, body, image=image, silent=p.silent, buttons=buttons, launch=url, sound=p.sound, sound_file=p.sound_file)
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

    def _run_jobs(self) -> None:
        while True:
            job = self._jobs.get()
            try:
                job()
            except Exception as e:  # noqa: BLE001 - one bad pop-up must not stop the next
                log.warning("toast failed: %s", e)
            finally:
                self._jobs.task_done()

    def toast(self, title: str, body: str, image: str = "", silent: bool = False,
              buttons: list[tuple[str, str]] | None = None, launch: str = "", sound: str = "default", sound_file: str = "",
              wait: float = 0.0) -> None:
        """Show a pop-up. It is handed to the pop-up thread and this returns at once; with `wait`
        (seconds) it waits for the result and raises what went wrong, for the test button."""
        if self._worker is None or not self._worker.is_alive():
            self._worker = threading.Thread(target=self._run_jobs, name="toasts", daemon=True)
            self._worker.start()
        done = threading.Event()
        err: list[BaseException] = []

        def job() -> None:
            try:
                self._show_toast(title, body, image, silent, buttons, launch, sound, sound_file)
            except BaseException as e:  # noqa: BLE001
                err.append(e)
                if not wait:
                    raise
            finally:
                done.set()
        self._jobs.put(job)
        if wait:
            if not done.wait(wait):
                raise TimeoutError("Windows did not show the pop-up in time")
            if err:
                raise err[0]

    def flush(self, timeout: float = 3.0) -> None:
        """Give pop-ups already asked for a moment to appear (used when the app is closing)."""
        end = time.time() + timeout
        while self._jobs.unfinished_tasks and time.time() < end:
            time.sleep(0.05)

    def _show_toast(self, title: str, body: str, image: str = "", silent: bool = False,
                    buttons: list[tuple[str, str]] | None = None, launch: str = "", sound: str = "default", sound_file: str = "") -> None:
        if not plat.IS_WIN:                              # a Mac alert: title, text and a sound; no picture, no buttons
            how, what = ("silent", "") if silent else sound_for(sound, sound_file)
            plat.mac_notify(title, body, "" if how in ("silent", "file") else plat.MAC_SOUNDS.get(what or "Default", "Glass"))
            if how == "file":
                plat.play_file(what)
            return
        from windows_toasts import (AudioSource, Toast, ToastAudio, ToastButton, ToastDisplayImage,
                                    ToastImagePosition)
        t = Toast([title, body])
        if image and Path(image).exists():
            t.AddImage(ToastDisplayImage.fromPath(image, position=ToastImagePosition.AppLogo, circleCrop=True))
        for label, arg in (buttons or [])[:3]:
            t.AddAction(ToastButton(label, arg))
        if launch:
            t.launch_action = "open:" + launch
        how, what = ("silent", "") if silent else sound_for(sound, sound_file)
        if how in ("silent", "file"):
            t.audio = ToastAudio(silent=True)          # a file is played by the app itself, below
        elif how == "windows":
            t.audio = ToastAudio(AudioSource[what], looping=False)
        t.on_activated = self._activated
        self._get_toaster().show_toast(t)
        if how == "file":
            try:
                plat.play_file(what)
            except Exception as e:  # noqa: BLE001 - a sound must never stop an alert
                log.warning("alert sound %s could not be played: %s", what, e)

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
