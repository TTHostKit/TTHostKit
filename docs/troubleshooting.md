# Troubleshooting

## Start here: three checks that solve most problems

1. **Look at Logs.** The **Logs** page in the app says what failed and why, in plain words. The files are in `<data folder>\Logs`.
2. **Check the bottom of the sidebar.** It says whether the app is watching, paused, offline, or being limited by TikTok.
3. **Check the version.** **About** shows it and has the update button. Many faults are already fixed in the newest version.

Find your problem below by where it happens. Each row says what you see, why, and what to do.

- [Installing and starting](#installing-and-starting)
- [Connecting to TikTok](#connecting-to-tiktok)
- [Alerts on the PC](#alerts-on-the-pc)
- [Alerts on your phone](#alerts-on-your-phone)
- [The phone app](#the-phone-app)
- [Recording](#recording)
- [Watching and replay](#watching-and-replay)
- [People, lists and numbers](#people-lists-and-numbers)
- [Storage](#storage)
- [Updating](#updating)
- [On a Mac](#on-a-mac)
- [Reset the settings](#reset-the-settings)
- [Report a problem](#report-a-problem)

## Installing and starting

| What you see | Why | What to do |
|---|---|---|
| A blue box: **Windows protected your PC** | The installer is not signed with a paid certificate, so Windows warns about it like any new program from a small developer | Click **More info**, then **Run anyway**. You can check the file first: see "Check your download" on the [download page](https://tthostkit.github.io/download.html). |
| The install seems stuck for minutes | The first install downloads the parts the app runs on | Leave it. It needs the internet and usually takes a few minutes. |
| The app will not start | Its files or packages are damaged | Run the installer again; it repairs the app and keeps your data and settings. Then look at `Logs\tiktokwatch.log`. |
| The Desktop icon does nothing, or there are two | Your Desktop is shared between PCs by OneDrive, and the icon was made on another PC | Use the icon named **TT HostKit (this PC's name)**, or the Start menu entry. From version 2.0.6 the installer gives each PC its own icon. |
| The app opens but shows no accounts or data | It is reading a different data folder | Settings → Storage → **Data folder**: empty means the default. Point it back at the folder that holds your data and restart. |
| The window closes but the app is still running | That is the setting **Close button hides to tray** | Right-click the tray icon → **Quit**, or switch the setting off in Settings → General. |

## Connecting to TikTok

| What you see | Why | What to do |
|---|---|---|
| Sidebar says **Offline - TikTok unreachable** | The VPN is off, or TikTok is blocked on your network | Connect the VPN, or set a proxy in Settings → Network. Checks resume by themselves. |
| An account shows **Issue** | Wrong username, the account was deleted or banned, or a temporary block | Open the account to read the last issue, then press **Check now**. If the username changed, add the account again under its new name. |
| Every account fails its profile or post checks | TikTok changed its website | About → **Update download tools**, then restart. If it continues, [report it](#report-a-problem). |
| Sidebar or an account says **TikTok is limiting checks** | TikTok is answering without data for now, usually after many requests from your connection | Nothing to do: those checks rest for 15 minutes, then longer, and resume by themselves. Lives, chat and recording usually keep working. If it keeps happening, raise the intervals in Settings → Monitoring. |
| Too many requests, or bot-check pages | The intervals are too short for the number of accounts | Raise the intervals in Settings → Monitoring. |
| An account says it **is private now** | Its owner made it private | Nothing can be read while it is private. The app keeps checking quietly and carries on if it becomes public again. |

## Alerts on the PC

| What you see | Why | What to do |
|---|---|---|
| No pop-ups at all | Windows Do Not Disturb or Focus is on, or pop-ups are off for this app | Windows Settings → System → Notifications → **TT HostKit**: On. In the app, check Settings → Notifications and that the bell at the bottom of the sidebar is not crossed out. |
| No pop-ups for one account | Alerts are off for that account | Open the account → its settings → **Alerts on**. |
| Pop-ups arrive but make no sound | **Toast sound** is off, or the sound is set to none | Settings → Notifications → **Toast sound** and **Which sound**. |
| My own sound file does not play | The file was moved or is not a .wav | Choose it again in Settings → Notifications → **My own sound file**. A missing file falls back to the Windows sound. |
| Nothing arrives at night | Quiet hours | Settings → Notifications → **Quiet**. |

## Alerts on your phone

The full guide, with set-up, is [TT HostKit on your phone](phone.md#part-1-phone-alerts).

| What you see | Why | What to do |
|---|---|---|
| The test never arrives | The phone is not subscribed to this channel | Settings → Notifications: scan the code again in the ntfy app, switch on **ntfy push to phone**, press **Send test to phone**. |
| The test arrives, real alerts do not | That event's phone switch is off | Settings → Notifications: switch on the phone column for the events you want. |
| Alerts arrive late on Android | The phone puts ntfy to sleep to save battery | Android Settings → Apps → ntfy → Battery → **Unrestricted**. |
| Alerts stopped after **New topic** | The phone still listens to the old channel | Scan the new code. |

## The phone app

The full guide, with pairing, is [TT HostKit on your phone](phone.md#part-2-the-phone-app).

| What you see | Why | What to do |
|---|---|---|
| The page never loads on the phone | Different networks, the firewall, or a VPN | Same Wi-Fi as the PC (not mobile data, not a guest network). Allow **Python** on **Private** networks in Windows Firewall. If the PC uses a VPN, switch on its "allow local network access". |
| **Pair this phone** appears | This phone has no key, or the key was changed | Scan the code in Settings → Phone app. |
| It worked yesterday, not today | The PC is asleep, the app is closed, or the PC's address changed | Wake the PC, open the app, scan the code again. |
| Settings says it **could not start on this port** | Another program uses the port | Settings → Phone app → **Port**: try 8788. |
| A recording will not play on the phone | It is not an MP4, or the phone cannot decode it | Settings → Live → **Recording format** → MP4 for future recordings. Play this one on the PC. |

## Recording

| What you see | Why | What to do |
|---|---|---|
| Recording does not start | ffmpeg is missing | Run `winget install Gyan.FFmpeg` in PowerShell, or set its path in Settings → Live. On a Mac: `brew install ffmpeg`. |
| Lives are not recorded by themselves | Auto-record is off | Settings → Live → **Auto-record lives**, or switch it on for one account in that account's settings. |
| A recording stops after some hours | The maximum recording length was reached | Settings → Live → **Maximum recording length**. It can be set per account. |
| Old recordings disappear | **Recordings to keep per account** is set | Settings → Live: 0 keeps them all. |
| Recordings are very large | They are kept exactly as TikTok sent them | Settings → Live → **Make recordings smaller**. The app shrinks each one after the live. |
| A live did not record and Logs shows an error from an old version | The installed copy is out of date | About → update, or run the newest installer. |

## Watching and replay

| What you see | Why | What to do |
|---|---|---|
| Viewer shows **Can't play this stream** | The stream address expired, or the live ended | Close the viewer and open it again. |
| Replay has chat but no video | That live, or that part of it, was not recorded | Switch on auto-record to keep the video in future. Chat, gifts and numbers are saved for every live the app joins (Settings → Live → **Auto-connect to live chat**). |
| A guest is shown as **Guest #123456** | TikTok gives guests as numbers only | The name fills in once they chat, like or rank, and from then on in every live. |
| The battle bar shows **Host 1234**, not a name | The app joined mid-battle; TikTok names hosts when a battle starts | The names appear when the next battle begins and are remembered for that live. |
| No battle or game score in an old live's replay | Scores were not saved before versions 1.4.0 (battles) and 1.5.0 (multi-guest points) | Lives saved since then have them. |
| The window flickers the first time Browse opens | An old version | Update: this was fixed in 2.0.3. |

## People, lists and numbers

| What you see | Why | What to do |
|---|---|---|
| The follower list is shorter than the profile's count | TikTok hands out only part of a big list, about 10,000 people | Expected. The app keeps everyone it has been given and marks nobody as gone unless nearly the whole list came back. |
| A list stops at 100 rows | Long lists load 100 at a time | Press **Show more** under the list. |
| Money figures look wrong | The value of a diamond is an estimate you can set | Settings → Insights & clips → **Value of one diamond** and **Currency symbol**. Each account can have its own. |
| An analytics view says there is nothing to show | No lives in the period chosen | Pick a longer period at the top of Analytics. |

## Storage

| What you see | Why | What to do |
|---|---|---|
| The disk is filling up | Recordings add up | About → **Manage data**: remove recordings older than a number of days, or cap their total size. Also see **Make recordings smaller** and **Recordings to keep per account**. |
| I removed an account but its files remain | The box **Also remove its library** was left unticked when it was removed | The files are in the data folder under Recordings, Downloads and ChatLogs, in a folder with the account's name. Delete those folders, or add the account again and remove it with the box ticked. |
| A message says the **database was restored from a backup** | The file that holds the lists (accounts, lives, activity) was damaged, for example by a power cut or a full disk | Nothing to do. The newest daily copy was put in its place and the damaged file was kept beside it. Recordings and chat files are separate and are not affected; anything listed after that day's copy is missing from the lists. |
| I want an older copy of the database | The app keeps one a day for a week | Close the app. In the data folder, `Backups` holds `tiktokwatch-<date>.sqlite3`. Copy the one you want over `tiktokwatch.sqlite3` in the data folder, then start the app. |
| I want everything on another drive | The data folder can be moved | Close the app, move the folder, then set Settings → Storage → **Data folder** to its new place. |

## Updating

| What you see | Why | What to do |
|---|---|---|
| The update button fails | The download was interrupted or did not match its checksum, or a package could not be installed | Nothing is lost: a failed update puts the old version back. Try again, or run the newest installer. |
| The app went back to the old version after updating | The new version could not start on this PC, so the app undid the update | It will not install that version again by itself. Look at Logs for the reason and [report it](#report-a-problem); **Install and restart** on the About page tries again when you choose. |
| The app still shows the old version | It has not restarted | Right-click the tray icon → **Quit**, then open the app again. |
| I use the old **TikTok Watch** | Versions before 2.0 had that name and are withdrawn | Install TT HostKit. It offers to remove the old program, and keeps your recordings, data and settings. |

## On a Mac

The Mac version is a beta that has not been tried on a real Mac yet. See [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| What you see | Why | What to do |
|---|---|---|
| "No Mac download for this chip yet" | That release has no Mac files | Use the newest release; Mac files are included from 2.0.6. |
| The app does not open on an Apple-silicon Mac | The build is for Intel and needs Rosetta | In Terminal: `softwareupdate --install-rosetta` |
| Recording does not start | ffmpeg is not installed | In Terminal: `brew install ffmpeg` (Homebrew is at brew.sh). |
| Recording the app fails, or the picture is black | The Mac has not been allowed to record the screen | System Settings → Privacy & Security → Screen Recording → allow TT HostKit, then start again. |
| A downloaded .dmg is blocked | It is not signed | Install with the Terminal line instead. |

## Reset the settings

Close the app, rename `%APPDATA%\TTHostKit\settings.json` (on a Mac: `~/Library/Application Support/TTHostKit/settings.json`), and start the app again. Your accounts, recordings and history are not in that file and are not touched.

## Report a problem

[Open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) and include:

1. the app version, from **About**;
2. Windows or Mac, and its version;
3. what you did, what you expected, and what happened instead;
4. the last 50 lines of `Logs\tiktokwatch.log`. Remove any usernames you do not want public.
