# Third-party notices

What TT HostKit is made of, where each part comes from, and under what licence.

## Inside the installer

`TTHostKit-Setup.exe` and `TTHostKit-<version>.zip` contain **only this project's own files**: the
app's Python source, the installer's C# source and its compiled form, the install scripts, the
documentation and website pages with their screenshots, and the app icon. All of it is released
under the [MIT licence](LICENSE). The installer contains no other project's program or library
files, no fonts and no media from anyone else.

| Part | Where it comes from | Licence |
|---|---|---|
| App source (`tthostkit/`), tests, scripts | This repository | MIT |
| Installer (`installer/Setup.cs`), compiled against the .NET Framework that ships with Windows | This repository; the framework is a system library and is not included | MIT |
| Documentation, website pages and screenshots (made from invented demo data) | This repository | MIT |
| App icon and logo artwork (`assets/`) | This project | MIT |

The build is `scripts/build_installer.py`, run by `.github/workflows/build-installer.yml`.

## Fetched on the user's PC when the app is installed

The installer does not carry these. `install.ps1` downloads them from their own publishers the
first time the app is installed, and the app's "Update download tools" button refreshes some of
them later. Versions are the ones the app was last tested with.

| Component | Used for | Downloaded from | Licence |
|---|---|---|---|
| Python 3.12 (only if the PC has no Python 3.11 or newer) | Runs the app | python.org, through winget | PSF License |
| PySide6 6.12 (Qt for Python, with Qt WebEngine) | The windows, the player and the in-app browser | PyPI | LGPL-3.0-only, or GPL-2.0-only, or GPL-3.0-only |
| TikTokLive 7.0 | Connects to a live's chat, gifts and battles | PyPI | A modified AGPL-3.0; **not an OSI-approved licence as published** (see the note below) |
| yt-dlp | Reads profiles and downloads posts and lives | PyPI | Unlicense |
| gallery-dl | Downloads photo posts and stories | PyPI | GPL-2.0-only |
| curl_cffi | Web requests | PyPI | MIT |
| httpx | Web requests (update check, phone notifications) | PyPI | BSD-3-Clause |
| Pillow | Pictures | PyPI | MIT-CMU |
| qrcode | The QR code for phone notifications | PyPI | BSD |
| Windows-Toasts | Windows notifications | PyPI | Apache-2.0 |
| PyAudioWPatch | Records the PC's sound for screen recordings | PyPI | Apache-2.0 (PortAudio inside it: MIT) |
| pytest | The app's self-tests | PyPI | MIT |
| ffmpeg (only if the PC has none) | Recording and cutting video | The Gyan.FFmpeg package, through winget | GPL-3.0-or-later for that build |

Each of these brings its own dependencies from PyPI under their own licences.

### Notes

- **TikTokLive.** Its licence is the AGPL-3.0 with added terms, and it reaches TikTok's live chat
  through a signing service run by a third party (Euler Stream). TT HostKit does not include it in
  the installer; it is installed from PyPI on the user's PC. Anyone redistributing TT HostKit
  together with TikTokLive should read that licence first.
- **ffmpeg.** The Gyan "essentials" build is licensed GPL-3.0-or-later. It is a separate program
  the app runs, is never included in the installer, and is only fetched when the PC has no ffmpeg.
- **Services the app talks to** are listed, with what each receives, on the
  [privacy page](https://tthostkit.github.io/privacy.html).
