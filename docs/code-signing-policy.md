# Code signing policy

**Status: the installer is not signed for Windows yet.** TT HostKit is preparing to apply to the
SignPath Foundation for free code signing for open-source projects. Until that is accepted,
`TTHostKit-Setup.exe` is unsigned, Windows shows its "Windows protected your PC" warning, and
every release publishes SHA-256 checksums so a download can be checked.

**The Microsoft Store copy is signed.** From version 2.2.4 each release also builds a Microsoft Store package (MSIX) from the same source. The Store signs that package, so a copy installed from the Store opens without the warning. The installer on GitHub is unchanged and still unsigned.

Separately, from version 2.2.0 the app checks its own updates: the release's list of checksums is
signed with a key that belongs to this project, and the app refuses an update whose list is not
signed with it. That is not a Windows code-signing certificate and does not remove the warning.
See [The project's own update key](#the-projects-own-update-key).

Once the project is accepted, releases will carry this statement:

> Free code signing provided by SignPath.io, certificate by SignPath Foundation

The certificate belongs to the SignPath Foundation, so Windows will show **SignPath Foundation**
as the publisher of the installer.

## What gets signed

Only `TTHostKit-Setup.exe`, the installer, built from the source in
[tthostkit/tthostkit](https://github.com/tthostkit/tthostkit). It contains this project's own
files and nothing from anyone else; the full list is in the
[third-party notices](https://github.com/tthostkit/tthostkit/blob/main/THIRD-PARTY-NOTICES.md).

## The project's own update key

`SHA256SUMS.txt`, the list of checksums for the Windows files of a release, is signed in the build
with an Ed25519 key. The signature is published beside it as `SHA256SUMS.txt.sig`. The private
half is a secret of the GitHub repository, used only by the build; the public half is in the app
(`tthostkit/update_key.py`). Before installing an update the app checks the signature on the
list, then the download against the list, and installs nothing if either fails.

From version 2.2.0 the checksum list of the Mac files (`SHA256SUMS-mac-*.txt`) is signed in the
same way, with its signature beside it. Nothing checks that signature for you: it is there for
anyone who wants to check a Mac download by hand.

What this does not cover: the installer a person downloads by hand, the Windows and Mac install
lines (they check the checksum only), and a git clone. It also cannot protect against someone who
has taken over the repository itself.

## How a release is built

1. A version tag (for example `v2.0.4`) is pushed to the repository.
2. GitHub Actions runs [`build-installer.yml`](https://github.com/tthostkit/tthostkit/blob/main/.github/workflows/build-installer.yml)
   on a GitHub-hosted Windows runner. Nothing is built on a personal computer.
3. The build zips the files git tracks and compiles the installer. It then installs the result
   into a scratch folder, runs the app's tests there and uninstalls it.
4. After acceptance, the same run will send the installer to SignPath. A signing request is
   approved by hand for every release, and SignPath checks that the file came from this build of
   this repository.
5. The same run attaches the installer, the zip, their SHA-256 checksums, the signature of
   that list and the install scripts to a draft GitHub release for the tag. The one step done by a person is reading that draft and publishing it;
   no file is downloaded and uploaded again by hand.

## Team roles

| Role | Who |
|---|---|
| Committers and reviewers | [Owners of the TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |
| Approvers | [Owners of the TTHostKit organisation](https://github.com/orgs/TTHostKit/people?query=role%3Aowner) |

The project has one maintainer, KIT ([@kit.surii](https://www.tiktok.com/@kit.surii)), who writes
the code, reviews every contribution from anyone else before it is merged, and approves each
signing request. Everyone with access uses multi-factor sign-in on GitHub and on SignPath.

## Privacy policy

TT HostKit has no account and no server of its own, and it sends no telemetry, analytics or crash
reports to anyone. What it saves stays on the user's PC.

To do its job it connects to the following, and to nothing else:

- **TikTok**, to check the accounts the user added, play and record lives, and read live chat.
- **A signing service (Euler Stream)** used by the open-source TikTokLive library to open the
  live chat connection. It receives the username of the live being connected to.
- **GitHub**, once a day by default, to see whether a newer version exists; this can be switched
  off in Settings → Updates. Also the Python package index (PyPI): when the app updates itself, and
  once a day by default to keep the download tools current, which can be switched off in the same place.
- **ntfy.sh**, only if the user switches on phone notifications. It is off by default.
- **Discord or Telegram**, only if the user sets up alerts for a team with their own webhook or
  bot. It is off by default, and only the text of the chosen alerts is sent.

The phone app, also off by default, is served by the user's own PC to devices on the user's own
network and sends nothing to the internet.

The full statement is on the [privacy page](https://tthostkit.github.io/privacy.html), and the
installer links to it before anything is installed.

## Installing and removing

The installer says what it will add (shortcuts, and starting with Windows, each with its own
tick box) before it does anything, needs no administrator rights, and registers an uninstaller
under Windows Settings → Apps. Uninstalling keeps the user's recordings, data and settings.

## Reporting a problem

If you believe a file signed for this project breaks SignPath's rules, write to
support@signpath.io. For anything else, [open an issue](https://github.com/tthostkit/tthostkit/issues).
