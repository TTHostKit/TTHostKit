<div align="center">

<img src="assets/app.png" width="96" alt="TikTok Watch icon">

# TikTok Watch

### by KIT ([@kit.surii](https://www.tiktok.com/@kit.surii))

**Watch public TikTok accounts from your Windows tray: lives, new posts, guests, profile changes. No login needed.**

[![Release](https://img.shields.io/github/v/release/tthostkit/tthostkit?label=release)](https://github.com/tthostkit/tthostkit/releases/latest)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[Install](#install) · [Features](#features) · [Help](docs/README.md) · [Troubleshooting](docs/troubleshooting.md) · [Releases](https://github.com/tthostkit/tthostkit/releases)

<img src="docs/images/dark_dashboard.png" width="900" alt="Dashboard">

</div>

## Install

Open **PowerShell** and paste:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

That's it. The installer sets up Python and ffmpeg if they are missing, adds **Desktop** and **Start Menu** shortcuts, starts with Windows, and opens the app. The app then updates itself from this repository's releases. See [Getting started](docs/getting-started.md) for details and options.

> TikTok is blocked in some countries, India among them. Connect a VPN for the whole PC, or set a proxy in Settings → Network.

## Features

| | |
|---|---|
| **Live alerts** | Know the moment someone goes live, on Windows (toast with **Watch / Record** buttons) and on your phone (ntfy, set up with a QR code). |
| **In-app live viewer** | Video plus Chat (names and stickers), Gifts, Top viewers, **Guests** and Stats. |
| **Auto-record** | ffmpeg records to a crash-safe `.ts`, remuxed to MP4 afterwards. |
| **Browse** | A real TikTok browser (Chromium) inside the app, with your accounts one click away. |
| **Stories** | Each account's current story is saved before it expires, with an alert. No login. |
| **Insights for hosts** | A report for every live: viewers, comments, diamonds with an earnings estimate, top gifters, supporters across lives, and a heatmap of your best hours. |
| **Tools for editors** | Automatic highlights (chat spikes, gift bursts), your own Ctrl+M markers, one-click clips from the recording, and exports: chapters, marker CSV, DaVinci Resolve EDL, chat as .srt subtitles. |
| **Followers & following** | Both lists are read in the background and kept on your PC (cap is a setting, default 20,000), searchable, with a view of who is no longer listed. |
| **New posts** | Old posts are recorded silently on the first check; each new post then alerts and is downloaded with its thumbnail and metadata. |
| **Profile tracking** | Follower history charts, plus alerts for name, bio and avatar changes and follower milestones. |
| **Guests & audience** | See who is on screen with a host. Get an alert when someone you watch shows up as a guest or in the chat of another live. |
| **Activity & Library** | A searchable timeline of everything. Each account keeps its own library of posts, stories, recordings and chat logs. |
| **Configurable** | Every timer, notification and folder lives in Settings, with per-account overrides, quiet hours and Do not disturb. |
| **Self-updating** | The app updates from GitHub releases with automatic rollback, and keeps yt-dlp, gallery-dl and TikTokLive current. |
| **Polished** | Dark and light themes, a state-aware tray icon, single instance, close-to-tray, and pages built on demand. |

<table>
<tr>
<td><img src="docs/images/dark_accounts.png" alt="Accounts"></td>
<td><img src="docs/images/light_accounts_posts.png" alt="Account library"></td>
</tr>
<tr>
<td><img src="docs/images/dark_activity.png" alt="Activity"></td>
<td><img src="docs/images/dark_settings_notifications.png" alt="Notifications settings"></td>
</tr>
</table>

<sub>Screenshots use fictional demo data.</sub>

## Help

1. [Getting started](docs/getting-started.md)
2. [User guide](docs/user-guide.md)
3. [Settings reference](docs/settings.md)
4. [Updating](docs/updating.md)
5. [Troubleshooting](docs/troubleshooting.md)
6. [FAQ](docs/faq.md)

## Limitations

1. **Public accounts only.** Nothing requires a login, and private accounts give profile stats only.
2. **Polling, not push.** Alerts can lag by up to one check interval; a very short live can be missed.
3. **TikTok changes its site.** When it does, checks fail until the download tools catch up. Auto-update shortens that window.
4. **Guests are identified by user ID.** Names appear once a guest chats, likes or ranks, or was seen in an earlier live.
5. **Audience spotting sees active viewers only.** Silent viewers are invisible to anyone outside TikTok.
6. **Very frequent checks can get you throttled.** Backoff slows down automatically after errors.
7. **Following lists can be private.** When an account hides its following list, TikTok does not give it out; followers lists are read newest first and a big one takes many minutes.
8. **Insights cover only the time the app was connected.** Earnings are an estimate from a diamond value you set; TikTok's real payout differs. Clips need a recording of that live.
9. **Instant clips cut on keyframes**, so they can start a second or two early. Choose frame-accurate export when that matters.

## Development

```powershell
git clone https://github.com/tthostkit/tthostkit.git; cd TikTokWatch
.\install.ps1 -NoLaunch
.\run.ps1 -Console          # run with the log in the console
.\run.ps1 -Tests            # unit tests
.\run.ps1 -E2E <handle>     # live end-to-end check against a public account
```

| Part | Where |
|---|---|
| Monitoring engine (asyncio on a worker thread, Qt signals to the UI) | `tiktokwatch/engine.py` |
| Profile parsing | `tiktok.py` (curl_cffi browser impersonation) |
| Posts | yt-dlp, with gallery-dl as fallback |
| Lives | `live.py` (TikTokLive 7.x) |
| Data | SQLite in WAL mode |
| Settings | Generated from `settings_schema.py` |
| Self-update | `updater.py` |
| Help settings page | Regenerated with `scripts/gen_settings_doc.py` |

## License

[MIT](LICENSE) © 2026 KIT ([@kit.surii](https://www.tiktok.com/@kit.surii))

## Disclaimer

TikTok Watch is an independent project and is not affiliated with TikTok or ByteDance. Use it only for accounts you have a legitimate reason to follow. Respect creators' rights and privacy. Downloaded content belongs to its creators.
