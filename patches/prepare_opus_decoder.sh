#!/usr/bin/env bash
set -euo pipefail
# Build the official Media3 1.11.1 Opus extension with its matching Java/JNI
# interfaces. libopus is pinned to its release, not the moving main branch.
APP="rufilm-tv-2.9/app/src/main"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT
git clone --depth 1 --branch 1.11.1 https://github.com/androidx/media.git "$WORK/media"
git clone --depth 1 --branch v1.5.2 https://github.com/xiph/opus.git "$WORK/opus"
SRC="$WORK/media/libraries/decoder_opus/src/main"
mkdir -p "$APP/opus" "$APP/java/androidx/media3/decoder/opus" "$APP/assets/third-party-licenses"
cp "$SRC"/java/androidx/media3/decoder/opus/*.java "$APP/java/androidx/media3/decoder/opus/"
cp "$SRC/jni/CMakeLists.txt" "$SRC/jni/opus_jni.cc" "$APP/opus/"
# Do not package libopus as a shared system-name library. Link it privately
# into opusV2JNI, and disable SIMD intrinsics for the observed NEON crash.
cp -a "$WORK/opus" "$APP/opus/libopus"
rm -rf "$APP/opus/libopus/.git"
# Preserve git version resolution for Opus CMake if no generated package
# version is present in the pinned source tree.
if [ ! -f "$APP/opus/libopus/package_version" ]; then
  printf 'PACKAGE_VERSION="1.5.2"\n' > "$APP/opus/libopus/package_version"
fi
cp "$WORK/media/LICENSE" "$APP/assets/third-party-licenses/Media3-LICENSE.txt"
cp "$WORK/opus/COPYING" "$APP/assets/third-party-licenses/Opus-COPYING.txt"
echo "Prepared Media3 Opus 1.11.1 and libopus 1.5.2."
