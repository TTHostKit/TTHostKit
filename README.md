<div align="center">

<img src="docs/promo/tiktokwatch_banner.png" alt="TikTok Watch by KIT: never miss a live again" width="100%">

# TikTok Watch

### by KIT ([@kit.surii](https://www.tiktok.com/@kit.surii))

**Never miss a live again. Your lives, gifts and fans in one free Windows app.**

[![Release](https://img.shields.io/github/v/release/tthostkit/tthostkit?label=download&color=7C6CFF)](https://github.com/tthostkit/tthostkit/releases/latest)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6)
![Free](https://img.shields.io/badge/price-free-2BD48A)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

[Install](#install-in-one-line) · [What it does](#what-it-does) · [For hosts](#for-hosts-and-editors) · [Help](docs/README.md) · [Share it](#share-it)

</div>

## Install in one line

Open **PowerShell** and paste:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

That's it. The installer sets up everything it needs, adds **Desktop** and **Start Menu** shortcuts, and opens the app. After that the app updates itself.

No TikTok login is needed. Signing in is optional and happens on TikTok's own page; the app never sees your password.

> TikTok is blocked in some countries. If it is blocked where you are, connect a VPN for the whole PC first.

## What it does

| | |
|---|---|
| 🔴 **Live alerts** | Know the moment someone goes live, on your PC and on your phone. |
| 🎥 **Watch and record** | Watch inside the app with chat, gifts, top viewers and guests. Record lives automatically. |
| 📥 **Never lose a post** | New videos, photos and stories are saved before they disappear. Right-click anything to save a copy. |
| 👀 **Know your people** | See who shows up, who gifts, who joins on screen, and who you look out for in other lives. |
| 📈 **Track growth** | Follower charts, name, bio and picture changes, follower and following lists with CSV export. |
| 🌐 **TikTok inside the app** | A built-in TikTok browser with your accounts one click away. |

<div align="center">
<img src="docs/images/dark_dashboard.png" width="92%" alt="Dashboard">
</div>

## For hosts and editors

Watch your own account and the app turns every live into answers.

| | |
|---|---|
| 💎 **Gift analysis** | Who gives, what they give, when gifts arrive, how much depends on a few people, new versus returning gifters. |
| ❤️ **Supporter view** | One page per fan: every gift and comment, lives attended, whether they follow, plus your private notes. A **Gone quiet** list flags top supporters who stopped coming. |
| 🧲 **What brought followers** | Which live or post was followed by new followers, and which by losses. |
| 🎬 **Highlight reel** | One button cuts a broadcast's best moments into a vertical video, ready to post. |
| 📊 **Post performance** | How fast each post grew in its first day and week. |
| 🤝 **Guest finder** | What happened to viewers, chat and gifts while each guest was on screen. |
| 🧭 **Live co-pilot** | A small always-on-top window during your live: unanswered questions, supporters who just came back, first-time chatters and your goal. |
| 🗓️ **Weekly digest** | A one-page summary every week: growth, best live, top supporters, best time to go live, what to repeat. |

<table>
<tr>
<td><img src="docs/images/dark_insights_gifts.png" alt="Gift analysis"></td>
<td><img src="docs/images/dark_insights_supporters.png" alt="Supporters and gone quiet"></td>
</tr>
<tr>
<td><img src="docs/images/dark_insights_posts.png" alt="Post performance"></td>
<td><img src="docs/images/dark_insights_guests.png" alt="Guest finder"></td>
</tr>
<tr>
<td><img src="docs/images/dark_accounts.png" alt="Accounts"></td>
<td><img src="docs/images/light_accounts_posts.png" alt="Saved posts and stories"></td>
</tr>
</table>

<div align="center">
<img src="docs/images/copilot.png" width="300" alt="Live co-pilot">
<img src="docs/images/dark_supporter.png" width="520" alt="Supporter view">
</div>

<sub>Screenshots use made-up demo people.</sub>

## Made to be easy

1. **Plain-English settings.** Every option says what it does in one line.
2. **Light and dark themes**, a tray icon that shows what is happening, and a sidebar you can pin or auto-hide.
3. **Quiet when you want it.** Quiet hours, Do not disturb, and per-person alert choices.
4. **Yours.** Everything is saved on your PC. No account, no cloud, no tracking.

## Share it

Like it? Post about it. Here is a ready-made vertical image for TikTok:

<div align="center">
<a href="docs/promo/tiktokwatch_promo_vertical.png"><img src="docs/promo/tiktokwatch_promo_vertical.png" width="300" alt="Promo image for TikTok"></a>
</div>

Download it: [tiktokwatch_promo_vertical.png](docs/promo/tiktokwatch_promo_vertical.png) (1080×1920). Tag **@kit.surii**.

## Help

1. [Getting started](docs/getting-started.md)
2. [User guide](docs/user-guide.md)
3. [Settings reference](docs/settings.md)
4. [Updating](docs/updating.md)
5. [Troubleshooting](docs/troubleshooting.md)
6. [FAQ](docs/faq.md)

## Good to know

1. **Public accounts only.** Private accounts show profile numbers only.
2. **Checks run on a timer**, so an alert can arrive a minute or two after something happens.
3. **TikTok changes its site from time to time.** The app keeps its tools up to date to cope, but a change can break a feature for a few days.
4. **Guests are named once they chat, like or rank**, or if they were seen in an earlier live.
5. **Follower changes are known to within a day** by default, because the follower list is re-read on a schedule.
6. **A highlight reel needs a recording** of that live.

## For developers

```powershell
git clone https://github.com/tthostkit/tthostkit.git; cd TikTokWatch
.\install.ps1 -NoLaunch
.\run.ps1 -Console          # run with the log in the console
.\run.ps1 -Tests            # unit tests
```

| Part | Where |
|---|---|
| Monitoring engine (asyncio on a worker thread, Qt signals to the UI) | `tiktokwatch/engine.py` |
| Host and editor analytics (pure, unit tested) | `tiktokwatch/hostkit.py`, `tiktokwatch/insights.py` |
| Settings, generated from one schema | `tiktokwatch/settings_schema.py` |
| Self-update from GitHub releases | `tiktokwatch/updater.py` |
| Demo data and screenshots | `scripts/demo_seed.py`, `scripts/make_promo.py` |

## License

[MIT](LICENSE) © 2026 KIT ([@kit.surii](https://www.tiktok.com/@kit.surii))

## Disclaimer

TikTok Watch is an independent project and is not affiliated with TikTok or ByteDance. Use it only for accounts you have a legitimate reason to follow. Respect creators' rights and privacy. Downloaded content belongs to its creators.
