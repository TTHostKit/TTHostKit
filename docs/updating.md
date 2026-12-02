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
2. check that the list of checksums was signed with the project's key, and stop if it was not;
3. check the zip against its checksum, and stop if it does not match;
4. back up the current code;
5. replace the code;
6. install any new requirements;
7. run an import check;
8. restart.

If a step fails, the old code is put back. If the new version is installed but cannot start, the old code is put back at that start and the app does not install that version again by itself for a week. Your settings, accounts, downloads and recordings are never touched. Updates also wait until any recordings have finished.

Limits, said plainly:

- The Python packages a newer version brought in are not rolled back with the code.
- The checksum comes from the same release as the zip, so alone it catches a damaged download and nothing more. The signature is what ties a release to the project.
- The signing key is kept as a secret of the GitHub repository and used only by the project's own build. So a signed release was built by that build; the signature cannot protect against someone who has taken over the repository itself.
- The signature check starts with version 2.2.0, the first to carry the project's key. Version 2.1.1 does not know the key, so the update from 2.1.1 to 2.2.0 is checked by checksum only.
- The signature covers the app's own updates on Windows. The install line checks the download against its checksum, not the signature. Nothing checks `TTHostKit-Setup.exe` for you: compare it with `SHA256SUMS.txt` by hand if you want to be sure. The Mac checksum list is signed in the same way from version 2.2.0; the Mac install line still checks the checksum, not the signature.
- A git clone is updated with `git pull` and checks no signature.
- A copy with no key in it (a build from source that left the key out) checks the checksum only.

When a version changes the database, the app first copies it beside itself (`tthostkit.before-v<number>.sqlite3` in the data folder). The app also keeps one copy of the database a day, for a week, in the data folder's `Backups` folder. See [Troubleshooting](troubleshooting.md#storage).

From version 2.2 the database is called `tthostkit.sqlite3` and the log `tthostkit.log`. The first start of 2.2 renames the files of an earlier version; nothing is copied and nothing is lost. If the database cannot be renamed (another program has it open), the app goes on with the old name and tries again at the next start. Copies in `Backups` made before 2.2 keep the name they were made with and are still used.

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

The line works on a PC left at Windows' default script policy. If setting up fails it stops and says so; run the same line again to retry.

## Download tools
yt-dlp, gallery-dl and TikTokLive update on the same schedule, because TikTok changes often. TikTokLive is held to 7.x by default, since a new major version changes the event API the app reads. A TikTokLive update takes effect after a restart.

## For maintainers: publishing a release
1. Bump `__version__` in `tthostkit/__init__.py` and give the version its section in `CHANGELOG.md`, headed `## <version> - <date>`. The release stops if there is no section with that number. Push to `main` and wait for the **Tests** workflow to pass.
2. Tag and push: `git tag v1.2.0 && git push origin v1.2.0`. The tag must match `__version__`; the build stops if it does not.
3. The two build workflows build and test the Windows and Mac files and attach them, with their checksums and the install scripts, to a **draft** release for the tag. The notes come from the changelog (`scripts/release_notes.py`).
4. The draft also holds `SHA256SUMS.txt.sig`, the signature of the Windows checksum list, and a `.sig` beside each Mac checksum list (`SHA256SUMS-mac-*.txt.sig`); the build stops if the app would refuse its own release. `tthostkit/update_key.py` must be committed, or the release carries no key and checks no signature.
5. Read the draft, then publish it: `gh release edit v1.2.0 --draft=false --latest`. Nothing is attached by hand, and nothing built on a personal computer is ever attached.

The signing key is made once with `python scripts/make_update_key.py`, which stores the private half as the repository secret `UPDATE_SIGNING_KEY` and writes the public half to `tthostkit/update_key.py`. `--next` adds a second key, to replace the first without stranding anyone.

The release tag must be newer than the version users run. The updater compares numbers, so `v1.10.0` is newer than `v1.9.0`.
