# User guide

## Dashboard
![Dashboard](images/dark_dashboard.png)

This is your overview. The cards at the top count how many accounts you watch, how many are live, and how many new posts and events there have been. Below them are the people live right now with a **Watch** button, a follower-trend chart for any account (24 h, 7 d, 30 d or all time), and the latest activity.

## Live
The left column lists who is live now and the lives you have watched recently. Pick a person to open the **viewer**:

1. **Video**, played in the app, with mute, volume and **Record** controls.
2. **Chat**, which shows names and stickers. Watched people are highlighted.
3. **Gifts**, with the sender, gift, count and diamonds.
4. **Viewers**, the room's top viewers.
5. **Guests**, the people on screen with the host. TikTok identifies guests by user ID. Their names appear once they chat, like or rank, or if TikTok Watch has seen them in an earlier live.
6. **Stats**: watching now, peak, total viewers, likes, diamonds, gifts, comments, follows, duration and top gifters.

## Browse
A full TikTok browser inside the app, built on Chromium. Your watched accounts sit on the left, showing each person's name and @username. Click one to open their profile, then switch between **Profile** and **Live**. Every TikTok link elsewhere in the app opens here too. Sign-ins made in Browse are kept, but signing in is never required.

## Accounts
![Accounts](images/dark_accounts.png)

Each account shows its name, @username, a short bio, followers, following, likes and posts, plus a follower-history chart and recent posts. The buttons do the following:

1. **Check now** checks the account immediately.
2. **Browse** opens their TikTok in the app.
3. **Watch live** appears only while they are live.
4. **Overrides** gives this account its own intervals, auto-record, download or notification settings.
5. The **Monitoring** switch pauses this one account.
6. The bin icon removes the account. Files stay on disk.

## Activity
This is the timeline of everything noticed. Filter it by type (Live, Posts, Profile, Guests & audience, System), by account, by period, or by text. Double-click an entry to open it.

## Insights

For hosts and editors. Everything here is worked out from the chat logs the app saves while it is connected to a live, so watch your own account to get your own numbers.

1. **Broadcasts.** One report per live: time live, peak viewers, comments, diamonds, an earnings estimate (set the value of a diamond in Settings → Insights & clips), new followers, a minute-by-minute chart, top gifters and the most active chatters.
2. **Highlights.** Chat spikes, gift bursts, follow bursts and the viewer peak are found for you. Press **Mark** (Ctrl+M) in the live viewer to flag a moment yourself.
3. **Clips.** If the live was recorded, **Clip** cuts the highlight out with ffmpeg and opens the folder. Right-click a highlight for a frame-accurate clip or audio only. Lead-in and lead-out are in Settings.
4. **Export.** Broadcast report (HTML), chapter list, marker CSV, DaVinci Resolve marker EDL, chat as `.srt` subtitles (named like the recording so players load it), and chat CSV. Files go to the `Exports` folder in your data folder.
5. **Supporters.** Everyone who gifted or chatted across all broadcasts, with CSV export.
6. **Best times.** A week-by-hour heatmap of when your lives did best.

### Host tools in Insights

1. **Supporters.** Double-click a viewer to see everything about them and keep a private note. The **Gone quiet** card lists top supporters who missed your last few lives (the number is in Settings → Insights & clips).
2. **Gifts.** The full gift picture: who gives, what they give, when gifts arrive, how much comes from a few people, and new versus returning gifters.
3. **Followers.** Which live or post brought followers in or was followed by losses. The follower list is re-read on a schedule (once a day by default), so a change is known only to within that time.
4. **Posts.** How each recent post grew. Views and likes are noted during the normal posts check, so the curves build up from the day you start.
5. **Guests.** What happened while each guest was on screen, compared with the rest of the same broadcast, and the audience shared between hosts you watch.
6. **Highlight reel.** On a broadcast, press **Highlight reel** to cut its best moments into one video. The broadcast must have been recorded.
7. **Weekly digest.** Press **Weekly digest** for this week's summary now. It is also made automatically on the day and time set in Settings → Weekly digest.
8. **Co-pilot.** Press **Co-pilot** (or the eye button in the live viewer) for a small window that stays on top during your own live. Click a question once you have answered it. Drag it anywhere; it remembers its place.

## Signing in to TikTok (optional)

Everything works without signing in. If you want Browse to show what your own account can see, go to **Settings → TikTok account** and press **Sign in to TikTok**. You sign in on TikTok's own page; TikTok Watch never sees your password. **Sign out** forgets the sign-in on this PC. The switch **Use my sign-in for checks** is off by default, because TikTok may limit accounts used by tools.

## Library (inside Accounts)

Each account carries its own library. Pick the account in **Accounts**, then use the tabs under its profile.

1. **Posts & stories** shows downloaded videos, photos and stories. Double-click one to play it; right-click for more options.
2. **Recordings** lists your recorded lives.
3. **Chat logs** holds every connected live's chat, gifts and guests, saved as JSON lines and readable here.
4. **Removing an account** asks whether to remove its library too. If you tick the box, its posts, stories, recordings, chat logs, clips and exports go to the Recycle Bin; otherwise the files stay in your data folder.

## Settings
![Settings](images/dark_settings_notifications.png)

Every timer and switch is here, saved as you change it. See the [settings reference](settings.md).

## Tray icon
The icon changes with state:

| State | Badge |
|---|---|
| Someone is live | red dot |
| Recording | red dot with a white centre |
| Paused | amber |
| Offline (TikTok unreachable) | grey |
| Do not disturb | violet |

Right-click it for **Live now**, **Recent posts**, **Check all now**, **Pause**, **Do not disturb**, **Open downloads**, **Settings** and **Quit**.

## Keyboard shortcuts
| Keys | Action |
|---|---|
| `Ctrl+1` … `Ctrl+9` | Switch page |
| `F5` | Check all accounts now |
| `Ctrl+W` | Hide to tray |
