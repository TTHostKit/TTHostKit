# Settings reference

Every setting lives on the **Settings** page and saves as you change it. This page is generated from `tthostkit/settings_schema.py`.

**Per-account** settings can be overridden for one account under **Accounts → Overrides**. **Restart** means the change applies after restarting the app.

## General

| Setting | Default | Notes |
|---|---|---|
| Language | auto | The language of the app. The English button beside it always switches back to English. |
| Theme | Dark | Dark or light colours. 'Follow Windows' matches your Windows setting. |
| Sidebar | Pinned open | Pinned keeps the menu open. Auto-hide shrinks it to icons and opens it when you point at it. |
| Sidebar side | Follow the language | Puts the menu on the left or right. 'Follow the language' puts it on the right for Arabic and Urdu, on the left otherwise. |
| Back and Forward bar | On | Back and Forward at the top right. Alt+Left, Alt+Right and mouse side buttons work either way. The account switch always stays. |
| Start with Windows | On | Opens TT HostKit automatically when you sign in to Windows, so you never miss a live. |
| Start minimised to tray | On | When it starts with Windows, it waits quietly in the tray instead of opening a window. |
| Close button hides to tray | Off | On: X hides the window to the tray icon and keeps watching. Off: X closes the app completely. |
| Ask before quitting | Off | Asks 'Are you sure?' before quitting, so you don't stop watching by accident. |
| Log level | Info | How much detail goes into the Logs page. Leave on Info unless you are reporting a problem. |
| Browse | On | Shows Browse in the menu. Turn off if you never look at TikTok inside the app; nothing is deleted. |
| Analytics | On | Shows Analytics in the menu. Turn off if you only record lives; nothing is deleted. |
| Search | On | Shows Search in the menu. Turn off if you never search chats and people; nothing is deleted. |
| Activity | On | Shows Activity in the menu. Turn off if you do not read the list of events; they are still kept. |
| Recordings | On | Shows Recordings in the menu. Turn off if you do not record lives; files already saved stay. |
| Live co-pilot | On | Shows the Co-pilot buttons on Analytics and in the live viewer. Turn off if you never go live yourself; nothing is deleted. |

## Monitoring

| Setting | Default | Notes |
|---|---|---|
| Profile check interval | 900 s | How often to check each person's profile for new followers, name, bio and picture changes. _(per-account)_ |
| Posts check interval | 1200 s | How often to look for new videos and photo posts. _(per-account)_ |
| Stories check interval | 1800 s | How often to look for new stories. Stories vanish after 24 hours, so every 30 minutes is plenty. _(per-account)_ |
| Follower / following list interval | 86400 s | How often to re-read follower and following lists. These are big, so once a day is sensible. _(per-account)_ |
| Live check interval | 60 s | How often to check whether someone has gone live. Shorter means faster alerts but more traffic. _(per-account)_ |
| Check more often near usual live times | On | Around the time of day an account usually goes live, checks run twice as often (never under 30 seconds). _(per-account)_ |
| Jitter | 20 % | Adds a little randomness to each check time so the app behaves less like a robot. |
| Stagger between accounts | 8 s | Spreads out the first checks when the app starts, instead of checking everyone at once. |
| Concurrent requests | 3 | How many checks may run at the same time. Lower is gentler on your connection. |
| Request timeout | 30 s | How long to wait for TikTok to answer before giving up on that check. |
| Backoff base | 60 s | After a failed check, wait this long before trying again. The wait doubles each time it fails. |
| Backoff ceiling | 600 s | The longest the app will wait between retries when something keeps failing. |
| Alert after consecutive failures | 5 | Tells you when an account has failed this many checks in a row. |
| Follower milestone step | 1000 | Alerts when followers pass a round number, e.g. every 1,000. Set 0 to turn it off. _(per-account)_ |
| Minimum gap between history points | 600 s | How often a point is saved to the follower chart when nothing changed. Changes are always saved. |

## Live

| Setting | Default | Notes |
|---|---|---|
| Auto-connect to live chat | On | When someone goes live, quietly join the chat (no login) to log comments, gifts and guests. _(per-account)_ |
| Auto-open live viewer | Off | Opens the live viewer window automatically the moment someone goes live. _(per-account)_ |
| Auto-record lives | Off | Records every live to a video file on your PC automatically. _(per-account)_ |
| Viewer starts muted | On | The live viewer opens with the sound off. Click the speaker to unmute. |
| Viewer volume | 60 % | Starting volume for the live viewer. |
| Stream quality | Best available | Video quality for watching and recording. Lower uses less internet and disk space. |
| Save chat logs | On | Keeps a copy of each live's chat, gifts and guests so you can read it later. _(per-account)_ |
| Log viewer joins | Off | Also logs everyone who enters the live. Useful for spotting people, but makes logs much bigger. |
| Chat lines kept in viewer | 2000 | How many chat messages the viewer keeps on screen. Older ones scroll away. |
| Reconnect attempts | 5 | If the live connection drops while they are still live, try to reconnect this many times. |
| End-of-live grace | 90 s | After the connection drops, wait this long before deciding the live has really ended. |
| Chat keywords to alert on | auto | Words or names to listen for in live chats, separated by commas. You get an alert when one is said. _(per-account)_ |
| Keyword alert cooldown | 120 s | After a keyword alert, stay quiet about the same word in the same live for this long. |
| ffmpeg | auto | The free tool that records lives. Leave empty and the app finds it for you. |
| Recordings to keep per account | 0 recordings | Only the newest recordings of each account are kept; older ones go to the Recycle Bin. 0 keeps them all. _(per-account)_ |
| Make recordings smaller | Off: keep as recorded | After a live ends, encodes the recording again so it takes less space. Uses the PC's processor for a while. _(per-account)_ |
| Custom: quality number | 29 | For Custom. 18 is nearly as recorded, 40 is very small and soft. 26 to 32 suits most lives. _(per-account)_ |
| Custom: picture size | Keep the size | For Custom. Makes the picture itself smaller, which saves the most space. _(per-account)_ |
| Encode with | H.265: smallest | H.265 makes the smallest file. H.264 is bigger but plays on anything, including old phones and editors. |
| Recording format | MP4 (remux after) | File type for recordings. MP4 plays everywhere. TS is the raw file and safest if the PC crashes. |
| Maximum recording length | 6.0 h | Stops a recording after this long, so a forgotten live does not fill your disk. _(per-account)_ |
| Stop recording below free space | 5.0 GB | Stops recording if your disk gets this close to full. |
| Warn when free space is below | 10.0 GB | Recording status warns when the recordings drive has less free space than this, before recording has to stop. |

## Guests & audience

| Setting | Default | Notes |
|---|---|---|
| Detect guests in watched rooms | On | Shows who joins the host on screen in multi-guest lives. _(per-account)_ |
| Alert on every guest | Off | Alert for every guest. Off: alert only when someone you watch joins as a guest. |
| Resolve guest names | On | Puts names to guests by matching them with people seen in chat or in earlier lives. |
| Audience spotting | On | Watches live chats for the people you care about and tells you when they show up. |
| Spot watched accounts in audiences | On | Also spots the accounts on your Accounts list when they appear in someone else's live. |
| Extra people to spot | auto | Other @usernames to look out for in lives, separated by commas. You don't need to watch them. |
| Spot alert cooldown per person/room | 1800 s | After spotting someone, wait this long before alerting about them in the same live again. |

## Followers & following

| Setting | Default | Notes |
|---|---|---|
| Cache follower and following lists | On | Keeps a copy of who follows each account and who they follow, so you can search and see changes. _(per-account)_ |
| Cache followers | On | Include the list of people who follow them. _(per-account)_ |
| Cache following | On | Include the list of people they follow. _(per-account)_ |
| Most people kept per list | 20000 | Stops reading a list after this many people. Huge lists take a long time and many requests. _(per-account)_ |
| Pause between pages | 1.5 s | Short pause between each page of a list, so TikTok is not hit too fast. |

## Insights & clips

| Setting | Default | Notes |
|---|---|---|
| Value of one diamond | 0.005 | Roughly what one gift diamond earns, used for the earnings estimate. Real payouts vary. _(per-account)_ |
| Currency symbol | $ | The money symbol shown next to earnings estimates. _(per-account)_ |
| Clip lead-in | 15 s | How much video to keep before a highlight when you make a clip. |
| Clip lead-out | 20 s | How much video to keep after a highlight when you make a clip. |
| Clip export | Instant, lossless | Instant is fast and keeps full quality but may start a second early. Frame-accurate is exact but slower. |
| Chat subtitle display time | 4.0 s | How long each chat message stays on screen in exported chat subtitles. |
| Gone quiet after | 3 lives | A top supporter is flagged as 'gone quiet' after missing this many of your lives in a row. |
| Follower attribution window | 172800 s | A new or lost follower is credited to the last live or post within this time before it. |
| Highlight reel length | 60 s | Roughly how long the automatic highlight reel should be. |
| Captions on reel moments | On | Shows a short caption on each moment in the reel, such as 'Gift burst'. |
| Vertical reel (9:16) | On | Makes the reel tall (9:16) for TikTok, Reels and Shorts. Off keeps the recording's shape. |

## Goals & reports

| Setting | Default | Notes |
|---|---|---|
| Monthly diamond goal | 0 | Analytics shows your pace against it. 0 = no goal. Each account can have its own. _(per-account)_ |
| Monthly follower goal | 0 | New followers to gain in a month. 0 = no goal. Each account can have its own. _(per-account)_ |
| Make a monthly report | On | Early each month, a one-page report of the month before is saved for every host that went live. |
| Tell me about unusual lives | On | After a live: a record, a top gifter back after a gap, or a live far below your usual. |
| Raise the live goal when it is reached | Off | The co-pilot's goal moves up by the step below each time you reach it. _(per-account)_ |
| Raise it by | 25 % | How much higher the next goal is. _(per-account)_ |
| Never raise it past | 0 | 0 = no limit. _(per-account)_ |
| Show take-home money | Off | Adds what you keep after the platform's share and your agency's fee, beside estimated value. _(per-account)_ |
| Platform's share | 0.0 % | The part of a diamond's value the platform keeps. 0 if your diamond value is already what you receive. _(per-account)_ |
| Agency's fee | 0.0 % | Taken from what is left after the platform's share. _(per-account)_ |
| Show the forecast | On | An estimate of diamonds for the hours you plan, on Analytics → Overview. |
| Hours I plan to go live | 10.0 h | The forecast is for this many hours. _(per-account)_ |
| Base it on my last | 12 lives | How many recent lives the estimate uses. |
| Ideal length: lives needed | 2 lives | A stretch of a live is judged once at least this many lives lasted that long. |
| Ideal length: tailing off means | 40 % | The rate has tailed off when it stays under this share of your best stretch. |
| Hosts side by side: measures | auto | Leave empty for all. Choose from: lives, hours, diamonds, value, rate, gifters, peak, viewers, comments, follows. |
| Rival to compare with | auto | The @username of another host this app watches. Empty = the watched host you share most viewers with. _(per-account)_ |
| Posts: a live counts as following if within | 24 h | Hours between a post and the start of the next live. |
| Posts: compare with my last | 10 lives | Your usual is the middle rate of this many lives before. |
| Posts: a gap needs at least | 2 posts | A gap between posting and going live is only called best with this many posts. |
| Posts: your usual needs at least | 5 posts | A post is called above or below your usual only when at least this many other posts have a reading at the same age. |
| Posts: a best day or hour needs at least | 3 posts | A day or an hour is only named the best time to post when it has at least this many posts. |
| Posts: taking off means | 3.0 times usual | A recent post is taking off when its views reach this many times the account's usual at the same age. Lower alerts more often. _(per-account)_ |
| Best times: diamonds per viewer hour | On | Adds this measure to the Best times heatmap. |
| Message for a supporter gone quiet | Hi {name}, we have missed you in {host}'s lives. Hope to see you again soon! | Copied to the clipboard for you to send yourself. You can use {name}, {username}, {host} and {days}. _(per-account)_ |

## Live helpers

| Setting | Default | Notes |
|---|---|---|
| Warn when the room is emptying | On | The co-pilot warns when viewers or chat fall quickly. |
| Warn at a fall of | 30 % | How big a fall in viewers or chat counts as a drop. |
| Measured over | 120 s | The stretch of time the fall is measured over. |
| Then stay quiet for | 300 s | So one slump does not warn again and again. |
| Watch | Viewers and chat | Whether to watch the viewer count, the chat rate, or both. |
| Tell me when a top supporter arrives | On | Shown on the co-pilot when someone in the segments below joins your live. |
| Which supporters | Whale, Regular | Segments from Analytics → Gifters: Whale, Regular, New, Lapsed, One-time, Occasional. |
| Sound | No sound | A sound when a top supporter arrives, played on this PC. |
| Show the battle gap | On | Under the battle bar: the gap, how fast each side is scoring, and what you need to draw level. |
| Highlight the last | 30 s | The closing seconds of a battle are highlighted. |
| Scoring rate measured over | 30 s | The scoring rates under the battle bar are averaged over this long. |
| Hide repeated messages | On | A message repeated too often is kept out of the co-pilot's lists. |
| Repeated at least | 3 times | How many times the same message must appear before it is hidden. |
| Within | 60 s | The repeats must happen within this long. |
| My warn words | auto | Your own list. The co-pilot flags a comment that contains one. It says nothing about TikTok's rules. |
| Moderator view | Off | The co-pilot without money figures, for someone helping in the room. |
| Panels to show | alerts, questions, returning, first, goal | Any of: alerts, questions, returning, first, goal. |
| Digest after every live | On | Top moments, biggest drop-offs, new top gifters and a few suggestions, saved when a live ends. |
| Top moments to list | 5 | How many of the live's best moments the digest lists. |
| Drop-offs to list | 3 | How many of the biggest falls in viewers the digest lists. |
| A drop-off is a fall of | 20 % | Viewers falling by this share from one minute to the next. |
| Top gifters to check for new faces | 5 | The digest names anyone new among this many top gifters. |
| Overlays for OBS | Off | Serves five browser-source pages on this PC only: goal bar, gifter leaderboard, recent gifts, poll results and giveaway winner. _(restart)_ |
| Port | 8765 | The pages are at http://127.0.0.1:<port>/ on this PC. _(restart)_ |
| Leaderboard rows | 5 | How many gifters the leaderboard overlay shows. |
| Recent gifts shown | 6 | How many of the latest gifts the recent-gifts overlay shows. |
| Gift-tier triggers | Off | Writes a line to Triggers/events.jsonl and to the overlay server when a gift reaches a tier, for other tools. |
| Tiers (diamonds) | 100, 1000, 5000 | A gift fires the highest tier it reaches. |
| Remind me before a planned live | 15 min | An alert this long before a slot in your weekly plan (co-pilot → Before you go live). 0 = no reminders. |
| Speak alerts during a live | Off | While the co-pilot is open for a live, the PC says the events chosen below. Nothing is sent to the live itself. |
| Mute voice alerts for now | Off | Silences speech and sounds without changing your choices. The speaker button on the co-pilot does the same. |
| A gift arrives | Say it | What happens when a gift at or above the size below arrives: its sender and name are said, or a short sound plays. |
| Only gifts worth at least | 100 diamonds | Smaller gifts stay silent, so a stream of roses does not talk over you. |
| A top supporter arrives | Say it | When someone from your chosen segments (Supporter arrives, above) joins: 'Maya is here', or a short sound. |
| A new follower | Nothing | When someone follows during the live. Off by default: in a busy live it is a lot of talking. |
| A question in chat | Nothing | When a comment ends in a question mark, it is read out. Off by default. |
| Voice volume | 80 % | How loud the voice is. Sounds use your system's volume. |
| Voice speed | 0 | 0 is the voice's normal speed. Lower is slower, higher is faster. |
| Voice | auto | The name of an installed voice. Empty = your system's default. Choose from a list in the co-pilot's Voice alerts. |
| Pause between lines | 1.5 s | Silence left after each spoken line, so alerts never run together. |
| Lines that may wait | 5 | When more lines than this are waiting, the oldest is dropped, so a gift storm never talks for minutes. |

## Live co-pilot

| Setting | Default | Notes |
|---|---|---|
| Goal | Diamonds | What the progress bar in the co-pilot window counts during a live. |
| Goal target | 1000 | The number you want to reach in one live. 0 hides the goal bar. |
| Question stays open for | 180 s | How long an unanswered question stays on the co-pilot before it drops off. |
| Window opacity | 92 % | How see-through the co-pilot window is, so you can keep it over other apps. |
| Text size | 13 px | Size of the text in the co-pilot window. |
| Open when my account goes live | Off | Opens the co-pilot automatically when the account below goes live. |
| My account | auto | Your own @username. The co-pilot treats this account as the host. |

## Weekly digest

| Setting | Default | Notes |
|---|---|---|
| Make a weekly digest | On | Once a week, makes a one-page summary of growth, best live, top supporters and best time. |
| Day | Monday | Which day the weekly digest is made. |
| Time | 09:00 | What time of day the weekly digest is made. |
| Send headline to phone | On | Also sends the headline numbers to your phone, if phone alerts are on. |
| Open the digest when it is ready | Off | Opens the digest page in your browser as soon as it is made. |

## Posts

| Setting | Default | Notes |
|---|---|---|
| Track posts | On | Watch for new videos and photo posts. _(per-account)_ |
| Auto-download new posts | On | Saves every new post to your PC as soon as it appears. _(per-account)_ |
| Download existing posts at first check | Off | Also saves the posts that were already there when you added the account. _(per-account)_ |
| Track stories | On | Watch for new stories. _(per-account)_ |
| Auto-download stories | On | Saves stories to your PC before they disappear after 24 hours. _(per-account)_ |
| Posts examined per check | 30 | How many of the newest posts to look at on each check. 30 is plenty unless someone posts a lot. |
| yt-dlp format | bv*+ba/b | Advanced: which video quality the downloader picks. Leave as it is unless you know you need to change it. |
| gallery-dl fallback for photo posts | On | Uses a second download tool for photo slideshows when the first one can't. |
| Download timeout | 600 s | Gives up on a single download if it takes longer than this. |
| Download sub-folder | {handle} | How downloads are sorted into folders, e.g. one folder per account. |
| Latest posts shown for an account | 12 posts | How many posts an account's Overview shows at first. More adds the same number again. Each account can have its own. _(per-account)_ |
| Track post performance | On | Records each recent post's views and likes over time, so you can see how fast it grew. _(per-account)_ |
| Sample views and likes every | 3600 s | How often views and likes are noted. They are read during the normal posts check. _(per-account)_ |
| Track each post for | 14 days | Posts older than this are no longer sampled. |

## Notifications

| Setting | Default | Notes |
|---|---|---|
| Alerts on | On | Off: no pop-ups and no phone alerts. Each account can be switched off on its own; its activity is still recorded. _(per-account)_ |
| Windows toasts | On | Shows pop-up notifications on this PC. |
| Toast sound | On | Plays a sound with each pop-up. |
| Which sound | Windows default | The sound an alert plays. Each account can have its own, so you know who it is without looking. _(per-account)_ |
| My own sound file | auto | A .wav file to play when 'My own sound file' is chosen. Each account can have its own. _(per-account)_ |
| ntfy push to phone | Off | Sends alerts to your phone with the free ntfy app. Scan the QR code above to set it up. |
| ntfy server | https://ntfy.sh | The ntfy service to use. Leave as ntfy.sh unless you run your own. |
| ntfy topic | auto | Your private channel name for phone alerts. Anyone who knows it can read them, so keep it secret. |
| ntfy access token | auto | Only needed if you run your own password-protected ntfy server. |
| Attach cover/avatar images | On | Adds the profile picture or video cover to phone alerts. |
| Discord alerts for a team | Off | Sends the alerts ticked under Events to a Discord channel. Everyone in that channel can read them. |
| Discord webhook link | auto | Paste the webhook link from the channel's settings (Integrations, Webhooks). Keep it private: it lets anyone post there. |
| Telegram alerts for a team | Off | Sends the alerts ticked under Events to a Telegram chat through your own bot. Everyone in that chat can read them. |
| Telegram bot token | auto | The token BotFather gave you for your bot. Keep it private: it lets anyone send as the bot. |
| Telegram chat ID | auto | The number of the chat or group the bot posts in (a group's starts with -), or a public @channelname. |
| Do not disturb | Off | Silences every alert. Everything is still recorded in Activity. |
| Quiet hours | Off | Turns on quiet hours, for example overnight. |
| Quiet from | 23:00 | When quiet hours begin. |
| Quiet until | 07:30 | When quiet hours end. |
| During quiet hours | Deliver silently | What happens during quiet hours: alerts arrive silently, are held back, or only lives get through. |
| Toast 'Mute' button duration | 60 min | How long the Mute button on a pop-up silences alerts. |

### Per-event notifications

| Event | Windows toast | Phone (ntfy) | ntfy priority |
|---|---|---|---|
| Account went live | On | On | 4 |
| Live ended | Off | Off | 2 |
| New post | On | On | 3 |
| A post is taking off | On | On | 3 |
| New story | On | On | 3 |
| Guest joined a watched host | On | Off | 3 |
| Watched account is a guest elsewhere | On | On | 4 |
| Watched person spotted in a live audience | On | On | 3 |
| Keyword said in a live chat | On | Off | 3 |
| Nickname changed | On | On | 3 |
| Bio changed | On | Off | 2 |
| Avatar changed | On | Off | 2 |
| Follower milestone | On | Off | 2 |
| Recording finished | On | Off | 2 |
| Post downloaded | Off | Off | 1 |
| Repeated errors / account unreachable | On | Off | 3 |
| TT HostKit update available | On | Off | 2 |
| Weekly digest ready | On | On | 3 |
| A record live (most diamonds or viewers yet) | On | On | 3 |
| A top gifter is back after a gap | On | Off | 3 |
| A live far below your usual | Off | Off | 2 |
| Monthly report ready | On | Off | 2 |
| Digest after a live ready | On | Off | 2 |
| A live was not recorded, or only in part | On | On | 4 |
| A planned live is about to start | On | On | 4 |

## Phone app

| Setting | Default | Notes |
|---|---|---|
| Phone app | Off | Serves a phone-sized TT HostKit to phones you pair by scanning a code. Only on your own Wi-Fi; off by default. |
| Let the phone make changes | On | On: a paired phone can pause, check, record and add accounts. Off: it can only look. It can never delete. |
| Port | 8787 | The port the phone app is served on. Windows may ask once to allow it on private networks: say yes. |
| Pairing key | auto | The secret inside the pairing code. Anyone on your Wi-Fi who has it can open the phone app, so keep it private. |
| Show notes about viewers in the phone app | Off | On: notes about viewers show in the phone app to everyone paired. Off: they are only on this PC. |
| View-only people may write notes | Off | On: view-only people can also write viewer notes and handover notes. They still cannot change anything else. |

## Capture

| Setting | Default | Notes |
|---|---|---|
| Screenshot shortcut | Ctrl+Shift+S | Works in every window of the app. Empty = no shortcut. |
| Copy each screenshot to the clipboard | On | Ready to paste into a chat or an editor. |
| Screenshots folder | auto | Empty = <data>/Screenshots. One folder per account inside it. |
| Record shortcut | Ctrl+Shift+R | Starts and stops a recording of the window in front. Empty = no shortcut. |
| Record sound | On | What the PC is playing (the live or the replay as you hear it) goes into the recording. |
| Recording shape | As the window | A fixed shape fits the window inside that frame. |
| Save the last | 30 s | How much of a live the 'Save the last seconds' shortcut cuts out of the recording that is running. |
| Save the last seconds shortcut | Ctrl+Shift+L | Empty = no shortcut. |
| Card size | 9:16 vertical, 1080x1920 (TikTok, Reels, Shorts) | The shape of share cards and animated cards. |
| Show the TikTok safe-zone guide | Off | Marks where TikTok's own buttons and caption sit, in presentation mode and on card previews. Never in a saved file. |
| Presentation mode shortcut | Ctrl+Shift+P | Empty = no shortcut. Esc always leaves presentation mode. |
| Text size in presentation mode | 125 % | Bigger text reads better on a phone. 100 % is the normal size. |
| Stamp captures with the brand | On | Adds a slim strip with the host's picture, handle and your credit under screenshots, panel pictures and recordings of that host. _(per-account)_ |
| Brand colour | #7C6CFF | A colour as #RRGGBB. Used on cards and the stamp. _(per-account)_ |
| Second brand colour | #22D3EE | A colour as #RRGGBB. _(per-account)_ |
| Editor's credit | auto | For example: Edit by @yourname. Shown small on cards and the stamp. _(per-account)_ |
| Hashtags for captions | #tiktoklive #live | Added to every drafted caption. _(per-account)_ |

## TikTok account

| Setting | Default | Notes |
|---|---|---|
| Use my sign-in for checks | Off | Lets checks and downloads see what your account can see. Off is safest: TikTok may limit accounts used by tools. _(per-account)_ |
| Pause other checks while I browse | On | Live checks and recordings go on. Other checks wait while Browse is open, up to the longest pause after your last page. |
| Longest pause while browsing | 15 min | How long other checks wait after the last page you opened in Browse. Then they go on, even if Browse stays open. |

## Network

| Setting | Default | Notes |
|---|---|---|
| Proxy | auto | Leave empty if your VPN covers the whole PC. Only fill this in if you use a proxy app. _(restart)_ |
| Browser impersonation | Chrome | Which browser the app pretends to be when it talks to TikTok. Chrome works best. |
| Pause checks while offline | On | If TikTok can't be reached (for example the VPN is off), pause checks instead of piling up errors. |
| Offline retry | 20 s | While offline, how often to test whether TikTok is reachable again. |

## Storage

| Setting | Default | Notes |
|---|---|---|
| Data folder | auto | Main folder for the app's data. Leave empty for the standard Windows location. _(restart)_ |
| Downloads folder | auto | Where saved posts and stories go. Leave empty to keep them in the data folder. _(restart)_ |
| Recordings folder | auto | Where recorded lives go. Choose a big drive if you record a lot. _(restart)_ |
| Chat logs folder | auto | Where saved live chats go. _(restart)_ |
| Keep logs for | 14 days | Old log files are deleted after this many days. |
| Keep cache for | 30 days | Temporary files (pictures, previews) are cleared after this many days. |
| Keep activity for | 365 days | Entries in Activity older than this are removed. |
| Clean up automatically | Off | Applies the rules below by itself a few times a day. Off: nothing below is removed until you clean up by hand. |
| Keep recordings for | 0 days | Recordings older than this go to the Recycle Bin. 0 keeps them for ever. |
| Most space for recordings | 0 GB | When recordings take more space than this, the oldest go first. 0 means no limit. |
| Keep saved posts for | 0 days | Saved posts and stories older than this go to the Recycle Bin. 0 keeps them for ever. |
| Keep chat and gifts of lives for | 0 days | Older lives lose their chat and gifts, so they leave Replay, Search and Insights. 0 keeps them for ever. |
| Keep clips for | 0 days | Clips and highlight reels older than this go to the Recycle Bin. 0 keeps them for ever. |
| Keep exports for | 0 days | Exported files older than this go to the Recycle Bin. 0 keeps them for ever. |
| Keep screenshots and app recordings for | 0 days | Screenshots, app recordings and cards older than this go to the Recycle Bin. 0 keeps them for ever. |
| Keep follower history for | 0 days | Follower chart points older than this are removed. 0 keeps the whole history. |
| Keep post view samples for | 0 days | Post view readings older than this are removed. 0 keeps them all. |
| Keep "no longer listed" followers for | 0 days | People who left a follower list are forgotten after this long. 0 keeps them for ever. |
| Keep remembered viewers for | 0 days | Viewers not seen in a live for this long are forgotten. 0 keeps them for ever. |

## Updates

| Setting | Default | Notes |
|---|---|---|
| Check GitHub for app updates | On | Checks for a newer version of TT HostKit once a day. |
| Install app updates automatically | Off | Installs new versions by itself. Off: you are asked first. It never updates mid-recording. |
| Include pre-releases | Off | Also offers test versions before they are finished. Leave off for stability. |
| Auto-update tools | On | Keeps the download tools current. TikTok changes often, so this keeps things working. |
| Check every | 24 h | How often to check for updates. |
| Update yt-dlp | On | Keep the video downloader up to date. |
| Update gallery-dl | On | Keep the photo downloader up to date. |
| Update TikTokLive | Within 7.x only | Keep the live-chat tool up to date. 'Within 7.x' avoids big changes that could break features. |
