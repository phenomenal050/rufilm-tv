# RuFilm Gecko Test 1.0
Separate experiment: one GeckoView 161.0.20261130185826 engine per APK.
ARM32 is for Tanix with armeabi-v7a; ARM64 is for devices reporting arm64-v8a.
Package tv.rufilm.geckotest, min SDK 26, debug signed. No change to existing applications or update channels.
Enter an HTTPS URL you are authorized to access. Normal Gecko settings; no media extraction, ad filtering, request rewriting, TLS exceptions or access-control changes. The initial page is example.org.
Diagnostics: adb logcat -v threadtime -s RuFilmGecko:I
Page loading and fullscreen events are logged without addresses. Playback, memory, D-pad and fullscreen need device verification.
