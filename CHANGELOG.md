# Changelog

## 2.3.2 - 2026-12-06

The window stays put when the app opens, quieter browsing, and a sign-in you can keep away from accounts that blocked you.

- **The window no longer vanishes and comes back** a few seconds after the app opens. Opening Browse the first time does not flash either.
- **Checks wait while you browse.** While Browse is in use, profile, posts, story and follower-list checks wait, so TikTok sees one person browsing and not a tool besides. Live checks and recordings go on. The pause ends by itself after your last page: 15 minutes at first, set in Settings → TikTok account → **Longest pause while browsing**; **Pause other checks while I browse** switches it off.
- **The browser gives TikTok the same name Chrome does,** without Qt's own word in it. Any "are you human" check TikTok shows is still yours to answer.
- **Use my sign-in for checks, per account.** In an account's Overrides, switch it off for an account that has blocked you: that account is read without your sign-in, the others with it.
- **The sign-in is known from the start.** After a restart, checks did not use your sign-in until Browse or Settings had been opened, so the setting seemed to do nothing. The app now reads it as it starts.
- **A failed tool update is tried again in 30 minutes,** not a day later. It failed when a tool was running at that moment (Windows will not replace a running program), and the failure was counted as done.

## 2.3.1 - 2026-12-05

Smoother, clearer and easier to use with the keyboard: nothing blinks or jumps when the app refreshes, one account picker, and the review's fixes.

- **Keyboard focus you can see.** Buttons, tabs and checkboxes show a clear ring when you move to them with Tab. A mouse click shows none.
- **When one account is chosen, every page says so.** The top of the page reads "Showing @… only" with **Show all accounts**. The row of earlier pages there is gone; right-click **Back** for the recent pages.
- **The account switch always stays.** Settings → General → Back and Forward bar now hides only Back and Forward.
- **Opening another account sticks.** With an account chosen, a toast's **Watch** or a right-click into another account's Analytics is no longer pulled back to the chosen account a few seconds later.
- **Accounts: fewer buttons.** **Watch live** (while live), **Check now**, **More** and the Monitoring switch. **More** has Browse, Overrides and Remove; the bin is no longer beside the switch.
- **Dashboard.** **Needs attention** says **All good** when nothing does; **Live right now**, **Recorded** and **New posts** open their pages; **Check all** is an ordinary button, as the page keeps itself up to date.
- **Tables.** The arrow and ⋯ at the end of a row show on the row under the pointer (or the keyboard's row) only.
- **Settings** stay within a readable width on a wide window.
- **Colours.** "Bad" (below usual, a fall) is a red-orange of its own, apart from the red of a live; grey text in the light theme is darker and easier to read.
- **Explore** no longer clears the list you are reading once a minute; it keeps the cell you clicked when new gifts arrive.
- **ffmpeg** is checked on a helper thread at start-up: the window and the live checks never wait for it.
- **Post counts.** Views, likes, comments and shares of saved posts follow each listing, also with performance tracking off.
- **Colour only for figures.** A title ending in "(new)" or "(lost)" is no longer coloured as if it were a verdict.
- **Back** after hiding the page you were on works at the first press.

- **No blinking, no lost place, when the app refreshes in the background.** The Accounts list and the list on the Live page were thrown away and built again at every background refresh (at least every 30 seconds), which blinked; now only a row whose name, picture, followers, state or "last live" wording changed is redrawn. On Accounts, a refresh no longer shows every section for a moment, no longer reloads the open section (Followers, Posts…) from the start or scrolls back to its tabs, and no longer pulls the page back to the account chosen in the switch at the top while you are reading another one. Measured on every page: a refresh with nothing new rebuilds nothing.
- **A story check that fails says so.** When TikTok answers with a bot check (a JavaScript challenge) or the story lookup runs out of time, the check used to read as "no stories", so stories were missed and nothing said why. It is now an error on the account and in the log, and it is tried again at the next check. Stories last 24 hours, so a later check that gets through still finds them.
- **One account picker.** Activity, Recordings, Search and Analytics no longer have an account box of their own beside the switch at the top: the switch is the only one, and every page follows it. Analytics needs one account for its views; while the switch says All accounts it says which account it shows ("Showing @… · pick an account at the top"). The Follower trend card on the Dashboard keeps its own picker only while all accounts are shown. Recordings of an account no longer watched are still found by typing its name in the Recordings search box.
- **"TikTok is limiting" says what pauses.** When TikTok refuses profile pages, only the profile checks rest (followers, likes, bio changes); the live check keeps running and lives are still seen and recorded. The Recordings status used to say a live might be seen late; it now says profile checks are paused until a time and that live checks and recording carry on.

## 2.3.0 - 2026-12-05

Explore, account focus, post comments and shares, Back and Forward, and colour that says how a number stands.

- **One account, or all of them, everywhere.** An account switch at the top of every page, beside Back: pick one account and the Dashboard, Activity, Recordings, Search, the Live list and Analytics show only it, until the ✕ beside the switch takes you back to all accounts. Picking an account in a page's own account box sets the switch too. The Accounts page keeps its whole list and shows the account chosen. Alerts still come for every account. The choice is remembered.
- **Every table sorts and every column can be sized.** Accounts → Recordings now sorts (size by bytes, date by time), and the lives list, Followers and Following and the TikTok Studio import preview let you drag every column with a heading. The import preview keeps the order of your file.

- **Comments and shares of each post.** The posts check now notes each post's comments and shares with its views and likes, from the same listing, so it costs no extra requests. Analytics → Posts → Scoreboard adds Comments, Shares and Engagement (likes, comments and shares per view) at the end of the table, with a card for each. Posts read before this version show – for them.
- **Colour says how a number stands.** Figures with a verdict are drawn in its colour, the word kept beside it: above or below your usual, taking off, a rise or a fall against the period before. Number cards on the Dashboard and in Analytics have a coloured edge and number.
- **Back and Forward.** A bar over every page shows where you came from, with Back and Forward at the top right; each page comes back with the same account, tab and scroll. Alt+Left, Alt+Right and the mouse's side buttons work too. Settings → General → Back and Forward bar hides the bar.
- **Menu on either side.** Settings → General → Sidebar side: left, right, or following the language. The button beside the pin at the top of the menu moves it to the other side.
- **Explore: slice and dice the saved lives.** A new lens in Analytics. Count gifts, comments, follows, shares or lives; add them up as a count, diamonds, value, different people, per live or share of the total; and lay them out by any two of weekday, time of day, hour, day, week, month, live, minutes into the live, person, gifter segment, gift, gift size, during a battle and guest on screen. Two dimensions show as a heat map, one as bars, or as a table. A click on a cell lists what is behind it, with a double-click to play that moment. Filters for battles, guests, gift size, a person and a gift; the change against the period before; six starter views and views of your own; CSV export.
- **Explore's heat map has a colour scale** from deep indigo to amber, brighter for more, with a colour key under it; in the light theme the same colours run the other way. Explore has a symbol on its tab like every lens.
- **A demo copy runs beside the app.** A copy started on demo data (TTHOSTKIT_DEMO) has a single-copy name of its own, so it no longer just brings the running app to the front.
- **Database version 4.** Two columns are added to the posts tables. A copy of the database is kept beside it before the upgrade, and an older version of the app still opens the upgraded file.

## 2.2.4 - 2026-12-03

- **Ready for the Microsoft Store.** Each release now also builds a Microsoft Store package (MSIX) from the same source, for the Store listing that is being prepared. The Store signs that package, so a copy installed from the Store opens without Windows' blue warning. The installer on GitHub is unchanged and still unsigned.
- **The Store copy shares your data with the GitHub one.** Settings, recordings and statistics stay in the same folders, so you can move between the two without losing anything, and removing the Store copy does not delete them.
- **The Store copy is updated by the Store.** Its own update check and its updates of the download tools (yt-dlp, gallery-dl) are switched off, and About says "Updates come from the Microsoft Store". Store rules do not let an app download new code, and a Store app's files cannot be changed. New download tools arrive with each Store update.
- **Start with Windows works in the Store copy too.** It starts through the Store copy's own name, which stays the same from one version to the next.

## 2.2.3 - 2026-12-03

- **Mac: leaving presentation mode no longer ends the app.** Now and then the Mac app closed by itself when presentation mode was left, most often after the theme had been changed. While the app was being restyled, its memory clean-up could delete parts of pages that had been thrown away, and the restyle then touched one that was gone. The clean-up now runs before a restyle and waits until it is over. This was seen in the automated Mac checks only, and the fix was tried there; the Mac version has still not been run on a real Mac. Windows is not known to have been affected, and gets the same change.

## 2.2.2 - 2026-12-03

- **No row is cut in half.** A row that does not fit whole at the top or bottom edge of a table or list is not drawn until it fits, and the mouse wheel stops on the edge of a row. Lists of cards and picture grids are left as they were.
- **The People tab fills its tab** in the live viewer and in Replay. The summary, the filter and the search stay at the top, and the table takes the rest of the height with its header in place. Before, the table stayed a few rows tall and the spare height was spread between the parts.
- **A tab is as tall as what it shows.** In Analytics and in a past live, a tab took the height of the tallest other tab, so a short list was stretched over a page of empty space and the page scrolled for nothing.
- **Followers and Following: "Show more" stays on screen.** The list is sized to the room under the tabs, counting the button, so the list, its scroll bar and the button are in view together.

## 2.2.1 - 2026-12-02

- **Lives are noticed sooner.** Each account is checked for a live every 60 seconds instead of 120. Around the time of day an account usually goes live (from half an hour before to an hour after, going by its lives of the last four weeks) the checks run twice as often, never under 30 seconds; switch this off with **Settings → Monitoring → Check more often near usual live times**. A single failed look is tried again after 15 seconds, the longest wait after repeated failures is 10 minutes instead of an hour, and while TikTok cannot be reached the app tests every 20 seconds instead of 60. More checks mean more traffic to TikTok; if it starts limiting you, raise the interval.
- **Your settings move to the new values once**, where they were still the old defaults (120 s, 3600 s, 60 s). A value you chose yourself is left alone, and you can set the old values back.

- **Side files of another database are never applied to yours.** If a second copy of the app that saw an empty data folder leaves its side files beside your database, the app now moves them into `Backups` and opens your database without them. Before, opening the two together could empty the database. Nothing is deleted, and the database's own side files are left alone.

## 2.2.0 - 2026-12-02

The app in 26 languages, a new home screen and menu, a Recordings page, post analytics, tools for running a live, and a phone app that a team can share. Each line says what you get, and what it does not do.

### Languages

- **The app in 26 languages.** English, Gujarati, Nepali, Arabic, Bengali, Chinese (Simplified and Traditional), Dutch, Filipino, French, German, Hindi, Indonesian, Italian, Japanese, Korean, Malay, Polish, Portuguese, Russian, Spanish, Thai, Turkish, Ukrainian, Urdu and Vietnamese. Choose one on first start, under Settings → General → **Language**, or from the tray icon's **Language** menu. It changes at once, without a restart, and the phone app follows it.
- **An English button, always in English.** Beside the list there is a button marked **English**, so you can find your way back from a language you cannot read.
- **Right to left.** In Arabic and Urdu the whole window is laid out from right to left.
- **Dates, numbers and plurals** follow the chosen language: month and day names, the order of a date, and forms such as "1 gift" and "5 gifts".
- **A phone can have its own language.** The phone app follows the PC. **More → Language** on a phone chooses another for that phone only; numbers and reports worked out on the PC stay in the PC's language.
- **Lists you type** (usernames in Add accounts, chat keywords, and the list settings of the co-pilot and Analytics) may be separated with the comma of a Japanese, Chinese, Arabic or Urdu keyboard as well as the ordinary one.
- **A window that is already open** on its own (a replay, the co-pilot, the live viewer) keeps its old language until you open it again.
- **What is not translated.** The translations were made by machine and have not yet been read by a native speaker of each language, so some wording will be stiff or wrong: [help to correct one](https://github.com/tthostkit/tthostkit/blob/main/docs/translating.md) is welcome. The website and the help pages are in English only. Chat, names and gift names are shown as TikTok sends them. A few of Windows' own buttons (Yes, No, Cancel) stay in English, and where a setting asks you to type a keyword, the keyword is the English word shown.

### Home and menu

- **A home screen made of sections.** The Dashboard is now a set of sections: Live now, Recorded and missed, Last live against usual, This week, Supporters to thank, Space left, Follower trend and Recent activity. A section is there only when it has something to show. **Customise** hides sections and changes their order, and the phone app's Home follows the same choice.
- **The menu.** Recordings has its own place in the menu, and Logs moved into About (**Open logs**, or Ctrl+Shift+G). The menu is now Dashboard, Live, Browse, Accounts, Recordings, Activity, Analytics, Search, Settings, About.
- **Shortcuts follow the menu.** Ctrl+1 to Ctrl+9 open the menu items from the top and Ctrl+0 opens About. If you knew the old numbers, the ones after Accounts have moved by one.
- **Buttons with names.** Pause, Capture, Quiet and Light or Dark at the bottom of the sidebar carry their names while the sidebar is open.
- **Hide what you do not use.** Settings → **Show these areas** takes Browse, Analytics, Search, Activity, Recordings or the live co-pilot out of the app. Nothing is deleted, and Settings and About always stay.
- **Pinned accounts.** **Pin** on an account, or right-click → **Pin to the top of every list**, puts it first in every list of accounts.
- **Rows show what they can do.** A row in a table has an arrow that opens it and three dots that open its menu, the same menu as a right-click. Double-click and Enter still open it. Words such as "regular", "rising" or "finished" are drawn as small coloured labels, and people have their picture beside their name.
- **Add accounts takes usernames and profile links only.** The box says what it will add and what is not a username before you press Add.

### Recordings

- **A Recordings page.** Every recording of every account in one list, newest first: search by name or date, pick an account, play with chat and gifts, show in folder, keep, delete.
- **Recording status.** The page says whether recording is armed, which accounts are recorded by themselves and why the others are not, and how much space is left on the recordings drive.
- **Missed lives.** A live that was not recorded, or only in part, is listed with the reason in one sentence, and you get an alert. A stretch of twenty minutes or more when the app could not look (it was closed, the PC was asleep, TikTok was limiting checks) is listed as "may have been missed", without an alert. The app cannot know what happened while it was not running.
- **Keep for ever.** A recording marked **Keep for ever** is never removed by a clean-up or by "Recordings to keep per account", and neither is the chat of its live. Deleting it by hand asks about it by name first.
- **Safer clean-up.** If the list of kept recordings cannot be read, or a folder cannot be read to its end, the clean-up removes nothing from it that time.
- **Send to phone.** **Send to phone…** on a recording shows a code; a phone paired with the phone app, on the same Wi-Fi, plays the recording and can save it. It needs the phone app switched on.
- **Removing an account opens at once.** Its files are counted in the background, and the box then says how many there are and their size. A folder holding recordings marked Keep for ever stays where it is.

### Lives and replay

- **An easier timeline in Replay.** Point near a mark and a caption says what it is and when; a key under the bar names the colours with a count of each; a click on a mark starts three seconds before it.
- **A clip with captions.** In a replay, **Clip with captions…** cuts up to ten minutes as a vertical video with that stretch's chat burned in. The captions are the chat, not what was said: the app does not turn speech into text. It needs a recording and ffmpeg.
- **A report of a live to send.** **Report** on a past live makes one page for the host: the numbers, who to thank, the best moments, what to repeat and how the live compared with the usual. Save it as one HTML file or copy it as text. It names viewers and what they gave, so send it only to people who should see that.
- **The live viewer's tabs always fit.** In a narrow window, or in a language with long words, the tab names shorten and then become icons with the open tab named. No tab is cut off at the edge.
- **Side-by-side panels keep their widths.** A panel squeezed to a sliver is no longer remembered, and a divider you placed yourself is kept.
- **A fast first load.** The app keeps a small summary of each finished live, so Analytics and the lives lists do not read every chat file again after a start.
- **Rests are remembered.** If TikTok was limiting checks when you closed the app, the app waits out the rest of that pause after a restart instead of asking again at once.

### Analytics

- **Each lens opens on a summary.** Its two or three headline answers, one chart, and every view of the lens with what it says. It is worked out in the background, so the page opens at once.
- **Nothing falls off a narrow window.** Controls that do not fit move into **More**, and tabs into **More views**.
- **A table too narrow for its columns scrolls sideways** inside its card, instead of hiding values or cutting figures. A cell that is cut short shows its whole text when you point at it.
- **One lives list.** Wherever the app lists past lives it is the same list: sort it, search it, open a live with the arrow.
- **Thank-you list.** Gifters → Thank-you list: after a live, the top givers, first-time givers, people who came back and new followers, with three ready texts to copy. "First time" and "back" are judged against the lives the app has saved.
- **Income by month.** Reports → Income by month adds up each month: lives, hours, diamonds, estimated value and, if you switched take-home on, the platform's share and the agency's fee. These are estimates from the gifts the app saw, not TikTok's payout figures; a column counts the lives the app saw only in part.
- **Numbers from TikTok Studio.** Audience → From TikTok Studio imports a CSV or XLSX file you downloaded from TikTok Studio and shows it beside the app's own numbers. The app could not be tested with a real file from TikTok, so it shows every column and asks what each is before storing anything. Imported numbers are marked as imported: the app cannot check them.

### Posts

- **Post analytics.** A new **Posts** lens, made from the view and like counts the app already notes for recent posts. **Scoreboard**: every post with views, likes, like rate, and views after 1 hour, 24 hours and 7 days, each marked above or below the account's usual. **Growth**: whether a post is still growing or finished, and a curve for the newest posts. **Best time to post**: day and hour of posting against views at 24 hours. A number the app has no reading for is shown as –, and "not enough posts yet" is said when there are too few to judge. See [the guide](https://github.com/tthostkit/tthostkit/blob/main/docs/user-guide.md#posts-scoreboard-growth-and-best-time).
- **A post is taking off.** One alert, once per post, when a recent post has at least 3 times the views that account's posts usually have at the same age. The switches are under Settings → Notifications; the multiple is under Settings → Goals & reports and can differ per account.

### People and privacy

- **Erase one person's data.** When a viewer asks you to remove what the app has saved about them: right-click them → **Erase this person's data…**. The box counts what is held (chat lines, gifts, guest and ranking entries, follower list entry, your note, their picture), then deletes it for good from the database, its daily copies, the copies an import from another PC left in Backups, and the chat logs; everyone else's lines stay. They are not stored again afterwards, unless you untick that. Recordings, clips, screenshots and exported files are not changed, and the box says so. See the [FAQ](https://github.com/tthostkit/tthostkit/blob/main/docs/faq.md#a-viewer-asked-me-to-remove-their-data-how-do-i-do-that).

### Working with others

- **The phone app for several people.** Settings → Phone app → **People who can connect** gives each helper a link of their own, with their name on it, as **Full access** or **View only**. You see when each last connected and can stop one person without disturbing the rest. View only limits what a person can change, not what they can see.
- **Shared notes.** A handover note on each account, "for whoever is on next", that everyone paired can read. Notes about viewers can be shared with paired phones too: that is off until you switch it on, and until then they stay on the PC. Every note shows who last changed it and keeps its earlier versions. If someone else changed a note about a viewer while you had it open on the PC, the app shows both texts and asks which to keep: theirs, yours, or go back to yours and edit it.
- **"New key" changes only your own code.** Phones paired with your code scan the new one. People you added keep their own links: to stop one of them, remove them from the list.
- **Alerts to Discord or Telegram.** Settings → Notifications → **Alerts for a team** sends the alerts you choose to a Discord channel or a Telegram chat. You need your own Discord webhook or Telegram bot. Only the alert's text is sent, and everyone in that channel or chat can read it.
- **Move to another PC.** Settings → Storage → **Move to another PC** makes one file with your database, settings and, if you tick them, chat, posts and recordings, and imports it on the other PC. It copies once and replaces the lists there; it does not merge two PCs or keep them in step. The file does not carry the list of people who can connect to the phone app, and an import keeps the phone pairings of the PC it runs on. The file is not encrypted and holds other people's chat and names: keep it private.

### Tools for a live

- **Before you go live.** Your own checklist to tick, and a weekly plan of live slots with a reminder before each. A time is suggested from your Best times once three lives are saved.
- **Voice and sound alerts.** The PC can say a gift above a size you choose, a top supporter arriving and, if you want, new followers and questions, or play a short sound instead. It works while the co-pilot is open for that live, and is heard on your PC only.
- **Giveaway picker.** Set the rule (a keyword, a gift, a follow), see who is in, and draw with the computer's secure random source. Every draw and re-draw is kept in a log with its rule and the number of entrants.
- **Chat polls.** Write the options, start, and the app counts one vote per person from the chat. The app only reads a live: it cannot post in the chat, so you read the options and the result out yourself.
- **Two more overlay pages.** With overlays on, `/poll` and `/winner` are browser sources for the running poll and the winner's name. They show only after you press **Show on overlay**.

### Phone app

- **The same home as the PC.** Home shows the PC's sections in the order you chose.
- **More in Insights.** Posts, Post growth, Best time to post, the Thank-you list, Income by month and the numbers from TikTok Studio.
- **Who you are.** More says who is signed in and with which access, and a view-only phone says **View only** at the top of every screen.

### Settings and first run

- **Essentials and Advanced.** Settings opens on **Essentials**, the two dozen settings most people need. In every section those come first and the rest wait under **Advanced**. The search still looks at every setting and says how many it found.
- **First-run setup.** With no accounts yet, four short steps offer to add an account, choose what is recorded, set alerts and quiet hours, and switch on the phone app. Each can be skipped; **Run setup again** is at the bottom of Essentials.

### Updates and install

- **Updates are signed.** Each release's list of checksums is signed with the project's own key, and from this version on the app refuses an update whose list is not signed with it. The step from 2.1.1 to this version is still checked by checksum only, because 2.1.1 does not know the key. The installer file itself is still not signed for Windows, so the blue box stays.
- **The Mac download's checksum list is signed too**, with the same key, from this release. The Mac install line still checks the checksum only; the signature is there for anyone who wants to check by hand.
- **The install line works on a PC with Windows' default script policy.** Before, such a PC downloaded everything and then set nothing up. A failed set-up now stops with a plain message, and a warning from the self-tests no longer aborts the install.

### Fixes and small things

- Names in the live viewer's chat can be read on the dark theme.
- The Followers list hides a column that has no value in any row.
- "Next read in N minutes" on the follower lists reads correctly.
- The preview of a report uses the app's fonts.
- An error message about a failed phone alert no longer shows your ntfy topic.
- Messages about a VPN no longer name one product.
- **The database and the log carry the app's name**: `tthostkit.sqlite3` and `tthostkit.log`. The first start renames the files of an earlier version, with nothing copied and nothing lost; if a file is in use the app goes on with the old name and tries again next time. Older backups keep their names and are still used.
- Behind the scenes: the engine is split into six files by job, with no change in what it does.

## 2.1.1 - 2026-12-02

A full review of the app: security, the engine, the numbers, the screens and how it is built and released. Nothing new to learn; a lot that is safer and more correct.

- **Updates are checked.** The Windows update and the PowerShell install line now check the download against the release's checksum and stop if it does not match. An update that installs but cannot start is undone at that start, and is not installed again by itself.
- **Your data is safer.** The database is copied once a day (a week of copies, in the data folder's `Backups`), and before any change a new version makes to it. A damaged database is moved aside and the newest copy put in its place, with a message.
- **Phone companion.** "New key" and switching it off now cut off a phone that is still connected. It answers only devices on this PC's own network. A device that is not paired can no longer stall it. The right key always pairs, so nobody can lock you out.
- **Recording.** A recording that breaks off while the live goes on carries on in a new part. Two recordings can no longer start for one live. A recording is never left half-finished under its final name.
- **Lives.** After a restart, an account that is live is announced again, and no false "live ended" is sent. One wrong "not live" answer from TikTok no longer ends a live. Checks that hit an error start again instead of stopping for good.
- **Numbers.** A live cut off by a crash no longer counts as still running. "All time" is no longer cut short by other accounts' lives, and the phone and the PC now use the same lives. "This month" is compared with the same days of last month. Totals across accounts keep each currency apart. Follower gains are not shown for an account too large for TikTok to list whole. A live that crosses midnight is filed by when each gift was given.
- **Faster with a lot of history.** Analytics uses about a third of the memory it did and no longer re-reads finished lives. The replay list scans each recordings folder once (40 lives with 300 recordings: 12.7 s before, 0.13 s now). Searching people uses an index (0.3 s before, a few thousandths now). The first live after starting connects without the ten-second wait.
- **Settings.** Changing one setting no longer undoes changes made elsewhere, such as a new pairing key or Do not disturb. "Reset section" asks first, and keeps folders and keys.
- **Clean-up.** The cache rule no longer removes your TikTok sign-in or gifters' pictures. An account that shares its folders with another (names that differ only by an underscore at an end) keeps them.
- **Installer.** A Windows user folder with an apostrophe in its name no longer stops the install.
- **Behind the scenes.** Tests run on every change, on Windows and Mac. The build attaches its files to a draft release, so nothing is uploaded by hand. Package versions are held at the newest ones tested.

## 2.1.0 - 2026-12-02

- **Phone app.** Settings → Phone app serves TT HostKit to phones on your home network, paired by scanning a code: who is live with a live room, replays with the recording and chat in step, supporters, the full analytics, activity, search and storage. With control on, the phone can pause, check now, record, mark a moment and add an account. Off by default; it can never delete anything.
- **Try it without a phone.** Settings → Phone app → **Try it on this PC** opens the phone app in a phone-sized window on the computer. Settings → Notifications → **See it on a phone** shows how alerts look on a phone's lock screen.
- **Help.** A new guide, [TT HostKit on your phone](docs/phone.md), covers phone alerts and the phone app with pairing and fixes. Troubleshooting is rebuilt by where the problem is. Both are on the website.

## 2.0.6 - 2026-12-01

- **Mac version (beta, untested on a real Mac).** One line in Terminal installs it; see the README. Built and tested on GitHub's Intel Mac machines.
- A Desktop shared between PCs by OneDrive: the installer no longer overwrites another PC's shortcut and gives this PC one with its own name; uninstalling removes only this PC's shortcut.
- A 30-second promo film on the website and the GitHub page.

## 2.0.5 - 2026-12-01

- **Smaller recordings.** Settings → Live → Make recordings smaller encodes a recording again after the live ends. Pick a level from the list (Light, Balanced, Strong, Smallest) or Custom with your own quality number and picture size, and H.265 or H.264. Each account can have its own level. The original is only replaced when the smaller file is complete.
- **Recordings to keep per account.** Only the newest recordings of an account are kept and older ones go to the Recycle Bin. 0, the default, keeps them all; each account can have its own number. The maximum recording length can also be set per account.
- **Alerts on or off per account.** Overrides → Notifications → Alerts on switches one account's pop-ups and phone alerts off without touching the others.
- **Latest posts: your number, and More.** How many posts an account's Overview shows is a setting, per account, and a More button shows the next ones.
- **Storage shows where things are.** An empty folder setting now shows the folder actually in use.
- **Fix: pop-ups could fail after an account stopped being checked.** Every pop-up is now shown from one thread that lives as long as the app, so "recording saved" appears when the app closes or restarts mid-live.
- **Fix: clicking an account always shows it.** On the Accounts page a click fills the right side even when the list already counted that account as selected.
- **Tidier.** A half-made smaller copy left by a closed app is cleared at the next start.
- **Fix: activity of a removed account is removed too,** including recording entries that were saved under the username only.
- **A sound of its own for each account.** Settings → Notifications → Which sound picks the alert sound: one of Windows' own, your own .wav file, or none. In an account's Overrides → Notifications you can give that account a different one, and **Hear its alert** plays it.
- **Removing an account removes all of it.** Its activity entries and the guests and viewers recorded in its lives now go too, and leftovers from earlier removals are swept up.

## 2.0.4 - 2026-12-01

- **Built in the open.** Releases are now built by GitHub Actions from the tagged source, installed and tested on a clean machine, and published with their checksums. How it works is in the code signing policy; releases are not signed yet.
- **The installer says what the app connects to** before installing, with a link to the privacy page, and carries its product name and version.
- **Third-party notices.** What the app is built on and each part's licence, in THIRD-PARTY-NOTICES.md.
- **Reports carry no app credit.** The saved reports end with what the numbers cover, without a "generated by" line.
- **The user guide and the settings reference are on the website**, beside the how-to answers.
- **One tagline.** "The live host's toolkit: record, replay and grow" on the website, the README and the promo images.

## 2.0.3 - 2026-12-01

- **Fix: no flash the first time you open Browse.** The window used to be taken down and put back the first time a web page was shown in it.
- **People have their pictures everywhere.** Jump to (Ctrl+K), every table that names a person and the followers and following lists show the person's picture, or their initial on their own colour when no picture has been saved.
- **A new website.** tthostkit.github.io has been redesigned for PC and phone.

## 2.0.2 - 2026-12-01

- **A home of its own.** The project now lives at `github.com/tthostkit/tthostkit` and the website at `tthostkit.github.io`. Old links are redirected, and the app checks the new place for updates.
- **Help on the website.** "How do I…?" is a page on the site, and About has a Website button.

## 2.0.1 - 2026-12-01

- **Install this one fresh.** The app's code folder took the new name too, so a copy of 2.0.0 cannot update itself to this version: run the installer (or the PowerShell line) once more. Settings, data and recordings are kept, and updates work as usual from here on.
- **Latest posts as tiles.** On Accounts → Overview the latest posts are the same small tiles as the Posts tab, with a Grid / List switch that is remembered.
- **Overlays pictured.** The website's OBS page shows the three overlays themselves.

## 2.0.0 - 2026-12-01

- **The app is now called TT HostKit.** It was TikTok Watch. Only the name changes: every feature, setting and recording is as it was. TT HostKit is not affiliated with, endorsed by or sponsored by TikTok.
- **Your settings and data carry over.** On its first start the new version carries over what the old name left behind: your settings move to `%APPDATA%\TTHostKit`, start-with-Windows and the notification entry take the new name, and the Desktop and Start menu shortcuts are renamed (only shortcuts that start this app). Your data folder is not moved: if it was at the old default place, the app keeps using it there. Nothing of yours is deleted.
- **New home on GitHub, and a clean start.** The project is at `github.com/tthostkit/tthostkit`. The versions called TikTok Watch are withdrawn and do not update themselves: install TT HostKit, which removes the old program for you and keeps your data.
- **Kept as they were.** Your phone-notification topic (only new topics start with `tthostkit-`), the data folder with your TikTok sign-in, and the old `TIKTOKWATCH_*` environment variables, which still work beside the new `TTHOSTKIT_*` ones.
- **A double-click installer.** `TTHostKit-Setup.exe` installs for you only, with no administrator rights: shortcuts, start-with-Windows, an entry in Windows Settings → Apps to uninstall, and updates in place keeping settings and data. It is not signed, so Windows asks for two clicks (More info, Run anyway); each release lists SHA-256 checksums. The PowerShell line still works and does the same.
- **A website.** What the app does, a page for each main use, a download page and a plain privacy page. No trackers or scripts.
- **Gifting over time.** Analytics → Gifters → Over time shows gifting across the period by day, week or month: diamonds, value, gifts, gifters and the top gifter of each step, who gave across the period, and every account you have added side by side, step by step and in total. Show one account or all accounts together.
- **Custom dates.** The period on the Analytics bar now takes any two dates, and every view and report obeys them.
- **Everything listed under 1.10.0 below** is released with this version; 1.10.0 was not published on its own.

## 1.10.0 - 2026-12-01

- **Insights is now Analytics.** Five lenses (Overview, Host, Gifters, Audience, Reports) with one bar every view obeys: the period, a comparison with the period before, and the account. Every view has the same shape: the question, the answer in sentences, the numbers, a chart, then the tables.
- **Overview and Goals.** Headline numbers with their change, what stands out, and a monthly diamond and follower goal with your pace against it.
- **Gifters.** Lifecycle (how long gifters stay), a win-back list of regular gifters gone quiet, and gift timing: the best part of a live and how much comes in battles or with a guest.
- **Host.** What battles are worth, what to repeat (day, time, length, battle, guest), how long a live keeps paying, and chat topics with the questions asked.
- **Audience.** Loyalty by the week people were first seen, the funnel from seen to gifted, whether new followers come back, and the audience you share with other watched hosts.
- **Reports.** A one-page report as a web page or PDF, hosts side by side, year-in-review share cards, and a monthly report made by itself.
- **Alerts on numbers.** After a live: a record, a live far below your usual, or a top gifter back after a gap.
- **Denser, and nothing wasted.** The dashboard fits the window without scrolling, with slim count tiles, a chart that takes the height left and a one-line activity list. Account lists on Live, Browse and Accounts are tighter, Activity is one line an entry, and Search, Activity and the last table on a page now grow to fill the window.
- **Saved posts as small tiles.** A grid of small square tiles, or a list with one line a post; the choice is remembered.
- **You can see what the app is doing.** The followers area says when it is reading (with a spinner, a running count and a bar), when the next read is due, or why it is waiting. The sidebar and the account header show any check as it runs.
- **Fix: an empty list read no longer waits a day.** When TikTok hands over nothing for a list, the app tries again in half an hour.
- **Co-pilot helpers.** Warnings when viewers or chat fall, a note when a top supporter arrives, repeated messages hidden, your own warn words flagged, a goal that raises itself, a moderator view without money, and a choice of panels.
- **Battle gap.** Under the battle bar: the gap, each side's scoring rate and what you need to draw level, with the closing seconds highlighted.
- **Digest after every live.** Top moments, biggest drop-offs, new top gifters and a few suggestions.
- **Overlays for OBS and gift-tier triggers.** A goal bar, leaderboard and recent gifts as browser sources, served on this PC only and off by default; a local event when a gift reaches a tier.
- **More analytics.** Take-home after the platform and agency, a forecast for planned hours, posts and the live that follows, a rival comparison, diamonds per viewer hour on Best times, and a supporter's usual hours.
- **Copy a message for a supporter.** Your template, filled in and copied to the clipboard.
- **Every one of these is a setting.** Each has its own switch and thresholds under Settings → Goals & reports and Settings → Live helpers.
- **Diamond value per account.** What a diamond is worth and the currency can be set for each account, from the Analytics bar.

## 1.9.0 - 2026-12-01

- **Capture menu.** A camera in the sidebar: Screenshot (Ctrl+Shift+S), Record with the PC's sound (Ctrl+Shift+R), Save the last 30 seconds of a live being recorded (Ctrl+Shift+L) and Presentation mode (Ctrl+Shift+P). The shortcuts work in every window.
- **Presentation mode.** No sidebar, bigger text and a 9:16 window, so a recording is already TikTok-shaped. Every page fits that width.
- **Capture one panel.** Right-click any board for "Save as image" or "Record this".
- **Share cards.** Top gifters with their profile pictures, battle result, milestone and live recap, from Insights → Export. Each is copied to the clipboard with a drafted caption.
- **Animated cards.** A leaderboard race, a diamond count-up and a battle score replay as short videos.
- **End-of-live pack.** One folder with the recap card, the top gifters card, the captions and the highlight reel.
- **Brand kit and sizes.** Two colours, an editor's credit and hashtags, app-wide or per account; 9:16, 1:1 and 16:9. A TikTok safe-zone guide shows on previews and in presentation mode, never in a saved file.
- **Details behind every number.** Right-click a row for what is behind it: a person's gifts and comments, who sent a gift, what happened in a highlight, how a battle went.
- **Sort and size.** Click a heading to sort the whole list; drag a heading's edge to size a column; drag between panels to resize them, and the app remembers.
- **Small things.** Account pictures in every account drop-down, a clear arrow on every drop-down, screenshots and app recordings in Manage data.
- **Fix: quitting during a recording of the app** now finishes the file first.

Recording sound needs the PyAudioWPatch package, which the installer and the updater add.

## 1.8.0 - 2026-12-01

- **Whole live in Replay.** A new last tab covers the live from start to finish and does not move with the video: ten headline numbers, what stands out in plain sentences, the full gifter ranking, how gifting was spread, biggest gifts, gift types, a minute-by-minute chart, battles, games, most active chatters and highlights. Double-click a row to play that moment.
- **Top gifters for the whole live.** The Top gifters tab in Replay switches between "Up to this moment" and "Whole live".
- **Export every list.** Right-click any list or table for "Export this list (CSV)" and "Copy this list". The whole list is saved, including rows behind "Show more". Top gifters, Ranking, People and the Whole live tables also have an Export button; Replay chat and gifts, Activity and Saved posts export with full columns.
- **Denser everywhere.** Smaller and lighter type, tighter cards, tables, tabs, sidebar and page margins. Number tiles take two lines instead of three.
- **Fix: table columns cut short.** A table built before it was on screen could show columns shortened with "…" although there was room.
- **Freeze reports.** If the window stops responding for 30 seconds, the app saves what it was doing to `Logs/hang_<time>.txt`, so the cause can be found.

## 1.7.1 - 2026-12-01

- **Team battles in any combination.** A battle of teams now shows each team as one side with its total, and each host's own points beside their name, whether it is two against two, three teams, or uneven teams. Before, every host was drawn as a side of their own.
- **Host names carry over.** A host named in one battle keeps their name in the next, so a side no longer reads "Host" until they chat.
- **Fix: Clip button.** The Clip column in a past live's highlights was cut off in a narrow window.
- **How do I…? FAQ.** Over a hundred tasks grouped by what you want to do, from adding an account to reading a gifter's profile.
- **Documentation brought up to date.** The user guide, getting started and troubleshooting pages cover Replay, Search, the Scorecard, the Gifters board, Gifter profiles, battles and data management, with new screenshots.

## 1.7.0 - 2026-12-01

- **Live and Replay share one layout.** Both have the same tabs in the same order: Chat, Gifts, Top gifters, Ranking, People, Guests and Stats, with the same tables and the same ten numbers.
- **Battle bar in Replay.** The score bar sits above the video as in a live, with both scores, each side's top supporters, the time left and the result, as they stood at the moment being played.
- **Ranking in Replay.** TikTok's ranking grows as the recording plays. Lives saved before 1.5.0 have no saved ranking, and the tab says so.
- **Top gifters in the live viewer.** A tab of its own lists everyone who has gifted since the app connected, with diamonds, gifts and share, 100 at a time.
- **Fits narrow windows.** The live viewer stacks its tabs under the video in a narrow pane instead of running off the edge.

## 1.6.0 - 2026-12-01

- **Replay looks like the live viewer.** The right side now has the same tabs: Chat, Gifts, Top gifters, People, Guests and Stats. Each shows the live as it stood at the moment being played.
- **Top gifters in Replay.** The ranking fills as the recording plays and follows you when you jump; right-click anyone for their Gifter profile.
- **Gifts feed, guests on screen and the numbers so far** each have their own tab, and a multi-guest game shows the same board above the video as in a live.
- **Replay stays smooth on very busy lives.** A live with over 100,000 saved moments froze Replay. Measured on such a live: opening went from 34 seconds to under one, a jump from 14 seconds to under a tenth of a second, and playback no longer pauses.
- **Fits narrow windows.** The tabs move under the video when the pane is narrow, and rows of buttons that wrap no longer overlap what is below them.

## 1.5.0 - 2026-12-01

- **Host Scorecard.** A new Insights tab shows where a host stands: eight key numbers with recent-against-earlier change, a live-by-live chart for nine measures, every live in one table, audience loyalty and the battle record, with the takeaways in plain sentences.
- **Gifters board.** A new Insights tab lists every gifter with segment and trend, filter and search, plus who is rising, who is slipping away, new gifters, and how many first-time gifters come back.
- **Everyone seen in a live.** The live viewer has a People tab with every person seen since the app connected and what each did: gifts, comments, likes, joins, follows and shares. A past live's People tab lists the same.
- **Multi-guest scoreboard.** In a multi-guest live the points of everyone on screen show as a ranked board above the video, are saved with the chat, appear in Replay at the moment being played, and are listed as "Games on screen" on a past live's Stats tab.
- **Ranking keeps growing.** TikTok sends only its current top five; the Ranking tab now keeps everyone TikTok has ranked while the app was connected.
- **Fuller records.** Each live now also saves shares, likes per person, TikTok's ranking, the whole audience including people who only watched, and a count of every kind of message the room sent.
- **Politer when TikTok says no.** When TikTok serves a profile page without its data, every account's profile check rests (15 minutes, then longer) and the app says so once, instead of failing each account in turn.
- **Fix: one Guests tab.** The guest counter could rename the wrong tab, so two tabs read "Guests".
- **Fix: Show more** now works on lists that refresh in place.

## 1.4.0 - 2026-11-30

- **Battle scoreboard.** When a host is in a battle, the live viewer shows the running score, the time left, each side's top supporters and the result. The score is saved with the chat, so Replay shows it at the moment being played and marks where each battle starts and ends; a past live's Stats tab lists its battles.
- **Gifter profile.** Right-click any gifter for one person in depth: over all time, the last 7, 30 or 90 days, or inside one live. It shows their segment (whale, regular, new, lapsed, one-time), whether their giving is rising or fading, rank and share, when in a live they give, how much during battles or with a guest on screen, favourite gifts, and every gift with a jump to that moment.
- **Gifter segments.** The Insights Gifts tab sorts everyone who has gifted into segments with their share of your diamonds.
- **Search.** A new page finds any comment, gift, follow, guest or battle in any saved live, by words, person, kind, account, period and gift size. Double-click a result to replay that exact moment; export the results to CSV.
- **Data management.** About → Manage data shows what is stored and takes a "remove when older than" rule for each kind of data, with a size cap for recordings. Preview what would go, clean up by hand for one account or all, or let the saved rules run automatically. Files go to the Recycle Bin; files being written are never touched; automatic clean-up is off until you switch it on.
- **Show more.** Every list of people shows 100 rows with a "Show more" button for the next 100, instead of stopping at a hidden limit.

## 1.3.0 - 2026-11-30

- **Replay.** Watch a recording with its chat, gifts, follows and guest arrivals moving in step. A timeline marks the recorded stretches, the biggest gifts and guests; click a mark or any line to jump there. Filters, search, speeds up to 4×, and several recordings of one live joined on one timeline. Without a recording it steps through the chat and gifts on their own.
- **New Live page.** Every account is listed, live ones first, then offline ones with when they were last live. Pick anyone to see their past lives; each opens with Replay, Stats, Gifts and People tabs.
- **Right-click anything.** One menu each for an account, a past live, an activity event and a person, the same on every list: watch, replay the exact moment, gifts, people, posts, followers, insights, profile, copy the username, start watching.
- **Names in the live chat are clickable** and open that person's menu.
- **Ctrl+K: jump to anything.** Type a few letters to reach any account, viewer, follower, page or action.
- **Compact layout.** Every page shows more in the same space: tighter cards, tables, buttons and stat tiles.
- **Lists stay on screen.** The followers list sizes itself to the window so its scroll bar is always in view.
- **Follower lists are more honest.** Nobody is marked "no longer listed" unless TikTok returned nearly the whole list; marks left by earlier partial reads are cleared on the next read.
- **A private account says so.** An account that goes private is reported once, plainly, instead of as failing checks.
- **Fix: switches stayed put.** A switch could slide to the left edge of its row when turned on.
- **Clean restart.** `launch.pyw --restart` asks the running app to finish its recordings and start again.

## 1.2.1 - 2026-11-30

- **No more freeze on the Followers tab.** The list used to rebuild up to 2,000 rows on every refresh while it was being read. It now draws only the rows on screen and adds new people in place.
- **One thread per account.** Each account's checks, live connection and recording run on their own thread, so a busy or slow account cannot hold up the others.
- **Follower lists are paced.** Lists are read one account at a time, a restart no longer re-reads them all, and when TikTok limits list reads the app waits and shows when it will try again instead of reporting every account as failing.
- **Nothing runs off the window.** Headers, button rows, tab bars, stat tiles and tables wrap, stack or shorten when the window is small. Long file paths shorten with … and show in full in the tooltip.
- **Natural scrolling.** The mouse wheel glides, a list that has reached its end hands the wheel to the page behind it, and the wheel no longer changes a drop-down or number box as you scroll past.
- **Busy lives stay smooth.** Chat lines in the live viewer are drawn in batches, and viewers seen in a room are saved in one write.
- **Quieter when offline.** Download tools that fail in their own words while the connection is down no longer count against an account.

## 1.2.0 - 2026-11-30

- **Supporter view.** Double-click anyone in Insights → Supporters for their full history: every gift and comment, lives attended, whether they follow, guest appearances, and a private note. A "Gone quiet" list flags top supporters who missed your last lives.
- **Gift analysis.** A Gifts tab: totals and estimated value, top gifters and their share, gift types, biggest gifts, gift sizes, new versus returning gifters, when gifts arrive (hour and weekday), per-broadcast numbers, gifting streaks, and CSV export.
- **Follower attribution.** A Followers tab credits each new or lost follower to the last live or post before it, and states the limits of what the follower list can show.
- **Highlight reel.** One button cuts a broadcast's best moments into a single vertical video with optional captions. Needs a recording.
- **Post performance.** Views and likes of recent posts are sampled over time; a Posts tab ranks posts by first-day and first-week growth and draws each post's curve.
- **Guest and collaboration finder.** A Guests tab compares each guest's time on screen with the rest of the broadcast, and shows the audience shared between hosts you watch.
- **Live co-pilot.** A small always-on-top window for your own live: unanswered questions, returning supporters, first-time chatters and a goal bar. It remembers its position.
- **Weekly digest.** A one-page summary made on the day and time you choose, with the headline sent to your phone if phone alerts are on.
- **Optional TikTok sign-in.** Sign in on TikTok's own page in Browse; status and sign-out in Settings → TikTok account. An opt-in switch lets checks use the sign-in (off by default).
- **Export followers and following to CSV** from each account's Followers and Following tabs.
- **Right-click a post or story** to save a copy, download it, download everything not yet saved, or copy its link.
- **No more window flashes.** Small status labels no longer appear as tiny windows while pages update.
- **Faster.** Settings opens in about 60 ms (was about 900), a theme switch takes about 0.2 s (was 2.7), and Activity adds new rows instead of rebuilding.
- **Offline handling.** A dropped VPN counts as "offline", not as failing accounts, so there are no error alerts per account. Browse explains when TikTok cannot be reached.

## 1.1.0 - 2026-11-30

- **By KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)).** The byline shows in the window title, sidebar, tray tooltip, About page and README.
- **New logo** from KIT's cat picture. Small sizes (tray, taskbar) use a face crop with a brand ring so it stays readable at 16 px.
- **Sidebar pin / auto-hide.** Pin it open, or let it fold into an icon rail that slides out on hover (pin button, or Settings → General → Sidebar).
- **Account overrides redesigned.** Category navigation with icons and counts, one card per setting showing its default and a Custom switch, an icon grid for per-event notifications, and Reset all.
- **Chat log management.** Multi-select, delete selected (Del key), delete older than 7/30/90 days, or delete all for an account. Deleted logs go to the Recycle Bin; a log still being written is never deleted.
- **Record button state.** It turns solid red while recording, with a running time and file size; the REC badge blinks with elapsed time; the button shows Starting…/Stopping… while ffmpeg responds.
- **Videos play in Browse.** Qt's web engine has no H.264, so opening a TikTok video plays it in a native player panel (seek, mute, save to Library); lives open in the live viewer.
- **Live avatar animation** no longer clipped: full pulse ring and LIVE tag at every size.
- Icons on every tab bar and the Cancel buttons.
- **Stories.** Each account's current story is checked and saved before it expires (public, no login), with a new-story alert, its own interval and a Stories filter in the Library.
- **Insights page.** Every live becomes one broadcast report: time live, peak viewers, comments, diamonds with an earnings estimate, new followers, a minute-by-minute chart, top gifters and most active chatters.
- **Highlights and clips.** Chat spikes, gift bursts, follow bursts and the viewer peak are found automatically. "Mark" (Ctrl+M) in the live viewer flags your own moments. One click cuts a highlight out of the recording with ffmpeg (instant copy, frame-accurate, or audio only).
- **Editor exports.** Chapter list, marker CSV, DaVinci Resolve marker EDL, chat as .srt subtitles timed to the recording, chat CSV and a one-page HTML report.
- **Supporters.** Everyone who gifted or chatted across all broadcasts, with diamonds, lives attended and CSV export.
- **Best times.** A week-by-hour heatmap of your own broadcasts.
- **Library moved into Accounts.** Each account has Posts & stories, Recordings and Chat logs tabs; removing an account asks whether its library goes to the Recycle Bin too.
- **Follower and following lists.** Read in the background and kept on this PC, with a configurable cap (default 20,000 per list), search, and a "no longer listed" view. Followers and Following tabs sit on each account.
- **New app icon**, built from `assets/icon_source.png` by `scripts/make_icon.py`.
- **Chat keyword alerts.** Get a toast or push when a word you choose is said in a connected live chat.
- Viewer counts are now saved every 15 seconds while connected, so reports have a viewer curve.
- Reconnects to the same room no longer split one live into several sessions, and replayed chat lines are no longer counted twice in reports.
- Fixed: Activity rows stretched far apart; "Guests & audience" filter lost its ampersand; "Live now" heading floated mid-card; small decimal settings showed as 0.0.

## 1.0.0 - 2026-11-30

First release.

- Tray app with Dashboard, Live, Browse, Accounts, Activity, Library, Settings, Logs and About pages; dark and light themes.
- Profile tracking with follower history and alerts for name, bio, avatar and follower milestones.
- Silent baseline of existing posts, then new-post alerts and automatic downloads (yt-dlp, gallery-dl fallback).
- Live detection, auto-connect, in-app viewer (video, chat with stickers, gifts, top viewers, guests, stats) and ffmpeg recording.
- Guests identified by user ID and named from the room and from earlier lives; alerts for watched people on screen or in a live audience.
- In-app TikTok browser (Chromium).
- Windows toasts with action buttons, and ntfy push with QR set-up; per-event toggles, quiet hours, Do not disturb.
- One settings schema drives the Settings page, per-account overrides and the settings reference.
- Self-update from GitHub releases with rollback; auto-update of yt-dlp, gallery-dl and TikTokLive.
- One-line web installer with Desktop and Start Menu shortcuts, start with Windows, and uninstall.
