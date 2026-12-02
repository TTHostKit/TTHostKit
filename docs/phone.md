# TT HostKit on your phone

There are two separate things, and you can use either or both. [Part 3](#part-3-privacy-when-a-team-uses-it) is for when other people help with your lives: who can see what, and good practice for a team.

| | Phone alerts | Phone app |
|---|---|---|
| What it is | A message on your phone the moment something happens | A companion to the app on your PC: TT HostKit itself, phone-sized, in any browser |
| Use it for | "Nova is LIVE", new posts, a recording finished | Looking things up, replaying a live with its chat, gifters, analytics, starting a recording |
| Works where | Anywhere your phone has internet | At home, on the same Wi-Fi as your PC |
| Needs on the phone | The free **ntfy** app | Nothing to install: just a browser. A tablet or another computer works too |
| Needs on the PC | TT HostKit running | TT HostKit running |
| Set up in | Settings → **Notifications** | Settings → **Phone app** |

The PC does all the work in both cases. If the PC is off or asleep, or TT HostKit is closed, nothing is checked and neither one has anything to show.

---

## Part 1. Phone alerts

Alerts are sent through **ntfy**, a free notification service. Your PC posts each alert to a private channel, and the ntfy app on your phone shows it.

### Set it up

1. On your phone, install **ntfy** from the Play Store (Android) or the App Store (iPhone).
2. On your PC, open TT HostKit → **Settings** → **Notifications**. A code is shown at the top.
3. In the ntfy app, tap **+** and scan the code. If your phone's camera opens a web page instead, tap **Subscribe** on that page.
4. Back on the PC, switch on **ntfy push to phone**.
5. Press **Send test to phone**. Your phone should buzz within a few seconds.

### See it without a phone

Settings → Notifications → **See it on a phone** shows a phone's lock screen with examples of the alerts your switches would send, in the app's own words. Nothing is sent. The exact look depends on the phone; **Send test to phone** checks a real one.

### Choose what reaches your phone

- **Which events.** Settings → Notifications has a row for every kind of event, with one switch for the PC and one for the phone.
- **Which accounts.** Open an account → its own settings → **Alerts on**, to silence one account without touching the rest.
- **When.** **Quiet hours** holds alerts back overnight; **Do not disturb** holds everything until you switch it off.
- **How loud.** Each event has a priority from 1 to 5. The ntfy app can treat high priorities differently, for example letting them through your phone's own do-not-disturb.

### Keep it private

The channel name is long and random, and it works like a password: **anyone who knows it can read your alerts**. Do not post a screenshot of the code. If it may have leaked, press **New topic** in Settings → Notifications and scan the new code.

Alerts travel through the ntfy.sh service on the internet. They contain what you see in the alert: the account's name and what happened. If you would rather not use a public service, ntfy can be run on your own server; put its address in **ntfy server**.

### Phone alerts: when something is wrong

| What you see | Why | What to do |
|---|---|---|
| The test never arrives | The phone is not subscribed to this channel | Scan the code again in the ntfy app, and check the channel in the app's list matches the link shown on the PC. |
| The test arrives, real alerts do not | That event's phone switch is off, or the account's alerts are off | Settings → Notifications: switch on the phone column for the events you want. Check the account's own **Alerts on**. |
| Nothing arrives at certain times | Quiet hours or Do not disturb in TT HostKit | Settings → Notifications → **Quiet**. **Quiet** at the bottom of the sidebar shows whether Do not disturb is on. |
| Alerts arrive late on Android | The phone is saving battery by putting ntfy to sleep | Android Settings → Apps → ntfy → Battery → **Unrestricted**. In ntfy, the channel's settings can also use "instant delivery". |
| Alerts arrive without sound | The phone's notification settings for ntfy | Phone Settings → Notifications → ntfy: allow sound. In ntfy, check the channel is not muted. |
| Nothing at all, and the PC shows "ntfy failed" in Logs | The PC cannot reach the ntfy server | Check the PC's internet. If you use a VPN or proxy, check it allows ntfy.sh. |
| Alerts stopped after "New topic" | The phone still listens to the old channel | Scan the new code. Remove the old channel in the ntfy app. |

---

## Part 2. The phone app

Switch it on and your phone can open TT HostKit in its browser: no app store, nothing to install, and nothing is sent to the internet. Your phone talks only to your own PC.

It is a **companion** to the app on your PC, not a separate app with its own data. The PC still does the watching, recording and saving; the companion is a window onto it. Because it is a web page that your PC serves, **any modern browser on your home network can open it**: a phone, a tablet, a laptop or another PC.

### What you can do in it

<table>
<tr>
<td><img src="images/phone_home.png" alt="The phone app's home: who is live now, quick buttons and recent activity"></td>
<td><img src="images/phone_replay.png" alt="A saved live on the phone: the recording with its chat in step"></td>
<td><img src="images/phone_insights.png" alt="Analytics on the phone: how gifting has gone over the period"></td>
<td><img src="images/phone_supporters.png" alt="Top supporters on the phone"></td>
</tr>
</table>

| Tab | What is there |
|---|---|
| **Home** | Who is live now, with a running clock. Check all, Pause and Quiet buttons. Then the same sections as the Dashboard on the PC, in the order you chose there with **Customise**: recorded and missed, last live against usual, this week, supporters to thank, space left, follower trend, recent activity. |
| **Accounts** | Every account you watch. Open one for its follower trend, lives, latest posts and its three switches: watch, alerts, record every live. Add an account with **+**. |
| **Replays** | Every saved live. Open one to **play the recording with its chat, gifts and battles scrolling in step**. Tap any chat line, highlight or guest to jump the video there. |
| **Insights** | The analytics from the PC: overview, goals, gifting, supporters, who to win back, gift timing, battles, what works, best length, how each post did, post growth, the best time to post, the thank-you list, income by month, numbers imported from TikTok Studio and more, for any period. |
| **More** | All activity with search, search across accounts and people, storage used, dark or light, the language, and "Forget this phone". |

**Language.** The phone app is in the language of the app on the PC, and changes with it: choose it on the PC under Settings → General → **Language**. To have one phone in another language, open **More → Language** on that phone and pick one; **Same as the PC** goes back. Only that phone changes, and the choice is kept on it. Numbers and reports worked out on the PC stay in the PC's language. English is first in the list and is always written "English". Arabic and Urdu are laid out from right to left. The translations were made by machine and have not yet been read by native speakers; chat, names and gift names are shown as TikTok sends them.

When an account is live, tapping it on Home opens its **live room**: viewers, diamonds, likes and gifts as they change, the top gifters so far, the chat as it arrives, and buttons to **Record** and **Mark moment**.

### What you need

- TT HostKit 2.1 or newer, open on your PC. A link for each helper, view-only access and shared notes need 2.2.
- The phone and the PC on the **same Wi-Fi or home network**.
- Any modern browser: Chrome on Android, Safari on iPhone or iPad, or Edge, Chrome or Safari on another computer.

### Pair your phone

1. On the PC: **Settings** → **Phone app** → switch on **Phone app**.
2. If Windows shows a blue **Windows Defender Firewall** box, tick **Private networks** and press **Allow access**. This is what lets your phone reach the PC; leave "Public networks" unticked.
3. A code appears at the top of that page. Point your phone's **camera** at it and tap the link that pops up.
4. TT HostKit opens in the phone's browser. That phone is now paired and stays paired.

Each phone is paired once. To pair another phone or a tablet, scan the same code on it.

### Open it on a tablet or another computer

A tablet pairs like a phone: scan the code with its camera. A computer has no camera to point, so use the link instead.

1. On the PC that runs TT HostKit: Settings → Phone app → **Copy link**.
2. Send the link to yourself, for example in an email or a note that only you can read.
3. On the other computer, open the link in its browser. It is now paired, the same as a phone.

The other computer must be on the same network. The link holds the pairing key, so send it only to your own devices. On a wide screen the companion stays a tidy column in the middle of the window.

### Try it on the PC first

Settings → Phone app → **Try it on this PC** opens the phone app in a phone-sized window on the computer, with your own data. No phone is needed, so it is a quick way to see what it does, and to tell a fault in the app from a fault in the network: if it works here but not on the phone, the cause is the Wi-Fi, the firewall or a VPN (see the table below).

The window uses Edge or Chrome if one is installed, otherwise your usual browser.

### Put it on your home screen

It then opens full-screen from an icon, like any other app.

- **Android (Chrome):** tap **⋮** at the top right → **Add to Home screen**.
- **iPhone (Safari):** tap the **Share** button → **Add to Home Screen**.

### Look only, or look and control

Settings → Phone app → **Let the phone make changes** (under **Advanced** on that page).

- **On:** the phone can pause and resume checking, check now, switch alerts quiet, start and stop a recording, mark a moment, add an account, and flip an account's three switches.
- **Off:** the phone can only look.

Either way, the phone **cannot delete anything**, cannot change the app's other settings, and cannot see your files: it is given only pictures and videos that TT HostKit itself saved.

### Send one recording to a phone

On the PC's **Recordings** page, press the three dots on a recording → **Send to phone…** and scan the code with a paired phone on the same Wi-Fi. The recording plays there, and the phone's browser can save it. The code holds no key: a phone that is not paired is asked to pair first. Only recordings and clips can be sent this way.

### Share it with helpers: a link for each person

The code at the top of Settings → Phone app is **yours**. If other people help with the lives, do not hand them your code: give each of them a link of their own, with their name on it. Then you can see who is connected, let some of them only look, and stop one person without disturbing anyone else.

![Settings, Phone app: people who can connect, each with their own access](images/dark_phone_people.png)

![The phone app for a view-only helper](images/phone_view_only.png)

**Add a person**

1. On the PC: Settings → Phone app → **People who can connect**.
2. Type their name, choose **Full access** or **View only**, and press **Add a person**.
3. A code and a link appear, **once**. They scan the code with their phone, or you send them the link. They must be on the same Wi-Fi as the PC.

The app keeps only a scrambled form of each person's key, so the link cannot be shown a second time. If it is lost, press **New link** beside their name; the old link stops working at once.

**What each kind of person can do**

| | You (your own code) | Full access | View only |
|---|---|---|---|
| See who is live, replays, chat, gifters, supporters, analytics, activity | Yes | Yes | Yes |
| Read the handover note on an account | Yes | Yes | Yes |
| Read the notes about viewers | Only if you switch that on | Only if you switch that on | Only if you switch that on |
| Pause, check now, quiet alerts, record, mark a moment, add an account, flip an account's switches | Yes | Yes | **No** |
| Write handover notes, and notes about viewers once those are shared | Yes | Yes | No, unless you allow it |
| Delete anything, change other settings, see your files, add or remove people | No. That is done on the PC | No | No |

A view-only person sees **View only** at the top of every screen, and the buttons that change something are not there. The rule is kept by the PC, not by the page: a change sent from a view-only phone is refused whatever that phone shows. Switching **Let the phone make changes** off stops every change from every phone, yours included, and that covers writing notes. Your own phone then says under **More** that changes from a phone are switched off on the PC.

Each person's screen says who they are: **More** → **Signed in as Maya · view only**.

**Change or remove a person**

- **Change their access:** pick Full access or View only beside their name. It applies to their very next tap.
- **Give them a new link:** **New link**. The link they had stops working at once.
- **Remove them:** the bin beside their name, then **Remove**. Their link stops working and a phone they have open is cut off within seconds. Notes they wrote are kept, with their name. Nobody else is affected.

**New key** (beside your own code) changes only your own code. It does not remove the people on the list: remove them there.

The list shows when each person last connected. Point at that line to see the address on your network it came from.

### Notes your team shares

There are two kinds of note, and they are shared differently.

- **Handover notes** are for the team. Everyone paired can read them, always.
- **Notes about viewers** stay on the PC. No phone can read or write them until you switch on **Show notes about viewers in the phone app**. It is off by default, so notes you wrote for your own eyes are not shown to helpers by accident.

**A note about a viewer.** Once you have switched that on, open a supporter in the phone app (an account → **Supporters** → a person) to read the note about them, and to write it if you may: a birthday, what they like, what was promised. It is the same note the app on the PC shows when you open that supporter, and the PC says which it is: "Private note (only on this PC)" or a note that paired people can read. Under it is who last changed it and when, for example "Last edited by Maya, 2 h ago", and **History** lists every earlier version. A small pencil beside a name in the Supporters list means that person has a note.

If two people change the same note at the same moment, the later save is the one shown. The earlier text is **not lost**: it is in History, and the person who saved second is told that the note had changed while they were writing. On the PC the app asks first: if someone changed a note about a viewer while you had it open, it shows their note and yours and nothing is saved until you choose **Keep theirs**, **Keep mine** or **Go back** to carry on editing.

**A handover note on an account.** A short note "for whoever is on next", at the top of that account's screen: what is planned, what to watch for. Everyone paired can read it, whatever the switch for viewer notes says. On the PC it is at the top of the account's Overview. It has the same "last edited by" line and History.

Notes are plain text, up to 2,000 characters for a viewer and 500 for a handover note.

Two switches in Settings → Phone app → **Notes** (under **Advanced** on that page):

- **Show notes about viewers in the phone app.** Off by default: the notes about viewers stay on the PC, and no paired phone can read or write them. Switch it on and everyone paired can read them on a supporter's page. Read your notes first: anything written for your eyes only will be seen by your helpers.
- **View-only people may write notes.** Off by default. Switch it on to let view-only people write handover notes and, when those are shared, notes about viewers. They still cannot change anything else.

### Who can see what

Said plainly, so there are no surprises:

- **Anyone you have paired**, with your code or a link of their own, sees what the app has saved about the accounts you watch: lives, chat, gifts, supporters, recordings, posts, analytics, activity, how much disk space is used, and the handover notes. View only limits what a person can **change**, not what they can **see**.
- **Notes about viewers** are seen by nobody on a phone until you switch on "Show notes about viewers in the phone app". Once it is on, everyone paired sees them.
- **A person's name** is shown beside the notes they write, to everyone paired.
- **You**, on the PC, see each person's name, their access, when they last connected and the address on your network they connected from. Nothing else about their phone is recorded.
- **Nobody outside your network** sees anything. The phone app answers only devices on the same network as the PC, and nothing in it is sent to the internet. A helper in another house cannot use it; for them, use phone alerts or the team alerts in Settings → Notifications.
- **Erasing a person** on request (their data, from the PC) also removes the note about them and every earlier version of it.

### How it is kept safe

- It is **off** until you switch it on.
- It answers only devices on this PC's own network. A caller from the internet, or from the far side of a VPN, is refused whatever key it holds.
- Nothing opens without the **pairing key**, which is inside the code you scan. Treat a photo of that code like a password.
- The key is far too long to guess. After ten wrong keys from one address on your network within ten minutes, that address is told to wait ten minutes; the right key still works at once, so nobody can lock you out.
- To unpair one phone: on that phone, **More** → **Forget this phone**.
- To unpair every phone that used **your own code** at once: on the PC, Settings → Phone app → **New key**. A phone that is connected at that moment is cut off within seconds. Then scan the new code on the phones you still want.
- To stop a person you added: Settings → Phone app → **People who can connect** → the bin beside their name. They are cut off within seconds. Each person's key is their own, and only a scrambled form of it is kept on the PC.
- To stop everyone at once: switch **Phone app** off.

One thing to know: inside your home network the connection is not encrypted, the same as a printer or a smart TV. Use it on a network you trust. Do not switch it on while the PC is on public Wi-Fi such as a café or hotel.

### The phone app: when something is wrong

| What you see | Why | What to do |
|---|---|---|
| The page never loads ("site can't be reached") | The phone and PC are not on the same network | Put the phone on the same Wi-Fi as the PC. Mobile data will not work. A **guest** Wi-Fi network usually cannot reach other devices: use the main one. |
| It never loads, and both are on the same Wi-Fi | Windows Firewall is blocking it | On the PC: Start → type **Allow an app through Windows Firewall** → Change settings → find **Python** (TT HostKit runs on it) → tick **Private** → OK. Then try again. |
| It never loads, and the firewall is allowed | A VPN on the PC is cutting it off from the home network | In the VPN app, switch on "allow local network access" (it may be called LAN access or split tunnelling). Without that, a VPN hides the PC from your phone. |
| It worked, and now does not load | The PC went to sleep, TT HostKit was closed, or the router gave the PC a new address | Wake the PC and open TT HostKit. If it still fails, scan the code again: the address inside it is always the current one. |
| "Pair this phone" page appears | This phone has no key, or the key was changed with **New key** | Scan the code in Settings → Phone app again. |
| "That code is no longer valid" | The code was scanned from an old photo or an old link | Scan the code as it is on the PC's screen now. |
| "Too many wrong tries" | Ten wrong keys came from this phone, usually from an old link | Scan the code as it is on the PC's screen now. The right key works at once. |
| Settings says "could not start on this port" | Another program uses that port number | Settings → Phone app → **Port**: try 8788 or 8790. The code updates by itself; scan it again. |
| No code is shown | The phone app is switched off | Switch on **Phone app** on that page. |
| A replay shows chat but "No recording for this live" | That live was not recorded | Switch on **Record every live** for the account. Chat, gifts and numbers are saved for every live the app joins (Settings → Live → **Auto-connect to live chat**). |
| "The recording cannot play in a phone browser" | It was saved as MKV, which phones do not play | Settings → Live → **Recording format** → MP4. Recordings made from then on play on the phone. |
| The video is black or will not start, on an older phone | The recording uses a newer video format the phone cannot decode | Settings → Live → Smaller recordings → **Encode with** → **H.264: plays everywhere**, for recordings made from then on. Play this one on the PC. |
| Buttons such as Record are missing | Control is switched off | Settings → Phone app → Advanced → **Let the phone make changes**. |
| "View only" is at the top, and buttons are missing | This phone was paired with a view-only link | The owner changes it on the PC: Settings → Phone app → People who can connect → **Full access** beside your name. |
| A helper suddenly sees "Pair this phone" | They were removed, or given a new link | Send them the new link, or add them again in People who can connect. |
| There is no note on a supporter's page | Notes about viewers stay on the PC until you share them | Settings → Phone app → Advanced → Notes → **Show notes about viewers in the phone app**. Everyone paired will then be able to read them. |
| "Too many wrong tries" on a helper's phone only | That phone kept opening an old link | Give them a **New link**. Other people are not affected: the count is kept for each address on your network. |
| The live room says "not connected to this live's chat" | The app has not joined that room | Settings → Live → **Auto-connect to live chat**, or open the live in the viewer on the PC. |
| The phone app is in a language I cannot read | The PC's language was changed, or a language was chosen on this phone | On the phone: **More** (the last tab) → open the drop-down list on that screen → **English**. It is near the top of the list and always written "English". To change the PC and every phone that follows it, see [Troubleshooting](troubleshooting.md#language). |
| Numbers look old | The page was in the background | Open it again; it refreshes by itself. Pull down or reopen the tab if not. |
| It does not work away from home | By design | The phone app is for your home network. Away from home, use phone alerts (Part 1). |

Still stuck? See [Troubleshooting](troubleshooting.md), or [open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) with what you tried.

---

## Part 3. Privacy when a team uses it

TT HostKit saves what other people did in public lives: their names, their comments, their gifts, and recordings they appear in. Alone, that stays on your PC. With a team, some of it reaches other people. This part says exactly what, and how to keep it tidy.

### Every way something reaches another person

| What you switch on or do | What leaves the PC | Who can then see it | How to stop it |
|---|---|---|---|
| The phone app, with your own code | Nothing goes to the internet. Devices on your network that hold your key can read what the app has saved | You, on your own devices | **New key** (it changes your own code only; helpers keep their links), or switch the phone app off |
| A link for a helper (full access or view only) | The same, for that person's device | That person: lives, chat, gifts, supporters, recordings, posts, analytics, activity, handover notes | The bin beside their name |
| **Show notes about viewers in the phone app** (off by default) | Your notes about viewers, to paired devices | Everyone paired, with the name of whoever wrote each note | Switch it off again |
| Phone alerts (ntfy) | The text of each alert, through the ntfy service | Anyone who knows your channel name | **New topic** |
| **Alerts for a team** (Discord or Telegram) | The text of each alert you ticked, and its link if it has one. No pictures, no files | Everyone in that channel or chat, and Discord or Telegram themselves | Switch the channel off; delete the webhook or revoke the bot token |
| A **Report** of a live, a thank-you list, an exported list | A file or text that you send yourself | Whoever you send it to, and whoever they pass it on to | Cannot be taken back once sent |
| **Send to phone…** | One recording, to a paired phone on your network | The person holding that phone, who can save the file | Cannot be taken back once saved |
| **Move to another PC** | One zip file with the database and what you ticked | Whoever holds the file. It has no password | Delete the file after the move |

Nothing in this table is on until you switch it on or do it. The app has no server of its own, and no telemetry.

### What view only does and does not mean

**View only** stops a person changing things: they cannot pause, record, mark a moment, add an account or, unless you allow it, write notes. It does not hide anything. A view-only helper reads the same chat, gifts, supporters and analytics as you do, money figures included. If someone should not see that, do not pair them; send them a report or use team alerts.

### What you, the owner, can see about helpers

Each person's name, their access, when they last connected and the address on your network they connected from. Nothing else about their phone is recorded. Their name is shown beside the notes they write, to everyone paired, and it stays on those notes after you remove them.

### What is kept where

- **Pairing keys.** The app keeps only a scrambled form of each helper's key, so a link cannot be shown twice. Your own pairing key, and the Discord and Telegram keys, are kept in the settings file on the PC as they are: anyone who can open your Windows account can read them.
- **On your network** the phone app's connection is not encrypted. Use it on a network you trust.
- **A file for another PC** does not hold the list of helpers or any pairing key. Importing a file leaves the pairings of that PC as they were, so on a new PC you switch the phone app on and add your helpers again.

### When a viewer asks to be removed

On the PC, right-click the person → **Erase this person's data…**. It deletes what the app saved about them, including your note about them and every earlier version of it, and can keep them from being stored again. It cannot reach what has already left the PC: a report someone was sent, a Discord or Telegram message, a recording saved on a helper's phone, a file made for another PC. Ask the people who hold those to delete them. Recordings, clips and screenshots that show the person are not changed either; delete the files if they should go. Details are in the [FAQ](faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Good practice for a team

1. **One link per person.** Never share your own code or one helper's link with a second person. Then removing one person disturbs nobody else, and every note carries the right name.
2. **Start with View only.** Give Full access to the people who really need to pause, record or add accounts.
3. **Read your notes before you share them.** Switch on notes about viewers only when everything in them is fit for the whole team to read. Write notes as if the viewer might one day ask to see them.
4. **Remove people when they leave the team,** the same day. Look at "last connected" now and then; remove anyone you do not recognise and press **New key** for your own code.
5. **Keep team alerts in a private channel.** Use a Discord channel or Telegram chat that only the team is in, and tick only the alerts the team needs. Alerts can carry a viewer's name or words.
6. **Treat links, codes and keys like passwords.** Send a pairing link straight to the person, never in a group. Do not post a screenshot of the Phone app or Notifications page.
7. **Send reports only to the host and the people the host names.** They list viewers and what each gave.
8. **Delete what was only needed once:** a file made for another PC, a recording sent to a phone, an exported list.
9. **Recordings of other people are your responsibility.** Whether you may record, keep or post someone else's live depends on the law where you are and on their rights. Agree in the team who may post what, and delete a recording when the person in it asks.
10. **Only on a network you trust.** Switch the phone app off while the PC is on public Wi-Fi.
