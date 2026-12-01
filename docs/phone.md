# TT HostKit on your phone

There are two separate things, and you can use either or both.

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
| Nothing arrives at certain times | Quiet hours or Do not disturb in TT HostKit | Settings → Notifications → **Quiet**. The bell at the bottom of the sidebar shows whether Do not disturb is on. |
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
| **Home** | Who is live now, with a running clock. Check all, Pause and Quiet buttons. The latest activity. |
| **Accounts** | Every account you watch. Open one for its follower trend, lives, latest posts and its three switches: watch, alerts, record every live. Add an account with **+**. |
| **Replays** | Every saved live. Open one to **play the recording with its chat, gifts and battles scrolling in step**. Tap any chat line, highlight or guest to jump the video there. |
| **Insights** | The analytics from the PC: overview, goals, gifting, supporters, who to win back, gift timing, battles, what works, best length and more, for any period. |
| **More** | All activity with search, search across accounts and people, storage used, dark or light, and "Forget this phone". |

When an account is live, tapping it on Home opens its **live room**: viewers, diamonds, likes and gifts as they change, the top gifters so far, the chat as it arrives, and buttons to **Record** and **Mark moment**.

### What you need

- TT HostKit 2.1 or newer, open on your PC.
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

Settings → Phone app → **Let the phone make changes**.

- **On:** the phone can pause and resume checking, check now, switch alerts quiet, start and stop a recording, mark a moment, add an account, and flip an account's three switches.
- **Off:** the phone can only look.

Either way, the phone **cannot delete anything**, cannot change the app's other settings, and cannot see your files: it is given only pictures and videos that TT HostKit itself saved.

### How it is kept safe

- It is **off** until you switch it on.
- It answers only devices on this PC's own network. A caller from the internet, or from the far side of a VPN, is refused whatever key it holds.
- Nothing opens without the **pairing key**, which is inside the code you scan. Treat a photo of that code like a password.
- The key is far too long to guess. A device that sends ten wrong keys is told to wait ten minutes; the right key still works at once, so nobody can lock you out.
- To unpair one phone: on that phone, **More** → **Forget this phone**.
- To unpair every phone at once: on the PC, Settings → Phone app → **New key**. A phone that is connected at that moment is cut off within seconds. Then scan the new code on the phones you still want.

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
| Buttons such as Record are missing | Control is switched off | Settings → Phone app → **Let the phone make changes**. |
| The live room says "not connected to this live's chat" | The app has not joined that room | Settings → Live → **Auto-connect to live chat**, or open the live in the viewer on the PC. |
| Numbers look old | The page was in the background | Open it again; it refreshes by itself. Pull down or reopen the tab if not. |
| It does not work away from home | By design | The phone app is for your home network. Away from home, use phone alerts (Part 1). |

Still stuck? See [Troubleshooting](troubleshooting.md), or [open an issue](https://github.com/tthostkit/tthostkit/issues/new/choose) with what you tried.
