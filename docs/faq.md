# FAQ: how do I…?

Short answers, grouped by what you are trying to do. Each one says where to click.

Three things work almost everywhere and are worth learning first:

1. **The arrow and the three dots** at the end of a row: the arrow opens it, the dots open its menu. A right-click opens the same menu.
2. **Ctrl+K** jumps to any account, viewer, follower, page or action by typing a few letters.
3. **Hover** over any button or setting for a one-line tip.

## Contents

1. [Getting set up](#1-getting-set-up)
2. [Accounts](#2-accounts)
3. [Alerts](#3-alerts)
4. [Watching a live](#4-watching-a-live)
5. [Recording](#5-recording)
6. [Battles and games](#6-battles-and-games)
7. [Replaying a past live](#7-replaying-a-past-live)
8. [People: gifters, viewers and followers](#8-people-gifters-viewers-and-followers)
9. [Numbers for hosts](#9-numbers-for-hosts)
10. [Searching](#10-searching)
11. [Posts and stories](#11-posts-and-stories)
12. [Clips, reels and exports](#12-clips-reels-and-exports)
13. [Getting around](#13-getting-around)
14. [Storage, clean-up and privacy](#14-storage-clean-up-and-privacy)
15. [Updates](#15-updates)
16. [When something is wrong](#16-when-something-is-wrong)
17. [About the app](#17-about-the-app)
18. [Capturing and sharing](#18-capturing-and-sharing)
19. [Analytics and reports](#19-analytics-and-reports)
20. [Live helpers and host tools](#20-live-helpers-and-host-tools)
21. [Working with a team](#21-working-with-a-team)

---

## 1. Getting set up

### How do I install it?
The easiest way: download [TTHostKit-Setup.exe](https://github.com/tthostkit/tthostkit/releases/latest/download/TTHostKit-Setup.exe), open it and press **Install**. Windows shows a blue warning because the file is not signed with a paid certificate: click **More info**, then **Run anyway**.

Or paste this into PowerShell and press Enter:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

It installs the app, puts an icon on the desktop and in the Start menu, and starts it. See [Getting started](getting-started.md).

### Can I use it on a Mac?
Yes, as a **beta that has not been tried on a real Mac yet**. It is built and tested on GitHub's Mac machines only, so please report what you find. Open **Terminal**, paste this line and press Return:

```sh
curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
```

It puts TT HostKit in the Applications folder of your own user, where Launchpad and Spotlight find it. It asks for no password and installs nothing else. Run the same line again to update. To remove it, add ` -s -- --uninstall` to the end of the line; your recordings, data and settings are kept.

What is different on a Mac:

- It sits in the **menu bar** at the top of the screen, not in a tray.
- Alerts have a title, text and sound, but no buttons or picture, and the Mac lists them under "Script Editor". The first alert may ask you to allow notifications.
- Recording needs **ffmpeg**, which is not installed for you. With Homebrew: `brew install ffmpeg`.
- Recordings of the app itself carry the sound of the live, replay and post players only.
- The first time you record the app, the Mac asks to let TT HostKit record the screen: allow it in System Settings → Privacy & Security → Screen Recording, then start the recording again.
- The build is for Intel Macs. An Apple-silicon Mac runs it through Rosetta, which Apple offers to install.
- **Start with Windows** is called **Start at login**.

### I have two "TT HostKit" icons on my Desktop, or the icon does nothing. Why?
Your Desktop is shared between your PCs by OneDrive. An icon made on one PC points at that PC's files, so it does nothing on the other. From version 2.0.6 the installer leaves the other PC's icon alone and gives each PC its own, named **TT HostKit (name of the PC)**. Use the one with this PC's name, or the Start menu entry, which is never shared.

### Do I need a TikTok account?
No. Everything works on public pages without logging in. Signing in is optional; see [How do I sign in to TikTok?](#how-do-i-sign-in-to-tiktok)

### How do I make it start with Windows?
Settings → General → **Start with Windows**. **Start minimised to tray** decides whether the window opens or it starts quietly in the tray. This works in the Microsoft Store copy too.

### How do I keep it running when I close the window?
Settings → General → **Close button hides to tray**. With this off, closing the window quits the app. To quit from the tray, right-click the tray icon and choose **Quit**.

### How do I switch between dark and light?
Click **Light** or **Dark** at the bottom of the sidebar, or choose Settings → General → **Theme**.

### Can I use the app in my language?
Yes, if it is one of the 26: English, Gujarati, Nepali, Arabic, Bengali, Chinese (Simplified), Chinese (Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu and Vietnamese. Choose it in one of three places:

1. the first screen of the setup, the first time the app starts;
2. Settings → General → **Language**;
3. right-click the tray icon → **Language**.

The app changes at once, without a restart, and the phone app follows it. Arabic and Urdu are laid out from right to left. Dates, numbers and plurals follow the language. A window that is already open on its own, such as a replay or the co-pilot, shows the new language when you open it again. See [Language](user-guide.md#language) in the user guide.

### How do I get back to English?
Press the button marked **English** beside the Language list (Settings → General, or the first screen of the setup). It is always written in English, with a globe on it. Or right-click the tray icon → **Language** → **English**, the first entry.

### A translation is wrong. How do I fix it?
The translations were made by machine and have not yet been read by a native speaker of each language, so corrections are welcome. Two ways:

1. [Open an issue](https://github.com/tthostkit/tthostkit/issues) with the language, the text as the app shows it, where it is, and what it should say.
2. Change it yourself: each language is one file, `tthostkit/locale/<code>.json`, where every English text has its translation beside it. Correct the text and open a pull request. [The app in other languages](translating.md#8-translating-a-language) has the steps and the rules, such as keeping every `{placeholder}` as it is.

### Why is some text still in English?
A few things are left in English or as they came, on purpose:

1. **Chat, names, gift names and live titles** are shown as TikTok sends them. The app does not translate what people wrote, and your own notes stay as you typed them.
2. **A few of the system's own buttons**, such as Yes, No and Cancel, stay in English.
3. **Keywords you type.** Where a setting asks you to type a keyword from a list it shows, the keyword is the English word shown: the app understands only those.
4. **The names** TT HostKit, TikTok, Discord, Telegram, ntfy and ffmpeg, and file and folder names.
5. **The website, this help and the installer** are in English only.
6. **Old entries.** An alert already in Activity stays in the language it was written in.

If a whole sentence of the app itself is in English while the rest is translated, that translation is missing or was refused because it was faulty: please [report it](https://github.com/tthostkit/tthostkit/issues).

### How do I hide or pin the sidebar?
Click the pin at the top of the sidebar. Unpinned, it shrinks to icons and slides open when you hover.

### There are too many settings. Which ones matter?
Open Settings → **Essentials**: the two dozen most people need, on one page. Everything else is in its own section under **Advanced**. The search box looks at every setting and tells you how many it found.

### How do I hide parts of the app I never use?
Settings → Essentials → **Show these areas**. Switch off Browse, Analytics, Search, Activity, Recordings or the live co-pilot and it leaves the menu. Nothing is deleted; switch it back on at any time.

### How do I see the first-run setup again?
Settings → Essentials → **Run setup again**, at the bottom of the page. It changes the same settings as the Settings page.

### TikTok only works for me through a VPN. Anything to set?
Connect the VPN and the app uses it. If you use a proxy instead, enter it in Settings → Network → **Proxy**. When TikTok cannot be reached the sidebar says **Offline** and checks wait instead of failing.

### How do I sign in to TikTok?
1. Go to Settings → **TikTok account** and press **Sign in to TikTok**.
2. Sign in on TikTok's own page, which opens inside the app. The app never sees or stores your password.
3. Optional: switch on **Use my sign-in for checks** so downloads and checks use your session.
4. Optional: for an account that has blocked you, open it, **More → Overrides…**, and switch **Use my sign-in for checks** off there. That account is then read without your sign-in.

Sign out again from the same place.

---

## 2. Accounts

### How do I see only one account everywhere?
Pick it in the account switch at the top of any page, beside Back. Every page then shows only that account, until you press the **✕** beside the switch or pick **All accounts**. Alerts still come for every account. See [One account, or all of them](user-guide.md#one-account-or-all-of-them).

### How do I add an account to watch?
1. Open **Accounts** and press **Add account**.
2. Paste an @username or a profile link. You can paste several at once.

Only usernames and TikTok profile links are accepted. As you paste, the box says which accounts it will add and which pieces are not a username. The first check is silent: existing posts are noted, not announced.

### How do I keep an account at the top of every list?
Open it and press **Pin**, or right-click it → **Pin to the top of every list**. Pinned accounts come first in every list of accounts. **Unpin** from the same places.

### How do I add someone I see in a list?
Right-click them anywhere (a gifter, a follower, a guest, a chat name) and choose **Start watching this account**.

### How do I stop watching an account?
1. To pause it, open the account and switch **Monitoring** off, or right-click it and choose **Pause monitoring**.
*Changed in 2.3.1 (5 December 2026): the bin is now under **More** → **Stop watching and remove…** on the account.*

2. To remove it, open the account and press the bin icon. The box counts its saved files; tick **Also remove its library** and they go to the Recycle Bin. A folder with recordings marked Keep for ever stays where it is.

### How do I check an account right now?
Open it and press **Check now**, or right-click it and choose **Check now**. **F5** checks every account.

### How do I give one account its own settings?
*Changed in 2.3.1 (5 December 2026): **Overrides** is now under **More** on the account, here and in the answers below.*

Open the account and press **Overrides**. You can set its own check times, recording, downloads and alerts. Settings marked **per account** on the Settings page are the ones you can override.

### How do I see an account's follower history?
Open the account. The **Overview** tab has the follower chart; choose 24 hours, 7 days, 30 days or all.

### Why does an account show "Issue"?
Open it and read the line under the buttons. The usual causes are a wrong username, an account that went private or was removed, or TikTok limiting checks for a while. See [When something is wrong](#16-when-something-is-wrong).

---

## 3. Alerts

### How do I switch alerts off for one account?
Accounts → pick the account → **Overrides** → **Notifications** → switch **Alerts on** to Custom and turn it off. That account still appears in Activity; it just stops pop-ups and phone alerts.

### How do I give one account its own alert sound?
Accounts → pick the account → **Overrides** → **Notifications**. Switch **Which sound** to Custom and choose a Windows sound, **My own sound file** (a .wav you pick underneath) or **No sound**. **Hear its alert** at the top plays it. The sound for everyone else is in Settings → Notifications.

### How do I get alerts on my phone?
1. Install the free **ntfy** app from the Play Store or App Store.
2. In Settings → **Notifications**, scan the QR code with your phone and tap Subscribe.
3. Switch on **ntfy push to phone** and press **Send test to phone**.

If the test does not arrive, see [Phone alerts: when something is wrong](phone.md#phone-alerts-when-something-is-wrong).

### Can I use TT HostKit on my phone?
Yes, on your home Wi-Fi. Settings → **Phone app** → switch on **Phone app**, then point your phone's camera at the code and open the link. Your phone's browser shows who is live, every saved live with its recording and chat, gifters and analytics, and can start a recording. Nothing is installed and nothing goes to the internet. The step-by-step guide is [TT HostKit on your phone](phone.md#part-2-the-phone-app).

### Is the phone app a separate app? Can I open it on a tablet or another computer?
It is a companion to the app on your PC, not a separate app: the PC does the watching and recording, and the companion shows it. It is a web page your PC serves, so any modern browser on your home network can open it. A tablet scans the code like a phone. On another computer, press **Copy link** in Settings → Phone app, send the link to yourself, and open it there. See [Open it on a tablet or another computer](phone.md#open-it-on-a-tablet-or-another-computer).

### How do I pair a phone?
1. Settings → **Phone app** → switch on **Phone app**. If Windows Firewall asks, allow it on **Private** networks.
2. Put the phone on the same Wi-Fi as the PC.
3. Point the phone's camera at the code on that page and tap the link.

To put it on the home screen: in Chrome tap **⋮** → **Add to Home screen**; in Safari tap **Share** → **Add to Home Screen**.

### My phone cannot open the phone app. Why?
Almost always one of three things: the phone is on mobile data or a guest Wi-Fi instead of the PC's Wi-Fi; Windows Firewall is blocking it (allow **Python** on **Private** networks); or a VPN on the PC is hiding it from your home network (switch on the VPN's "allow local network access"). Every case, with its fix, is in [The phone app: when something is wrong](phone.md#the-phone-app-when-something-is-wrong).

### Can someone else open my phone app?
Only with a pairing key, and only from your own network. Your own key is inside the code you scan: do not share a photo of it. If it may have leaked, press **New key** in Settings → Phone app: that changes only your own code, so phones paired with it scan the new one, and people you added keep their own links. To let a helper in, do not hand over your code: [give them a link of their own](#how-do-i-let-a-helper-use-the-phone-app). The phone app can never delete anything, and with **Let the phone make changes** off it can only look.

### How do I replay a live on my phone?
In the phone app open **Replays**, tap a live marked **Recorded**, and press play. The chat, gifts and battles scroll in step with the video; tap any line, highlight or guest to jump there. Recordings saved as MP4 play on a phone.

### How do I choose what I get alerted about?
Settings → Notifications has a row for each kind of event, with one switch for Windows pop-ups and one for your phone. The events are: went live, live ended, new post, new story, guest joined, a watched account is a guest elsewhere, a watched person spotted in an audience, a keyword said in chat, nickname, bio or avatar changed, follower milestone, recording finished, a live that was not recorded, a post taking off, a planned live about to start, post downloaded, repeated errors, app update, weekly digest. Some rows are under **Advanced** on that page.

### How do I silence alerts for a while?
Click **Quiet** at the bottom of the sidebar, or right-click the tray icon and choose **Do not disturb**. Checks carry on; only the alerts stop.

### How do I get an alert when a word is said in a live chat?
Settings → Live → **Chat keywords to alert on**. Enter words separated by commas, for example your name or "collab". The comma of a Japanese, Chinese, Arabic or Urdu keyboard works as well as the ordinary one.

### How do I get an alert when a particular person turns up in someone's live?
Settings → **Guests & audience** → **Extra people to spot**. Enter their @usernames. People you already watch are spotted automatically. The app sees people who chat, gift, like, follow, share or rank; it cannot see silent viewers by name unless TikTok reports them joining.

### How do I get an alert when someone joins a live as a guest?
Guests of watched hosts are detected automatically. To be told about every guest, switch on Settings → Guests & audience → **Alert on every guest**.

### How do I change how fast it notices things?
*Corrected 5 December 2026: since version 2.2.1 lives are checked every minute by default, not every 2 minutes as the next line says.*

Settings → **Monitoring**. By default lives are checked every 2 minutes, profiles every 15, posts every 20 and stories every 30. Shorter times across many accounts risk TikTok limiting you.

Around the time of day an account usually goes live (from half an hour before to an hour after, going by its lives of the last four weeks) its live checks run twice as often, never more often than every 30 seconds. Switch this off with Settings → Monitoring → **Check more often near usual live times**. A single failed look for a live is tried again after 15 seconds; after repeated failures the longest wait is 10 minutes. While TikTok cannot be reached at all, the app tests the connection every 20 seconds.

**After updating to 2.2.1 my intervals changed.** Where your settings still had the old defaults (120 seconds for lives, 3600 seconds for the longest wait, 60 seconds for the connection test), they moved to the new ones once. A value you had chosen yourself was left alone, and you can set the old values back in Settings → Monitoring.

### I get no pop-ups on Windows. Why?
Check Windows Settings → System → Notifications → TT HostKit, and turn off Do Not Disturb or Focus. Then press **Test Windows toast** in Settings → Notifications.

---

## 4. Watching a live

### How do I watch a live?
1. Open **Live**. People who are live are at the top of the list.
2. Click one. The video plays on the left with tabs on the right.

A **Watch** button also appears on the Dashboard, in the alert, and in every right-click menu while someone is live.

### What are the tabs beside the video?
| Tab | What it shows |
|---|---|
| Chat | Comments, gifts, follows and joins as they happen |
| Gifts | Every gift, newest first |
| Top gifters | Everyone who has gifted since the app connected, with diamonds, gifts and share |
| Ranking | TikTok's own leaderboard for the room |
| People | Everyone seen in the room and what each did |
| Guests | Who is on screen with the host |
| Stats | Watching now, peak, total viewers, time, comments, gifts, diamonds, gifters, follows, likes |

### How do I see the top gifters and full numbers for a whole recorded live?
Open the replay and choose the **Whole live** tab. It has the final numbers, the full gifter ranking, how gifting was spread, the biggest gifts, gift types, battles, games and the most active chatters. On the **Top gifters** tab, switch from **Up to this moment** to **Whole live** for the final ranking.

### Why is Top gifters different from Ranking?
They measure different things. **Top gifters** is the app's own count of diamonds from gifts it saw after it connected. **Ranking** is TikTok's leaderboard in TikTok's points, which can include giving from before the app joined. TikTok sends only its current top few; the app keeps everyone it has ranked.

### Can I see everyone who is watching?
No tool can list every silent viewer. The **People** tab lists everyone TikTok reports: people who chat, gift, like, follow, share, join or rank. Filter it by Gifters, Chatters, Followed or shared, Likers, or Only watched.

### How do I look someone up from the chat?
Click or right-click their name in the chat. The menu offers their profile, their Gifter profile, their comments and gifts, and Start watching.

### How do I mark a moment to come back to?
Press **Mark** in the viewer, or **Ctrl+M**. Marks show as highlights for that live.

### How do I open their TikTok page?
Press **Profile**, or the compass button in the viewer. It opens in the app's own browser (the **Browse** page).

### How do I have the viewer open by itself when someone goes live?
Settings → Live → **Auto-open live viewer**. Use Overrides to do this for one account only.

---

## 5. Recording

### How do I make recordings take less space?
Settings → Live → **Make recordings smaller**. After a live ends the app encodes the recording again at the level you pick: Light, Balanced, Strong, Smallest, or Custom with your own numbers. It uses the processor for a while and never touches a recording until the smaller one is complete. To do it for one account only, set it in that account's Overrides → Live & recording.

### How do I keep only the last few recordings of an account?
Settings → Live → **Recordings to keep per account**. 0 keeps them all. With 5, the sixth-newest and older go to the Recycle Bin after each new recording. Each account can have its own number in its Overrides.

### How do I record a live?
Press **Record** in the viewer. The button shows clearly when recording is on. Press it again to stop.

### How do I record every live automatically?
Settings → Live → **Auto-record lives**. To record only some accounts, leave this off and switch it on in each account's **Overrides**.

### Where do recordings go?
`Recordings\<username>` inside your data folder. In the app: the **Recordings** page lists every recording of every account, and an account's own **Recordings** tab lists its own. About → Locations shows the folder.

### What do I need for recording?
ffmpeg. If recording does not start, run `winget install Gyan.FFmpeg`, or set the path in Settings → Live → **ffmpeg**.

The Microsoft Store copy never installs ffmpeg itself (Store apps may not download programs), so on that copy install it once with the line above.

### How do I stop recordings filling my disk?
1. Settings → Live → **Maximum recording length** and **Stop recording below free space**.
2. [Data management](#how-do-i-free-up-space) can remove recordings older than a number of days, or keep recordings under a size.

### Can I restart the app while it is recording?
Yes. Quitting from the tray, or restarting after an update, finishes the recording file first. A new file starts when the app reconnects, and Replay joins both on one timeline.

### Where do I see every recording?
Open **Recordings** in the menu (Ctrl+5): every recording from every account, newest first. Search by name or date, or pick one account. **Play** opens it with its chat and gifts.

### How do I know recording is working?
Recordings → **Status and missed lives**. The card says **Recording**, **Armed** or **Not armed** in one sentence, lists which accounts are recorded by themselves and why the others are not, and shows the free space on the recordings drive.

### How do I make sure a recording is never deleted?
On the **Recordings** page select it and press **Keep for ever** (it is also in the three-dots menu, and on an account's Recordings tab). No clean-up removes it, or the chat and gifts of its live, whatever the rules say, and "Recordings to keep per account" skips it. Deleting it by hand asks you about it by name first.

### How do I know a live was not recorded?
You get an alert that says why, for example the disk was full or ffmpeg was not found, and the live is listed under **Recordings → Status and missed lives** and on the Dashboard. A live recorded only in part is listed too, with what is missing.

### The app was closed last night. Did I miss a live?
The app cannot know, so it says so: accounts you record get a "may have been missed" note with the times it was closed, under Recordings → Status and missed lives. It is noted only when the app was away for twenty minutes or more, and there is no alert for it.

### How do I get one recording onto my phone?
On the Recordings page press the three dots on the recording → **Send to phone…** and scan the code with a phone that is paired with the phone app, on the same Wi-Fi. It plays there and the phone's browser can save it. There is no key in that code, so a phone that is not paired is asked to pair first. The phone app must be switched on.

---

## 6. Battles and games

### How do I see the score of a battle?
Open the live. When the host is in a battle a score bar appears above the video with both scores, the time left and each side's top supporters. It shows the result when the battle ends.

### What about team battles?
The bar treats each team as one side, named by its hosts, with the team totals and each host's own points underneath. With three or more hosts or teams it becomes a ranked list. TikTok names the hosts when a battle starts, so if you join mid-battle an unnamed host shows as "Host" with the end of their id until the next battle begins.

### What is the board in a multi-guest live?
When several people are on screen, TikTok gives each of them points. The app shows them as a ranked board above the video: everyone on screen, best first, with the host marked.

### Are scores saved?
Yes, with the chat, from version 1.4.0 (battles) and 1.5.0 (multi-guest points). Replay shows them at the moment being played, and a past live's **Stats** tab lists its battles and games. Lives saved by older versions have no saved scores.

---

## 7. Replaying a past live

### How do I replay a past live?
1. Open **Live** and pick the account (offline accounts are listed under the live ones).
2. Choose **Past lives** and open the live: press the arrow at the end of its row, or double-click it.
3. The **Replay** tab plays the recording with the chat and gifts moving in step.

You can also open a recording on the **Recordings** page, or right-click any past live and choose **Replay with chat and gifts**.

### What can I do in Replay?
1. Click any line to jump the video there.
2. Use the timeline: purple is recorded, yellow marks are the biggest gifts, blue are guests joining, red marks a battle starting or ending. Point near a mark to read what it is; click to jump to just before it. The key under the bar names the colours.
3. Use the same tabs as a live. Each shows the live as it stood at the moment being played, so Top gifters and Ranking fill up as the recording plays.
4. Filter the chat by kind, or search it.
5. Change speed up to 4×. **Space** plays and pauses; **Left** and **Right** move 10 seconds.

### What if the live was not recorded?
Replay still works. It steps through the chat and gifts on their own clock, without video.

### Where is the top gifters list for a whole live?
Open the past live and click the **Gifts** tab beside Replay. **Top gifters** is the first table. In Replay itself, the **Top gifters** tab shows the ranking up to the moment being played.

### How do I jump straight to a gift, a guest or a highlight?
Double-click it in the past live's **Gifts**, **People** or **Stats** tab. Replay opens at that moment.

### How do I see a past live's numbers?
The past live's **Stats** tab: time live, peak viewers, comments, diamonds, estimated earnings, new followers, a minute-by-minute chart, battles, games and highlights.

---

## 8. People: gifters, viewers and followers

### How do I learn everything about one gifter?
Right-click them in any list and choose **Gifter profile**. It shows:

1. their segment (whale, regular, new, lapsed, one-time, occasional) and whether their giving is rising or fading;
2. diamonds, estimated value, rank and share, lives they gave in, average per live and biggest gift;
3. when in a live they usually give, and how much during battles or with a guest on screen;
4. a live-by-live table and their favourite gifts.

Choose **All time**, 90, 30 or 7 days, or **One live** at the top; every number follows.

### How do I see who my biggest supporters are?
Analytics → Gifters → **Gifters** lists every gifter with segment and trend; filter by segment or search by name. Gifters → **Supporters** lists everyone who gifted or chatted.

### How do I see who is giving more, and who is slipping away?
Analytics → Gifters → Gifters has **Rising**, **Slipping away** and **New gifters** lists, and **Who comes back**: of each live's first-time gifters, how many gave again.

### How do I find supporters who stopped coming?
Analytics → Gifters → Supporters → **Gone quiet** lists top supporters who missed your recent lives. Set how many in Settings → Insights & clips → **Gone quiet after**.

### How do I keep a private note about a viewer?
Analytics → Gifters → Supporters → open the viewer and type in the note box. Notes stay on your PC, unless you switch on **Show notes about viewers in the phone app** (Settings → Phone app); then everyone paired with the phone app can read them. The box says which it is: "Private note (only on this PC)" or a note that paired people can read.

### How do I see an account's followers and following?
Open the account and choose **Followers** or **Following**. The list shows 100 at a time with **Show more**, and **Search** reaches the whole list. **No longer listed** shows people who left.

### How do I export followers to a spreadsheet?
Open the account → Followers (or Following) → **Export CSV**.

### Why does the follower list hold fewer people than the profile says?
TikTok hands out only part of a big list, and a different part each time. The app keeps everyone it has been given. For that reason nobody is marked "no longer listed" unless nearly the whole list came back.

### How do I open someone's TikTok profile?
Right-click them and choose **View profile** (inside the app) or **Open profile in web browser**. Double-clicking a follower or a ranked viewer does the same.

### How do I see everything one person said or sent?
Right-click them and choose **Find their comments and gifts**. Search opens on that person across every saved live.

---

## 9. Numbers for hosts

Everything here is worked out from lives the app was connected to. Watch your own account to get your own numbers.

### How do I see how my lives are going overall?
Analytics → Host → **Scorecard**. It gives the takeaways in plain sentences, eight key numbers with recent-against-earlier change, a live-by-live chart you can switch between nine measures, every live in one table, audience loyalty and your battle record.

### How do I see one live's report?
Analytics → Host → **Broadcasts** → click the live; its report shows underneath. Or open it from Live → Past lives.

### How do I see what gifts I receive?
Analytics → Gifters → **Gifts**: totals and value, top gifters, gift types, biggest gifts, gift sizes, when gifts arrive, streaks and gifter segments.

### How do I see which live or post brought followers?
Analytics → Audience → **Followers**. Each gain or loss is credited to the last live or post before it. The follower list is re-read about once a day, so a change is known only to within that time.

### How do I see how a post is doing?
Analytics → **Posts**. Scoreboard compares every post with your usual, and **Post by post** shows one post's curve. Views and likes are sampled over time, so the curves build up from the day you start.

### How do I see which guests help?
Analytics → Audience → **Guests** compares each guest's time on screen with the rest of the same live, and shows the audience shared between hosts you watch.

### How do I find my best time to go live?
Analytics → Host → **Best times**: a week-by-hour heatmap. An hour needs at least 10 minutes of live time to count.

### How do I use the co-pilot during my own live?
Press **Co-pilot** in Analytics, or the eye button in the viewer. A small window stays on top showing unanswered questions, returning supporters, first-time chatters and your goal. Click a question once you have answered it. Set your goal in Settings → **Live co-pilot**.

### How do I get the weekly digest?
Press **Weekly digest** in Analytics to make it now. It is also made on the day and time in Settings → **Weekly digest**, and the headline can go to your phone.

---

## 10. Searching

### How do I find a comment, gift or person in any saved live?
Open **Search**. Type words, then narrow it:

1. by kind: chat, gifts, follows, guests or battles;
2. by account and by period;
3. by person (**From**);
4. by gift size (**Gifts from N diamonds**).

Double-click a result to replay that exact moment. **Export CSV** saves the results.

### How do I find the biggest gifts across all my lives?
Search → **Gifts** → set **Gifts from 500 diamonds** (or any size).

### How do I search what the app noticed, not what was said?
Open **Activity** and use its filters and search box. Right-click an entry for **Replay this moment of the live**.

### How do I jump to an account or page quickly?
Press **Ctrl+K** and type. It finds accounts, viewers, followers, pages and actions.

---

## 11. Posts and stories

### How do I save new posts automatically?
It is on by default: Settings → Posts → **Auto-download new posts** and **Auto-download stories**. Stories vanish after 24 hours, so every story found is saved.

### How do I save posts that existed before I added the account?
Settings → Posts → **Download existing posts at first check**, before adding the account. For an account already added, right-click any post and choose **Download all not yet saved**.

### How do I save or open one post?
Right-click it for **Open**, **Save a copy to…**, **Show in folder**, **Download now**, **Open in browser tab** and **Copy link**.

### How do I watch a post inside the app?
Open **Browse**, pick the account and click a video. It plays in the panel on the right.

### Where are saved posts?
`Downloads\<username>` in your data folder, or the account's **Posts & stories** tab.

### How did a post do against my usual?
Analytics → Posts → **Scoreboard** lists every post with its views, likes and like rate, and its views after 1 hour, 24 hours and 7 days, each marked above, below or usual. Your usual is the middle value of the account's 20 most recent other posts at the same age. See [Posts: scoreboard, growth and best time](user-guide.md#posts-scoreboard-growth-and-best-time).

### Why does a post show – instead of its views after 1 hour or 24 hours?
The app notes each recent post's views about every hour and works the number out between the two readings around that moment. If it was not running then, or the post was already old when you added the account, there is no reading near enough, so it shows – and does not guess.

### Why is nothing marked above or below?
A post is compared with at least 5 other posts that have a reading at the same age. Until the account has that many, the scoreboard shows the numbers without a verdict. Change the 5 in Settings → Goals & reports → Analytics.

### Is a post still growing, or finished?
Analytics → Posts → **Growth**. A post is finished when its latest 24 hours of readings added under 2% to its views. The view also shows how long finished posts took to reach 95% of their views, and a curve for each of the newest posts.

### What is the "post is taking off" alert?
A post between 1 hour and 3 days old has at least 3 times the views your posts usually have at the same age. You are told once per post, on the PC and on your phone. Turn it off, or off for one account, in Settings → Notifications → **A post is taking off**. Change the 3 in Settings → Goals & reports → Analytics → **Posts: taking off means**.

### When is the best time to post?
Analytics → Posts → **Best time to post** compares the day of the week and the hour of posting with views at 24 hours. A best day or hour is named only when at least two have 3 posts each; before that it says "not enough posts yet". It shows what has gone well so far, not what caused it.

---

## 12. Clips, reels and exports

### How do I cut a clip from a live?
Analytics → Host → Broadcasts → pick the live → press **Clip** beside a highlight. The live must have been recorded. Set the lead-in and lead-out in Settings → Insights & clips.

### Do clips with captions use what I said?
No. In a replay, **Clip with captions…** burns in the saved chat of that stretch, up to ten minutes. The app has no speech-to-text. It needs a recording and ffmpeg.

### How do I make a highlight reel?
Analytics → Host → Broadcasts → pick the live → **Highlight reel**. It cuts the best moments into one vertical video. Set its length and captions in Settings → Insights & clips.

### What can I export from a live?
Analytics → Host → Broadcasts → **Export**: the broadcast report (HTML), a chapter list, highlight markers (CSV), DaVinci Resolve markers (EDL), the chat as subtitles (SRT) and the chat and gifts (CSV).

### How do I export a list?
Right-click any list or table in the app and choose **Export this list (CSV)**. The whole list is saved, including rows behind "Show more". **Copy this list** puts it on the clipboard, ready to paste into a spreadsheet. Top gifters, Ranking, People and the Whole live tables also have an **Export** button.

### How do I export the chat and gifts of a replay?
In Replay, right-click the Chat list or the Gifts list → **Export this list (CSV)**. Each row has the time into the live, the date and time, who, what and the diamonds. The Chat list exports what its filter and search are showing.

### Where do exports go?
The `Exports` folder in your data folder. The app opens the folder when an export finishes.

---

## 13. Getting around

### What does right-click do?
| Right-click on | You get |
|---|---|
| An account | Watch, record, past lives, details, posts, followers, insights, gift analysis, profile, copy username, check now, pause |
| A person | View profile, open in web browser, copy username, Gifter profile, supporter history, their comments and gifts, start watching |
| A past live | Replay, numbers, gifts, people, own window, exports, show the recording |
| A recording | Play with chat and gifts, your video player, show in folder, send to phone, keep for ever, delete |
| An activity entry | Replay that moment, the live's gifts and people, open the post or file, plus the person and the account |
| A post or recording | Open, save, download, show in folder |

### What are the arrow and the three dots at the end of a row?
The arrow opens the row: it plays the recording, opens the live, or jumps to that moment. Double-click and Enter do the same. The three dots open the row's menu, the same one a right-click opens. One click only selects the row. In Replay's chat and gift lists one click jumps to that moment.

### What are the keyboard shortcuts?
| Keys | Does |
|---|---|
| Ctrl+K | Jump to anything |
| Ctrl+1 to Ctrl+9 | Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings (the menu from the top) |
| Ctrl+0 | About |
| Ctrl+Shift+G | Logs (also a button on the About page) |
| F5 | Check every account now |
| Ctrl+M | Mark this moment in a live |
| Space, Left, Right | In Replay: play or pause, back or forward 10 seconds |
| Ctrl+W | Hide the window |
| Esc | Close a Replay or profile window |

### What is in the tray menu?
Right-click the tray icon for: open the app, who is live, recent posts, check all now, pause monitoring, do not disturb, open downloads, settings, language and quit.

### A list stops at 100 people. How do I see the rest?
Press **Show more** under the list for the next 100.

### How do I sort a list?
Click a column heading. Click again to reverse, and a third time for the original order. The whole list is sorted, including rows behind "Show more".

### How do I make a column or a panel wider?
Drag the edge of a column heading; double-click it to fit. Drag the gap between two panels (the list and what it opens) to resize them; the app remembers where you left it.

### How do I see what is behind a number?
Right-click the row → **Details**. On a person: every gift, comment and follow of theirs in the live or lives on show. On a gift type: who sent it. On a gift size band, a highlight or a battle: everything inside it. Double-click a row in Details to play that moment.

---

## 14. Storage, clean-up and privacy

### Where are my files?
About → Locations lists every folder. The default data folder is `%LOCALAPPDATA%\TTHostKit\Data`; change it in Settings → Storage. Settings live in `%APPDATA%\TTHostKit\settings.json`.

### How do I free up space?
1. Open About → **Manage data** (or Ctrl+K and type "manage").
2. Tick a kind of data and say how old it may get. You can also cap the space recordings take.
3. Read **Would be removed**, then press **Clean up now**.

Files go to the Recycle Bin. Temporary files, logs and database entries are deleted for good. Files being written are never touched.

### How do I clean up automatically?
In **Manage data**, set the rules, press **Save these rules** and switch on **Automatic clean-up**. It is off until you switch it on, and it removes only what your saved rules say.

### How do I clean up one account only?
In Manage data, choose the account under **Apply to**.

### How do I delete saved chats?
Open the account → **Chat logs**, select one or more and press Delete, or use the menu to remove old ones or all of them. They go to the Recycle Bin. Removing a live's chat removes it from Replay, Search and Analytics.

### A viewer asked me to remove their data. How do I do that?
1. Right-click them in any list (chat, gifters, supporters, followers, guests, search results), or press the three dots on their row, and choose **Erase this person's data…**.
2. Read what the app holds about them: their chat lines and gifts, their place in guest lists and rankings, their follower list entry, your note about them with its earlier versions, their saved picture.
3. Press **Erase**.

It is deleted for good, not moved to the Recycle Bin. Everyone else's lines stay exactly as they were. If the box says a live is still on, erase again after that live ends: the chat of a running live is not touched.

**Do not store this person again** is ticked for you. With it the app leaves them out of every later live, list and alert. To know them it keeps a scrambled mark of their TikTok ID, not their name. They still show in the live viewer while a live runs; nothing of it is saved.

### What stays when I erase a person?
1. Recordings, clips, screenshots and cards. A video or a picture cannot have one person taken out of it; delete the file if it shows them.
2. Files you exported. The box tells you how many files in `Exports` name them.
3. What other people typed about them in chat.
4. The totals of a live, such as its diamonds and comments. They are plain numbers.
5. Anything already sent: a report, a Discord or Telegram alert, a file made for another PC.

The copies of the database in `Backups` are cleaned too: the daily ones, and the ones kept when you imported a file from another PC (with "before-import" or "replaced" in their names).

A person is found by their TikTok ID, so someone else with the same display name is never touched. An account you watch is not erased this way: [remove the account](#how-do-i-stop-watching-an-account) instead.

### How do I store an erased person again?
Right-click them (in the viewer of a live they are in) and choose **Store this person's data again…**. What was erased does not come back.

### What is saved for each live?
Every comment, gift, follow and share; likes per person; guest changes; battle and game scores; TikTok's ranking; the viewer count over time; and everyone seen in the room. People joining one by one are not saved unless you switch on Settings → Live → **Log viewer joins**.

### Does anything leave my PC?
Only these:

1. requests to TikTok;
2. the username of a live being joined, to the signing service (Euler Stream) that the live-chat library uses to open the chat;
3. requests to GitHub for update checks, and to the Python package index when the app or its download tools update;
4. alerts you choose to send to ntfy;
5. alerts you choose to send to your own Discord channel or Telegram chat. Both are off until you set them up.

There is no telemetry. The phone app is served by your own PC to your own network and sends nothing to the internet. A report, a thank-you list or a file for another PC leaves only when you send it yourself. The [privacy page](https://tthostkit.github.io/privacy.html) has the full statement.

### How do I move everything to a new PC?
Settings → Storage → Move to another PC. Make a file on the old PC, copy it over, import it on the new one and restart. It copies once; it is not a sync.

### Does importing merge with what is on the PC?
No. It replaces the accounts, lives, posts, activity and people there, after keeping a copy of the old database in Backups. Recordings, chat files and posts already there are never deleted or overwritten.

### What is inside the file I move, and is it private?
The database, your settings, the watched accounts' pictures and what you ticked: chat, posts, recordings. It is an ordinary zip file with no password, and it holds other people's names, comments and gifts and your notes about viewers. Keep it private and delete it after the move. Your phone pairing key, the phone app's settings and the list of people who can connect are never in it; alert keys only if you tick them. Importing a file leaves the phone pairings of that PC as they were.

---

## 15. Updates

### How do I update the app?
About → **Check for updates**, then **Install update**. Your data and settings are kept. The app can also check by itself: Settings → Updates.

### How do I know an update is the real one?
The app checks it for you. Each release's list of checksums is signed with the project's key; the app refuses an update whose list is not signed with it, then checks the download against the list. If either check fails, nothing is installed. This starts with version 2.2.0: older versions check the checksum only. The installer file you download yourself is not checked by anything; you can compare it with `SHA256SUMS.txt` by hand. See [Updating](updating.md).

### How do I update the download tools?
About → **Update download tools**. This fixes most problems that appear after TikTok changes its site.

### I installed it from the Microsoft Store. How is it updated?
By the Store, like any Store app. In the Store copy the app's own update check and its updates of the download tools (yt-dlp, gallery-dl) are switched off, and About says **Updates come from the Microsoft Store**: Store rules do not let an app download new code, and a Store app's files cannot be changed. New download tools arrive with each Store update.

### Can I switch between the Store copy and the copy from this website?
Yes. Both keep settings, recordings and statistics in the same folders, so either one finds what the other saved. Removing the Store copy does not delete them. The Store copy is signed by Microsoft, so Windows shows no blue warning when you install it.

### How do I see what changed?
Read the [changelog](../CHANGELOG.md) or the [releases page](https://github.com/tthostkit/tthostkit/releases).

---

## 16. When something is wrong

### How do I check that everything works?
About → **Test with TikTok**. It checks every account, connects to a live if one is on, and records for a short while. It needs TikTok to be reachable.

### The sidebar says Offline. What do I do?
TikTok cannot be reached. Connect your VPN or check your proxy. The app retries by itself and carries on when TikTok answers.

### It says TikTok is limiting checks. What does that mean?
TikTok is answering without data for now, usually because too many requests came from your connection. The app rests those checks, for longer each time, and tries again by itself. Lives, chat and recording usually keep working. Raising the check times in Settings → Monitoring helps.

### A guest shows as a number. Why?
TikTok sends guests as user ids. The name fills in once they chat, like or rank, and is remembered for later lives.

### Where do I see what the app is doing?
About → **Open logs**, or **Ctrl+Shift+G** from anywhere. The files are in `Logs` in your data folder; **Open log folder** on About opens it.

### How do I reset my settings?
Close the app, rename `%APPDATA%\TTHostKit\settings.json` and start the app again. Your data is not touched.

### Where do I report a problem?
[Open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) with the version from About, what you did, what happened, and the last lines of the log. Remove any usernames you do not want public. More fixes are in [Troubleshooting](troubleshooting.md).

---

## 17. About the app

### Can it watch private accounts?
No. A private account is reported as private, and nothing about it can be read.

### Is the money figure exact?
No. It multiplies diamonds by the value you set, as an estimate. TikTok's payout to a creator is different.

### Do the numbers cover a whole live?
They cover what the app saw while it was connected. Anything before it joined, or while it was disconnected, is missing.

### Is this affiliated with TikTok?
No. It is an independent tool. Use it responsibly, and respect creators' rights and privacy.

---

## 18. Capturing and sharing

### How do I take a screenshot of the app?
Press **Ctrl+Shift+S** in any window of the app, or click **Capture** at the bottom of the sidebar → **Screenshot**. The window in front is saved as a PNG in `Screenshots/<account>` and copied to the clipboard.

### How do I record the app with sound?
Press **Ctrl+Shift+R**, or Capture → **Record**. A small red badge with a timer and a stop button appears over the title bar; it is not in the recording. Press the shortcut again or the stop button to finish. The MP4 is saved beside the screenshots. Sound is whatever the PC is playing; switch it off with Capture → **Record sound**.

### How do I record in TikTok's shape?
Capture → **Recording shape** → 9:16. For a picture that fills the frame, turn on **Presentation mode** first.

### What is presentation mode?
Capture → **Presentation mode**, or **Ctrl+Shift+P**. The sidebar goes, the text gets bigger and the window becomes 9:16, so a recording is already TikTok-shaped and readable on a phone. **Esc** leaves it.

### How do I capture just one panel?
Right-click any board (Top gifters, a chart, the scorecard) → **Save as image** or **Record this**. Nothing else on the screen is in the result.

### How do I make a thank-you card for my top gifters?
Analytics → Host → Broadcasts → pick the live → **Export** → **Share card** → **Top gifters card**. The picture is saved, shown in a preview, and copied to the clipboard together with a drafted caption. Gifters appear with their profile pictures.

### What other cards are there?
**Battle result**, **Live recap** and **Milestone** (a follower milestone, or a new peak-viewer record). **Animated card** makes short videos: a leaderboard race, a diamond count-up and a battle score replay.

### How do I get everything for a post in one go?
Export → **End-of-live pack**. One folder with the recap card, the top gifters card, the captions and, when the live was recorded, the highlight reel.

### How do I change the size of cards?
Settings → Capture → **Card size**: 9:16 for TikTok, Reels and Shorts, 1:1 for a feed post, 16:9 for YouTube.

### How do I put my colours and credit on everything?
Settings → Capture → **Brand kit**: two colours, your editor's credit and the hashtags for captions. Each account can have its own (Accounts → the account → its own settings). Screenshots, panel pictures and recordings of that host get a slim strip with the host's picture, handle and your credit.

### What is the TikTok safe-zone guide?
It marks where TikTok's own buttons and caption sit on a vertical video. Turn it on from the Capture menu or on a card preview. It is a guide only and is never in a saved file. The zones are approximate: TikTok publishes no exact figures.

### How do I save the moment that just happened in a live?
Press **Ctrl+Shift+L** (Capture → **Save the last 30 seconds**). It cuts the last 30 seconds out of the recording that is already running into `Clips/<account>`. The live must be being recorded; the app says so when it is not. The length is in Settings → Capture.

### Where are gifters' pictures from?
The app saves each gifter's picture as their gift arrives. For lives saved before version 1.9.0 it tries TikTok's link from that time; those links expire after a few days, so older gifters may show an initial instead.

---

## 19. Analytics and reports

### How is the Analytics page laid out?
Six lenses along the top: **Overview**, **Host**, **Posts**, **Gifters**, **Audience** and **Reports**, each with its own views underneath. Every view has the same shape: the question, the answer in a sentence or two, the headline numbers, one chart, then the tables.

### Where do I start in Analytics?
Pick a lens. It opens on a **Summary**: the headline answers of that lens, one chart, and every view listed with what it says. Press **See more** or **Open** to read a view in full.

### Some Analytics buttons are missing in a small window. Where did they go?
Into **More** at the end of the bar (compare, the value of a diamond, Goal), tabs into **More views** at the end of the tab row, and lenses into **More lenses**. Nothing is removed: widen the window and they come back to the row.

### How do I look at one period, or compare two?
Pick the period beside the lenses (all time, the last 7, 30 or 90 days, this month, last month, this year, or **Custom dates…** for any two dates). **Compared with the period before** adds each number's change against the period just before it. Every view on the page follows both.

### How do I see gifting over a period, for one account or all of them?
Analytics → Gifters → **Over time**. Pick the period on the bar. You get diamonds, value, gifts and gifters by day, week or month (**Steps** changes the cut), the top gifter of each step, and who gave across the period. **All accounts together** adds every account up, and the two tables at the bottom put every account you have added side by side. It counts the gifts the app saw while connected to each live.

### How do I set what a diamond is worth?
Click the diamond-value button on the Analytics bar (in a narrow window it is under **More**). Set the value and the currency symbol, for every account or only for the one on show. The same two are in Settings → Insights & clips. Every money figure in the app uses them. It is an estimate: TikTok's real payout varies.

### How do I set a monthly goal?
Analytics → **Goal**. Set diamonds and new followers for the month. Overview → **Goals** then shows where you are, where the month will end at this rate, and how many more lives it takes.

### Who should I try to win back?
Analytics → Gifters → **Win back**: regular gifters who have missed the last three lives or more, ranked by what they used to give. **Lifecycle** shows how long gifters stay and when they tend to stop.

### When do gifts come, and what are battles worth?
Gifters → **Gift timing** shows the best part of a live and how much came during battles or with a guest on screen. Host → **Battles** compares diamonds a minute in and out of battles, by opponent, and lists gifters who give only in battles.

### Is my audience building or churning?
Audience → **Loyalty**: of the people first seen in a week, how many were back the weeks after. **Funnel** shows how many viewers chat, follow and gift. **New followers** shows how many people who followed came back.

### What should I repeat, and how long should I go live?
Host → **What to repeat** ranks your lives by day, time of day, length, and whether there was a battle or a guest. **Length** shows where diamonds a minute fall away.

### What do people talk about in chat?
Host → **Chat topics**: the words used most (by at least two people) and the questions asked, with what is rising against the period before.

### How do I compare several hosts?
Reports → **Hosts side by side**: one row per watched host on the same measures, each with its own diamond value.

### How do I get a report to send?
For a period: Reports → **Make the report** opens a one-page report for the account and period on the bar; **Save as PDF** saves it as a PDF. A monthly report is also made by itself early each month (Settings → Goals & reports). For one live, see [How do I send the host a report of one live?](#how-do-i-send-the-host-a-report-of-one-live)

### What are the alerts about unusual lives?
After a live the app tells you if it was a record, far below your usual, or brought a top gifter back after a gap. Choose which you get in Settings → Notifications.

### How far back do these go, and what do they miss?
They cover every saved live in the period. Numbers cover only what the app saw while connected. Loyalty and New followers need lives in at least two different weeks before they say anything.

### How do I thank the people who gave in my last live?
Analytics → Gifters → **Thank-you list**. It lists the top givers, first-time givers, people who came back and new followers of the newest live, with three **Copy** buttons: a short text for a caption, a longer one for a pinned comment, and the @handles alone. The Dashboard's **Supporters to thank** has a quick copy too. The app posts nothing; you paste it.

### How much did I make each month?
Analytics → Reports → **Income by month**: lives, hours, diamonds and their estimated value for each month, with the platform's share and agency's fee if take-home is switched on. Save it as a spreadsheet or a page to print. It is an estimate from the gifts the app saw, not TikTok's payout; the last column counts lives the app saw only in part.

### Can I bring in my numbers from TikTok Studio?
Yes, from a file. Download a CSV or XLSX from TikTok Studio's analytics pages, then Analytics → Audience → From TikTok Studio → **Import from TikTok Studio…**. Check the preview: the app was written without a sample of TikTok's files, so it shows every column and asks what each is before it stores anything. Imported numbers are marked as imported, and **Remove imported numbers…** takes them out again. See the [guide](user-guide.md#numbers-from-tiktok-studio).

---

## 20. Live helpers and host tools

### Why are an account's followers not syncing, and how do I see what it is doing?
Open the account → Followers. The line under the count says what is happening: reading now (with a spinner, a running count and a progress bar), when the next read is due, or why it is waiting (TikTok cannot be reached, TikTok is limiting list reads, monitoring is paused, the list is switched off or private). Lists are re-read once a day by default; **Sync** reads now. The sidebar and the account header show the same while any check is running.

### How do I get warned when the room is emptying?
The co-pilot's **Alerts** panel warns when viewers or the chat rate fall by a set share within a set time. Settings → Live helpers → Drop alerts sets the share, the time, the quiet period after a warning, and whether to watch viewers, chat or both.

### How do I know when a top supporter arrives?
The co-pilot says so once when someone in the segments you chose joins or first speaks, with an optional sound. Settings → Live helpers → Supporter arrives. TikTok does not send every join in a large room, so an arrival can show at their first comment or gift instead.

### What is the line under the battle bar?
The gap, how fast each side is scoring, and what you need a minute to draw level. The closing seconds are highlighted. Settings → Live helpers → Battles sets the length of that window.

### What do I get after every live?
A digest: the top moments, the biggest drops in viewers, anyone new among your top gifters and up to five suggestions. It is saved in Exports and appears on Activity. Settings → Live helpers → After a live.

### How do I put a goal bar, leaderboard or recent gifts in OBS?
Settings → Live helpers → **Overlays for OBS**, then restart the app. Open `http://127.0.0.1:8765/` for the addresses (goal bar, leaderboard, recent gifts, poll and winner) and add one as a Browser source. They work on this PC only and use your brand colours.

### How do I see what I keep after the platform and my agency?
Settings → Goals & reports → Take-home: set the platform's share and the agency's fee. Analytics → Overview then shows take-home beside estimated value.

### Can the live goal move up by itself?
Yes. Settings → Goals & reports → "Raise the live goal when it is reached", with the step and an optional limit.

### How do I message a supporter who has gone quiet?
Right-click them → **Copy a message for them**. Your own template is filled in and copied; paste it where you want to send it. The app does not send anything.

### Do posts lift the next live, and what gap works best?
Analytics → Posts → **Posts and lives** compares the live after each post with your usual, and shows which gap between posting and going live has gone best, with how many posts that rests on.

### How do I compare myself with one other host?
Analytics → Reports → **Rival**. Choose the rival in Settings → Goals & reports, or leave it empty for the watched host you share most viewers with. It also lists their gifters who have never been seen in your lives.

### What is the forecast?
Analytics → Overview → **Forecast** estimates diamonds for the hours you plan to go live, from your recent lives, with a likely range. It is an estimate, not a promise.

### How do I hide spam and flag words in the co-pilot?
Settings → Live helpers → Spam and warn words. A message repeated too often is kept out of the lists. "My warn words" is your own list; it says nothing about TikTok's rules.

### What is moderator view?
The co-pilot without money figures, for someone helping in the room. You can also choose which panels it shows.

### Can the app read gifts out loud while I am live?
Yes, while the co-pilot is open for that live. Click the speaker button in the co-pilot. Choose what is spoken and the smallest gift worth a line. It is heard on your PC only; nothing is sent to the live. Close the co-pilot and it stops. A PC with no voice installed plays short sounds instead.

### How do I run a fair giveaway?
Co-pilot → Giveaway. Set the rule, read it out, and press Draw. The winner is picked by the computer's secure random source. "Copy proof" gives the time, the rule, how many entered and the winner. A re-draw is recorded as a re-draw.

### Can the app post a poll or a winner in the chat?
No. The app only reads a live. The Poll tab shows a line to say out loud, then counts one vote per person from the chat, for as long as the co-pilot is open with the poll running.

### How do I get reminded before a live I planned?
Co-pilot menu → **Before you go live…**, or the **Before you go live** button on the account's Live page → Weekly plan. Add your slots. The alert comes 15 minutes before; change that beside "Remind me". It comes only while the app is running.

### Can other tools react to big gifts?
Settings → Live helpers → Gift-tier triggers. A line is written to `Triggers/events.jsonl` in the data folder when a gift reaches a tier, and sent to `/api/events` when overlays are on. This PC only.

---

## 21. Working with a team

### How do I let a helper use the phone app?
Settings → Phone app → **People who can connect**. Type their name, choose **Full access** or **View only**, and press **Add a person**. A link and a code are shown once: they scan the code, or you send them the link. They must be on the same network as the PC. Do not give anyone your own code. See [Share it with helpers](phone.md#share-it-with-helpers-a-link-for-each-person).

### What can a view-only helper see?
Everything a full-access person can see: lives, chat, gifts, supporters, recordings, analytics and handover notes. View only limits what a person can change, not what they can see. They cannot pause, record, add an account or, unless you allow it, write notes.

### Who can read my notes about viewers?
Only you, on the PC, until you switch on Settings → Phone app → **Show notes about viewers in the phone app**. It is off by default. Once on, everyone paired with the phone app can read them, and those with full access can write them. Handover notes on an account are different: everyone paired can always read those.

### How do I stop one helper?
Settings → Phone app → People who can connect → the bin beside their name. Their link stops working and a phone they have open is cut off within seconds. Nobody else is affected. **New link** gives them a fresh link and ends the old one.

### How do I send the host a report of one live?
Open the past live and press **Report** (or Analytics → Host → Broadcasts → Export → **Report to send to the host…**). Save HTML gives one file that opens in any browser and prints to PDF; Copy text gives the same for a chat app. It names viewers and their gifts, so send it only to people who should see that.

### Can alerts go to my team's Discord or Telegram?
Yes, with your own Discord webhook or Telegram bot: Settings → Notifications → Alerts for a team. Paste a Discord webhook link, or a Telegram bot token and chat ID, switch it on and send a test. Choose which alerts go there in the Events table.

### What does a Discord or Telegram alert send, and who sees it?
Only the text of the alerts you ticked: the account, what happened and sometimes a viewer's name or words. It goes to Discord or Telegram, and everyone in that channel or chat can read it. Nothing is sent while the channel is off.

### Is my Discord webhook link or Telegram bot token safe in the app?
It is kept in the settings file on this PC, typed hidden and never written to the log. The app sends it only to Discord's and Telegram's own addresses. Treat it like a password; if it leaks, delete the webhook or revoke the token.

### What should a team agree on?
Who may see viewers' names and gifts, where reports and alerts are sent, and who deletes files after use. A short list is in [Privacy when a team uses it](phone.md#part-3-privacy-when-a-team-uses-it).
