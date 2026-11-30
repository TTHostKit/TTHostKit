# Changelog

## Unreleased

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
