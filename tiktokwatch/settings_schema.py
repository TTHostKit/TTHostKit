"""The one settings schema. It drives defaults, validation, the Settings page
and the per-account override dialog. Add a Field here and it appears in the UI.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

# Event kinds that can notify. Order is the order shown in Settings.
EVENT_KINDS: list[tuple[str, str]] = [
    ("live_start", "Account went live"),
    ("live_end", "Live ended"),
    ("new_post", "New post"),
    ("new_story", "New story"),
    ("guest_join", "Guest joined a watched host"),
    ("guest_watched", "Watched account is a guest elsewhere"),
    ("audience_spotted", "Watched person spotted in a live audience"),
    ("chat_keyword", "Keyword said in a live chat"),
    ("profile_nickname", "Nickname changed"),
    ("profile_bio", "Bio changed"),
    ("profile_avatar", "Avatar changed"),
    ("followers_milestone", "Follower milestone"),
    ("recording_done", "Recording finished"),
    ("download_done", "Post downloaded"),
    ("error", "Repeated errors / account unreachable"),
    ("app_update", "TikTok Watch update available"),
]

# Defaults per event: (toast, ntfy, ntfy priority 1-5)
_EVENT_DEFAULTS = {
    "live_start": (True, True, 4),
    "live_end": (False, False, 2),
    "new_post": (True, True, 3),
    "new_story": (True, True, 3),
    "guest_join": (True, False, 3),
    "guest_watched": (True, True, 4),
    "audience_spotted": (True, True, 3),
    "chat_keyword": (True, False, 3),
    "profile_nickname": (True, True, 3),
    "profile_bio": (True, False, 2),
    "profile_avatar": (True, False, 2),
    "followers_milestone": (True, False, 2),
    "recording_done": (True, False, 2),
    "download_done": (False, False, 1),
    "error": (True, False, 3),
    "app_update": (True, False, 2),
}


@dataclass
class Field:
    key: str
    type: str  # bool int float str secret choice time path file list
    default: Any
    label: str
    help: str = ""
    min: float | None = None
    max: float | None = None
    step: float | None = None
    suffix: str = ""
    choices: list[tuple[str, str]] = field(default_factory=list)
    per_account: bool = False
    restart: bool = False
    group: str = ""


@dataclass
class Section:
    id: str
    title: str
    icon: str
    fields: list[Field]


def _f(*a, **k) -> Field:
    return Field(*a, **k)


SCHEMA: list[Section] = [
    Section("general", "General", "settings", [
        _f("general.theme", "choice", "dark", "Theme", choices=[("dark", "Dark"), ("light", "Light"), ("system", "Follow Windows")]),
        _f("general.sidebar", "choice", "pinned", "Sidebar", "Auto-hide shows an icon rail that opens when you hover it.", choices=[("pinned", "Pinned open"), ("auto", "Auto-hide")]),
        _f("general.start_with_windows", "bool", True, "Start with Windows", "Adds TikTok Watch to your sign-in programs (HKCU Run key)."),
        _f("general.start_minimized", "bool", True, "Start minimised to tray"),
        _f("general.close_to_tray", "bool", True, "Close button hides to tray", "Quit from the tray menu."),
        _f("general.confirm_quit", "bool", False, "Ask before quitting"),
        _f("general.log_level", "choice", "INFO", "Log level", choices=[("DEBUG", "Debug"), ("INFO", "Info"), ("WARNING", "Warning"), ("ERROR", "Error")]),
    ]),
    Section("monitor", "Monitoring", "activity", [
        _f("monitor.profile_interval", "int", 900, "Profile check interval", "Followers, nickname, bio, avatar.", 60, 86400, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.posts_interval", "int", 1200, "Posts check interval", "", 120, 86400, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.stories_interval", "int", 1800, "Stories check interval", "Stories last 24 hours, so anything under a few hours catches them all.", 300, 43200, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.relations_interval", "int", 86400, "Follower / following list interval", "How often the cached lists are refreshed.", 3600, 2592000, 3600, " s", per_account=True, group="Intervals"),
        _f("monitor.live_interval", "int", 120, "Live check interval", "How often each account is checked for a live stream.", 30, 3600, 10, " s", per_account=True, group="Intervals"),
        _f("monitor.jitter_pct", "int", 20, "Jitter", "Random spread added to every interval so checks do not line up.", 0, 90, 5, " %", group="Pacing"),
        _f("monitor.stagger", "int", 8, "Stagger between accounts", "Delay between first checks of each account at start-up.", 0, 120, 1, " s", group="Pacing"),
        _f("monitor.max_concurrent", "int", 3, "Concurrent requests", "", 1, 10, 1, group="Pacing"),
        _f("monitor.request_timeout", "int", 30, "Request timeout", "", 5, 120, 5, " s", group="Pacing"),
        _f("monitor.backoff_base", "int", 60, "Backoff base", "First retry delay after a failure; doubles each failure.", 5, 3600, 5, " s", group="Backoff"),
        _f("monitor.backoff_max", "int", 3600, "Backoff ceiling", "", 60, 86400, 60, " s", group="Backoff"),
        _f("monitor.error_alert_after", "int", 5, "Alert after consecutive failures", "", 1, 100, 1, group="Backoff"),
        _f("monitor.follower_milestone", "int", 1000, "Follower milestone step", "Alert each time followers cross a multiple of this. 0 = off.", 0, 10000000, 100, per_account=True, group="Profile"),
        _f("monitor.history_min_gap", "int", 600, "Minimum gap between history points", "Follower history keeps one point per gap unless the count changed.", 0, 86400, 60, " s", group="Profile"),
    ]),
    Section("live", "Live", "radio", [
        _f("live.auto_connect", "bool", True, "Auto-connect to live chat", "Joins the room's event stream (no login) to log chat, gifts and guests.", per_account=True),
        _f("live.auto_open", "bool", False, "Auto-open live viewer", "Opens the in-app viewer when an account goes live.", per_account=True),
        _f("live.auto_record", "bool", False, "Auto-record lives", "Records the stream with ffmpeg.", per_account=True),
        _f("live.viewer_muted", "bool", True, "Viewer starts muted"),
        _f("live.viewer_volume", "int", 60, "Viewer volume", "", 0, 100, 5, " %"),
        _f("live.quality", "choice", "best", "Stream quality", choices=[("best", "Best available"), ("HD1", "HD"), ("SD1", "SD"), ("SD2", "Low")]),
        _f("live.save_chat", "bool", True, "Save chat logs", "Writes comments, gifts and joins to ChatLogs as JSON lines.", per_account=True),
        _f("live.log_joins", "bool", False, "Log viewer joins", "Join events are noisy; enable for full audience logs."),
        _f("live.chat_buffer", "int", 2000, "Chat lines kept in viewer", "", 100, 50000, 100),
        _f("live.reconnect_attempts", "int", 5, "Reconnect attempts", "If the event stream drops while still live.", 0, 50, 1),
        _f("live.end_grace", "int", 90, "End-of-live grace", "Wait this long after a drop before declaring the live ended.", 0, 900, 10, " s"),
        _f("live.keywords", "list", "", "Chat keywords to alert on", "Comma-separated words or phrases. You get an alert when one is said in a connected live chat.", per_account=True),
        _f("live.keyword_cooldown", "int", 120, "Keyword alert cooldown", "Per keyword and room.", 0, 3600, 10, " s"),
        _f("live.ffmpeg_path", "file", "", "ffmpeg", "Empty = find automatically (PATH, winget, Chocolatey)."),
        _f("live.record_container", "choice", "mp4", "Recording format", "Recorded as .ts (crash-safe), then remuxed if mp4/mkv.", choices=[("mp4", "MP4 (remux after)"), ("mkv", "MKV (remux after)"), ("ts", "TS (raw)")]),
        _f("live.record_max_hours", "float", 6.0, "Maximum recording length", "", 0.5, 48, 0.5, " h"),
        _f("live.min_free_gb", "float", 5.0, "Stop recording below free space", "", 0.5, 500, 0.5, " GB"),
    ]),
    Section("guests", "Guests & audience", "users", [
        _f("guests.detect", "bool", True, "Detect guests in watched rooms", "Reads the multi-guest layout of connected rooms.", per_account=True),
        _f("guests.alert_every_guest", "bool", False, "Alert on every guest", "Off: only alert when a watched account joins as a guest."),
        _f("guests.resolve_names", "bool", True, "Resolve guest names", "Looks up guest IDs against users seen in the room and known accounts."),
        _f("audience.spot", "bool", True, "Audience spotting", "Watches chat, gifts, likes and top viewers of connected rooms for the people listed below and your watched accounts."),
        _f("audience.spot_watched", "bool", True, "Spot watched accounts in audiences"),
        _f("audience.extra_handles", "list", "", "Extra people to spot", "Comma-separated @handles that you do not monitor but want to spot in audiences."),
        _f("audience.cooldown", "int", 1800, "Spot alert cooldown per person/room", "", 0, 86400, 60, " s"),
    ]),
    Section("relations", "Followers & following", "users", [
        _f("relations.enabled", "bool", True, "Cache follower and following lists", "Read in the background and kept on this PC, so you can search them and see who joined or left.", per_account=True),
        _f("relations.followers", "bool", True, "Cache followers", per_account=True),
        _f("relations.following", "bool", True, "Cache following", per_account=True),
        _f("relations.cap", "int", 20000, "Most people kept per list", "Reading stops here. Big lists take many requests; a lower cap is gentler on TikTok's limits.", 100, 500000, 100, per_account=True),
        _f("relations.page_delay", "float", 1.5, "Pause between pages", "", 0.5, 30.0, 0.5, " s"),
    ]),
    Section("insights", "Insights & clips", "sparkles", [
        _f("insights.diamond_value", "float", 0.005, "Value of one diamond", "Used for the earnings estimate. TikTok's real payout varies by region and programme.", 0.0, 1.0, 0.0005),
        _f("insights.currency", "str", "$", "Currency symbol"),
        _f("insights.clip_before", "int", 15, "Clip lead-in", "Seconds kept before a highlight.", 0, 600, 5, " s"),
        _f("insights.clip_after", "int", 20, "Clip lead-out", "Seconds kept after a highlight.", 0, 600, 5, " s"),
        _f("insights.clip_mode", "choice", "copy", "Clip export", "Instant copy cuts on the nearest keyframe (can start a second or two early).", choices=[("copy", "Instant, lossless"), ("exact", "Frame-accurate (re-encode)")]),
        _f("insights.subtitle_hold", "float", 4.0, "Chat subtitle display time", "", 1.0, 15.0, 0.5, " s"),
    ]),
    Section("posts", "Posts", "film", [
        _f("posts.enabled", "bool", True, "Track posts", per_account=True),
        _f("posts.auto_download", "bool", True, "Auto-download new posts", per_account=True),
        _f("posts.download_baseline", "bool", False, "Download existing posts at first check", "First check is a silent baseline; enable to also archive what is already there.", per_account=True),
        _f("stories.enabled", "bool", True, "Track stories", "Checks each account's current story (public, no login).", per_account=True),
        _f("stories.auto_download", "bool", True, "Auto-download stories", "Saved to a Stories sub-folder before they expire.", per_account=True),
        _f("posts.list_limit", "int", 30, "Posts examined per check", "", 5, 500, 5),
        _f("posts.format", "str", "bv*+ba/b", "yt-dlp format", "Passed to yt-dlp -f."),
        _f("posts.gallery_fallback", "bool", True, "gallery-dl fallback for photo posts"),
        _f("posts.download_timeout", "int", 600, "Download timeout", "", 30, 7200, 30, " s"),
        _f("posts.folder_pattern", "str", "{handle}", "Download sub-folder", "Placeholders: {handle} {year} {month}."),
    ]),
    Section("notify", "Notifications", "bell", [
        _f("notify.toast_enabled", "bool", True, "Windows toasts", group="Channels"),
        _f("notify.toast_sound", "bool", True, "Toast sound", group="Channels"),
        _f("notify.ntfy_enabled", "bool", False, "ntfy push to phone", "Subscribe with the QR code on this page.", group="Channels"),
        _f("notify.ntfy_server", "str", "https://ntfy.sh", "ntfy server", group="Channels"),
        _f("notify.ntfy_topic", "str", "", "ntfy topic", "Random, generated on first run. Anyone who knows it can read your alerts.", group="Channels"),
        _f("notify.ntfy_token", "secret", "", "ntfy access token", "Only for a protected self-hosted server.", group="Channels"),
        _f("notify.ntfy_attach_images", "bool", True, "Attach cover/avatar images", group="Channels"),
        _f("notify.dnd", "bool", False, "Do not disturb", "Suppresses every notification; events still go to Activity.", group="Quiet"),
        _f("notify.quiet_enabled", "bool", False, "Quiet hours", group="Quiet"),
        _f("notify.quiet_start", "time", "23:00", "Quiet from", group="Quiet"),
        _f("notify.quiet_end", "time", "07:30", "Quiet until", group="Quiet"),
        _f("notify.quiet_mode", "choice", "silent", "During quiet hours", choices=[("silent", "Deliver silently"), ("suppress", "Suppress"), ("live_only", "Only live alerts")], group="Quiet"),
        _f("notify.mute_minutes", "int", 60, "Toast 'Mute' button duration", "", 5, 1440, 5, " min", group="Quiet"),
    ] + [
        f for kind, label in EVENT_KINDS for f in (
            _f(f"notify.ev.{kind}.toast", "bool", _EVENT_DEFAULTS[kind][0], f"{label}: toast", per_account=True, group="Events"),
            _f(f"notify.ev.{kind}.ntfy", "bool", _EVENT_DEFAULTS[kind][1], f"{label}: ntfy", per_account=True, group="Events"),
            _f(f"notify.ev.{kind}.priority", "int", _EVENT_DEFAULTS[kind][2], f"{label}: ntfy priority", "", 1, 5, 1, group="Events"),
        )
    ]),
    Section("network", "Network", "globe", [
        _f("network.proxy", "str", "", "Proxy", "Empty = system route (NordVPN). e.g. http://127.0.0.1:8080 or socks5://127.0.0.1:1080", restart=True),
        _f("network.impersonate", "choice", "chrome", "Browser impersonation", choices=[("chrome", "Chrome"), ("edge", "Edge"), ("safari", "Safari"), ("firefox", "Firefox")]),
        _f("network.connectivity_check", "bool", True, "Pause checks while offline", "Probes tiktok.com; if blocked (VPN off), checks wait instead of failing."),
        _f("network.offline_retry", "int", 60, "Offline retry", "", 10, 3600, 10, " s"),
    ]),
    Section("storage", "Storage", "hard-drive", [
        _f("storage.data_root", "path", "", "Data folder", "Database, cache and logs. Empty = %LOCALAPPDATA%/TikTokWatch/Data.", restart=True),
        _f("storage.downloads", "path", "", "Downloads folder", "Empty = <data>/Downloads", restart=True),
        _f("storage.recordings", "path", "", "Recordings folder", "Empty = <data>/Recordings", restart=True),
        _f("storage.chatlogs", "path", "", "Chat logs folder", "Empty = <data>/ChatLogs", restart=True),
        _f("storage.log_keep_days", "int", 14, "Keep logs for", "", 1, 365, 1, " days"),
        _f("storage.cache_keep_days", "int", 30, "Keep cache for", "", 1, 365, 1, " days"),
        _f("storage.activity_keep_days", "int", 365, "Keep activity for", "", 7, 3650, 7, " days"),
    ]),
    Section("updates", "Updates", "refresh-cw", [
        _f("updates.app_check", "bool", True, "Check GitHub for app updates", "Looks at the latest release of tthostkit/tthostkit.", group="TikTok Watch"),
        _f("updates.app_auto_install", "bool", False, "Install app updates automatically", "Off: you get a notification with an Install button. Never installs during a recording.", group="TikTok Watch"),
        _f("updates.app_prerelease", "bool", False, "Include pre-releases", group="TikTok Watch"),
        _f("updates.enabled", "bool", True, "Auto-update tools", group="Download tools"),
        _f("updates.interval_hours", "int", 24, "Check every", "Applies to app and tool checks.", 1, 720, 1, " h", group="Download tools"),
        _f("updates.yt_dlp", "bool", True, "Update yt-dlp", group="Download tools"),
        _f("updates.gallery_dl", "bool", True, "Update gallery-dl", group="Download tools"),
        _f("updates.tiktoklive", "choice", "minor", "Update TikTokLive", "Major versions change the event API this app reads.", choices=[("minor", "Within 7.x only"), ("latest", "Latest"), ("off", "Off")], group="Download tools"),
    ]),
]

FIELDS: dict[str, Field] = {f.key: f for s in SCHEMA for f in s.fields}
PER_ACCOUNT_KEYS = [f.key for f in FIELDS.values() if f.per_account]


def defaults() -> dict[str, Any]:
    return {k: f.default for k, f in FIELDS.items()}


def coerce(key: str, value: Any) -> Any:
    """Coerce a value to its field's type, clamping numeric ranges.
    Unknown keys pass through. Bad values fall back to the default."""
    f = FIELDS.get(key)
    if f is None:
        return value
    try:
        if f.type == "bool":
            if isinstance(value, str):
                return value.strip().lower() in ("1", "true", "yes", "on")
            return bool(value)
        if f.type in ("int", "float"):
            v = int(round(float(value))) if f.type == "int" else float(value)
            if f.min is not None:
                v = max(v, int(f.min) if f.type == "int" else f.min)
            if f.max is not None:
                v = min(v, int(f.max) if f.type == "int" else f.max)
            return v
        if f.type == "choice":
            ok = [c[0] for c in f.choices]
            return value if value in ok else f.default
        if f.type == "time":
            h, m = str(value).split(":")[:2]
            h, m = int(h), int(m)
            if not (0 <= h < 24 and 0 <= m < 60):
                raise ValueError
            return f"{h:02d}:{m:02d}"
        return "" if value is None else str(value)
    except (TypeError, ValueError):
        return f.default
