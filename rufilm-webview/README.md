# RuFilmTV WebView 1.0

Independent Android / Android TV experiment. Package `tv.rufilm.webview`.
No dependencies on the Native or stable app. Opens ordinary HTTPS pages using Android WebView;
only use sources you are authorized to access. No media extraction, request rewriting, script
injection, proxying or access-control overrides. Standard WebView cookie policy and certificate
validation are retained. Back, address entry, reload and HTML5 fullscreen are supported.
Debug-signed test APK; not part of the existing update channels.

Diagnostic log: `adb logcat -v threadtime -s RuFilmWV:I`.
Navigation IDs identify top-level page starts, not individual resource ownership.
HTTP errors for subresources do not establish failure of the primary video.
Device playback and D-pad usability require real device testing.
