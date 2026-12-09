"""Align the final stable 4.0.0 Activity with the Clean per-view lifecycle.
Fail closed if the original state-restore anchor has changed.
"""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
old = 'if (state != null) web.restoreState(state); else web.loadUrl(BASE + "/");'
new = 'if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");'
if s.count(old) != 1:
    raise SystemExit("Unexpected state restoration anchor")
s = s.replace(old, new, 1)
for forbidden in ("setUserAgentString(", ".pauseTimers(", ".resumeTimers("):
    if forbidden in s:
        raise SystemExit("Unexpected WebView override: " + forbidden)
if "setMediaPlaybackRequiresUserGesture(false)" not in s:
    raise SystemExit("Expected existing autoplay configuration")
if "web.onPause()" not in s or "web.onResume()" not in s:
    raise SystemExit("Expected existing per-view lifecycle")
p.write_text(s, encoding="utf-8")
