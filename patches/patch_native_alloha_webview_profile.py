#!/usr/bin/env python3
"""Match Build434's WebView network profile on the Native line."""
from pathlib import Path

source = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = source.read_text(encoding="utf-8")

old = 'ua = ua.replace("; wv", "").replace("Version/4.0 ", "");'
new = 'ua = ua.replace("; wv", "");'
if old in s:
    if s.count(old) != 1:
        raise SystemExit("Ambiguous Native WebView User-Agent normalization")
    s = s.replace(old, new, 1)

ua_anchor = "if (Build.VERSION.SDK_INT >= 21) android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);"
ua_block = """        try {
            String ua = android.webkit.WebSettings.getDefaultUserAgent(getApplicationContext());
            if (ua != null) {
                ua = ua.replace("; wv", "");
                web.getSettings().setUserAgentString(ua);
                cachedWebViewUserAgent = ua;
            }
        } catch (Exception ignored) { }
"""
if 'web.getSettings().setUserAgentString(ua);' not in s:
    if s.count(ua_anchor) != 1:
        raise SystemExit("Could not find unique third-party cookie setup for WebView User-Agent parity")
    s = s.replace(ua_anchor, ua_anchor + "\n" + ua_block.rstrip(), 1)
elif 'ua = ua.replace("; wv", "");' not in s:
    raise SystemExit("Existing WebView User-Agent override does not match Build434")

mixed = "web.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);"
if mixed not in s:
    if s.count(ua_anchor) != 1:
        raise SystemExit("Could not find unique third-party cookie setup for mixed-content parity")
    s = s.replace(ua_anchor, ua_anchor + "\n        " + mixed, 1)

if 'ua = ua.replace("; wv", "");' not in s or 'replace("Version/4.0 "' in s:
    raise SystemExit("Native WebView User-Agent does not match Build434")
if mixed not in s:
    raise SystemExit("Native WebView mixed-content setting missing")

source.write_text(s, encoding="utf-8")
print("Build434 WebView profile applied: stock UA with only ; wv removed, plus mixed-content support.")
