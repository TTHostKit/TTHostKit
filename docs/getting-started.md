# Getting started

## 1. Install

There are two ways. Both end with the same app.

**The installer.** Download [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), open it and press **Install**. It needs no administrator rights. Windows shows a blue "Windows protected your PC" box, because the file is not signed with a paid certificate: click **More info**, then **Run anyway**. To be sure the file is the real one, compare it with `SHA256SUMS.txt` on the release page:

```powershell
Get-FileHash .\TTHostKit-Setup.exe -Algorithm SHA256
```

To remove the app later: Windows Settings → Apps → TT HostKit → Uninstall. Your recordings, data and settings are kept.

**One line.** Open **PowerShell** (no admin needed) and paste:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

The installer:

1. downloads the latest release into `%LOCALAPPDATA%\Programs\TTHostKit`;
2. finds Python 3.11 or newer, and installs Python 3.12 with winget if there is none;
3. installs ffmpeg with winget if it is missing (needed only for recording);
4. creates **Desktop** and **Start Menu** shortcuts, turns on start-with-Windows, and opens the app.

The line checks the download against the release's checksum and works on a PC left at Windows' default script policy. If setting up fails it says so; run the same line again.

On a Desktop that OneDrive shares between your PCs, a "TT HostKit" shortcut made on another PC is left alone and this PC gets one named **TT HostKit (name of the PC)**.

**On a Mac (beta, not yet tried on a real Mac).** Open **Terminal** and paste:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

It puts the app in `~/Applications` with no password and no `sudo`. Recording needs ffmpeg (`brew install ffmpeg`). See [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac) for what differs from Windows and how to remove it.

If you'd rather install from a clone:

```powershell
git clone https://github.com/tthostkit/tthostkit.git
cd tthostkit
.\install.ps1
```

Installer options: `-NoDesktop`, `-NoAutostart`, `-NoLaunch`, `-SkipTests`, and `-Uninstall`.

> **In a country where TikTok is blocked**, connect your VPN for the whole PC first. You can also set a proxy in **Settings → Network**. While TikTok is unreachable, the app pauses its checks and resumes by itself.

## 2. Choose your language

The app starts in the language of your PC if it has that language, and in English otherwise. The first screen of the setup has the **Language** list at its top right: pick one of the 26 languages and everything changes at once, without a restart. Beside the list is a button marked **English**, always written in English, which switches back in one click.

![The first screen of the setup, with the Language list and the English button](images/dark_first_run_language.png)

To change it later: **Settings → General → Language**, or right-click the tray icon → **Language**. The translations were made by machine and have not yet been read by native speakers; this help and the website are in English only. More in the [user guide](user-guide.md#language).

## 3. Add the accounts you want to watch

The first time the app starts, four short setup steps offer to add an account, choose what is recorded, set alerts and switch on the phone app. Skip any of them; every choice is an ordinary setting, and Settings → Essentials → **Run setup again** brings the steps back.

To add accounts later, go to **Accounts → Add account** and paste one or more `@usernames` or profile links. Nothing else is accepted, and the box says what it will add. Only public accounts work, and no login is needed.

The first check of each account does two things:

1. it reads the profile: name, @username, bio, followers, likes and posts;
2. it records the posts already there as a silent **baseline**, so you aren't flooded with alerts for old posts.

From then on you're alerted about new posts, lives, name, bio and avatar changes, and follower milestones.

## 4. Get alerts on your phone (optional)

1. Install the free **ntfy** app (Android or iOS).
2. In TT HostKit, open **Settings → Notifications** and scan the QR code with the ntfy app.
3. Switch on **ntfy push to phone** and press **Send test to phone**.

If the test does not arrive, [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong) lists every cause.

## 5. Open TT HostKit on your phone (optional)

At home, your phone's browser can show the whole app: who is live, replays with chat, gifters and analytics.

1. Open **Settings → Phone app** and switch on **Phone app**. If Windows Firewall asks, allow it on **Private** networks.
2. Put the phone on the same Wi-Fi as the PC.
3. Point the phone's camera at the code and tap the link.

Pairing, what the phone can do, and fixes for when it will not open are in [TT HostKit on your phone](phone.md).

## 6. Everyday use

| You want to… | Do this |
|---|---|
| See who is live | **Live** page, or the tray icon menu **Live now** |
| Watch a live with chat, gifts, battle scores and guests | **Live → pick a person**, or **Watch** on a notification |
| Replay a past live with its chat and gifts | **Live → pick the account → Past lives →** the arrow on the live's row |
| Find a recording | **Recordings**: every recording of every account |
| See whether a live was missed | **Recordings → Status and missed lives** |
| Scroll someone's TikTok inside the app | **Browse** |
| Record a live | **Record** in the viewer, or switch on auto-record (Settings → Live, or per account) |
| Find a downloaded video | **Accounts** → the account → **Posts & stories**, or tray → **Open downloads** |
| Find anything said or sent in a saved live | **Search** |
| Look into one gifter | Right-click them anywhere → **Gifter profile** |
| Jump to any account, person or page | **Ctrl+K** |
| See what is using disk space and clean it up | **About → Manage data** |
| Pause everything | Tray → **Pause monitoring** |
| Silence alerts | Tray → **Do not disturb**, or **Quiet** at the bottom of the sidebar |
| Change the language | **Settings → General → Language**, or tray → **Language** |

Closing the window quits the app. To keep it running in the tray instead, switch on **Settings → General → Close button hides to tray**; then quit it from the tray menu.

Right-click works almost everywhere: on an account, a person, a past live or an activity entry it lists every way into that thing. Rows in tables also have an arrow that opens them and three dots that open the same menu.

To find your way faster: Settings → **Essentials** has the settings most people need, and **Show these areas** there hides the pages you do not use.

Next: [FAQ: how do I…?](faq.md) · [User guide](user-guide.md) · [Settings reference](settings.md) · [Troubleshooting](troubleshooting.md)
