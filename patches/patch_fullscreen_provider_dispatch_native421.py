#!/usr/bin/env python3
"""Build421: route the fullscreen button to the provider-specific or generic Media3 handoff."""
from pathlib import Path

path = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = path.read_text(encoding="utf-8")

old_listener = "videoFullscreenButton.setOnClickListener(v->startMedia3FromAllohaCapture());"
new_listener = "videoFullscreenButton.setOnClickListener(v->startMedia3FromProviderAwareFullscreenButton());"
if s.count(old_listener) == 1:
    s = s.replace(old_listener, new_listener, 1)
elif s.count(new_listener) != 1:
    raise SystemExit("Build421 expected exactly one Alloha fullscreen listener")

method = r'''
    // Keep the original provider-independent Media3 handoff for OK.ru, VK and
    // other supported players. Use the dedicated Alloha path only when a fresh
    // Alloha master/variant manifest was actually captured on the current page.
    private void startMedia3FromProviderAwareFullscreenButton() {
        boolean hasFreshAllohaManifest;
        synchronized (allohaCaptureLock) {
            long age = android.os.SystemClock.elapsedRealtime() - allohaCapturedAtElapsed;
            hasFreshAllohaManifest = allohaCapturedUrl != null &&
                    allohaCapturedAtElapsed > 0L && age >= 0L &&
                    age <= ALLOHA_CAPTURE_TTL_MS;
        }
        if (hasFreshAllohaManifest) {
            android.util.Log.i("RuFilmTV", "Fullscreen handoff: fresh Alloha manifest detected");
            startMedia3FromAllohaCapture();
        } else {
            android.util.Log.i("RuFilmTV", "Fullscreen handoff: using generic provider capture");
            startMedia3FromFullscreenButton();
        }
    }

'''
if "private void startMedia3FromProviderAwareFullscreenButton()" not in s:
    anchor = "    private void startMedia3FromAllohaCapture() {"
    if s.count(anchor) != 1:
        raise SystemExit("Build421 Alloha handoff insertion anchor missing or ambiguous")
    s = s.replace(anchor, method + anchor, 1)

if "videoFullscreenButton.setOnClickListener(v->startMedia3FromProviderAwareFullscreenButton());" not in s:
    raise SystemExit("Build421 provider-aware button listener verification failed")
if "startMedia3FromFullscreenButton();" not in s[s.find("private void startMedia3FromProviderAwareFullscreenButton()"):s.find("private void startMedia3FromAllohaCapture()")]:
    raise SystemExit("Build421 generic provider fallback verification failed")
if "startMedia3FromAllohaCapture();" not in s[s.find("private void startMedia3FromProviderAwareFullscreenButton()"):s.find("private void startMedia3FromAllohaCapture()")]:
    raise SystemExit("Build421 Alloha provider route verification failed")

path.write_text(s, encoding="utf-8")
print("Build421: fullscreen button dispatches to Alloha only with a fresh captured manifest; otherwise preserves the generic OK.ru/VK Media3 handoff.")
