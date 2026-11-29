#!/usr/bin/env python3
"""Add a native playback button; no Chromium/WebView player is created."""
import pathlib, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
def once(old, new, label):
    global s
    if new in s: return
    if old not in s: raise SystemExit("Required playback-button anchor missing: " + label)
    s = s.replace(old, new, 1)
once(
    "    private Button cleanButton, filterButton, playerButton, moreButton, refreshButton;",
    "    private Button cleanButton, filterButton, playerButton, moreButton, refreshButton;\n    private Button videoFullscreenButton;\n",
    "button field")
once(
    '        Button search=button("⌕",true);search.setTextSize(20);search.setOnClickListener(v->searchDialog());',
    '        videoFullscreenButton=button("⛶",true);videoFullscreenButton.setTextSize(20);\n'
    '        videoFullscreenButton.setContentDescription("Открыть во встроенном плеере");\n'
    '        videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());\n'
    '        LinearLayout.LayoutParams vfp=new LinearLayout.LayoutParams(dp(48),dp(42));vfp.leftMargin=dp(6);header.addView(videoFullscreenButton,vfp);\n'
    '        Button search=button("⌕",true);search.setTextSize(20);search.setOnClickListener(v->searchDialog());',
    "header button")
methods = r"""
    // Wait for the original player to start, then capture the signed stream pair.
    // OK.ru launches only when video and audio belong to the same captured content id.
    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching || web == null) return;
        mxOfferTriggered = false;
        armMxPlayIntent();
        web.postDelayed(() -> {
            if (isFinishing() || nativePlayerLaunching || mxOfferTriggered) return;
            boolean hasVideo = false, hasAudio = false;
            synchronized (mediaCaptureLock) {
                long age = System.currentTimeMillis() - capturedMediaAt;
                if (age >= 0 && age < 90000L) {
                    hasVideo = capturedOkVideoUrl != null;
                    hasAudio = capturedOkAudioUrl != null;
                }
            }
            android.util.Log.w("RuFilmTV", "Player button timeout: video=" + hasVideo + " audio=" + hasAudio);
            Toast.makeText(this, hasVideo && !hasAudio
                ? "OK.ru: ожидаю аудиодорожку. Убедитесь, что оригинальное видео уже играет."
                : "Поток ещё не перехвачен. Дождитесь запуска оригинального видео и повторите.",
                Toast.LENGTH_LONG).show();
        }, 9000L);
    }

"""
anchor = "    private int getAudioSyncOffsetMs() {"
if methods not in s:
    if anchor not in s: raise SystemExit("Missing playback button insertion point")
    s = s.replace(anchor, methods + anchor, 1)
p.write_text(s, encoding="utf-8")
