"""The one settings schema. It drives defaults, validation, the Settings page
and the per-account override dialog. Add a Field here and it appears in the UI.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from . import plat
from .i18n import N_, tr

# Event kinds that can notify. Order is the order shown in Settings.
EVENT_KINDS: list[tuple[str, str]] = [
    ("live_start", "Account went live"),
    ("live_end", "Live ended"),
    ("new_post", "New post"),
    ("post_takeoff", "A post is taking off"),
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
    ("app_update", "TT HostKit update available"),
    ("digest", "Weekly digest ready"),
    ("record_live", "A record live (most diamonds or viewers yet)"),
    ("gifter_back", "A top gifter is back after a gap"),
    ("low_live", "A live far below your usual"),
    ("report", "Monthly report ready"),
    ("postlive", "Digest after a live ready"),
    ("missed_live", "A live was not recorded, or only in part"),
    ("live_reminder", "A planned live is about to start"),
]

# Defaults per event: (toast, ntfy, ntfy priority 1-5)
_EVENT_DEFAULTS = {
    "live_start": (True, True, 4),
    "live_end": (False, False, 2),
    "new_post": (True, True, 3),
    "post_takeoff": (True, True, 3),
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
    "digest": (True, True, 3),
    "record_live": (True, True, 3),
    "gifter_back": (True, False, 3),
    "low_live": (False, False, 2),
    "report": (True, False, 2),
    "postlive": (True, False, 2),
    "missed_live": (True, True, 4),
    "live_reminder": (True, True, 4),
}
_TEAM_EVENTS = {"live_start", "live_end", "post_takeoff", "record_live", "error", "postlive"}  # on by default for Discord and Telegram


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
        _f("general.language", "str", "", "Language"),
        _f("general.theme", "choice", "dark", "Theme", choices=[("dark", "Dark"), ("light", "Light"), ("system", "Follow Windows")]),
        _f("general.sidebar", "choice", "pinned", "Sidebar", "Auto-hide shows an icon rail that opens when you hover it.", choices=[("pinned", "Pinned open"), ("auto", "Auto-hide")]),
        _f("general.sidebar_side", "choice", "auto", "Sidebar side", "Which edge of the window the menu is on.",
           choices=[("auto", "Follow the language"), ("left", "Left"), ("right", "Right")]),
        _f("general.nav_bar", "bool", True, "Back and Forward bar", "Back and Forward at the top right of every page. The account switch beside them always stays."),
        _f("general.start_with_windows", "bool", True, plat.START_LABEL,
           "Adds TT HostKit to the things your Mac opens at login (a LaunchAgent)." if plat.IS_MAC else "Adds TT HostKit to your sign-in programs (HKCU Run key)."),
        _f("general.start_minimized", "bool", True, "Start minimised to the menu bar" if plat.IS_MAC else "Start minimised to tray"),
        _f("general.close_to_tray", "bool", False, "Close button hides to tray", "Quit from the tray menu."),
        _f("general.confirm_quit", "bool", False, "Ask before quitting"),
        _f("general.log_level", "choice", "INFO", "Log level", choices=[("DEBUG", "Debug"), ("INFO", "Info"), ("WARNING", "Warning"), ("ERROR", "Error")]),
        _f("areas.browse", "bool", True, "Browse", group="Show these areas"),
        _f("areas.analytics", "bool", True, "Analytics", group="Show these areas"),
        _f("areas.search", "bool", True, "Search", group="Show these areas"),
        _f("areas.activity", "bool", True, "Activity", group="Show these areas"),
        _f("areas.recordings", "bool", True, "Recordings", group="Show these areas"),
        _f("areas.copilot", "bool", True, "Live co-pilot", group="Show these areas"),
    ]),
    Section("monitor", "Monitoring", "activity", [
        _f("monitor.profile_interval", "int", 900, "Profile check interval", "Followers, nickname, bio, avatar.", 60, 86400, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.posts_interval", "int", 1200, "Posts check interval", "", 120, 86400, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.stories_interval", "int", 1800, "Stories check interval", "Stories last 24 hours, so anything under a few hours catches them all.", 300, 43200, 60, " s", per_account=True, group="Intervals"),
        _f("monitor.relations_interval", "int", 86400, "Follower / following list interval", "How often the cached lists are refreshed.", 3600, 2592000, 3600, " s", per_account=True, group="Intervals"),
        _f("monitor.live_interval", "int", 60, "Live check interval", "How often each account is checked for a live stream.", 30, 3600, 10, " s", per_account=True, group="Intervals"),
        _f("monitor.live_fast_near_usual", "bool", True, "Check more often near usual live times", "", per_account=True, group="Intervals"),
        _f("monitor.jitter_pct", "int", 20, "Jitter", "Random spread added to every interval so checks do not line up.", 0, 90, 5, " %", group="Pacing"),
        _f("monitor.stagger", "int", 8, "Stagger between accounts", "Delay between first checks of each account at start-up.", 0, 120, 1, " s", group="Pacing"),
        _f("monitor.max_concurrent", "int", 3, "Concurrent requests", "", 1, 10, 1, group="Pacing"),
        _f("monitor.request_timeout", "int", 30, "Request timeout", "", 5, 120, 5, " s", group="Pacing"),
        _f("monitor.backoff_base", "int", 60, "Backoff base", "First retry delay after a failure; doubles each failure.", 5, 3600, 5, " s", group="Backoff"),
        _f("monitor.backoff_max", "int", 600, "Backoff ceiling", "", 60, 86400, 60, " s", group="Backoff"),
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
        _f("live.record_keep", "int", 0, "Recordings to keep per account", "", 0, 10000, 1, " recordings", per_account=True, group="Smaller recordings"),
        _f("live.shrink", "choice", "off", "Make recordings smaller", choices=[("off", "Off: keep as recorded"), ("light", "Light: sharpest"),
           ("balanced", "Balanced"), ("strong", "Strong: smaller, a little softer"), ("smallest", "Smallest: smaller picture too"),
           ("custom", "Custom: my own numbers")], per_account=True, group="Smaller recordings"),
        _f("live.shrink_quality", "int", 29, "Custom: quality number", "", 18, 40, 1, per_account=True, group="Smaller recordings"),
        _f("live.shrink_side", "choice", "0", "Custom: picture size", choices=[("0", "Keep the size"), ("1080", "1080 on the long side"), ("960", "960 on the long side"),
           ("720", "720 on the long side"), ("540", "540 on the long side")], per_account=True, group="Smaller recordings"),
        _f("live.shrink_codec", "choice", "h265", "Encode with", choices=[("h265", "H.265: smallest"), ("h264", "H.264: plays everywhere")], group="Smaller recordings"),
        _f("live.record_container", "choice", "mp4", "Recording format", "Recorded as .ts (crash-safe), then remuxed if mp4/mkv.", choices=[("mp4", "MP4 (remux after)"), ("mkv", "MKV (remux after)"), ("ts", "TS (raw)")]),
        _f("live.record_max_hours", "float", 6.0, "Maximum recording length", "", 0.5, 48, 0.5, " h", per_account=True),
        _f("live.min_free_gb", "float", 5.0, "Stop recording below free space", "", 0.5, 500, 0.5, " GB"),
        _f("live.disk_warn_gb", "float", 10.0, "Warn when free space is below", "", 0.5, 1000, 0.5, " GB"),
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
        _f("insights.diamond_value", "float", 0.005, "Value of one diamond", "What one diamond is worth to the host, used for every money figure. Each account can have its own.", 0.0, 100.0, 0.0005, per_account=True),
        _f("insights.currency", "str", "$", "Currency symbol", "Shown before money figures, for example $, £, € or Rs. Each account can have its own.", per_account=True),
        _f("insights.clip_before", "int", 15, "Clip lead-in", "Seconds kept before a highlight.", 0, 600, 5, " s"),
        _f("insights.clip_after", "int", 20, "Clip lead-out", "Seconds kept after a highlight.", 0, 600, 5, " s"),
        _f("insights.clip_mode", "choice", "copy", "Clip export", "Instant copy cuts on the nearest keyframe (can start a second or two early).", choices=[("copy", "Instant, lossless"), ("exact", "Frame-accurate (re-encode)")]),
        _f("insights.subtitle_hold", "float", 4.0, "Chat subtitle display time", "", 1.0, 15.0, 0.5, " s"),
        _f("insights.quiet_after", "int", 3, "Gone quiet after", "", 1, 30, 1, " lives", group="Supporters"),
        _f("insights.attribution_window", "int", 172800, "Follower attribution window", "", 3600, 1209600, 3600, " s", group="Followers"),
        _f("insights.reel_target", "int", 60, "Highlight reel length", "", 15, 600, 5, " s", group="Highlight reel"),
        _f("insights.reel_captions", "bool", True, "Captions on reel moments", group="Highlight reel"),
        _f("insights.reel_vertical", "bool", True, "Vertical reel (9:16)", group="Highlight reel"),
    ]),
    Section("goals", "Goals & reports", "star", [
        _f("goals.diamonds_month", "int", 0, "Monthly diamond goal", "Analytics shows your pace against it. 0 = no goal. Each account can have its own.", 0, 100000000, 1000, per_account=True),
        _f("goals.followers_month", "int", 0, "Monthly follower goal", "New followers to gain in a month. 0 = no goal. Each account can have its own.", 0, 100000000, 100, per_account=True),
        _f("reports.monthly_auto", "bool", True, "Make a monthly report", "Early each month, a one-page report of the month before is saved for every host that went live."),
        _f("reports.number_alerts", "bool", True, "Tell me about unusual lives", "After a live: a record, a top gifter back after a gap, or a live far below your usual."),
        _f("goals.auto_raise", "bool", False, "Raise the live goal when it is reached", "The co-pilot's goal moves up by the step below each time you reach it.", per_account=True, group="Goal that raises itself"),
        _f("goals.raise_step", "int", 25, "Raise it by", "How much higher the next goal is.", 5, 200, 5, " %", per_account=True, group="Goal that raises itself"),
        _f("goals.raise_cap", "int", 0, "Never raise it past", "0 = no limit.", 0, 100000000, 1000, per_account=True, group="Goal that raises itself"),
        _f("money.take_home", "bool", False, "Show take-home money", "Adds what you keep after the platform's share and your agency's fee, beside estimated value.", per_account=True, group="Take-home"),
        _f("money.platform_pct", "float", 0.0, "Platform's share", "The part of a diamond's value the platform keeps. 0 if your diamond value is already what you receive.", 0.0, 100.0, 1.0, " %", per_account=True, group="Take-home"),
        _f("money.agency_pct", "float", 0.0, "Agency's fee", "Taken from what is left after the platform's share.", 0.0, 100.0, 1.0, " %", per_account=True, group="Take-home"),
        _f("forecast.on", "bool", True, "Show the forecast", "An estimate of diamonds for the hours you plan, on Analytics → Overview.", group="Forecast"),
        _f("forecast.hours", "float", 10.0, "Hours I plan to go live", "The forecast is for this many hours.", 0.5, 500.0, 0.5, " h", per_account=True, group="Forecast"),
        _f("forecast.lookback", "int", 12, "Base it on my last", "How many recent lives the estimate uses.", 3, 100, 1, " lives", group="Forecast"),
        _f("analytics.length_min_lives", "int", 2, "Ideal length: lives needed", "A stretch of a live is judged once at least this many lives lasted that long.", 1, 50, 1, " lives", group="Analytics"),
        _f("analytics.length_tail_pct", "int", 40, "Ideal length: tailing off means", "The rate has tailed off when it stays under this share of your best stretch.", 5, 90, 5, " %", group="Analytics"),
        _f("analytics.host_measures", "list", "", "Hosts side by side: measures", "Leave empty for all. Choose from: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows.", group="Analytics"),
        _f("analytics.rival", "str", "", "Rival to compare with", "The @username of another host this app watches. Empty = the watched host you share most viewers with.", per_account=True, group="Analytics"),
        _f("analytics.post_window_h", "int", 24, "Posts: a live counts as following if within", "Hours between a post and the start of the next live.", 1, 168, 1, " h", group="Analytics"),
        _f("analytics.post_norm_lives", "int", 10, "Posts: compare with my last", "Your usual is the middle rate of this many lives before.", 2, 100, 1, " lives", group="Analytics"),
        _f("analytics.post_min_sample", "int", 2, "Posts: a gap needs at least", "A gap between posting and going live is only called best with this many posts.", 1, 50, 1, " posts", group="Analytics"),
        _f("analytics.post_usual_min", "int", 5, "Posts: your usual needs at least", "A post is compared with your usual only when this many other posts have a reading at the same age.", 2, 50, 1, " posts", group="Analytics"),
        _f("analytics.post_slot_min", "int", 3, "Posts: a best day or hour needs at least", "A day or an hour is only named best for posting with this many posts in it.", 2, 50, 1, " posts", group="Analytics"),
        _f("analytics.takeoff_multiple", "float", 3.0, "Posts: taking off means", "A recent post with this many times your usual views at the same age.", 1.5, 50.0, 0.5, " times usual", per_account=True, group="Analytics"),
        _f("analytics.viewer_hour", "bool", True, "Best times: diamonds per viewer hour", "Adds this measure to the Best times heatmap.", group="Analytics"),
        _f("winback.template", "str", "Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon!", "Message for a supporter gone quiet", "Copied to the clipboard for you to send yourself. You can use {name}, {username}, {host} and {days}.", per_account=True, group="Win back"),
    ]),
    Section("livehelp", "Live helpers", "radio", [
        _f("copilot.drop_alerts", "bool", True, "Warn when the room is emptying", "The co-pilot warns when viewers or chat fall quickly.", group="Drop alerts"),
        _f("copilot.drop_share", "int", 30, "Warn at a fall of", "", 5, 90, 5, " %", group="Drop alerts"),
        _f("copilot.drop_window", "int", 120, "Measured over", "", 20, 1800, 10, " s", group="Drop alerts"),
        _f("copilot.drop_cooldown", "int", 300, "Then stay quiet for", "So one slump does not warn again and again.", 0, 3600, 30, " s", group="Drop alerts"),
        _f("copilot.drop_measures", "choice", "both", "Watch", choices=[("both", "Viewers and chat"), ("viewers", "Viewers only"), ("chat", "Chat only")], group="Drop alerts"),
        _f("copilot.entry_alert", "bool", True, "Tell me when a top supporter arrives", "Shown on the co-pilot when someone in the segments below joins your live.", group="Supporter arrives"),
        _f("copilot.entry_segments", "list", "Whale, Regular", "Which supporters", "Segments from Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional.", group="Supporter arrives"),
        _f("copilot.entry_sound", "choice", "none", "Sound", choices=[("none", "No sound"), ("beep", "Short beep"), ("chime", "Windows chime")], group="Supporter arrives"),
        _f("battle.gap_tracker", "bool", True, "Show the battle gap", "Under the battle bar: the gap, how fast each side is scoring, and what you need to draw level.", group="Battles"),
        _f("battle.final_window", "int", 30, "Highlight the last", "The closing seconds of a battle are highlighted.", 5, 300, 5, " s", group="Battles"),
        _f("battle.rate_window", "int", 30, "Scoring rate measured over", "", 10, 300, 5, " s", group="Battles"),
        _f("copilot.spam_filter", "bool", True, "Hide repeated messages", "A message repeated too often is kept out of the co-pilot's lists.", group="Spam and warn words"),
        _f("copilot.spam_repeats", "int", 3, "Repeated at least", "", 2, 50, 1, " times", group="Spam and warn words"),
        _f("copilot.spam_window", "int", 60, "Within", "", 5, 1800, 5, " s", group="Spam and warn words"),
        _f("copilot.warn_words", "list", "", "My warn words", "Your own list. The co-pilot flags a comment that contains one. It says nothing about TikTok's rules.", group="Spam and warn words"),
        _f("copilot.moderator", "bool", False, "Moderator view", "The co-pilot without money figures, for someone helping in the room.", group="Co-pilot panels"),
        _f("copilot.panels", "list", "alerts, questions, returning, first, goal", "Panels to show", "Any of: alerts, questions, returning, first, goal.", group="Co-pilot panels"),
        _f("postlive.digest", "bool", True, "Digest after every live", "Top moments, biggest drop-offs, new top gifters and a few suggestions, saved when a live ends.", group="After a live"),
        _f("postlive.moments", "int", 5, "Top moments to list", "", 0, 25, 1, group="After a live"),
        _f("postlive.drops", "int", 3, "Drop-offs to list", "", 0, 25, 1, group="After a live"),
        _f("postlive.drop_pct", "int", 20, "A drop-off is a fall of", "Viewers falling by this share from one minute to the next.", 5, 90, 5, " %", group="After a live"),
        _f("postlive.supporters", "int", 5, "Top gifters to check for new faces", "", 1, 50, 1, group="After a live"),
        _f("overlay.enabled", "bool", False, "Overlays for OBS", "Serves five browser-source pages on this PC only: goal bar, gifter leaderboard, recent gifts, poll results and giveaway winner.", restart=True, group="Overlays"),
        _f("overlay.port", "int", 8765, "Port", "The pages are at http://127.0.0.1:<port>/ on this PC.", 1024, 65535, 1, restart=True, group="Overlays"),
        _f("overlay.rows", "int", 5, "Leaderboard rows", "", 1, 20, 1, group="Overlays"),
        _f("overlay.gifts", "int", 6, "Recent gifts shown", "", 1, 30, 1, group="Overlays"),
        _f("trigger.enabled", "bool", False, "Gift-tier triggers", "Writes a line to Triggers/events.jsonl and to the overlay server when a gift reaches a tier, for other tools.", group="Triggers"),
        _f("trigger.tiers", "str", "100, 1000, 5000", "Tiers (diamonds)", "A gift fires the highest tier it reaches.", group="Triggers"),
        _f("schedule.remind_minutes", "int", 15, "Remind me before a planned live", "", 0, 240, 5, " min", group="Before you go live"),
        _f("voice.enabled", "bool", False, "Speak alerts during a live", "", group="Voice alerts"),
        _f("voice.muted", "bool", False, "Mute voice alerts for now", "", group="Voice alerts"),
        _f("voice.gift", "choice", "speak", "A gift arrives", choices=[("off", "Nothing"), ("speak", "Say it"), ("sound", "Short sound")], group="Voice alerts"),
        _f("voice.gift_min", "int", 100, "Only gifts worth at least", "", 0, 1000000, 10, " diamonds", group="Voice alerts"),
        _f("voice.supporter", "choice", "speak", "A top supporter arrives", choices=[("off", "Nothing"), ("speak", "Say it"), ("sound", "Short sound")], group="Voice alerts"),
        _f("voice.follower", "choice", "off", "A new follower", choices=[("off", "Nothing"), ("speak", "Say it"), ("sound", "Short sound")], group="Voice alerts"),
        _f("voice.question", "choice", "off", "A question in chat", choices=[("off", "Nothing"), ("speak", "Say it"), ("sound", "Short sound")], group="Voice alerts"),
        _f("voice.volume", "int", 80, "Voice volume", "", 0, 100, 5, " %", group="Voice alerts"),
        _f("voice.speed", "int", 0, "Voice speed", "", -10, 10, 1, group="Voice alerts"),
        _f("voice.name", "str", "", "Voice", "", group="Voice alerts"),
        _f("voice.gap", "float", 1.5, "Pause between lines", "", 0.0, 30.0, 0.5, " s", group="Voice alerts"),
        _f("voice.queue", "int", 5, "Lines that may wait", "", 1, 30, 1, group="Voice alerts"),
    ]),
    Section("copilot", "Live co-pilot", "eye", [
        _f("copilot.goal_kind", "choice", "diamonds", "Goal", choices=[("diamonds", "Diamonds"), ("follows", "New followers")]),
        _f("copilot.goal_target", "int", 1000, "Goal target", "", 0, 10000000, 50),
        _f("copilot.question_window", "int", 180, "Question stays open for", "", 30, 1800, 30, " s"),
        _f("copilot.opacity", "int", 92, "Window opacity", "", 40, 100, 2, " %"),
        _f("copilot.font_size", "int", 13, "Text size", "", 10, 24, 1, " px"),
        _f("copilot.auto_open", "bool", False, "Open when my account goes live"),
        _f("copilot.my_handle", "str", "", "My account"),
    ]),
    Section("digest", "Weekly digest", "chart", [
        _f("digest.enabled", "bool", True, "Make a weekly digest"),
        _f("digest.weekday", "choice", "0", "Day", choices=[("0", "Monday"), ("1", "Tuesday"), ("2", "Wednesday"), ("3", "Thursday"), ("4", "Friday"), ("5", "Saturday"), ("6", "Sunday")]),
        _f("digest.time", "time", "09:00", "Time"),
        _f("digest.ntfy", "bool", True, "Send headline to phone"),
        _f("digest.open", "bool", False, "Open the digest when it is ready"),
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
        _f("posts.latest_count", "int", 12, "Latest posts shown for an account", "", 1, 200, 1, " posts", per_account=True),
        _f("posts.track_performance", "bool", True, "Track post performance", per_account=True, group="Performance"),
        _f("posts.sample_interval", "int", 3600, "Sample views and likes every", "", 600, 86400, 600, " s", per_account=True, group="Performance"),
        _f("posts.sample_days", "int", 14, "Track each post for", "", 1, 90, 1, " days", group="Performance"),
    ]),
    Section("notify", "Notifications", "bell", [
        _f("notify.enabled", "bool", True, "Alerts on", per_account=True, group="Channels"),
        _f("notify.toast_enabled", "bool", True, "Windows toasts", group="Channels"),
        _f("notify.toast_sound", "bool", True, "Toast sound", group="Channels"),
        _f("notify.sound", "choice", "default", "Which sound", choices=[("default", "Windows default"), ("im", "Message"), ("mail", "Mail"),
           ("reminder", "Reminder"), ("sms", "Text message"), ("alarm", "Alarm"), ("alarm2", "Alarm 2"), ("call", "Ringtone"), ("call2", "Ringtone 2"),
           ("file", "My own sound file"), ("none", "No sound")], per_account=True, group="Channels"),
        _f("notify.sound_file", "file", "", "My own sound file", per_account=True, group="Channels"),
        _f("notify.ntfy_enabled", "bool", False, "ntfy push to phone", "Subscribe with the QR code on this page.", group="Channels"),
        _f("notify.ntfy_server", "str", "https://ntfy.sh", "ntfy server", group="Channels"),
        _f("notify.ntfy_topic", "str", "", "ntfy topic", "Random, generated on first run. Anyone who knows it can read your alerts.", group="Channels"),
        _f("notify.ntfy_token", "secret", "", "ntfy access token", "Only for a protected self-hosted server.", group="Channels"),
        _f("notify.ntfy_attach_images", "bool", True, "Attach cover/avatar images", group="Channels"),
        _f("notify.discord_enabled", "bool", False, "Discord alerts for a team", group="Channels"),
        _f("notify.discord_webhook", "secret", "", "Discord webhook link", group="Channels"),
        _f("notify.telegram_enabled", "bool", False, "Telegram alerts for a team", group="Channels"),
        _f("notify.telegram_token", "secret", "", "Telegram bot token", group="Channels"),
        _f("notify.telegram_chat", "str", "", "Telegram chat ID", group="Channels"),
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
            _f(f"notify.ev.{kind}.discord", "bool", kind in _TEAM_EVENTS, f"{label}: Discord", group="Events"),
            _f(f"notify.ev.{kind}.telegram", "bool", kind in _TEAM_EVENTS, f"{label}: Telegram", group="Events"),
            _f(f"notify.ev.{kind}.priority", "int", _EVENT_DEFAULTS[kind][2], f"{label}: ntfy priority", "", 1, 5, 1, group="Events"),
        )
    ]),
    Section("phone", "Phone app", "smartphone", [
        _f("companion.enabled", "bool", False, "Phone app", "Lets a phone you have paired open TT HostKit in its browser, on your own network only."),
        _f("companion.control", "bool", True, "Let the phone make changes", "Pause, check now, record, mark a moment, add an account. Off = the phone can only look."),
        _f("companion.port", "int", 8787, "Port", "The number at the end of the phone's address. Change it only if another program uses it.", 1024, 65535, 1),
        _f("companion.token", "secret", "", "Pairing key", "Made for you. It is inside the code a phone scans. 'New key' unpairs the phones on your own code; people you added keep their links."),
        _f("companion.notes", "bool", False, "Show notes about viewers in the phone app", "Everyone paired can read them on a supporter's page. Off = notes stay on this PC.", group="Notes"),
        _f("companion.view_notes", "bool", False, "View-only people may write notes", "Lets people with view-only access edit viewer notes and handover notes. Nothing else.", group="Notes"),
    ]),
    Section("capture", "Capture", "image", [
        _f("capture.hotkey", "str", "Ctrl+Shift+S", "Screenshot shortcut", "Works in every window of the app. Empty = no shortcut."),
        _f("capture.clipboard", "bool", True, "Copy each screenshot to the clipboard", "Ready to paste into a chat or an editor."),
        _f("capture.folder", "path", "", "Screenshots folder", "Empty = <data>/Screenshots. One folder per account inside it."),
        _f("capture.record_hotkey", "str", "Ctrl+Shift+R", "Record shortcut", "Starts and stops a recording of the window in front. Empty = no shortcut.", group="Recording"),
        _f("capture.sound", "bool", True, "Record sound", "What the PC is playing (the live or the replay as you hear it) goes into the recording.", group="Recording"),
        _f("capture.shape", "choice", "window", "Recording shape", "A fixed shape fits the window inside that frame.", choices=[("window", "As the window"), ("9x16", "9:16 vertical, 1080x1920 (TikTok, Reels, Shorts)"), ("1x1", "1:1 square, 1080x1080 (feed post)"), ("16x9", "16:9 wide, 1920x1080 (YouTube)")], group="Recording"),
        _f("capture.instant_seconds", "int", 30, "Save the last", "How much of a live the 'Save the last seconds' shortcut cuts out of the recording that is running.", 5, 300, 5, " s", group="Recording"),
        _f("capture.instant_hotkey", "str", "Ctrl+Shift+L", "Save the last seconds shortcut", "Empty = no shortcut.", group="Recording"),
        _f("capture.size", "choice", "9x16", "Card size", "The shape of share cards and animated cards.", choices=[("9x16", "9:16 vertical, 1080x1920 (TikTok, Reels, Shorts)"), ("1x1", "1:1 square, 1080x1080 (feed post)"), ("16x9", "16:9 wide, 1920x1080 (YouTube)")], group="Share cards"),
        _f("capture.safe_zone", "bool", False, "Show the TikTok safe-zone guide", "Marks where TikTok's own buttons and caption sit, in presentation mode and on card previews. Never in a saved file.", group="Share cards"),
        _f("capture.present_hotkey", "str", "Ctrl+Shift+P", "Presentation mode shortcut", "Empty = no shortcut. Esc always leaves presentation mode.", group="Presentation mode"),
        _f("capture.present_scale", "int", 125, "Text size in presentation mode", "Bigger text reads better on a phone. 100 % is the normal size.", 100, 200, 5, " %", group="Presentation mode"),
        _f("brand.stamp", "bool", True, "Stamp captures with the brand", "Adds a slim strip with the host's picture, handle and your credit under screenshots, panel pictures and recordings of that host.", per_account=True, group="Brand kit"),
        _f("brand.accent", "str", "#7C6CFF", "Brand colour", "A colour as #RRGGBB. Used on cards and the stamp.", per_account=True, group="Brand kit"),
        _f("brand.accent2", "str", "#22D3EE", "Second brand colour", "A colour as #RRGGBB.", per_account=True, group="Brand kit"),
        _f("brand.credit", "str", "", "Editor's credit", "For example: Edit by @yourname. Shown small on cards and the stamp.", per_account=True, group="Brand kit"),
        _f("brand.hashtags", "str", "#tiktoklive #live", "Hashtags for captions", "Added to every drafted caption.", per_account=True, group="Brand kit"),
    ]),
    Section("account", "TikTok account", "user", [
        _f("account.use_login", "bool", False, "Use my sign-in for checks", per_account=True),
        _f("account.pause_while_browsing", "bool", True, "Pause other checks while I browse"),
        _f("account.browse_pause_minutes", "int", 15, "Longest pause while browsing", "", 1, 240, 1, " min"),
    ]),
    Section("network", "Network", "globe", [
        _f("network.proxy", "str", "", "Proxy", "Empty = system route (including a VPN). e.g. http://127.0.0.1:8080 or socks5://127.0.0.1:1080", restart=True),
        _f("network.impersonate", "choice", "chrome", "Browser impersonation", choices=[("chrome", "Chrome"), ("edge", "Edge"), ("safari", "Safari"), ("firefox", "Firefox")]),
        _f("network.connectivity_check", "bool", True, "Pause checks while offline", "Probes tiktok.com; if blocked (VPN off), checks wait instead of failing."),
        _f("network.offline_retry", "int", 20, "Offline retry", "", 10, 3600, 10, " s"),
    ]),
    Section("storage", "Storage", "hard-drive", [
        _f("storage.data_root", "path", "", "Data folder", "Database, cache and logs. Empty = ~/Library/Application Support/TTHostKit/Data." if plat.IS_MAC
           else "Database, cache and logs. Empty = %LOCALAPPDATA%/TTHostKit/Data.", restart=True),
        _f("storage.downloads", "path", "", "Downloads folder", "Empty = <data>/Downloads", restart=True),
        _f("storage.recordings", "path", "", "Recordings folder", "Empty = <data>/Recordings", restart=True),
        _f("storage.chatlogs", "path", "", "Chat logs folder", "Empty = <data>/ChatLogs", restart=True),
        _f("storage.log_keep_days", "int", 14, "Keep logs for", "", 1, 365, 1, " days"),
        _f("storage.cache_keep_days", "int", 30, "Keep cache for", "", 1, 365, 1, " days"),
        _f("storage.activity_keep_days", "int", 365, "Keep activity for", "", 7, 3650, 7, " days"),
        _f("storage.auto_clean", "bool", False, "Clean up automatically", "", group="Automatic clean-up"),
        _f("storage.keep_recordings_days", "int", 0, "Keep recordings for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.max_recordings_gb", "int", 0, "Most space for recordings", "", 0, 10000, 5, " GB", group="Automatic clean-up"),
        _f("storage.keep_downloads_days", "int", 0, "Keep saved posts for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.keep_chatlogs_days", "int", 0, "Keep chat and gifts of lives for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.keep_clips_days", "int", 0, "Keep clips for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.keep_exports_days", "int", 0, "Keep exports for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.keep_captures_days", "int", 0, "Keep screenshots and app recordings for", "", 0, 3650, 1, " days", group="Automatic clean-up"),
        _f("storage.keep_history_days", "int", 0, "Keep follower history for", "", 0, 3650, 30, " days", group="Automatic clean-up"),
        _f("storage.keep_samples_days", "int", 0, "Keep post view samples for", "", 0, 3650, 30, " days", group="Automatic clean-up"),
        _f("storage.keep_gone_days", "int", 0, "Keep \"no longer listed\" followers for", "", 0, 3650, 30, " days", group="Automatic clean-up"),
        _f("storage.keep_viewers_days", "int", 0, "Keep remembered viewers for", "", 0, 3650, 30, " days", group="Automatic clean-up"),
    ]),
    Section("updates", "Updates", "refresh-cw", [
        _f("updates.app_check", "bool", True, "Check GitHub for app updates", "Looks at the latest release of tthostkit/tthostkit.", group="TT HostKit"),
        _f("updates.app_auto_install", "bool", False, "Install app updates automatically", "Off: you get a notification with an Install button. Never installs during a recording.", group="TT HostKit"),
        _f("updates.app_prerelease", "bool", False, "Include pre-releases", group="TT HostKit"),
        _f("updates.enabled", "bool", True, "Auto-update tools", group="Download tools"),
        _f("updates.interval_hours", "int", 24, "Check every", "Applies to app and tool checks.", 1, 720, 1, " h", group="Download tools"),
        _f("updates.yt_dlp", "bool", True, "Update yt-dlp", group="Download tools"),
        _f("updates.gallery_dl", "bool", True, "Update gallery-dl", group="Download tools"),
        _f("updates.tiktoklive", "choice", "minor", "Update TikTokLive", "Major versions change the event API this app reads.", choices=[("minor", "Within 7.x only"), ("latest", "Latest"), ("off", "Off")], group="Download tools"),
    ]),
]

# Plain-English help for every setting, written for people who are not technical.
HELP: dict[str, str] = {
    # General
    "general.language": "The language of the app. The English button beside it always switches back to English.",
    "general.theme": "Dark or light colours. 'Follow Windows' matches your Windows setting.",
    "general.sidebar": "Pinned keeps the menu open. Auto-hide shrinks it to icons and opens it when you point at it.",
    "general.sidebar_side": "Puts the menu on the left or right. 'Follow the language' puts it on the right for Arabic and Urdu, on the left otherwise.",
    "general.nav_bar": "Back and Forward at the top right. Alt+Left, Alt+Right and mouse side buttons work either way. The account switch always stays.",
    "general.start_with_windows": "Opens TT HostKit automatically when you sign in to Windows, so you never miss a live.",
    "general.start_minimized": "When it starts with Windows, it waits quietly in the tray instead of opening a window.",
    "general.close_to_tray": "On: X hides the window to the tray icon and keeps watching. Off: X closes the app completely.",
    "general.confirm_quit": "Asks 'Are you sure?' before quitting, so you don't stop watching by accident.",
    "general.log_level": "How much detail goes into the Logs page. Leave on Info unless you are reporting a problem.",
    "areas.browse": "Shows Browse in the menu. Turn off if you never look at TikTok inside the app; nothing is deleted.",
    "areas.analytics": "Shows Analytics in the menu. Turn off if you only record lives; nothing is deleted.",
    "areas.search": "Shows Search in the menu. Turn off if you never search chats and people; nothing is deleted.",
    "areas.activity": "Shows Activity in the menu. Turn off if you do not read the list of events; they are still kept.",
    "areas.recordings": "Shows Recordings in the menu. Turn off if you do not record lives; files already saved stay.",
    "areas.copilot": "Shows the Co-pilot buttons on Analytics and in the live viewer. Turn off if you never go live yourself; nothing is deleted.",
    # Monitoring
    "monitor.profile_interval": "How often to check each person's profile for new followers, name, bio and picture changes.",
    "monitor.posts_interval": "How often to look for new videos and photo posts.",
    "monitor.stories_interval": "How often to look for new stories. Stories vanish after 24 hours, so every 30 minutes is plenty.",
    "monitor.relations_interval": "How often to re-read follower and following lists. These are big, so once a day is sensible.",
    "monitor.live_interval": "How often to check whether someone has gone live. Shorter means faster alerts but more traffic.",
    "monitor.live_fast_near_usual": "Around the time of day an account usually goes live, checks run twice as often (never under 30 seconds).",
    "monitor.jitter_pct": "Adds a little randomness to each check time so the app behaves less like a robot.",
    "monitor.stagger": "Spreads out the first checks when the app starts, instead of checking everyone at once.",
    "monitor.max_concurrent": "How many checks may run at the same time. Lower is gentler on your connection.",
    "monitor.request_timeout": "How long to wait for TikTok to answer before giving up on that check.",
    "monitor.backoff_base": "After a failed check, wait this long before trying again. The wait doubles each time it fails.",
    "monitor.backoff_max": "The longest the app will wait between retries when something keeps failing.",
    "monitor.error_alert_after": "Tells you when an account has failed this many checks in a row.",
    "monitor.follower_milestone": "Alerts when followers pass a round number, e.g. every 1,000. Set 0 to turn it off.",
    "monitor.history_min_gap": "How often a point is saved to the follower chart when nothing changed. Changes are always saved.",
    # Live
    "live.auto_connect": "When someone goes live, quietly join the chat (no login) to log comments, gifts and guests.",
    "live.auto_open": "Opens the live viewer window automatically the moment someone goes live.",
    "live.auto_record": "Records every live to a video file on your PC automatically.",
    "live.viewer_muted": "The live viewer opens with the sound off. Click the speaker to unmute.",
    "live.viewer_volume": "Starting volume for the live viewer.",
    "live.quality": "Video quality for watching and recording. Lower uses less internet and disk space.",
    "live.save_chat": "Keeps a copy of each live's chat, gifts and guests so you can read it later.",
    "live.log_joins": "Also logs everyone who enters the live. Useful for spotting people, but makes logs much bigger.",
    "live.chat_buffer": "How many chat messages the viewer keeps on screen. Older ones scroll away.",
    "live.reconnect_attempts": "If the live connection drops while they are still live, try to reconnect this many times.",
    "live.end_grace": "After the connection drops, wait this long before deciding the live has really ended.",
    "live.keywords": "Words or names to listen for in live chats, separated by commas. You get an alert when one is said.",
    "live.keyword_cooldown": "After a keyword alert, stay quiet about the same word in the same live for this long.",
    "live.ffmpeg_path": "The free tool that records lives. Leave empty and the app finds it for you.",
    "live.record_container": "File type for recordings. MP4 plays everywhere. TS is the raw file and safest if the PC crashes.",
    "live.record_max_hours": "Stops a recording after this long, so a forgotten live does not fill your disk.",
    "posts.latest_count": "How many posts an account's Overview shows at first. More adds the same number again. Each account can have its own.",
    "live.record_keep": "Only the newest recordings of each account are kept; older ones go to the Recycle Bin. 0 keeps them all.",
    "live.shrink": "After a live ends, encodes the recording again so it takes less space. Uses the PC's processor for a while.",
    "live.shrink_quality": "For Custom. 18 is nearly as recorded, 40 is very small and soft. 26 to 32 suits most lives.",
    "live.shrink_side": "For Custom. Makes the picture itself smaller, which saves the most space.",
    "live.shrink_codec": "H.265 makes the smallest file. H.264 is bigger but plays on anything, including old phones and editors.",
    "live.min_free_gb": "Stops recording if your disk gets this close to full.",
    "live.disk_warn_gb": "Recording status warns when the recordings drive has less free space than this, before recording has to stop.",
    # Guests & audience
    "guests.detect": "Shows who joins the host on screen in multi-guest lives.",
    "guests.alert_every_guest": "Alert for every guest. Off: alert only when someone you watch joins as a guest.",
    "guests.resolve_names": "Puts names to guests by matching them with people seen in chat or in earlier lives.",
    "audience.spot": "Watches live chats for the people you care about and tells you when they show up.",
    "audience.spot_watched": "Also spots the accounts on your Accounts list when they appear in someone else's live.",
    "audience.extra_handles": "Other @usernames to look out for in lives, separated by commas. You don't need to watch them.",
    "audience.cooldown": "After spotting someone, wait this long before alerting about them in the same live again.",
    # Followers & following
    "relations.enabled": "Keeps a copy of who follows each account and who they follow, so you can search and see changes.",
    "relations.followers": "Include the list of people who follow them.",
    "relations.following": "Include the list of people they follow.",
    "relations.cap": "Stops reading a list after this many people. Huge lists take a long time and many requests.",
    "relations.page_delay": "Short pause between each page of a list, so TikTok is not hit too fast.",
    # Insights
    "insights.diamond_value": "Roughly what one gift diamond earns, used for the earnings estimate. Real payouts vary.",
    "insights.currency": "The money symbol shown next to earnings estimates.",
    "insights.clip_before": "How much video to keep before a highlight when you make a clip.",
    "insights.clip_after": "How much video to keep after a highlight when you make a clip.",
    "insights.clip_mode": "Instant is fast and keeps full quality but may start a second early. Frame-accurate is exact but slower.",
    "insights.subtitle_hold": "How long each chat message stays on screen in exported chat subtitles.",
    "insights.quiet_after": "A top supporter is flagged as 'gone quiet' after missing this many of your lives in a row.",
    "insights.attribution_window": "A new or lost follower is credited to the last live or post within this time before it.",
    "insights.reel_target": "Roughly how long the automatic highlight reel should be.",
    "insights.reel_captions": "Shows a short caption on each moment in the reel, such as 'Gift burst'.",
    "insights.reel_vertical": "Makes the reel tall (9:16) for TikTok, Reels and Shorts. Off keeps the recording's shape.",
    # Live co-pilot
    "copilot.goal_kind": "What the progress bar in the co-pilot window counts during a live.",
    "copilot.goal_target": "The number you want to reach in one live. 0 hides the goal bar.",
    "copilot.question_window": "How long an unanswered question stays on the co-pilot before it drops off.",
    "copilot.opacity": "How see-through the co-pilot window is, so you can keep it over other apps.",
    "copilot.font_size": "Size of the text in the co-pilot window.",
    "copilot.drop_share": "How big a fall in viewers or chat counts as a drop.",
    "copilot.drop_window": "The stretch of time the fall is measured over.",
    "copilot.drop_measures": "Whether to watch the viewer count, the chat rate, or both.",
    "copilot.entry_sound": "A sound when a top supporter arrives, played on this PC.",
    "battle.rate_window": "The scoring rates under the battle bar are averaged over this long.",
    "copilot.spam_repeats": "How many times the same message must appear before it is hidden.",
    "copilot.spam_window": "The repeats must happen within this long.",
    "postlive.moments": "How many of the live's best moments the digest lists.",
    "postlive.drops": "How many of the biggest falls in viewers the digest lists.",
    "postlive.supporters": "The digest names anyone new among this many top gifters.",
    "companion.enabled": "Serves a phone-sized TT HostKit to phones you pair by scanning a code. Only on your own Wi-Fi; off by default.",
    "companion.control": "On: a paired phone can pause, check, record and add accounts. Off: it can only look. It can never delete.",
    "companion.port": "The port the phone app is served on. Windows may ask once to allow it on private networks: say yes.",
    "companion.token": "The secret inside the pairing code. Anyone on your Wi-Fi who has it can open the phone app, so keep it private.",
    "companion.notes": "On: notes about viewers show in the phone app to everyone paired. Off: they are only on this PC.",
    "companion.view_notes": "On: view-only people can also write viewer notes and handover notes. They still cannot change anything else.",
    "overlay.rows": "How many gifters the leaderboard overlay shows.",
    "overlay.gifts": "How many of the latest gifts the recent-gifts overlay shows.",
    "schedule.remind_minutes": "An alert this long before a slot in your weekly plan (co-pilot → Before you go live). 0 = no reminders.",
    "voice.enabled": "While the co-pilot is open for a live, the PC says the events chosen below. Nothing is sent to the live itself.",
    "voice.muted": "Silences speech and sounds without changing your choices. The speaker button on the co-pilot does the same.",
    "voice.gift": "What happens when a gift at or above the size below arrives: its sender and name are said, or a short sound plays.",
    "voice.gift_min": "Smaller gifts stay silent, so a stream of roses does not talk over you.",
    "voice.supporter": "When someone from your chosen segments (Supporter arrives, above) joins: 'Maya is here', or a short sound.",
    "voice.follower": "When someone follows during the live. Off by default: in a busy live it is a lot of talking.",
    "voice.question": "When a comment ends in a question mark, it is read out. Off by default.",
    "voice.volume": "How loud the voice is. Sounds use your system's volume.",
    "voice.speed": "0 is the voice's normal speed. Lower is slower, higher is faster.",
    "voice.name": "The name of an installed voice. Empty = your system's default. Choose from a list in the co-pilot's Voice alerts.",
    "voice.gap": "Silence left after each spoken line, so alerts never run together.",
    "voice.queue": "When more lines than this are waiting, the oldest is dropped, so a gift storm never talks for minutes.",
    "copilot.auto_open": "Opens the co-pilot automatically when the account below goes live.",
    "copilot.my_handle": "Your own @username. The co-pilot treats this account as the host.",
    # Weekly digest
    "digest.enabled": "Once a week, makes a one-page summary of growth, best live, top supporters and best time.",
    "digest.weekday": "Which day the weekly digest is made.",
    "digest.time": "What time of day the weekly digest is made.",
    "digest.ntfy": "Also sends the headline numbers to your phone, if phone alerts are on.",
    "digest.open": "Opens the digest page in your browser as soon as it is made.",
    # Posts & stories
    "posts.enabled": "Watch for new videos and photo posts.",
    "posts.auto_download": "Saves every new post to your PC as soon as it appears.",
    "posts.download_baseline": "Also saves the posts that were already there when you added the account.",
    "stories.enabled": "Watch for new stories.",
    "stories.auto_download": "Saves stories to your PC before they disappear after 24 hours.",
    "posts.list_limit": "How many of the newest posts to look at on each check. 30 is plenty unless someone posts a lot.",
    "posts.format": "Advanced: which video quality the downloader picks. Leave as it is unless you know you need to change it.",
    "posts.gallery_fallback": "Uses a second download tool for photo slideshows when the first one can't.",
    "posts.download_timeout": "Gives up on a single download if it takes longer than this.",
    "posts.folder_pattern": "How downloads are sorted into folders, e.g. one folder per account.",
    "posts.track_performance": "Records each recent post's views and likes over time, so you can see how fast it grew.",
    "posts.sample_interval": "How often views and likes are noted. They are read during the normal posts check.",
    "posts.sample_days": "Posts older than this are no longer sampled.",
    "analytics.post_usual_min": "A post is called above or below your usual only when at least this many other posts have a reading at the same age.",
    "analytics.post_slot_min": "A day or an hour is only named the best time to post when it has at least this many posts.",
    "analytics.takeoff_multiple": "A recent post is taking off when its views reach this many times the account's usual at the same age. Lower alerts more often.",
    # Notifications
    "notify.toast_enabled": "Shows pop-up notifications on this PC.",
    "notify.enabled": "Off: no pop-ups and no phone alerts. Each account can be switched off on its own; its activity is still recorded.",
    "notify.toast_sound": "Plays a sound with each pop-up.",
    "notify.sound": "The sound an alert plays. Each account can have its own, so you know who it is without looking.",
    "notify.sound_file": "A .wav file to play when 'My own sound file' is chosen. Each account can have its own.",
    "notify.ntfy_enabled": "Sends alerts to your phone with the free ntfy app. Scan the QR code above to set it up.",
    "notify.ntfy_server": "The ntfy service to use. Leave as ntfy.sh unless you run your own.",
    "notify.ntfy_topic": "Your private channel name for phone alerts. Anyone who knows it can read them, so keep it secret.",
    "notify.ntfy_token": "Only needed if you run your own password-protected ntfy server.",
    "notify.ntfy_attach_images": "Adds the profile picture or video cover to phone alerts.",
    "notify.discord_enabled": "Sends the alerts ticked under Events to a Discord channel. Everyone in that channel can read them.",
    "notify.discord_webhook": "Paste the webhook link from the channel's settings (Integrations, Webhooks). Keep it private: it lets anyone post there.",
    "notify.telegram_enabled": "Sends the alerts ticked under Events to a Telegram chat through your own bot. Everyone in that chat can read them.",
    "notify.telegram_token": "The token BotFather gave you for your bot. Keep it private: it lets anyone send as the bot.",
    "notify.telegram_chat": "The number of the chat or group the bot posts in (a group's starts with -), or a public @channelname.",
    "notify.dnd": "Silences every alert. Everything is still recorded in Activity.",
    "notify.quiet_enabled": "Turns on quiet hours, for example overnight.",
    "notify.quiet_start": "When quiet hours begin.",
    "notify.quiet_end": "When quiet hours end.",
    "notify.quiet_mode": "What happens during quiet hours: alerts arrive silently, are held back, or only lives get through.",
    "notify.mute_minutes": "How long the Mute button on a pop-up silences alerts.",
    # TikTok account
    "account.pause_while_browsing": "Live checks and recordings go on. Other checks wait while Browse is open, up to the longest pause after your last page.",
    "account.browse_pause_minutes": "How long other checks wait after the last page you opened in Browse. Then they go on, even if Browse stays open.",
    "account.use_login": "Lets checks and downloads see what your account can see. Off is safest: TikTok may limit accounts used by tools.",
    # Network
    "network.proxy": "Leave empty if your VPN covers the whole PC. Only fill this in if you use a proxy app.",
    "network.impersonate": "Which browser the app pretends to be when it talks to TikTok. Chrome works best.",
    "network.connectivity_check": "If TikTok can't be reached (for example the VPN is off), pause checks instead of piling up errors.",
    "network.offline_retry": "While offline, how often to test whether TikTok is reachable again.",
    # Storage
    "storage.data_root": "Main folder for the app's data. Leave empty for the standard Windows location.",
    "storage.downloads": "Where saved posts and stories go. Leave empty to keep them in the data folder.",
    "storage.recordings": "Where recorded lives go. Choose a big drive if you record a lot.",
    "storage.chatlogs": "Where saved live chats go.",
    "storage.log_keep_days": "Old log files are deleted after this many days.",
    "storage.cache_keep_days": "Temporary files (pictures, previews) are cleared after this many days.",
    "storage.activity_keep_days": "Entries in Activity older than this are removed.",
    "storage.auto_clean": "Applies the rules below by itself a few times a day. Off: nothing below is removed until you clean up by hand.",
    "storage.keep_recordings_days": "Recordings older than this go to the Recycle Bin. 0 keeps them for ever.",
    "storage.max_recordings_gb": "When recordings take more space than this, the oldest go first. 0 means no limit.",
    "storage.keep_downloads_days": "Saved posts and stories older than this go to the Recycle Bin. 0 keeps them for ever.",
    "storage.keep_chatlogs_days": "Older lives lose their chat and gifts, so they leave Replay, Search and Insights. 0 keeps them for ever.",
    "storage.keep_clips_days": "Clips and highlight reels older than this go to the Recycle Bin. 0 keeps them for ever.",
    "storage.keep_exports_days": "Exported files older than this go to the Recycle Bin. 0 keeps them for ever.",
    "storage.keep_captures_days": "Screenshots, app recordings and cards older than this go to the Recycle Bin. 0 keeps them for ever.",
    "storage.keep_history_days": "Follower chart points older than this are removed. 0 keeps the whole history.",
    "storage.keep_samples_days": "Post view readings older than this are removed. 0 keeps them all.",
    "storage.keep_gone_days": "People who left a follower list are forgotten after this long. 0 keeps them for ever.",
    "storage.keep_viewers_days": "Viewers not seen in a live for this long are forgotten. 0 keeps them for ever.",
    # Updates
    "updates.app_check": "Checks for a newer version of TT HostKit once a day.",
    "updates.app_auto_install": "Installs new versions by itself. Off: you are asked first. It never updates mid-recording.",
    "updates.app_prerelease": "Also offers test versions before they are finished. Leave off for stability.",
    "updates.enabled": "Keeps the download tools current. TikTok changes often, so this keeps things working.",
    "updates.interval_hours": "How often to check for updates.",
    "updates.yt_dlp": "Keep the video downloader up to date.",
    "updates.gallery_dl": "Keep the photo downloader up to date.",
    "updates.tiktoklive": "Keep the live-chat tool up to date. 'Within 7.x' avoids big changes that could break features.",
}

EVENT_HELP: dict[str, str] = {
    "live_start": "Someone you watch starts a live.",
    "live_end": "Their live finishes.",
    "new_post": "They post a new video or photo.",
    "post_takeoff": "A recent post is getting several times the views that account's posts usually have at the same age. Once per post.",
    "new_story": "They add a new story.",
    "guest_join": "Someone joins a watched person's live on screen.",
    "guest_watched": "Someone you watch appears as a guest in another person's live.",
    "audience_spotted": "Someone you look out for is seen in a live's chat or top viewers.",
    "chat_keyword": "One of your keywords is said in a live chat.",
    "profile_nickname": "They change their display name.",
    "profile_bio": "They change their bio.",
    "profile_avatar": "They change their profile picture.",
    "followers_milestone": "Their followers pass a round number.",
    "recording_done": "A recording has been saved.",
    "download_done": "A post has been saved to your PC.",
    "error": "An account keeps failing to load, for example the VPN dropped or the account was removed.",
    "app_update": "A new version of TT HostKit is ready.",
    "digest": "Your weekly summary has been made.",
    "record_live": "A live beat every one before it for diamonds or for viewers at once.",
    "gifter_back": "One of your top gifters gave again after missing three or more lives.",
    "low_live": "A live brought far fewer diamonds than your usual.",
    "report": "Last month's one-page report has been made.",
    "postlive": "The digest of the live that just ended has been made.",
    "missed_live": "A live you record was not recorded, or only part of it was. The alert says why.",
    "live_reminder": "A slot in your weekly plan (Before you go live) starts soon.",
}

for _s in SCHEMA:
    for _fld in _s.fields:
        if _fld.key in HELP:
            _fld.help = HELP[_fld.key]
        elif _fld.key.startswith("notify.ev."):
            _fld.help = EVENT_HELP.get(_fld.key.split(".")[2], "")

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
            import math
            if not math.isfinite(float(value)):  # Infinity or NaN in the settings file
                return f.default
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
    except (TypeError, ValueError, OverflowError):
        return f.default


# -- How the Settings page lays the settings out. Nothing here changes what a setting is or does. ----------------
# The settings most people need. In each section these show first and the rest sit under "Advanced";
# the "Essentials" entry at the top of the section list shows all of them on one page.
ESSENTIAL: frozenset[str] = frozenset({
    "general.language", "general.theme", "general.start_with_windows", "general.close_to_tray",
    "live.auto_record", "live.quality", "live.shrink",
    "posts.auto_download", "stories.auto_download",
    "notify.enabled", "notify.ntfy_enabled", "notify.quiet_enabled", "notify.quiet_start", "notify.quiet_end",
    "notify.ev.live_start.toast", "notify.ev.new_post.toast",
    "companion.enabled",
    "storage.data_root", "storage.recordings", "storage.downloads",
    "storage.auto_clean", "storage.keep_recordings_days", "storage.max_recordings_gb",
    "updates.app_check", "updates.app_auto_install",
})

# "Show these areas": one switch per part of the menu that can be hidden. Settings and About can never be hidden,
# so they have no switch. Always in view on the page, never under Advanced.
AREA_KEYS: tuple[str, ...] = ("areas.browse", "areas.analytics", "areas.search", "areas.activity",
                              "areas.recordings", "areas.copilot")

# Keys shown before everything else in their section, whatever line they were added on.
PINNED_FIRST: tuple[str, ...] = ("general.language",)

# One line saying what a section is for, shown at the top of a section that has nothing in view but "Advanced".
SECTION_SUMMARY: dict[str, str] = {
    "general": "How the app looks and starts, and which parts of the menu are shown.",
    "monitor": "How often each account is checked, and how the app paces itself. The usual values suit most people.",
    "live": "What happens when someone goes live: joining the chat, the viewer, and recording.",
    "guests": "Guests in a live, and looking out for people in a live's audience.",
    "relations": "Keeping a copy of follower and following lists.",
    "insights": "The value of a diamond, clips and the highlight reel.",
    "goals": "Monthly goals, reports, take-home money, the forecast and how Analytics judges things.",
    "livehelp": "Help while you are live: drop warnings, supporters arriving, battles, spam, overlays and the digest after a live.",
    "copilot": "The small window that sits beside your live: its goal, its size and when it opens.",
    "digest": "The one-page summary made once a week.",
    "posts": "Watching and saving posts and stories.",
    "notify": "Which alerts you get, where they go, and when they stay quiet.",
    "phone": "TT HostKit in your phone's browser, on your own network.",
    "capture": "Screenshots, recordings of the app, share cards, presentation mode and your brand kit.",
    "account": "Using your own TikTok sign-in. Optional: everything works without it.",
    "network": "Proxy and connection options. Leave these alone unless something cannot connect.",
    "storage": "Where files are kept, and what is cleaned up by itself.",
    "updates": "Updates of TT HostKit and of the download tools it uses.",
}


# What each switch of an event's row is for. The label of such a setting is "<event>: <this>".
_EVENT_PART = {"toast": N_("toast"), "ntfy": "ntfy", "discord": "Discord", "telegram": "Telegram", "priority": N_("ntfy priority")}


def shown_label(f: Field) -> str:
    """A setting's name in the language in use. The schema itself stays English data."""
    if f.key.startswith("notify.ev."):
        kind, _, part = f.key[len("notify.ev."):].rpartition(".")
        event = dict(EVENT_KINDS).get(kind)
        if event and part in _EVENT_PART:
            # i18n: the name of one alert switch, as in "Account went live: toast"
            return tr("{event}: {what}", event=tr(event), what=tr(_EVENT_PART[part]))
    return tr(f.label)


def always_shown(key: str) -> bool:
    """Whether the Settings page shows this setting without opening "Advanced"."""
    return key in ESSENTIAL or key in AREA_KEYS
