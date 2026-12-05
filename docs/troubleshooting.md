# Troubleshooting

## Start here: three checks that solve most problems

1. **Look at Logs.** About → **Open logs** (or Ctrl+Shift+G) says what failed and why, in plain words. The files are in `<data folder>\Logs`.
2. **Check the bottom of the sidebar.** It says whether the app is watching, paused, offline, or being limited by TikTok.
3. **Check the version.** **About** shows it and has the update button. Many faults are already fixed in the newest version.

Find your problem below by where it happens. Each row says what you see, why, and what to do.

- [Installing and starting](#installing-and-starting)
- [Language](#language)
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
| The PowerShell line downloaded everything, then nothing was set up | An older copy of the install line could not run its set-up on a PC with Windows' default script policy | Run the same line again: it now starts the set-up in a way that policy allows, and says so plainly if a step fails. |
| The install seems stuck for minutes | The first install downloads the parts the app runs on | Leave it. It needs the internet and usually takes a few minutes. |
| The app will not start | Its files or packages are damaged | Run the installer again; it repairs the app and keeps your data and settings. Then look at `Logs\tthostkit.log`. |
| The Desktop icon does nothing, or there are two | Your Desktop is shared between PCs by OneDrive, and the icon was made on another PC | Use the icon named **TT HostKit (this PC's name)**, or the Start menu entry. From version 2.0.6 the installer gives each PC its own icon. |
| The app opens but shows no accounts or data | It is reading a different data folder | Settings → Storage → **Data folder**: empty means the default. Point it back at the folder that holds your data and restart. |
| A page I used is gone from the menu | It was hidden with **Show these areas** | Settings → Essentials → **Show these areas**: switch it back on. Nothing was deleted. |
| Logs is not in the menu | It moved into About | About → **Open logs**, or Ctrl+Shift+G. |
| Ctrl+number opens a different page than before | The numbers follow the menu, which gained Recordings | Ctrl+1 to Ctrl+9 are Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings; Ctrl+0 is About. |
| The window closes but the app is still running | That is the setting **Close button hides to tray** | Right-click the tray icon → **Quit**, or switch the setting off in Settings → General. |

## Language

| What you see | Why | What to do |
|---|---|---|
| The app is in a language I cannot read | A language was chosen by mistake, or the app took the language of the PC | Right-click the tray icon → the entry with the globe that ends in "· Language" → **English**, the first in the list. Or open Settings → General: the button marked **English** beside the first setting is always written in English. The app changes at once. |
| Letters show as empty boxes | The PC has no font for that script. Windows 11 has one for every language of the app; an older Windows may not | Go back to English as in the row above. Adding the language in Windows Settings → Time & language may install its fonts; then choose it again. Please [report it](#report-a-problem) with the language and your Windows version. |
| Some text is still in English | Chat, names and gift names are shown as TikTok sends them; a few system buttons (Yes, No, Cancel) and typed keywords stay English; the help and website are English only | Expected. A whole sentence of the app left in English is a missing translation: [report it](#report-a-problem). See [Why is some text still in English?](faq.md#why-is-some-text-still-in-english) |
| A translation is wrong or reads oddly | The translations were made by machine and have not yet been read by native speakers | [Report it](#report-a-problem), or correct it yourself: see [A translation is wrong. How do I fix it?](faq.md#a-translation-is-wrong-how-do-i-fix-it) |
| A window stayed in the old language after I changed it | A window that is open on its own (a replay, the co-pilot, the live viewer) keeps its text | Close that window and open it again. |
| An old alert in Activity is in another language | Alerts are stored in the language they were made in | Expected. New alerts use the new language. |
| The phone app is in a different language from the PC | A language was chosen on that phone | On the phone: More → Language → **Same as the PC**. |
| A setting ignores the word I typed | Where a setting lists keywords to type, it understands only the English words shown | Type the English word shown in the setting's one-line help. |

## Connecting to TikTok

| What you see | Why | What to do |
|---|---|---|
| Sidebar says **Offline - TikTok unreachable** | The VPN is off, or TikTok is blocked on your network | Connect the VPN, or set a proxy in Settings → Network. Checks resume by themselves. |
| An account shows **Issue** | Wrong username, the account was deleted or banned, or a temporary block | Open the account to read the last issue, then press **Check now**. If the username changed, add the account again under its new name. |
| Every account fails its profile or post checks | TikTok changed its website | About → **Update download tools**, then restart. If it continues, [report it](#report-a-problem). |
| Sidebar or an account says **TikTok is limiting checks** | TikTok is answering without data for now, usually after many requests from your connection | Nothing to do: those checks rest for 15 minutes, then longer, and resume by themselves. A rest is remembered if you restart the app, so restarting does not shorten it. Lives, chat and recording usually keep working. If it keeps happening, raise the intervals in Settings → Monitoring. |
| Too many requests, or bot-check pages | The intervals are too short for the number of accounts | Raise the intervals in Settings → Monitoring. |
| **Add account** says "Not a username" | Only @usernames and tiktok.com/@name links are accepted | Paste the username (letters, digits, _ and ., 2 to 24 characters) or the profile link. A link to one video or a share link will not do. |
| An account says it **is private now** | Its owner made it private | Nothing can be read while it is private. The app keeps checking quietly and carries on if it becomes public again. |

## Alerts on the PC

| What you see | Why | What to do |
|---|---|---|
| No pop-ups at all | Windows Do Not Disturb or Focus is on, or pop-ups are off for this app | Windows Settings → System → Notifications → **TT HostKit**: On. In the app, check Settings → Notifications and that **Quiet** at the bottom of the sidebar is not switched on. |
| No pop-ups for one account | Alerts are off for that account | Open the account → its settings → **Alerts on**. |
| Pop-ups arrive but make no sound | **Toast sound** is off, or the sound is set to none | Settings → Notifications → **Toast sound** and **Which sound**. |
| My own sound file does not play | The file was moved or is not a .wav | Choose it again in Settings → Notifications → **My own sound file**. A missing file falls back to the Windows sound. |
| Nothing arrives at night | Quiet hours | Settings → Notifications → **Quiet**. |
| Voice alerts say nothing | The co-pilot is closed, voice alerts are off or muted, or the PC has no voice installed | Voice alerts work only while the co-pilot is open for that live. Click the speaker button in the co-pilot. With no voice installed, choose sounds, or add a voice in Windows' speech settings. |
| Nothing arrives in Discord or Telegram | The channel is off, the link or token is wrong, or that alert is not ticked | Settings → Notifications → **Alerts for a team** → **Send a test message**. Then tick the alert in the Discord or Telegram column of the Events table, under Advanced. Do not disturb, quiet hours and an account's "Alerts on" hold these back too. |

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
| A helper sees **View only** and no buttons | They were added with view-only access | Settings → Phone app → People who can connect → **Full access** beside their name. |
| Notes about viewers do not show on the phone | They stay on the PC until you share them | Settings → Phone app → Advanced → **Show notes about viewers in the phone app**. Everyone paired can then read them. |
| **Send to phone** says "Not ready to send" | The phone app is switched off or not running | Settings → Phone app: switch it on and pair the phone once. |
| A recording will not play on the phone | It is not an MP4, or the phone cannot decode it | Settings → Live → **Recording format** → MP4 for future recordings. Play this one on the PC. |

## Recording

| What you see | Why | What to do |
|---|---|---|
| Recording does not start | ffmpeg is missing | Run `winget install Gyan.FFmpeg` in PowerShell, or set its path in Settings → Live. On a Mac: `brew install ffmpeg`. |
| Recording does not start in the Microsoft Store copy | The Store copy never installs ffmpeg itself | Run `winget install Gyan.FFmpeg` once in PowerShell, then start the app again. |
| Lives are not recorded by themselves | Auto-record is off | Settings → Live → **Auto-record lives**, or switch it on for one account in that account's settings. Recordings → **Status and missed lives** says which accounts are recorded and why the others are not. |
| I do not know whether a live was recorded | The app keeps a list | Recordings → **Status and missed lives** lists every live that was not recorded or only in part, with the reason, and the times the app could not look. |
| "May have been missed" is listed, but nobody was live | The app only knows it could not look for twenty minutes or more | Nothing to do. It tells you when the app was not watching, not that a live happened. |
| A recording stops after some hours | The maximum recording length was reached | Settings → Live → **Maximum recording length**. It can be set per account. |
| Old recordings disappear | **Recordings to keep per account** is set, or a clean-up rule removes them | Settings → Live: 0 keeps them all. About → Manage data shows the clean-up rules. Mark a recording **Keep for ever** on the Recordings page and nothing removes it. |
| **Clip with captions…** is not there, or says ffmpeg cannot do it | The live has no recording, or this ffmpeg has no subtitles filter | Clips need a recording of that stretch. Install the full ffmpeg: `winget install Gyan.FFmpeg`. |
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
| Analytics buttons or tabs are missing | The window is narrow | They are under **More**, **More views** or **More lenses** at the end of each row. |
| A TikTok Studio file imports the wrong numbers | The app guessed a column wrongly; TikTok's column names vary | **Remove imported numbers…**, import again, and set each column yourself in the preview. |
| A panel is squeezed to a sliver | An old saved divider | Drag the gap between the panels. From 2.2.0 a squeezed panel is no longer remembered. |

## Storage

| What you see | Why | What to do |
|---|---|---|
| The disk is filling up | Recordings add up | About → **Manage data**: remove recordings older than a number of days, or cap their total size. Also see **Make recordings smaller** and **Recordings to keep per account**. |
| I removed an account but its files remain | The box **Also remove its library** was left unticked when it was removed | The files are in the data folder under Recordings, Downloads and ChatLogs, in a folder with the account's name. Delete those folders, or add the account again and remove it with the box ticked. |
| A message says the **database was restored from a backup** | The file that holds the lists (accounts, lives, activity) was damaged, for example by a power cut or a full disk | Nothing to do. The newest daily copy was put in its place and the damaged file was kept beside it. Recordings and chat files are separate and are not affected; anything listed after that day's copy is missing from the lists. |
| I want an older copy of the database | The app keeps one a day for a week | Close the app. In the data folder, `Backups` holds one file for each day, with the date in its name (`tthostkit-<date>.sqlite3`; a copy made before version 2.2 starts with an older name and works the same). Copy the one you want over `tthostkit.sqlite3` in the data folder, then start the app. |
| `Backups` holds a pair of files ending `-wal` and `-shm` that I did not make | Another copy of the app, started while it saw an empty data folder, left its side files beside your database | Nothing to do. From version 2.2.1 the app moves such side files into `Backups` and opens your database without them, because opening the two together could empty it. Nothing is deleted, and your database's own side files are left alone. |
| The database is called `tthostkit.sqlite3` and the log `tthostkit.log`, not the older names | Version 2.2 renamed them | The app renames the old files at its first start after the update. If a file is in use then, it tries again at the next start; nothing is lost in the meantime. |
| I want everything on another drive | The data folder can be moved | Close the app, move the folder, then set Settings → Storage → **Data folder** to its new place. |
| I want everything on another PC | There is a tool for it | Settings → Storage → **Move to another PC**. It copies once and replaces the lists on the other PC; it does not merge. |
| After importing a file from another PC the old lists are gone | Importing replaces accounts, lives, posts, activity and people | The database from before is in the data folder's `Backups`, with "replaced" in its name. Close the app and copy it over `tthostkit.sqlite3` to go back. Recordings and chat files were not touched. |

## Updating

| What you see | Why | What to do |
|---|---|---|
| The update button fails | The download was interrupted or did not match its checksum, or a package could not be installed | Nothing is lost: a failed update puts the old version back. Try again, or run the newest installer. |
| "This release is not signed with the project's key; nothing was installed" | The app checks each update's signature and this one has none, or a wrong one | Nothing was installed and nothing is lost. Try again later. If it stays, do not install that release by hand: [report it](#report-a-problem). |
| The app went back to the old version after updating | The new version could not start on this PC, so the app undid the update | It will not install that version again by itself for a week. Look at Logs for the reason and [report it](#report-a-problem); **Install and restart** on the About page tries again when you choose. |
| The app still shows the old version | It has not restarted | Right-click the tray icon → **Quit**, then open the app again. |

## On a Mac

The Mac version is a beta that has not been tried on a real Mac yet. See [Can I use it on a Mac?](faq.md#can-i-use-it-on-a-mac)

| What you see | Why | What to do |
|---|---|---|
| "No Mac download for this chip yet" | That release has no Mac files | Use the newest release; Mac files are included from 2.0.6. |
| The app does not open on an Apple-silicon Mac | The build is for Intel and needs Rosetta | In Terminal: `softwareupdate --install-rosetta` |
| Recording does not start | ffmpeg is not installed | In Terminal: `brew install ffmpeg` (Homebrew is at brew.sh). |
| Recording the app fails, or the picture is black | The Mac has not been allowed to record the screen | System Settings → Privacy & Security → Screen Recording → allow TT HostKit, then start again. |
| A downloaded .dmg is blocked | It is not signed | Install with the Terminal line instead. |
| The app closed by itself when leaving presentation mode | Fixed in 2.2.3 | Update to the newest version. This was seen only in automated Mac checks. |

## Reset the settings

Close the app, rename `%APPDATA%\TTHostKit\settings.json` (on a Mac: `~/Library/Application Support/TTHostKit/settings.json`), and start the app again. Your accounts, recordings and history are not in that file and are not touched.

## Report a problem

[Open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) and include:

1. the app version, from **About**;
2. Windows or Mac, and its version;
3. what you did, what you expected, and what happened instead;
4. the last 50 lines of `Logs\tthostkit.log`. Remove any usernames you do not want public.
