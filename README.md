<div align="center">

<img src="docs/promo/tthostkit_banner.png" alt="TT HostKit by KIT: record, replay and grow" width="100%">

# TT HostKit

### by KIT ([@kit.surii](https://www.tiktok.com/@kit.surii))

**The live host's toolkit: record, replay and grow.**<br>
**Records any public TikTok live, yours or anyone else's, without logging in.**<br>
**Every live, gift, battle and fan, saved and replayable, in one free Windows app.**

[![Download](https://img.shields.io/github/v/release/tthostkit/tthostkit?label=download&color=7C6CFF&style=for-the-badge)](https://github.com/tthostkit/tthostkit/releases/latest)
![Windows](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=for-the-badge)
![Free](https://img.shields.io/badge/price-free-2BD48A?style=for-the-badge)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

[Website](https://tthostkit.github.io/) · [Install](#install) · [See it](#see-it) · [For hosts](#for-hosts-and-editors) · [How do I…?](docs/faq.md) · [Help](docs/README.md) · [Share it](#share-it)

<img src="docs/images/dark_dashboard.png" width="94%" alt="TT HostKit dashboard">

</div>

> **TT HostKit is the new name of TikTok Watch.** Same app, same author. The old versions are withdrawn: install TT HostKit (the installer removes the old program for you). Your recordings and data stay, and your settings are carried over. Not affiliated with, endorsed by or sponsored by TikTok.

## Why TT HostKit

1. **You stop missing things.** The moment someone you follow goes live or posts, you know, on your PC and on your phone.
2. **It records any public live, with no login.** Add a username, yours or anyone's, and their lives are recorded by themselves. No TikTok sign-in, no password, no account.
3. **Nothing disappears.** Every comment, gift, battle score and guest is saved with the recording. Stories and posts are saved before they are gone.
4. **You can go back to any moment.** Replay a live with its chat, gifts and scores moving in step, or search every saved live for one comment and jump straight to it.
5. **Hosts get real answers.** Who your gifters are, who is slipping away, what brought followers, and how each live compares with the last.
6. **It is yours.** Free, no account, no cloud, no tracking. Everything stays on your PC.

## Install

Two ways; both end with the same app.

**1. The installer.** Download **[TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe)**, open it and press Install. No administrator rights are needed. Windows shows a blue "Windows protected your PC" box because the file is not signed with a paid certificate: click **More info**, then **Run anyway**. Each release lists a SHA-256 checksum for the file in `SHA256SUMS.txt`, and from version 2.2.0 that list is signed with the project's own key.

**2. One line.** Open **PowerShell** and paste:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

Either way sets up everything the app needs (the first install downloads Python packages, so give it a few minutes), adds **Desktop** and **Start Menu** shortcuts, and opens the app. The one line checks the download against its checksum and works on a PC left at Windows' default script policy. After that the app tells you when there is an update and installs it when you say so (or by itself, if you switch that on), after checking it is signed with the project's key. To remove it: Windows Settings → Apps → TT HostKit → Uninstall; your recordings, data and settings are kept.

No TikTok login is needed. Signing in is optional and happens on TikTok's own page; the app never sees your password.

> TikTok is blocked in some countries. If it is blocked where you are, connect a VPN for the whole PC first.

If you like it, a ⭐ on this page helps other people find it.

### Mac (beta, untested on a real Mac)

The Mac version is built and tested on GitHub's Mac machines, but no person has run it on a real Mac yet. Open Terminal, paste this line and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

It downloads the newest release for your Mac's chip, checks it against the published checksum, and puts TT HostKit in `~/Applications`, where Launchpad and Spotlight find it. From version 2.2.0 the Mac checksum list is signed with the project's key, like the Windows one; the line itself checks the checksum, not the signature. No password, no `sudo`, nothing else installed. Run the same line again to update.

To remove it (recordings, data and settings are kept; add `--remove-data` to delete those too):

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh -s -- --uninstall
```

What your Mac will ask:

- The first time you record the app, the Mac asks to let TT HostKit record the screen. Allow it in System Settings, Privacy & Security, Screen Recording, then start the recording again. After an update the Mac may ask again, because the app is not signed.
- The first alert may ask to allow notifications from “Script Editor”. Allow it to see alerts.

What differs from Windows:

- Alerts show a title, text and sound, but no buttons and no picture, and the Mac lists them under “Script Editor”.
- Recordings of the app carry the sound of the app's own players (live, replay, posts) only, not alert sounds or the built-in browser, and sound and picture timing has not been measured on a Mac.
- The app lives in the menu bar at the top of the screen instead of the tray.
- ffmpeg is not installed for you. Recording needs it; with Homebrew it is `brew install ffmpeg`.
- There is no double-click installer yet. A disk image (.dmg) is built for the future, but it is not signed, so a Mac blocks it when it comes from a browser. Use the Terminal line.
- Nothing from the old “TikTok Watch” is carried over: that version never existed on a Mac.
- The build is for Intel Macs. An Apple-silicon Mac runs it through Rosetta, which Apple offers to install; a build made for Apple silicon will follow when GitHub provides those machines to the project.

## See it

### Live now, or long over: it is all here

Pick anyone you follow. If they are live, watch inside the app with chat, gifts, top gifters, TikTok's ranking, everyone seen, guests and the numbers beside the video. If they are not, every past live is listed, ready to replay. Record with one click, or let the app record every live for you.

<div align="center">
<img src="docs/images/dark_live_past.png" width="92%" alt="Who is live now, and every past live of an account">
</div>

### Battle and game scores, as they happen

One against one, team battles in any combination with each host's own points, and a ranked board for multi-guest games. Top supporters sit under each side.

<div align="center">
<img src="docs/images/battle_bars.png" width="82%" alt="Battle bar for team battles and one against one">
</div>

### Replay any live, exactly as it was

The recording plays with its chat, gifts, scores and rankings moving in step. Click anywhere on the timeline, or on any comment or gift, to jump to that moment.

<div align="center">
<img src="docs/images/dark_replay.png" width="92%" alt="Replay a live with its chat and gifts">
</div>

### Find anything, ever

Search every saved live for a comment, gift, follow, guest or battle. Filter by person, account, kind and date, then replay that exact moment or export the results.

<div align="center">
<img src="docs/images/dark_search.png" width="92%" alt="Search across every saved live">
</div>

### Every recording, and what was missed

One page lists every recording from every account. It says whether recording is armed, and lists any live that was not recorded, or only in part, with the reason. Mark a recording **Keep for ever** and no clean-up touches it.

![Recordings: every recording from every account, and missed lives](docs/images/dark_recordings.png)

### An arrow and a menu on every row. Ctrl+K anywhere.

Every account, person, past live and event has a menu with every way into it: the three dots on its row, or a right-click. **Ctrl+K** jumps to anything by typing a few letters.

<div align="center">
<img src="docs/images/dark_jump.png" width="70%" alt="Jump to anything">
</div>

### Made to post

Thank-you cards with your gifters' profile pictures, battle results, milestones and live recaps, in TikTok's shape, with your colours and a drafted caption. Animated versions too. Or record the app itself, with sound, in presentation mode.

<table>
<tr>
<td width="33%"><img src="docs/images/card_gifters.png" alt="Top gifters card"></td>
<td width="33%"><img src="docs/images/dark_presentation.png" alt="Presentation mode"></td>
<td><img src="docs/images/card_recap_square.png" alt="Live recap card"><br><img src="docs/images/card_battle_wide.png" alt="Battle result card"></td>
</tr>
</table>

## On your phone

<table>
<tr>
<td><img src="docs/images/phone_home.png" alt="The phone app: who is live now"></td>
<td><img src="docs/images/phone_replay.png" alt="A saved live on the phone, with its chat"></td>
<td><img src="docs/images/phone_insights.png" alt="Analytics on the phone"></td>
<td><img src="docs/images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

Switch on **Settings → Phone app**, point your phone's camera at the code, and TT HostKit opens in the phone's browser: who is live, every saved live with its recording and chat, gifters, analytics, and a Record button. Your own PC serves it on your home network; nothing is installed and nothing goes to the internet. It is a companion to the PC app, and any browser on your network can open it: a tablet or another computer too. Helpers get a link of their own, with full access or view only. Away from home, alerts reach your phone through the free ntfy app, and a team's Discord or Telegram if you set that up.

Pairing step by step, what the phone can and cannot do, who can see what when a team uses it, and fixes for when it will not open: **[TT HostKit on your phone](docs/phone.md)**.

## What it does

| | |
|---|---|
| 🔴 **Live alerts** | Know the moment someone goes live, on your PC and on your phone. |
| 📱 **On your phone** | Open TT HostKit in your phone's browser at home: who is live, replays with chat, gifters, analytics, and a Record button. Pair by scanning a code. |
| 👥 **For a team** | A phone app link for each helper (full access or view only), handover notes, alerts to your own Discord or Telegram, and a report of each live to send to the host. |
| 🎥 **Watch and record** | Watch inside the app with chat, gifts, top gifters, TikTok's ranking, everyone seen, and guests. Record lives automatically. |
| 🗂️ **Recordings and missed lives** | Every recording in one list, a plain answer to "is recording working?", and a list of lives that were not recorded, with the reason. |
| ⚔️ **Battle and game scores** | A score bar for battles, including team battles with each host's own points, and a board for multi-guest games. |
| ⏪ **Replay any live** | Play a recording with its chat, gifts, scores and rankings moving in step. Click any moment to jump there. |
| 🔎 **Search everything** | Find any comment, gift, follow, guest or battle in any saved live, then replay that exact moment. |
| 📥 **Never lose a post** | New videos, photos and stories are saved before they disappear. Right-click anything to save a copy. |
| 👀 **Know your people** | See who shows up, who gifts, who joins on screen, and who you look out for in other lives. |
| 📈 **Track growth** | Follower charts, name, bio and picture changes, follower and following lists with CSV export. |
| 🌐 **TikTok inside the app** | A built-in TikTok browser with your accounts one click away. |
| 📸 **Capture and share** | Screenshots, recordings with sound, share cards, animated cards and an end-of-live pack, sized for TikTok, feed posts or YouTube. |
| 🔬 **Details behind every number** | Right-click any row: which gifts, who sent them, what happened in that minute. Sort and size every table. |
| 🧹 **Stays tidy** | See what is stored and clear old data by your own rules, by hand or on a timer. Erase one viewer's data when they ask. Move everything to another PC with one file. |
| 🏠 **Yours to arrange** | A home screen made of sections you can hide and reorder, pinned accounts, and a menu without the pages you never use. |
| 🌍 **In 26 languages** | The app and the phone app in 26 languages, changed at once without a restart, with Arabic and Urdu laid out right to left. The translations are machine-made; the website and help are in English. |

## For hosts and editors

**Analytics that answer questions.** Six lenses (Overview, Host, Posts, Gifters, Audience, Reports) over any period, compared with the period before. Each opens on a summary of its headline answers: who to win back, when gifts come, what battles are worth, whether people come back, what to repeat, how long to go live, how each post did against your usual, a monthly goal with your pace, and a one-page report to send.

<div align="center">
<img src="docs/images/dark_analytics_overview.png" width="92%" alt="Analytics overview">
</div>


Watch your own account and the app turns every live into answers.

<table>
<tr>
<td><img src="docs/images/dark_scorecard.png" alt="Host scorecard"></td>
<td><img src="docs/images/dark_gifters.png" alt="Gifters board"></td>
</tr>
<tr>
<td align="center"><sub><b>Scorecard</b>: how your lives are going, and what changed</sub></td>
<td align="center"><sub><b>Gifters board</b>: who is rising, who is slipping away</sub></td>
</tr>
<tr>
<td><img src="docs/images/dark_gifter_profile.png" alt="Gifter profile"></td>
<td><img src="docs/images/dark_pastlive_stats.png" alt="A past live's numbers"></td>
</tr>
<tr>
<td align="center"><sub><b>Gifter profile</b>: one gifter in depth, over time or in one live</sub></td>
<td align="center"><sub><b>Past live</b>: every number, battle and game of one live</sub></td>
</tr>
</table>

| | |
|---|---|
| 🧮 **Scorecard** | How your lives are going: key numbers with recent-against-earlier change, a live-by-live chart, audience loyalty and your battle record. |
| 👑 **Gifter profile** | One gifter in depth, over time or inside one live: segment, trend, rank, when they give, favourite gifts. |
| 📋 **Gifters board** | Every gifter with segment and trend; who is rising, who is slipping away, and how many come back. |
| 💎 **Gift analysis** | Who gives, what they give, when gifts arrive, how much depends on a few people, new versus returning gifters. |
| ❤️ **Supporter view** | One page per fan: every gift and comment, lives attended, whether they follow, plus your private notes. A **Gone quiet** list flags top supporters who stopped coming. |
| 🧲 **What brought followers** | Which live or post was followed by new followers, and which by losses. |
| 🎬 **Highlight reel** | One button cuts a broadcast's best moments into a vertical video, ready to post. |
| 📊 **Post analytics** | Every post against your usual after 1 hour, 24 hours and 7 days, whether it is still growing, the best time to post, and an alert when one takes off. |
| 🤝 **Guest finder** | What happened to viewers, chat and gifts while each guest was on screen. |
| 🧭 **Live co-pilot** | A small always-on-top window during your live: unanswered questions, supporters who just came back, first-time chatters and your goal. |
| 🎙️ **Tools for a live** | A before-you-go-live checklist and weekly plan, spoken or sound alerts for gifts, a giveaway picker with a draw log, and chat polls. The app only reads the chat; you say the results. |
| 🙏 **Thank-you list and income** | After each live, who to thank, ready to paste. Income by month as an estimate from the gifts the app saw, not TikTok's payout. |
| 🎞️ **Clips with captions** | A vertical clip with the chat burned in. The captions are the chat, not speech. |
| 🗓️ **Weekly digest** | A one-page summary every week: growth, best live, top supporters, best time to go live, what to repeat. |

<details>
<summary><b>More screenshots</b></summary>
<br>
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
<tr>
<td><img src="docs/images/dark_live_past.png" alt="Past lives of an account"></td>
<td><img src="docs/images/dark_manage_data.png" alt="Manage data"></td>
</tr>
<tr>
<td><img src="docs/images/light_dashboard.png" alt="Dashboard, light theme"></td>
<td><img src="docs/images/light_insights.png" alt="Analytics, light theme"></td>
</tr>
</table>

<div align="center">
<img src="docs/images/copilot.png" width="300" alt="Live co-pilot">
<img src="docs/images/dark_supporter.png" width="520" alt="Supporter view">
</div>
</details>

<sub>Screenshots use made-up demo people.</sub>

## Made to be easy

1. **A menu on everything.** Every account, person, past live and event has a menu with every way into it, on its three dots or a right-click. **Ctrl+K** jumps to anything by typing.
2. **Settings in plain words.** Every option says what it does in one line. **Essentials** shows the two dozen most people need, and a short setup greets a first start.
3. **Light and dark themes**, a tray icon that shows what is happening, and a sidebar you can pin or auto-hide.
4. **Quiet when you want it.** Quiet hours, Do not disturb, and per-person alert choices.
5. **In your language.** 26 languages, chosen on first start and changed at any time. See [below](#in-your-language).
6. **Yours.** Everything is saved on your PC. No account, no cloud, no tracking.

## In your language

The app is in 26 languages: English, Gujarati and Nepali, then Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu and Vietnamese.

Choose one on the first start, under **Settings → General → Language**, or from the tray icon's **Language** menu. The app changes at once, without a restart, and the phone app follows it. Beside the list is a button marked **English**, always written in English, so you can find your way back from a language you cannot read. Arabic and Urdu are laid out from right to left. Dates, numbers and plurals follow the language.

![The dashboard in Gujarati](docs/images/dark_dashboard_gujarati.png)

![The dashboard in Arabic, laid out from right to left](docs/images/dark_dashboard_arabic.png)

What to expect:

- **The translations were made by machine** and have not yet been read by a native speaker of each language. Some wording will be stiff or wrong. Corrections are welcome: [how to fix a translation](docs/translating.md#8-translating-a-language).
- **The website and the help pages are in English only.**
- **Chat, names and gift names are shown as TikTok sends them.** The app does not translate what people wrote.
- **A few of the system's own buttons** (Yes, No, Cancel) stay in English.
- **Where a setting asks you to type a keyword**, the keyword is the English word shown.

## Share it

Like it? Star this page and post about it. Here is a 30-second film with sound, free to download and post:

<div align="center">
<a href="https://tthostkit.github.io/#video"><img src="docs/promo/tthostkit_promo_wide.jpg" width="640" alt="TT HostKit in 30 seconds: watch the film"></a>
</div>

| Version | Size | Download |
|---|---|---|
| Wide, for websites and YouTube | 1920×1080, 30 s | [tthostkit_promo_wide.mp4](https://github.com/tthostkit/tthostkit/raw/main/docs/promo/tthostkit_promo_wide.mp4) |
| Tall, for TikTok, Reels and Shorts | 1080×1920, 30 s | [tthostkit_promo_tiktok.mp4](https://github.com/tthostkit/tthostkit/raw/main/docs/promo/tthostkit_promo_tiktok.mp4) |

The music was made for it by `scripts/make_video.py`, so there is nothing to credit or clear. And a ready-made vertical image for TikTok:

<div align="center">
<a href="docs/promo/tthostkit_promo_vertical.png"><img src="docs/promo/tthostkit_promo_vertical.png" width="300" alt="Promo image for TikTok"></a>
</div>

Download it: [tthostkit_promo_vertical.png](docs/promo/tthostkit_promo_vertical.png) (1080×1920). Tag **@kit.surii**.

Found a problem or have an idea? [Open an issue](https://github.com/tthostkit/tthostkit/issues).

## Help

1. [Getting started](docs/getting-started.md)
2. [FAQ: how do I…?](docs/faq.md) — over two hundred tasks, grouped by what you want to do
3. [User guide](docs/user-guide.md) — every page explained
4. [Settings reference](docs/settings.md)
5. [Updating](docs/updating.md)
6. [TT HostKit on your phone](docs/phone.md) — phone alerts and the phone app: pairing step by step, fixes, and privacy when a team uses it
7. [Troubleshooting](docs/troubleshooting.md) — what you see, why, and what to do
8. [Changelog](CHANGELOG.md) — what is new in each version
9. [The app in other languages](docs/translating.md) — for translators: how to correct or add a translation

## Good to know

1. **Public accounts only.** A private account is reported as private and nothing about it can be read.
2. **Checks run on a timer**, so an alert can arrive a minute or two after something happens.
3. **TikTok changes its site from time to time.** The app keeps its tools up to date to cope, but a change can break a feature for a few days.
4. **Guests are named once they chat, like or rank**, or if they were seen in an earlier live.
5. **Follower changes are known to within a day** by default, because the follower list is re-read on a schedule.
6. **A highlight reel needs a recording** of that live. Replay works without one, showing the chat and gifts on their own.
7. **Numbers cover what the app saw.** Anything before it connected to a live, or while it was disconnected, is missing.
8. **Your data stays manageable.** About → Manage data shows what is stored and removes old data by your rules, by hand or automatically.
9. **Money figures are estimates.** Diamonds multiplied by the value you set. TikTok's payout is different.
10. **The app only reads a live.** It cannot post in the chat, so giveaways and polls are announced by you.
11. **Other people's data is your responsibility.** The app saves viewers' names, comments and gifts, and recordings of other people's lives. Keep, share and post them only as the law where you are and their rights allow, and erase a viewer's data when they ask.

## For developers

```powershell
git clone https://github.com/tthostkit/tthostkit.git; cd tthostkit
.\install.ps1 -NoLaunch
.\run.ps1 -Console          # run with the log in the console
.\run.ps1 -Tests            # unit tests
```

| Part | Where |
|---|---|
| Monitoring engine (asyncio, one thread per account, Qt signals to the UI), split by job | `tthostkit/engine.py` and `engine_checks.py`, `engine_posts.py`, `engine_live.py`, `engine_record.py`, `engine_services.py` |
| Host and editor analytics (pure, unit tested) | `tthostkit/hostkit.py`, `tthostkit/insights.py`, `tthostkit/analytics.py`, `tthostkit/gifters.py` |
| Battles, replay, search and clean-up (pure, unit tested) | `tthostkit/battle.py`, `tthostkit/replay.py`, `tthostkit/search.py`, `tthostkit/cleanup.py` |
| One layout shared by the live viewer and Replay | `tthostkit/ui/livetabs.py`, `tthostkit/ui/viewer.py`, `tthostkit/ui/replay.py` |
| Settings, generated from one schema | `tthostkit/settings_schema.py` |
| Languages: one file per language, and how to translate ([guide](docs/translating.md)) | `tthostkit/i18n.py`, `tthostkit/locale/`, `tthostkit/ui/langpick.py`, `tthostkit/ui/rtl.py` |
| Self-update from GitHub releases, with a signed checksum list | `tthostkit/updater.py`, `tthostkit/update_key.py`, `tthostkit/ed25519.py` |
| Demo data and screenshots | `scripts/demo_seed.py`, `scripts/make_promo.py` |
| The 30-second promo film and its music | `scripts/make_video.py` |
| Everything that differs between Windows and the Mac | `tthostkit/plat.py` |
| The Mac app build, and the Terminal installer | `mac/build_app.sh`, `get.sh`, `.github/workflows/build-mac.yml` |

## License

[MIT](LICENSE) © 2026 KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)). What the app is built on, and each part's licence, is in the [third-party notices](THIRD-PARTY-NOTICES.md).

## Code signing policy

The installer is not signed for Windows yet; each release lists SHA-256 checksums, and from 2.2.0 that list is signed with the project's own key, which the app checks before it installs an update. The project is preparing to apply for free code signing from the SignPath Foundation. How releases are built, who approves them and the privacy policy are in the [code signing policy](docs/code-signing-policy.md).

## Disclaimer

TT HostKit is an independent project. It is not affiliated with, endorsed by or sponsored by TikTok or ByteDance. Until version 2.0.0 it was called TikTok Watch. Use it only for accounts you have a legitimate reason to follow. Respect creators' rights and privacy. Downloaded content belongs to its creators.
