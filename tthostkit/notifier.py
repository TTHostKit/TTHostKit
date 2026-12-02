"""Notifications: Windows toasts (registered AUMID, action buttons), ntfy, and a team's Discord or Telegram.
`plan()` is pure policy (DND, mute, quiet hours, per-event toggles) and is unit tested.

The Discord webhook link and the Telegram bot token are secrets: anyone who has one can post as the
webhook or the bot. They are kept where the ntfy token is kept (the settings file on this PC), they are
never put in a log line or an error message (`mask` and `LogMask`), and the app only ever sends them to
the service they belong to (`discord_request` and `telegram_request` refuse any other address)."""
from __future__ import annotations

import datetime as dt
import logging
import queue
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import AUMID, APP_NAME, plat
from .settings import Settings
from .i18n import tr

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
    discord: bool = False       # also send it to the team's Discord channel
    telegram: bool = False      # also send it to the team's Telegram chat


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
    discord = bool(settings.get("notify.discord_enabled")) and bool(settings.get(f"notify.ev.{kind}.discord", overrides))
    telegram = bool(settings.get("notify.telegram_enabled")) and bool(settings.get(f"notify.ev.{kind}.telegram", overrides))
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
            return Plan(toast, ntfy, True, min(pr, 2), "quiet hours (silent)", discord=discord, telegram=telegram)
    return Plan(toast, ntfy, silent, pr, sound=sound, sound_file=sound_file, discord=discord, telegram=telegram)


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
        self._jobs: "queue.Queue" = queue.Queue()
        self._worker: threading.Thread | None = None
        self.team = TeamChannels(settings)
        install_log_mask(settings)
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
        for channel in CHANNELS:
            # handed to that channel's own thread: a slow or broken Discord never holds up Telegram, ntfy or the pop-up
            if getattr(p, channel) and self.team.send(channel, title, body, url, silent=p.silent):
                sent.append(channel)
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
                raise TimeoutError(tr("Windows did not show the pop-up in time"))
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
            log.warning("ntfy failed: %s", self._ntfy_mask(e))   # the topic is a key: whoever knows it reads the alerts

    def _ntfy_mask(self, text) -> str:
        """An error from ntfy as it may be logged or shown: without the topic, the token, or a password in the server's address."""
        s = self.settings
        server = str(s.get("notify.ntfy_server") or "")
        creds = server.split("://", 1)[-1].split("/", 1)[0].rsplit("@", 1)[0] if "@" in server.split("://", 1)[-1].split("/", 1)[0] else ""
        own = [str(s.get("notify.ntfy_topic") or ""), str(s.get("notify.ntfy_token") or ""), creds, creds.split(":", 1)[-1]]
        out = str(text)
        for v in sorted((v for v in own if len(v) >= 3), key=len, reverse=True):
            out = out.replace(v, MASKED)
        return mask(out, secret_values(s))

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
            payload["actions"] = [{"action": "view", "label": tr("Open"), "url": url}]
        if image_url and self.settings.get("notify.ntfy_attach_images"):
            payload["attach"] = image_url
            payload["filename"] = "image.jpg"
        h = {"Authorization": f"Bearer {token}"} if token else {}
        proxy = self.settings.get("network.proxy") or None
        try:
            with httpx.Client(timeout=15, proxy=proxy) as c:
                r = c.post(server, json=payload, headers=h)
        except Exception as e:  # noqa: BLE001 - told again without the request: its text may name the topic or the token
            raise RuntimeError(self._ntfy_mask(f"{type(e).__name__}: {e}")[:300]) from None
        if r.status_code >= 300:   # the server's answer can repeat what was sent to it
            raise RuntimeError(self._ntfy_mask(f"ntfy HTTP {r.status_code}: {r.text[:200]}"))
        return r.status_code


TAGS = {"live_start": "red_circle", "live_end": "black_circle", "new_post": "movie_camera",
        "guest_join": "busts_in_silhouette", "guest_watched": "star", "audience_spotted": "eyes",
        "profile_nickname": "pencil2", "profile_bio": "memo", "profile_avatar": "frame_with_picture",
        "followers_milestone": "chart_with_upwards_trend", "recording_done": "film_projector",
        "download_done": "inbox_tray", "error": "warning", "post_takeoff": "rocket",
        "new_story": "hourglass_flowing_sand", "chat_keyword": "speech_balloon", "app_update": "arrow_up",
        "digest": "bar_chart", "report": "bar_chart", "postlive": "clipboard", "record_live": "trophy",
        "gifter_back": "gift", "low_live": "chart_with_downwards_trend",
        "missed_live": "no_entry", "live_reminder": "alarm_clock"}   # one for every kind in settings_schema.EVENT_KINDS


# -- a team's Discord channel or Telegram chat -------------------------------------------------------
CHANNELS = ("discord", "telegram")
CHANNEL_NAMES = {"discord": "Discord", "telegram": "Telegram"}
DISCORD_HOSTS = ("discord.com", "discordapp.com")
TELEGRAM_HOST = "api.telegram.org"
SECRET_KEYS = ("notify.discord_webhook", "notify.telegram_token", "notify.ntfy_token", "companion.token")
MASKED = "(hidden)"
TOPIC_MASK_MIN = 12      # an ntfy topic this long is hidden in every log line (the app's own are 26 characters)
_DISCORD_PATH = re.compile(r"^/api/(?:v\d{1,2}/)?webhooks/\d{5,25}/[A-Za-z0-9_\-]{20,200}$")
_DISCORD_QUERY = re.compile(r"^(?:thread_id=\d{5,25})?$")
_TELEGRAM_TOKEN = re.compile(r"^\d{5,20}:[A-Za-z0-9_\-]{30,80}$")
_TELEGRAM_CHAT = re.compile(r"^(?:-?\d{1,20}|@[A-Za-z][A-Za-z0-9_]{3,40})$")
# what a secret looks like wherever it turns up, so one that is no longer in the settings is hidden too
_SECRET_SHAPES = (re.compile(r"(?i)(https?://[^\s/\"'<>]*discord(?:app)?\.com/api/(?:v\d+/)?webhooks/)[^\s\"'<>]+"),
                  re.compile(r"(?i)(api\.telegram\.org/(?:file/)?bot)[^\s/\"'<>]+"),
                  re.compile(r"()(?<!\d)\d{6,20}:[A-Za-z0-9_\-]{30,80}"))
MAX_AGE = 300.0          # an alert that waited this long in a queue is no longer news: it is dropped
MAX_WAIT = 60.0          # the longest a channel's thread sleeps for the service's "slow down" before dropping instead
MAX_QUEUE = 40           # alerts waiting for one channel; the newest is dropped when it is full
PAUSE_AFTER = 3          # failures in a row before a channel is left alone for a while
PAUSE_MAX = 900.0


class ChannelError(RuntimeError):
    """Why an alert was not sent, in words that can be shown to the person. Never holds a link or a token."""


class SlowDown(ChannelError):
    """The service answered 429: wait `after` seconds before the next message."""

    def __init__(self, after: float, text: str = ""):
        super().__init__(text or tr("the service asked for a pause of {seconds} s", seconds=f"{after:.0f}"))
        self.after = max(0.0, float(after))


def mask(text, secrets=()) -> str:
    """The same text with every webhook link, bot token and given secret replaced. For log lines and errors."""
    out = str(text)
    for s in secrets or ():
        s = str(s or "")
        if len(s) >= 6:
            out = out.replace(s, MASKED)
    for shape in _SECRET_SHAPES:
        out = shape.sub(lambda m: m.group(1) + MASKED, out)
    return out


def secret_values(settings) -> list[str]:
    """The secrets in the settings as they stand now (and the parts of them that are secret on their own)."""
    out: list[str] = []
    for k in SECRET_KEYS:
        try:
            v = str(settings.get(k) or "").strip()
        except Exception:  # noqa: BLE001 - masking must never raise
            v = ""
        if len(v) >= 6:
            out.append(v)
            if k == "notify.discord_webhook":  # .../webhooks/<id>/<the secret part>
                out.append(v.rstrip("/").rsplit("/", 1)[-1].split("?", 1)[0])
    try:   # the ntfy topic is a key too (whoever knows it can read the alerts). One the app made, or any long one, is
        # hidden wherever it turns up; a short one a person chose ("alerts") is an everyday word and would blank
        # ordinary log lines, so it is kept out of the log where it could get in instead (Notifier._ntfy_mask).
        topic = str(settings.get("notify.ntfy_topic") or "").strip()
    except Exception:  # noqa: BLE001 - masking must never raise
        topic = ""
    if len(topic) >= TOPIC_MASK_MIN:
        out.append(topic)
    return [v for v in out if len(v) >= 6]


class LogMask(logging.Filter):
    """Put on every log handler: no line and no traceback written to the log (which the Logs page shows and
    people send when they report a problem) can hold a webhook link, a bot token or the phone's pairing key."""

    def __init__(self, settings=None):
        super().__init__()
        self.settings = settings

    def filter(self, record: logging.LogRecord) -> bool:
        try:
            secrets = secret_values(self.settings) if self.settings is not None else []
            msg = record.getMessage()
            clean = mask(msg, secrets)
            if clean != msg:
                record.msg, record.args = clean, None
            if record.exc_info and not record.exc_text:
                record.exc_text = logging.Formatter().formatException(record.exc_info)
            if record.exc_text:
                record.exc_text = mask(record.exc_text, secrets)
            if record.stack_info:
                record.stack_info = mask(record.stack_info, secrets)
        except Exception:  # noqa: BLE001 - a log line must still be written
            pass
        return True


def install_log_mask(settings=None) -> int:
    """Put a LogMask on the handlers of the app's log (and of the root log). Safe to call again: a handler
    that has one only gets the newest settings. Returns how many handlers are covered."""
    n = 0
    handlers = list(logging.getLogger("tthostkit").handlers) + list(logging.getLogger().handlers)
    if logging.lastResort is not None:
        handlers.append(logging.lastResort)
    for h in handlers:
        have = next((f for f in h.filters if isinstance(f, LogMask)), None)
        if have is None:
            h.addFilter(LogMask(settings))
        elif settings is not None:
            have.settings = settings
        n += 1
    return n


def _split_url(url: str):
    from urllib.parse import urlsplit
    try:
        u = urlsplit(url)
        port = u.port
    except ValueError as e:
        raise ChannelError(tr("the link cannot be read as a web address")) from e
    return u, port


def discord_request(webhook: str) -> str:
    """The address an alert is posted to, or ChannelError saying what is wrong with the link.
    Only https to discord.com or discordapp.com, only a webhook address, nothing else in it."""
    webhook = str(webhook or "").strip()
    if not webhook:
        raise ChannelError(tr("no Discord webhook link is filled in"))
    u, port = _split_url(webhook)
    if u.scheme != "https":
        raise ChannelError(tr("the Discord webhook link must start with https://"))
    if (u.hostname or "").lower() not in DISCORD_HOSTS or u.username or u.password or port not in (None, 443):
        raise ChannelError(tr("the Discord webhook link must be on discord.com (it starts with https://discord.com/api/webhooks/)"))
    if not _DISCORD_PATH.match(u.path.rstrip("/")) or not _DISCORD_QUERY.match(u.query) or u.fragment:
        raise ChannelError(tr("this is not a Discord webhook link (it looks like https://discord.com/api/webhooks/ then numbers, a slash and a long code)"))
    return f"https://{u.hostname.lower()}{u.path.rstrip('/')}" + (f"?{u.query}" if u.query else "")


def telegram_request(token: str, chat: str) -> tuple[str, str]:
    """(address, chat id) for one Telegram message, or ChannelError saying what is missing or wrong."""
    token, chat = str(token or "").strip(), str(chat or "").strip()
    if not token:
        raise ChannelError(tr("no Telegram bot token is filled in"))
    if not _TELEGRAM_TOKEN.match(token):
        raise ChannelError(tr("this is not a Telegram bot token (BotFather gives one that looks like numbers, a colon and a long code)"))
    if not chat:
        raise ChannelError(tr("no Telegram chat ID is filled in"))
    if not _TELEGRAM_CHAT.match(chat):
        raise ChannelError(tr("the Telegram chat ID must be a number (a group's starts with -) or a public @channelname"))
    return f"https://{TELEGRAM_HOST}/bot{token}/sendMessage", chat


def host_allowed(channel: str, url: str) -> bool:
    """True only for an https address on the one service this channel belongs to."""
    try:
        u, port = _split_url(url)
    except ChannelError:
        return False
    hosts = DISCORD_HOSTS if channel == "discord" else (TELEGRAM_HOST,) if channel == "telegram" else ()
    return u.scheme == "https" and (u.hostname or "").lower() in hosts and not u.username and not u.password and port in (None, 443)


_DISCORD_SPECIAL = re.compile(r"([\\*_~`|>#\[\]()<])")


def discord_escape(text: str) -> str:
    """Text that Discord shows exactly as written: no bold, no links, no hidden text, and nobody is pinged."""
    out = _DISCORD_SPECIAL.sub(r"\\\1", " ".join(str(text or "").split()))
    return out.replace("@", "@​")  # an @everyone typed by a viewer stays words (mentions are switched off as well)


def _link(url: str) -> str:
    url = str(url or "").strip()
    return url if re.match(r"^https?://[^\s<>\"']{4,500}$", url) else ""


def discord_payload(title: str, body: str, url: str = "", silent: bool = False) -> dict:
    """One alert as Discord takes it. Names and chat lines come from strangers, so all of it is escaped."""
    head, text = discord_escape(title)[:300], discord_escape(body)[:1400]
    lines = [f"**{head}**" if head else "", text if text and text != head else ""]
    link = _link(url)
    if link:
        lines.append(f"<{link}>")  # the angle brackets stop Discord fetching a preview of the page
    flags = 4 | (4096 if silent else 0)  # no link previews; during quiet hours, no sound on the members' phones
    return {"content": "\n".join(x for x in lines if x)[:1990] or tr("(empty alert)"), "allowed_mentions": {"parse": []}, "flags": flags}


def telegram_payload(chat: str, title: str, body: str, url: str = "", silent: bool = False) -> dict:
    """One alert as Telegram takes it. No parse_mode is sent, so Telegram shows the text exactly as written:
    nothing a viewer typed can turn into formatting or a hidden link."""
    title, body = " ".join(str(title or "").split())[:300], " ".join(str(body or "").split())[:3000]
    lines = [title, body if body != title else "", _link(url)]
    return {"chat_id": chat, "text": "\n".join(x for x in lines if x)[:4000] or tr("(empty alert)"),
            "disable_web_page_preview": True, "disable_notification": bool(silent)}


def _http_post(url: str, payload: dict, proxy: str | None) -> tuple[int, dict, str]:
    """One POST. Never follows a redirect: a 3xx comes back as it is and the caller refuses it."""
    import httpx
    with httpx.Client(timeout=httpx.Timeout(12.0, connect=8.0), proxy=proxy or None, follow_redirects=False) as c:
        r = c.post(url, json=payload)
    return r.status_code, {k.lower(): v for k, v in r.headers.items()}, r.text[:2000]


def _retry_after(headers: dict, text: str) -> float:
    """How long the service asks us to wait, from its header or its JSON answer (Discord: retry_after; Telegram:
    parameters.retry_after). 5 s when it does not say."""
    import json
    vals: list[float] = []
    try:
        vals.append(float(headers.get("retry-after", "")))
    except (TypeError, ValueError):
        pass
    try:
        d = json.loads(text or "{}")
        for v in (d.get("retry_after"), (d.get("parameters") or {}).get("retry_after")):
            if isinstance(v, (int, float)):
                vals.append(float(v))
    except (ValueError, AttributeError):
        pass
    return min(3600.0, max(vals)) if vals else 5.0


def _why(channel: str, status: int, text: str) -> str:
    name = CHANNEL_NAMES[channel]
    if 300 <= status < 400:
        return tr("{name} answered by sending the message somewhere else, which is refused", name=name)
    if channel == "discord" and status in (401, 403, 404):
        return tr("Discord does not know this webhook link any more (it was deleted or the link is incomplete)")
    if channel == "telegram" and status in (401, 404):
        return tr("Telegram does not accept this bot token")
    if channel == "telegram" and status in (400, 403):
        return tr("Telegram could not deliver to this chat ID: check the number, and that the bot was added to the group "
                  "or that you pressed Start in a chat with it")
    return tr("{name} answered with error {status}", name=name, status=status)


class TeamChannels:
    """Sends alerts to a Discord channel and a Telegram chat, each from its own thread and queue.

    `send` only puts the alert in the queue and returns, so it is safe on the engine's and the screen's
    threads. A channel that fails is tried again only with the next alert; after a few failures in a row it
    is left alone for a while. HTTP 429 is obeyed: nothing is sent to that service until the time it gave."""

    def __init__(self, settings, post: Callable | None = None, clock: Callable[[], float] = time.time,
                 sleep: Callable[[float], None] = time.sleep):
        self.settings = settings
        self._post = post or _http_post
        self._clock, self._sleep = clock, sleep
        self._queues: dict[str, "queue.Queue"] = {c: queue.Queue(maxsize=MAX_QUEUE) for c in CHANNELS}
        self._threads: dict[str, threading.Thread] = {}
        self._lock = threading.Lock()
        self.until: dict[str, float] = {c: 0.0 for c in CHANNELS}   # nothing is sent on a channel before this time
        self.fails: dict[str, int] = {c: 0 for c in CHANNELS}
        self.last_error: dict[str, str] = {c: "" for c in CHANNELS}

    # -- what is asked of a service ------------------------------------------------------------
    def configured(self, channel: str) -> bool:
        try:
            self.request(channel, "", "")
            return True
        except ChannelError:
            return False

    def request(self, channel: str, title: str, body: str, url: str = "", silent: bool = False) -> tuple[str, dict]:
        """(address, JSON body) for one alert. ChannelError when the channel is not set up or its link is wrong."""
        s = self.settings
        if channel == "discord":
            return discord_request(s.get("notify.discord_webhook")), discord_payload(title, body, url, silent)
        if channel == "telegram":
            addr, chat = telegram_request(s.get("notify.telegram_token"), s.get("notify.telegram_chat"))
            return addr, telegram_payload(chat, title, body, url, silent)
        raise ChannelError(f"unknown channel {channel}")

    def _mask(self, text) -> str:
        return mask(text, secret_values(self.settings))

    def deliver(self, channel: str, title: str, body: str, url: str = "", silent: bool = False) -> None:
        """Send one alert now, on the calling thread. Raises ChannelError (SlowDown for a 429) with a plain,
        secret-free reason. Used by the channel threads and by the "Send a test message" buttons."""
        addr, payload = self.request(channel, title, body, url, silent)
        if not host_allowed(channel, addr):   # checked again at the door, whatever built the address
            raise ChannelError(tr("{name} alerts only go to {name}'s own address", name=CHANNEL_NAMES[channel]))
        try:
            status, headers, text = self._post(addr, payload, self.settings.get("network.proxy") or None)
        except ChannelError:
            raise
        except Exception as e:  # noqa: BLE001 - the reason is shown, never the address (it holds the secret)
            raise ChannelError(tr("{name} could not be reached ({error})", name=CHANNEL_NAMES[channel],
                                  error=self._mask(type(e).__name__ + ': ' + str(e))[:160])) from None
        if status == 429:
            raise SlowDown(_retry_after(headers or {}, text or ""), tr("{name} asked for a pause", name=CHANNEL_NAMES[channel]))
        if status >= 300:
            raise ChannelError(_why(channel, status, text or ""))

    # -- the queues --------------------------------------------------------------------------------
    def send(self, channel: str, title: str, body: str, url: str = "", silent: bool = False) -> bool:
        """Queue one alert. False when the channel is not set up, is being left alone, or its queue is full."""
        if channel not in CHANNELS or not self.configured(channel):
            return False
        if self._clock() < self.until[channel] - MAX_WAIT:
            return False
        try:
            self._queues[channel].put_nowait((self._clock(), title, body, url, silent))
        except queue.Full:
            log.warning("%s alerts are piling up; this one was not sent", CHANNEL_NAMES[channel])
            return False
        with self._lock:
            t = self._threads.get(channel)
            if t is None or not t.is_alive():
                t = threading.Thread(target=self._run, args=(channel,), name=f"alerts-{channel}", daemon=True)
                self._threads[channel] = t
                t.start()
        return True

    def _run(self, channel: str) -> None:
        q = self._queues[channel]
        while True:
            job = q.get()
            try:
                self.process(channel, *job)
            except Exception as e:  # noqa: BLE001 - one bad alert must not end the channel's thread
                log.warning("%s alert failed: %s", CHANNEL_NAMES[channel], self._mask(e))
            finally:
                q.task_done()

    def process(self, channel: str, asked: float, title: str, body: str, url: str = "", silent: bool = False) -> str:
        """Deal with one queued alert. Returns "sent", "old", "paused" or "failed" (for the tests and the log)."""
        name = CHANNEL_NAMES[channel]
        now = self._clock()
        if now - asked > MAX_AGE:
            return "old"
        wait = self.until[channel] - now
        if wait > MAX_WAIT:
            return "paused"
        if wait > 0:
            self._sleep(wait)
        for attempt in (1, 2):
            try:
                self.deliver(channel, title, body, url, silent)
                self.fails[channel], self.last_error[channel] = 0, ""
                return "sent"
            except SlowDown as e:
                self.until[channel] = self._clock() + e.after
                if attempt == 1 and e.after <= MAX_WAIT / 2:
                    self._sleep(e.after)   # one more try for this alert, after exactly the pause that was asked for
                    continue
                log.warning("%s asked for a pause of %.0f s; alerts to it wait until then", name, e.after)
                self.last_error[channel] = str(e)
                return "paused"
            except ChannelError as e:
                self.fails[channel] += 1
                self.last_error[channel] = str(e)
                if self.fails[channel] >= PAUSE_AFTER:
                    pause = min(PAUSE_MAX, 60.0 * 2 ** (self.fails[channel] - PAUSE_AFTER))
                    self.until[channel] = self._clock() + pause + MAX_WAIT
                    log.warning("%s alert not sent: %s. After %s failures in a row it is left alone for %.0f minutes.",
                                name, self._mask(e), self.fails[channel], (pause + MAX_WAIT) / 60)
                else:
                    log.warning("%s alert not sent: %s", name, self._mask(e))
                return "failed"
        return "failed"

    def test(self, channel: str) -> str:
        """Send the test message now (call it off the screen's thread). Returns the words for a success;
        raises ChannelError with the reason otherwise. A success clears a pause left by earlier failures."""
        self.deliver(channel, tr("{app_name} test", app_name=APP_NAME), tr("Alerts from {app_name} will arrive here.", app_name=APP_NAME))
        self.fails[channel], self.until[channel], self.last_error[channel] = 0, 0.0, ""
        return tr("Test sent to {name}", name=CHANNEL_NAMES[channel])
