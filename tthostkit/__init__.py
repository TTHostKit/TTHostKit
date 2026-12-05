"""TT HostKit - the live host's toolkit: a Windows tray app that watches public TikTok accounts.

Until version 2.0.0 the app was called TikTok Watch, and until 2.0.1 this package was called
tiktokwatch. The database and log files had that name up to 2.1; paths.adopt_names renames them at the first start."""

__version__ = "2.3.1"
APP_NAME = "TT HostKit"
APP_ID = "TTHostKit"
AUMID = "Local.TTHostKit.App"
OLD_APP_ID = "TikTokWatch"  # the name before 2.0.0, for moving what an earlier version left behind
WEBSITE = "https://tthostkit.github.io/"          # help, downloads and what the app does
DISCLAIMER = "Not affiliated with, endorsed by or sponsored by TikTok."
AUTHOR = "KIT"
AUTHOR_HANDLE = "kit.surii"
BYLINE = f"by {AUTHOR} (@{AUTHOR_HANDLE})"
