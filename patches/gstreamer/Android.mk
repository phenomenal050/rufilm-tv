LOCAL_PATH := $(call my-dir)
ifeq ($(TARGET_ARCH_ABI),armeabi-v7a)
GST_ARCH := armv7
else ifeq ($(TARGET_ARCH_ABI),arm64-v8a)
GST_ARCH := arm64
else
$(error Unsupported ABI)
endif
GSTREAMER_ROOT := $(GSTREAMER_ROOT_ANDROID)/$(GST_ARCH)
GSTREAMER_NDK_BUILD_PATH := $(GSTREAMER_ROOT)/share/gst-android/ndk-build
include $(CLEAR_VARS)
LOCAL_MODULE := rfgst
LOCAL_SRC_FILES := bridge.c
LOCAL_SHARED_LIBRARIES := gstreamer_android
LOCAL_LDLIBS := -landroid -llog
include $(BUILD_SHARED_LIBRARY)
include $(GSTREAMER_NDK_BUILD_PATH)/plugins.mk
# Keep the Ogg diagnostic and common adaptive/progressive playback formats.
# Prefer Android MediaCodec; VPx, Opus and OpenH264 remain software options.
GSTREAMER_PLUGINS := $(GSTREAMER_PLUGINS_CORE) $(GSTREAMER_PLUGINS_PLAYBACK) $(GSTREAMER_PLUGINS_SYS) \
    soup ogg theora vorbis opus opusparse audioparsers isomp4 matroska vpx \
    videoparsersbad androidmedia openh264 hls mpegtsdemux
# dashdemux is an element name, not the static plugin library name.
GST_PLUGIN_LIBDIR := $(GSTREAMER_ROOT)/lib/gstreamer-1.0
ifneq ($(wildcard $(GST_PLUGIN_LIBDIR)/libgstdash.a),)
GSTREAMER_PLUGINS += dash
endif
ifneq ($(wildcard $(GST_PLUGIN_LIBDIR)/libgstadaptivedemux2.a),)
GSTREAMER_PLUGINS += adaptivedemux2
endif
ifeq ($(filter dash adaptivedemux2,$(GSTREAMER_PLUGINS)),)
$(error No DASH-capable static plugin in GStreamer SDK for $(TARGET_ARCH_ABI))
endif
G_IO_MODULES := openssl
GSTREAMER_EXTRA_DEPS := gstreamer-video-1.0
include $(GSTREAMER_NDK_BUILD_PATH)/gstreamer-1.0.mk
