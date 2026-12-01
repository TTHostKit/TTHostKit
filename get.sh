#!/bin/sh
# TT HostKit for Mac: the one-line Terminal installer (beta, untested on a real Mac).
#
#   Install or upgrade:
#     curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh
#   Uninstall (your recordings and settings are kept):
#     curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh -s -- --uninstall
#   Uninstall and delete recordings, data and settings too:
#     curl -fsSL https://raw.githubusercontent.com/tthostkit/tthostkit/main/get.sh | sh -s -- --uninstall --remove-data
#
# What it does: finds the latest release, downloads the Mac app for this Mac's chip, checks the
# download against the checksum published with the release, and puts "TT HostKit.app" in the
# Applications folder of your own user (~/Applications), where Launchpad and Spotlight find it.
# It does not ask for your password, does not use sudo, and installs nothing else. ffmpeg, which
# recording needs, is NOT installed for you: the script tells you if it is missing and how to get it.
#
# Options: --no-launch  do not open the app afterwards
# Settings for testing: TTHOSTKIT_APPS (folder to install into), TTHOSTKIT_FROM and
# TTHOSTKIT_SUMS (a .tar.gz and its checksum file already on this Mac, instead of downloading).
set -eu

REPO="tthostkit/tthostkit"
NAME="TT HostKit.app"
APPS="${TTHOSTKIT_APPS:-$HOME/Applications}"
APP="$APPS/$NAME"
AGENT="$HOME/Library/LaunchAgents/io.github.tthostkit.app.plist"
UNINSTALL=0; REMOVE_DATA=0; LAUNCH=1
for a in "$@"; do
  case "$a" in
    --uninstall) UNINSTALL=1 ;;
    --remove-data) REMOVE_DATA=1 ;;
    --no-launch) LAUNCH=0 ;;
    *) echo "Unknown option: $a" >&2; exit 2 ;;
  esac
done

say() { printf '  > %s\n' "$1"; }
fail() { printf '  ! %s\n' "$1" >&2; exit 1; }
stop_app() {            # only this app: the match is the path inside its own bundle
  pkill -f "$NAME/Contents/Resources" 2>/dev/null || true
  sleep 1
}

echo "TT HostKit for Mac (beta)"
[ "$(uname -s)" = "Darwin" ] || fail "This installer is for a Mac. On Windows, see https://tthostkit.github.io/download.html"

if [ "$UNINSTALL" = 1 ]; then
  stop_app
  rm -f "$AGENT"
  if [ -d "$APP" ]; then rm -rf "$APP"; say "Removed $APP"; else say "The app was not in $APPS"; fi
  if [ "$REMOVE_DATA" = 1 ]; then
    rm -rf "$HOME/Library/Application Support/TTHostKit" "$HOME/Library/Logs/TTHostKit"
    say "Removed recordings, data, settings and logs"
    echo "Uninstalled."
  else
    echo "Uninstalled. Your recordings, data and settings were kept in ~/Library/Application Support/TTHostKit."
  fi
  exit 0
fi

case "$(uname -m)" in
  arm64) ARCH="arm64" ;;
  x86_64) ARCH="x86_64" ;;
  *) fail "This Mac's chip ($(uname -m)) is not supported." ;;
esac

TMP="$(mktemp -d "${TMPDIR:-/tmp}/tthostkit.XXXXXX")"
trap 'rm -rf "$TMP"' EXIT

if [ -n "${TTHOSTKIT_FROM:-}" ]; then
  TAR="$TTHOSTKIT_FROM"
  SUMS="${TTHOSTKIT_SUMS:-}"
  [ -f "$TAR" ] || fail "No such file: $TAR"
  [ -f "$SUMS" ] || fail "TTHOSTKIT_SUMS must name the checksum file for $TAR"
  say "Using $TAR"
else
  say "Looking for the latest release"
  curl -fsSL -H "Accept: application/vnd.github+json" "https://api.github.com/repos/$REPO/releases/latest" -o "$TMP/release.json" \
    || fail "GitHub could not be reached. Check the internet connection and try again."
  urls="$(grep -o '"browser_download_url": *"[^"]*"' "$TMP/release.json" | sed 's/.*"\(https[^"]*\)"/\1/')"
  TAR_URL="$(printf '%s\n' "$urls" | grep -- "-mac-$ARCH\.tar\.gz$" | head -1 || true)"
  SUMS_URL="$(printf '%s\n' "$urls" | grep "SHA256SUMS-mac-$ARCH\.txt$" | head -1 || true)"
  if [ -z "$TAR_URL" ] && [ "$ARCH" = "arm64" ]; then
    # no Apple-silicon build in this release: the Intel build runs on these Macs through Apple's Rosetta
    ARCH="x86_64"
    TAR_URL="$(printf '%s\n' "$urls" | grep -- "-mac-$ARCH\.tar\.gz$" | head -1 || true)"
    SUMS_URL="$(printf '%s\n' "$urls" | grep "SHA256SUMS-mac-$ARCH\.txt$" | head -1 || true)"
    if [ -n "$TAR_URL" ]; then
      echo "  ! This release has no Apple-silicon build yet, so the Intel build will be installed."
      echo "    It needs Apple's Rosetta. If the app does not open, run:  softwareupdate --install-rosetta"
    fi
  fi
  [ -n "$TAR_URL" ] && [ -n "$SUMS_URL" ] || fail "The latest release has no Mac download for this chip ($ARCH) yet. See https://tthostkit.github.io/download.html"
  TAR="$TMP/$(basename "$TAR_URL")"
  SUMS="$TMP/sums.txt"
  say "Downloading $(basename "$TAR_URL")"
  curl -fL --progress-bar "$TAR_URL" -o "$TAR" || fail "The download failed."
  curl -fsSL "$SUMS_URL" -o "$SUMS" || fail "The checksum file could not be downloaded."
fi

say "Checking the download"
want="$(grep " $(basename "$TAR")\$" "$SUMS" | awk '{print $1}' | head -1)"
got="$(shasum -a 256 "$TAR" | awk '{print $1}')"
[ -n "$want" ] || fail "The checksum file does not list $(basename "$TAR"). Nothing was installed."
[ "$want" = "$got" ] || fail "The download does not match its published checksum. Nothing was installed."

say "Installing to $APP"
mkdir -p "$APPS" "$TMP/x"
tar -xzf "$TAR" -C "$TMP/x"
[ -x "$TMP/x/$NAME/Contents/MacOS/TTHostKit" ] || fail "The download does not contain the app. Nothing was installed."
stop_app
rm -rf "$APP"
mv "$TMP/x/$NAME" "$APP"

if command -v ffmpeg >/dev/null 2>&1 || [ -x /opt/homebrew/bin/ffmpeg ] || [ -x /usr/local/bin/ffmpeg ]; then
  say "ffmpeg found"
else
  echo "  ! ffmpeg is not installed. Watching and alerts work without it; recording needs it."
  echo "    If you use Homebrew (https://brew.sh), run:  brew install ffmpeg"
fi

echo "Installed. Open TT HostKit from Launchpad, Spotlight or ~/Applications."
echo "This Mac version is a beta that has not been tested on a real Mac: please report what you find."
if [ "$LAUNCH" = 1 ]; then open "$APP" || true; fi
