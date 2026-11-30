# Getting started

## 1. Install

Open **PowerShell** (no admin needed) and paste:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

The installer:

1. downloads the latest release into `%LOCALAPPDATA%\Programs\TikTokWatch`;
2. finds Python 3.11 or newer, and installs Python 3.12 with winget if there is none;
3. installs ffmpeg with winget if it is missing (needed only for recording);
4. creates **Desktop** and **Start Menu** shortcuts, turns on start-with-Windows, and opens the app.

If you'd rather install from a clone:

```powershell
git clone https://github.com/tthostkit/tthostkit.git
cd TikTokWatch
.\install.ps1
```

Installer options: `-NoDesktop`, `-NoAutostart`, `-NoLaunch`, `-SkipTests`, and `-Uninstall`.

> **In a country where TikTok is blocked** (for example India), connect your VPN for the whole PC first. You can also set a proxy in **Settings → Network**. While TikTok is unreachable, the app pauses its checks and resumes by itself.

## 2. Add the accounts you want to watch

Go to **Accounts → Add account** and paste one or more `@usernames` or profile links. Only public accounts work, and no login is needed.

The first check of each account does two things:

1. it reads the profile: name, @username, bio, followers, likes and posts;
2. it records the posts already there as a silent **baseline**, so you aren't flooded with alerts for old posts.

From then on you're alerted about new posts, lives, name, bio and avatar changes, and follower milestones.

## 3. Get alerts on your phone (optional)

1. Install the free **ntfy** app (Android or iOS).
2. In TikTok Watch, open **Settings → Notifications** and scan the QR code with the ntfy app.
3. Switch on **ntfy push to phone** and press **Send test to phone**.

## 4. Everyday use

| You want to… | Do this |
|---|---|
| See who is live | **Live** page, or the tray icon menu **Live now** |
| Watch a live with chat, gifts and guests | **Live → pick a person**, or **Watch** on a notification |
| Scroll someone's TikTok inside the app | **Browse** |
| Record a live | **Record** in the viewer, or switch on auto-record (Settings → Live, or per account) |
| Find a downloaded video | **Accounts** → the account → **Posts & stories**, or tray → **Open downloads** |
| Pause everything | Tray → **Pause monitoring** |
| Silence alerts | Tray → **Do not disturb**, or set quiet hours |

Closing the window keeps the app running in the tray. Quit it from the tray menu.

Next: [User guide](user-guide.md) · [Settings reference](settings.md) · [Troubleshooting](troubleshooting.md)
