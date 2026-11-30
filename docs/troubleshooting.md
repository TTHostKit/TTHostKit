# Troubleshooting

Start with **Logs** in the app: it shows what failed and why. The log files live in `<data folder>\Logs`.

| Symptom | Likely cause | Fix |
|---|---|---|
| Sidebar says **Offline - TikTok unreachable** | VPN off, or TikTok blocked on your network | Connect the VPN, or set a proxy in Settings → Network. Checks resume by themselves. |
| An account shows **Issue** | Wrong username, account deleted or banned, or a temporary block | Open the account to read the last issue, then press **Check now**. A username change means re-adding the account. |
| Profile or post checks fail for every account | TikTok changed its site | About → **Update download tools**, then restart. If it persists, [open an issue](https://github.com/tthostkit/tthostkit/issues). |
| No toasts | Windows Focus Assist / Do Not Disturb, or toasts off for this app | Windows Settings → System → Notifications → TikTok Watch: On. In the app, check Settings → Notifications and that the app's own DND is off. |
| Phone gets nothing | ntfy not subscribed, or switched off | Settings → Notifications: rescan the QR code, switch on **ntfy push to phone**, then **Send test to phone**. |
| Recording does not start | ffmpeg missing | Run `winget install Gyan.FFmpeg`, or set the path in Settings → Live. |
| Viewer shows "Can't play this stream" | The stream URL expired, or the live ended | Close the viewer and open it again. |
| Guest shown as "Guest #123456" | TikTok gives guests as user IDs only | The name fills in once they chat, like or rank, and from then on in every live. |
| Too many requests / bot-check pages | Intervals too short for many accounts | Raise the intervals in Settings → Monitoring. Backoff already slows down after errors. |
| Sidebar or an account says **TikTok is limiting checks** | TikTok is answering without data for now, usually after many requests from your connection | Nothing to do: those checks rest (15 minutes, then longer) and resume by themselves. Lives, chat and recording usually keep working. Raise the intervals in Settings → Monitoring if it keeps happening. |
| An account says it **is private now** | The owner made the account private | Nothing can be read while it is private. The app keeps checking quietly and carries on if it becomes public again. |
| Follower list is much shorter than the profile's count | TikTok hands out only part of a big list | Expected. The app keeps everyone it has been given and marks nobody as gone unless nearly the whole list came back. |
| Battle bar shows "Host 1234" instead of a name | The app joined mid-battle; TikTok names hosts when a battle starts | The names appear when the next battle begins and are then remembered for that live. |
| No battle or game score in an old live's Replay | Scores were not saved before 1.4.0 (battles) and 1.5.0 (multi-guest points) | Lives saved from those versions on have them. |
| Replay has chat but no video | That live, or that part of it, was not recorded | Turn on auto-record in Settings → Live to keep the video in future. |
| A list stops at 100 rows | Long lists load 100 at a time | Press **Show more** under the list. |
| Disk filling up | Recordings add up | About → **Manage data**: remove recordings older than a number of days, or cap their size. |
| App won't start | Broken environment | Run `install.ps1` again (it keeps your data). Check `Logs\tiktokwatch.log`. |

## Reset

To reset the settings, close the app, rename `%APPDATA%\TikTokWatch\settings.json`, and start the app again.

## Reporting a bug

[Open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) and include:

1. the app version (from About);
2. what you did, and what happened instead;
3. the last 50 lines of `Logs\tiktokwatch.log`. Remove any usernames you don't want public.
