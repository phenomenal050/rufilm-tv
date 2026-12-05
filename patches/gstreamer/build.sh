#!/usr/bin/env bash
set -euo pipefail
ROOT="$(pwd)"
SDK="$RUNNER_TEMP/rfgst-sdk"
WORK="$RUNNER_TEMP/rfgst-build"
APP="$ROOT/rufilm-tv-2.9/app/src/main"
ARCHIVE=gstreamer-1.0-android-universal-1.26.11.tar.xz
URL=https://gstreamer.freedesktop.org/pkg/android/1.26.11
mkdir -p "$SDK" "$WORK/jni" "$APP/jniLibs" "$APP/assets"
cd "$SDK"
curl --fail --location --retry 3 "$URL/$ARCHIVE" -o "$ARCHIVE"
curl --fail --location --retry 3 "$URL/$ARCHIVE.sha256sum" -o "$ARCHIVE.sha256sum"
sha256sum -c "$ARCHIVE.sha256sum"
tar -xf "$ARCHIVE"
rm "$ARCHIVE"
cp "$ROOT"/patches/gstreamer/{Android.mk,Application.mk,bridge.c} "$WORK/jni/"
install -D "$ROOT/patches/gstreamer/VkGstPlayback.java" "$APP/java/tv/rufilm/app/VkGstPlayback.java"
cd "$WORK"
"$ANDROID_HOME/ndk/27.2.12479018/ndk-build" -j2 NDK_PROJECT_PATH="$WORK" APP_BUILD_SCRIPT="$WORK/jni/Android.mk" NDK_APPLICATION_MK="$WORK/jni/Application.mk" GSTREAMER_ROOT_ANDROID="$SDK" GSTREAMER_JAVA_SRC_DIR="$APP/java" GSTREAMER_ASSETS_DIR="$APP/assets"
# Package only ARM runtime libraries, not the SDK or unstripped build objects.
STRIP="$ANDROID_HOME/ndk/27.2.12479018/toolchains/llvm/prebuilt/linux-x86_64/bin/llvm-strip"
for abi in armeabi-v7a arm64-v8a; do
  mkdir -p "$APP/jniLibs/$abi"
  for so in "$WORK/libs/$abi/"*.so; do
    install -m 755 "$so" "$APP/jniLibs/$abi/$(basename "$so")"
    "$STRIP" --strip-debug "$APP/jniLibs/$abi/$(basename "$so")"
  done
done
du -h "$APP/jniLibs/"*/*.so
test -f "$APP/java/org/freedesktop/gstreamer/GStreamer.java"
for abi in armeabi-v7a arm64-v8a; do
  test -s "$APP/jniLibs/$abi/librfgst.so"
  test -s "$APP/jniLibs/$abi/libgstreamer_android.so"
done
