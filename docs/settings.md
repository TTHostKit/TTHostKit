# Settings reference

Every setting lives on the **Settings** page and saves as you change it. This page is generated from `tiktokwatch/settings_schema.py`.

**Per-account** settings can be overridden for one account under **Accounts → Overrides**. **Restart** means the change applies after restarting the app.

## General

| Setting | Default | Notes |
|---|---|---|
| Theme | Dark |  |
| Sidebar | Pinned open | Auto-hide shows an icon rail that opens when you hover it. |
| Start with Windows | On | Adds TikTok Watch to your sign-in programs (HKCU Run key). |
| Start minimised to tray | On |  |
| Close button hides to tray | On | Quit from the tray menu. |
| Ask before quitting | Off |  |
| Log level | Info |  |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | Followers, nickname, bio, avatar. _(per-account)_ |
| Posts check interval | 1200 s | _(per-account)_ |
| Stories check interval | 1800 s | Stories last 24 hours, so anything under a few hours catches them all. _(per-account)_ |
| Follower / following list interval | 86400 s | How often the cached lists are refreshed. _(per-account)_ |
| Live check interval | 120 s | How often each account is checked for a live stream. _(per-account)_ |
| Jitter | 20 % | Random spread added to every interval so checks do not line up. |
| Stagger between accounts | 8 s | Delay between first checks of each account at start-up. |
| Concurrent requests | 3 |  |
| Request timeout | 30 s |  |
| Backoff base | 60 s | First retry delay after a failure; doubles each failure. |
| Backoff ceiling | 3600 s |  |
| Alert after consecutive failures | 5 |  |
| Follower milestone step | 1000 | Alert each time followers cross a multiple of this. 0 = off. _(per-account)_ |
| Minimum gap between history points | 600 s | Follower history keeps one point per gap unless the count changed. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | Joins the room's event stream (no login) to log chat, gifts and guests. _(per-account)_ |
| Auto-open live viewer | Off | Opens the in-app viewer when an account goes live. _(per-account)_ |
| Auto-record lives | Off | Records the stream with ffmpeg. _(per-account)_ |
| Viewer starts muted | On |  |
| Viewer volume | 60 % |  |
| Stream quality | Best available |  |
| Save chat logs | On | Writes comments, gifts and joins to ChatLogs as JSON lines. _(per-account)_ |
| Log viewer joins | Off | Join events are noisy; enable for full audience logs. |
| Chat lines kept in viewer | 2000 |  |
| Reconnect attempts | 5 | If the event stream drops while still live. |
| End-of-live grace | 90 s | Wait this long after a drop before declaring the live ended. |
| Chat keywords to alert on | auto | Comma-separated words or phrases. You get an alert when one is said in a connected live chat. _(per-account)_ |
| Keyword alert cooldown | 120 s | Per keyword and room. |
| ffmpeg | auto | Empty = find automatically (PATH, winget, Chocolatey). |
| Recording format | MP4 (remux after) | Recorded as .ts (crash-safe), then remuxed if mp4/mkv. |
| Maximum recording length | 6.0 h |  |
| Stop recording below free space | 5.0 GB |  |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Reads the multi-guest layout of connected rooms. _(per-account)_ |
| Alert on every guest | Off | Off: only alert when a watched account joins as a guest. |
| Resolve guest names | On | Looks up guest IDs against users seen in the room and known accounts. |
| Audience spotting | On | Watches chat, gifts, likes and top viewers of connected rooms for the people listed below and your watched accounts. |
| Spot watched accounts in audiences | On |  |
| Extra people to spot | auto | Comma-separated @handles that you do not monitor but want to spot in audiences. |
| Spot alert cooldown per person/room | 1800 s |  |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | Read in the background and kept on this PC, so you can search them and see who joined or left. _(per-account)_ |
| Cache followers | On | _(per-account)_ |
| Cache following | On | _(per-account)_ |
| Most people kept per list | 20000 | Reading stops here. Big lists take many requests; a lower cap is gentler on TikTok's limits. _(per-account)_ |
| Pause between pages | 1.5 s |  |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Used for the earnings estimate. TikTok's real payout varies by region and programme. |
| Currency symbol | $ |  |
| Clip lead-in | 15 s | Seconds kept before a highlight. |
| Clip lead-out | 20 s | Seconds kept after a highlight. |
| Clip export | Instant, lossless | Instant copy cuts on the nearest keyframe (can start a second or two early). |
| Chat subtitle display time | 4.0 s |  |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | _(per-account)_ |
| Auto-download new posts | On | _(per-account)_ |
| Download existing posts at first check | Off | First check is a silent baseline; enable to also archive what is already there. _(per-account)_ |
| Track stories | On | Checks each account's current story (public, no login). _(per-account)_ |
| Auto-download stories | On | Saved to a Stories sub-folder before they expire. _(per-account)_ |
| Posts examined per check | 30 |  |
| yt-dlp format | bv*+ba/b | Passed to yt-dlp -f. |
| gallery-dl fallback for photo posts | On |  |
| Download timeout | 600 s |  |
| Download sub-folder | {handle} | Placeholders: {handle} {year} {month}. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Windows toasts | On |  |
| Toast sound | On |  |
| ntfy push to phone | Off | Subscribe with the QR code on this page. |
| ntfy server | https://ntfy.sh |  |
| ntfy topic | auto | Random, generated on first run. Anyone who knows it can read your alerts. |
| ntfy access token | auto | Only for a protected self-hosted server. |
| Attach cover/avatar images | On |  |
| Do not disturb | Off | Suppresses every notification; events still go to Activity. |
| Quiet hours | Off |  |
| Quiet from | 23:00 |  |
| Quiet until | 07:30 |  |
| During quiet hours | Deliver silently |  |
| Toast 'Mute' button duration | 60 min |  |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TikTok Watch update available | On | Off | 2 |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Empty = system route (NordVPN). e.g. http://127.0.0.1:8080 or socks5://127.0.0.1:1080 _(restart)_ |
| Browser impersonation | Chrome |  |
| Pause checks while offline | On | Probes tiktok.com; if blocked (VPN off), checks wait instead of failing. |
| Offline retry | 60 s |  |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Database, cache and logs. Empty = %LOCALAPPDATA%/TikTokWatch/Data. _(restart)_ |
| Downloads folder | auto | Empty = <data>/Downloads _(restart)_ |
| Recordings folder | auto | Empty = <data>/Recordings _(restart)_ |
| Chat logs folder | auto | Empty = <data>/ChatLogs _(restart)_ |
| Keep logs for | 14 days |  |
| Keep cache for | 30 days |  |
| Keep activity for | 365 days |  |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | Looks at the latest release of tthostkit/tthostkit. |
| Install app updates automatically | Off | Off: you get a notification with an Install button. Never installs during a recording. |
| Include pre-releases | Off |  |
| Auto-update tools | On |  |
| Check every | 24 h | Applies to app and tool checks. |
| Update yt-dlp | On |  |
| Update gallery-dl | On |  |
| Update TikTokLive | Within 7.x only | Major versions change the event API this app reads. |
