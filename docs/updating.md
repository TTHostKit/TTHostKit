# Updating

## Coming from TikTok Watch
TT HostKit is the same app under a new name (from version 2.0.0), and the versions called TikTok Watch are withdrawn. They do not update themselves to TT HostKit: install TT HostKit with the installer or the one line in [Getting started](getting-started.md). Either removes the old program for you. On its first start the new app:

- moves your settings from `%APPDATA%\TikTokWatch` to `%APPDATA%\TTHostKit`;
- keeps using your data folder where it is, with your TikTok sign-in (nothing is moved or copied);
- gives start-with-Windows, notifications and the Desktop and Start menu shortcuts the new name;
- leaves your phone-notification topic as it is.

Nothing of yours is deleted. If the new settings folder already exists, both are kept and the old one is left alone.

## The app
TT HostKit checks this repository's **latest GitHub release**, once a day by default. When a newer version exists you get a notification with **Install and restart**, and the same button appears on the **About** page. You can also press **Check for updates** there at any time.

An update runs these steps:

1. download the release from GitHub;
2. verify that it contains the app;
3. back up the current code;
4. replace the code;
5. install any new requirements;
6. run an import check;
7. restart.

If any step fails, the old version is put back. Your settings, accounts, downloads and recordings are never touched. Updates also wait until any recordings have finished.

| Setting (Settings → Updates) | Default |
|---|---|
| Check GitHub for app updates | On |
| Install app updates automatically | Off |
| Include pre-releases | Off |
| Check every | 24 h |

A **git clone** is updated with `git pull --ff-only` instead of a download.

You can also re-run the web installer at any time. It upgrades in place:

```powershell
irm https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.ps1 | iex
```

## Download tools
yt-dlp, gallery-dl and TikTokLive update on the same schedule, because TikTok changes often. TikTokLive is held to 7.x by default, since a new major version changes the event API the app reads. A TikTokLive update takes effect after a restart.

## For maintainers: publishing a release
1. Bump `__version__` in `tiktokwatch/__init__.py` and add a section to `CHANGELOG.md`.
2. Commit, then tag and push: `git tag v1.2.0 && git push --tags`.
3. Create the release with `gh release create v1.2.0 --notes-file <notes>`.

The release tag must be newer than the version users run. The updater compares numbers, so `v1.10.0` is newer than `v1.9.0`.
