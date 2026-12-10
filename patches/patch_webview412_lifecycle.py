#!/usr/bin/env python3
"""Port the WebView lifecycle/state-restoration fixes from Build412 onto stable 4.0.0
without removing its existing Media3 capture and fullscreen handoff.
"""
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
s = path.read_text(encoding="utf-8")

def replace_once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    s = s.replace(old, new, 1)

# Build412 restores the saved WebView only when Android actually restored it.
replace_once(
    "if (state != null) web.restoreState(state); else web.loadUrl(BASE + \"/\");",
    "if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + \"/\");",
    "WebView state restoration"
)

# Keep Build412's per-Activity WebView lifecycle, but retain stable 4.0.0's
# Media3 handoff cleanup and original-player synchronization.
pause_pattern = re.compile(
    r"    @Override protected void onPause\(\)\s*\{.*?\n    \}\n(?=    @Override protected void onResume\(\))",
    re.S
)
pause_replacement = """    @Override protected void onPause() {
        applyAudioSyncOffset(0);
        if (web != null) web.onPause();
        super.onPause();
    }

"""
s, n = pause_pattern.subn(pause_replacement, s, count=1)
if n != 1:
    raise SystemExit(f"Build412 onPause lifecycle anchor missing/ambiguous: {n}")

resume_pattern = re.compile(
    r"    @Override protected void onResume\(\)\s*\{.*?\n    \}\n(?=\})",
    re.S
)
resume_replacement = """    @Override protected void onResume() {
        super.onResume();
        boolean returningFromNativePlayer = nativePlayerLaunching;
        if (web != null) web.onResume();
        if (returningFromNativePlayer && customView != null) hideCustomView();
        if (returningFromNativePlayer) {
            synchronized (mediaCaptureLock) {
                if (capturedOkId != null && capturedOkVideoUrl != null) {
                    // Keep the selected OK.ru video track, but require a fresh audio track.
                    capturedOkAudioUrl = null;
                    capturedMediaAt = 0L;
                    android.util.Log.i("RuFilmTV", "Retained OK video track; waiting for fresh audio track");
                } else {
                    capturedMediaUrl = null;
                    capturedMediaReferer = null;
                    capturedMediaUserAgent = null;
                    capturedMediaHeaders.clear();
                    capturedOkVideoUrl = null;
                    capturedOkAudioUrl = null;
                    capturedOkId = null;
                    capturedMediaAt = 0L;
                    capturedMediaPriority = 0;
                    android.util.Log.i("RuFilmTV", "Cleared previous non-OK or incomplete media capture");
                }
            }
            mxPlayIntentUntil = 0L;
            mxOfferTriggered = false;
        }
        nativePlayerLaunching = false;
        syncOriginalPlayback(0L, false);
        applyAudioSyncOffset(getAudioSyncOffsetMs());
        if (returningFromNativePlayer && web != null) {
            web.postDelayed(() -> syncOriginalPlayback(0L, false), 350L);
            web.postDelayed(() -> syncOriginalPlayback(0L, false), 1100L);
        }
    }
"""
s, n = resume_pattern.subn(resume_replacement, s, count=1)
if n != 1:
    raise SystemExit(f"Build412 onResume lifecycle anchor missing/ambiguous: {n}")

# Match Build412's safe fullscreen fallback: if the selected frame cannot be
# expanded, leave fullscreen mode cleanly instead of trapping the user.
old = "            web.evaluateJavascript(js, null);\n            web.requestFocus();"
new = """            web.evaluateJavascript(js, result -> {
                if (videoFullscreenMode && !"true".equals(result)) {
                    exitVideoFullscreenMode();
                    Toast.makeText(this, "Откройте полный экран в оригинальном плеере", Toast.LENGTH_SHORT).show();
                }
            });
            web.requestFocus();"""
replace_once(old, new, "fullscreen fallback callback")

required = [
    "captureMediaRequest(request);",
    "startMedia3FromFullscreenButton()",
    "videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());",
    "private boolean launchCapturedMedia()",
    "NativePlayerActivity.EXTRA_URL",
    "if (web != null) web.onPause();",
    "if (web != null) web.onResume();",
]
for token in required:
    if token not in s:
        raise SystemExit("Required stable 4.0.0 + Build412 integration missing: " + token)

if "videoFullscreenButton.setOnClickListener(v->enterVideoFullscreenMode())" in s:
    raise SystemExit("Fullscreen button was incorrectly changed to WebView-only fullscreen")

path.write_text(s, encoding="utf-8")
print("Applied Build412 WebView lifecycle/state fixes; preserved stable 4.0.0 Media3 capture and existing fullscreen-to-Media3 button.")
