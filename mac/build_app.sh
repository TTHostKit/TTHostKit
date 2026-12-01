#!/bin/bash
# Builds the Mac app from the source in this repository. Run on a Mac (GitHub's Mac runners do).
#
#   bash mac/build_app.sh
#
# What it makes, in dist/:
#   TT HostKit.app                          the app
#   TTHostKit-<version>-mac-<arch>.tar.gz   the app, packed for the Terminal installer (get.sh)
#   TTHostKit-<version>-mac-<arch>.dmg      the app as a disk image, to drag into Applications
#   SHA256SUMS-mac-<arch>.txt               a checksum for each
#
# How the app is put together: its own copy of Python (a free, relocatable build fetched by the
# free tool "uv"), the packages in requirements.txt installed into that Python, and the files git
# tracks. Nothing is bought and nothing needs an Apple account.
#
# Signing: by default the app is signed "ad hoc" (no certificate), which is what lets it start on
# Apple-silicon Macs. To sign with a real Developer ID certificate, set SIGN_IDENTITY to its name;
# the workflow does that only when signing is switched on. See .github/workflows/build-mac.yml.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY_VERSION="${PY_VERSION:-3.12.10}"
SIGN_IDENTITY="${SIGN_IDENTITY:--}"
VERSION="$(sed -n 's/^__version__ = "\(.*\)"/\1/p' tthostkit/__init__.py)"
ARCH="$(uname -m)"                                   # arm64 (Apple silicon) or x86_64 (Intel)
DIST="$ROOT/dist"
APP="$DIST/TT HostKit.app"
BUILD="$ROOT/build/mac"
[ -n "$VERSION" ] || { echo "no __version__ in tthostkit/__init__.py" >&2; exit 1; }
[ "$(uname -s)" = "Darwin" ] || { echo "this script builds the Mac app and must run on a Mac" >&2; exit 1; }

echo "== TT HostKit $VERSION for Mac ($ARCH)"
rm -rf "$APP" "$BUILD"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources/app" "$BUILD"

echo "== Python $PY_VERSION"
command -v uv >/dev/null 2>&1 || python3 -m pip install --quiet uv==0.12.17
UV="$(command -v uv)"
"$UV" python install "$PY_VERSION" --install-dir "$BUILD/py"
PYSRC="$(find "$BUILD/py" -maxdepth 1 -type d -name "cpython-$PY_VERSION-*" | head -1)"
[ -d "$PYSRC" ] || { echo "the Python build was not found under $BUILD/py" >&2; exit 1; }
cp -R "$PYSRC" "$APP/Contents/Resources/python"
PY="$APP/Contents/Resources/python/bin/python3"
# this marker tells pip the Python belongs to someone else; here it belongs to the app, which updates its own packages
find "$APP/Contents/Resources/python" -name EXTERNALLY-MANAGED -delete

echo "== packages"
"$PY" -m pip install --quiet --disable-pip-version-check --no-warn-script-location -r requirements.txt

echo "== the app's files"
git ls-files --cached | grep -v -E '^(work-orders/|dist/|\.venv/|\.claude/|site/)' | while IFS= read -r f; do
  [ -f "$f" ] || continue
  mkdir -p "$APP/Contents/Resources/app/$(dirname "$f")"
  cp "$f" "$APP/Contents/Resources/app/$f"
done

echo "== icon"
ICONSET="$BUILD/app.iconset"
mkdir -p "$ICONSET"
for s in 16 32 128 256; do
  sips -z $s $s assets/app_512.png --out "$ICONSET/icon_${s}x${s}.png" >/dev/null
  d=$((s * 2))
  sips -z $d $d assets/app_512.png --out "$ICONSET/icon_${s}x${s}@2x.png" >/dev/null
done
iconutil -c icns "$ICONSET" -o "$APP/Contents/Resources/app.icns"

cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleName</key><string>TT HostKit</string>
  <key>CFBundleDisplayName</key><string>TT HostKit</string>
  <key>CFBundleIdentifier</key><string>io.github.tthostkit.app</string>
  <key>CFBundleExecutable</key><string>TTHostKit</string>
  <key>CFBundleIconFile</key><string>app</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>$VERSION</string>
  <key>CFBundleVersion</key><string>$VERSION</string>
  <key>LSMinimumSystemVersion</key><string>12.0</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>LSApplicationCategoryType</key><string>public.app-category.video</string>
</dict></plist>
PLIST

# What the Mac starts: a few lines that hand over to the app's own Python.
cat > "$APP/Contents/MacOS/TTHostKit" <<'LAUNCH'
#!/bin/sh
HERE="$(cd "$(dirname "$0")/.." && pwd)"
# an app opened from Finder does not get the Terminal's PATH; this is where Homebrew puts ffmpeg
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$HERE/Resources/app" || exit 1
exec "$HERE/Resources/python/bin/python3" -X utf8 "$HERE/Resources/app/launch.pyw" "$@"
LAUNCH
chmod +x "$APP/Contents/MacOS/TTHostKit"

echo "== signing ($([ "$SIGN_IDENTITY" = "-" ] && echo "ad hoc, no certificate" || echo "$SIGN_IDENTITY"))"
if [ "$SIGN_IDENTITY" = "-" ]; then
  codesign --force --deep --sign - "$APP" || echo "warning: ad-hoc signing did not finish; the parts that need it are already signed by their makers"
else
  # a real certificate: every program inside is signed with the hardened runtime, which notarising requires
  find "$APP" -type f \( -name "*.dylib" -o -name "*.so" -o -perm -111 \) -print0 |
    xargs -0 -n 20 codesign --force --options runtime --timestamp --entitlements mac/entitlements.plist --sign "$SIGN_IDENTITY" 2>/dev/null || true
  codesign --force --deep --options runtime --timestamp --entitlements mac/entitlements.plist --sign "$SIGN_IDENTITY" "$APP"
  codesign --verify --deep --strict "$APP"
fi

echo "== packing"
TAR="$DIST/TTHostKit-$VERSION-mac-$ARCH.tar.gz"
DMG="$DIST/TTHostKit-$VERSION-mac-$ARCH.dmg"
rm -f "$TAR" "$DMG"
tar -czf "$TAR" -C "$DIST" "TT HostKit.app"
STAGE="$BUILD/dmg"
mkdir -p "$STAGE"
cp -R "$APP" "$STAGE/"
ln -s /Applications "$STAGE/Applications"
hdiutil create -quiet -volname "TT HostKit" -srcfolder "$STAGE" -ov -format UDZO "$DMG"
(cd "$DIST" && shasum -a 256 "$(basename "$TAR")" "$(basename "$DMG")" > "SHA256SUMS-mac-$ARCH.txt")
cat "$DIST/SHA256SUMS-mac-$ARCH.txt"
du -sh "$APP" "$TAR" "$DMG"
