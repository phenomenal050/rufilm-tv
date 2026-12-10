#!/usr/bin/env python3
"""Arm capture when the existing website player's fullscreen control is used.

Stable 4.0.0 already owns fullscreen through WebChromeClient.onShowCustomView.
Do not add another app-header button or replace the original player.
"""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

method = r"""
    private void startCaptureFromFullscreenButton() {
        mxOfferTriggered = false;
        armMxPlayIntent();
        if (web != null) web.postDelayed(() -> {
            if (!isFinishing() && !mxOfferTriggered) {
                Toast.makeText(this,
                    "Видеопоток пока не обнаружен. Оригинальный плеер продолжает работу.",
                    Toast.LENGTH_LONG).show();
                android.util.Log.w("RuFilmCapture",
                    "Existing player fullscreen: no fresh media candidate yet");
            }
        }, 2500L);
    }

"""
if "private void startCaptureFromFullscreenButton()" not in s:
    anchor = "    private int getAudioSyncOffsetMs() {"
    if anchor not in s:
        raise SystemExit("Audio sync insertion anchor missing")
    s = s.replace(anchor, method + anchor, 1)

# The user's existing fullscreen button is inside the original Alloha player.
# WebChromeClient receives its fullscreen request; use that event as the capture trigger.
hook = "            @Override public void onShowCustomView(View view, CustomViewCallback callback){\n"
if "MainActivity.this.startCaptureFromFullscreenButton();" not in s:
    if hook not in s:
        raise SystemExit("Existing WebChromeClient fullscreen callback missing")
    s = s.replace(hook, hook + "                MainActivity.this.startCaptureFromFullscreenButton();\n", 1)

p.write_text(s, encoding="utf-8")
print("Connected capture to the existing website-player fullscreen control; no new button added")
