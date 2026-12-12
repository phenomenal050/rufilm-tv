#!/usr/bin/env python3
"""Match the known-good Build434 WebView UA and mixed-content profile on Native."""
from pathlib import Path

source = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = source.read_text(encoding="utf-8")

old = 'ua = ua.replace("; wv", "").replace("Version/4.0 ", "");'
new = 'ua = ua.replace("; wv", "");'
if old in s:
    if s.count(old) != 1:
        raise SystemExit("Ambiguous Native WebView User-Agent normalization")
    s = s.replace(old, new, 1)
elif new not in s:
    raise SystemExit("Expected Native WebView User-Agent normalization was not found")

mixed = "web.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);"
if mixed not in s:
    anchor = "web.getSettings().setUserAgentString(ua);"
    if s.count(anchor) != 1:
        raise SystemExit("Could not find the unique WebView User-Agent setup for mixed-content parity")
    s = s.replace(anchor, anchor + "\n                " + mixed, 1)

if 'ua.replace("; wv", "")' not in s or 'replace("Version/4.0 "' in s:
    raise SystemExit("Native WebView User-Agent does not match Build434")
if mixed not in s:
    raise SystemExit("Native WebView mixed-content setting missing")

source.write_text(s, encoding="utf-8")
print("Build434 WebView profile applied: remove only the ; wv marker and allow mixed content.")
