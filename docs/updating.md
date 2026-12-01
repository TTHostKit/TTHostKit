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

1. download the release's zip and its list of checksums from GitHub;
2. check the zip against its checksum, and stop if it does not match;
3. back up the current code;
4. replace the code;
5. install any new requirements;
6. run an import check;
7. restart.

If a step fails, the old code is put back. If the new version is installed but cannot start, the old code is put back at that start and the app does not install that version again by itself. Your settings, accounts, downloads and recordings are never touched. Updates also wait until any recordings have finished.

Two limits, said plainly: the Python packages a newer version brought in are not rolled back with the code, and the checksum comes from the same release as the zip, so it catches a damaged or swapped download but is not a signature.

When a version changes the database, the app first copies it beside itself (`tiktokwatch.before-v<number>.sqlite3` in the data folder). The app also keeps one copy of the database a day, for a week, in the data folder's `Backups` folder. See [Troubleshooting](troubleshooting.md#storage).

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
1. Bump `__version__` in `tthostkit/__init__.py` and add a section to `CHANGELOG.md`. Push to `main` and wait for the **Tests** workflow to pass.
2. Tag and push: `git tag v1.2.0 && git push origin v1.2.0`. The tag must match `__version__`; the build stops if it does not.
3. The two build workflows build and test the Windows and Mac files and attach them, with their checksums and the install scripts, to a **draft** release for the tag. The notes come from the changelog (`scripts/release_notes.py`).
4. Read the draft, then publish it: `gh release edit v1.2.0 --draft=false --latest`. Nothing is attached by hand, and nothing built on a personal computer is ever attached.

The release tag must be newer than the version users run. The updater compares numbers, so `v1.10.0` is newer than `v1.9.0`.
