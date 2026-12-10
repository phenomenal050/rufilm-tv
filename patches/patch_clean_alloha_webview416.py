#!/usr/bin/env python3
"""Make the RuFilmTV 4.0.0 WebView network profile match the known-good clean app.

The existing fullscreen button and Media3 handoff are deliberately untouched.
"""
from pathlib import Path

source = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = source.read_text(encoding="utf-8")

# The clean app removes only the WebView marker. Keep the rest of Chromium's UA
# intact; in particular, do not strip the Version/4.0 token as older patches did.
old_ua = 'ua.replace("; wv", "").replace("Version/4.0 ", "")'
new_ua = 'ua.replace("; wv", "")'
if old_ua in s:
    if s.count(old_ua) != 1:
        raise SystemExit("Ambiguous WebView User-Agent patch anchor")
    s = s.replace(old_ua, new_ua, 1)

ua_block = """        try {
            String ua = web.getSettings().getUserAgentString();
            if (ua != null) web.getSettings().setUserAgentString(ua.replace("; wv", ""));
        } catch (Exception ignored) { }
"""
if 'setUserAgentString(ua.replace("; wv", ""))' not in s:
    if 'setUserAgentString(' in s:
        raise SystemExit("Found an unexpected WebView User-Agent override; refusing to stack another")
    cookie_anchor = "if (Build.VERSION.SDK_INT >= 21) android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);"
    if s.count(cookie_anchor) != 1:
        raise SystemExit("Could not find the existing third-party cookie setup for User-Agent parity")
    s = s.replace(cookie_anchor, cookie_anchor + "\n" + ua_block.rstrip(), 1)

# Match the clean app's explicit mixed-content policy.
mixed = "web.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);"
if mixed not in s:
    cookie_anchor = "if (Build.VERSION.SDK_INT >= 21) android.webkit.CookieManager.getInstance().setAcceptThirdPartyCookies(web, true);"
    if s.count(cookie_anchor) != 1:
        raise SystemExit("Could not find the third-party cookie setup for mixed-content parity")
    s = s.replace(cookie_anchor, cookie_anchor + "\n        " + mixed, 1)

# Fail closed if the generated source diverges from the expected known-good profile.
if 'setUserAgentString(ua.replace("; wv", ""))' not in s:
    raise SystemExit("Clean WebView User-Agent parity verification failed")
if mixed not in s:
    raise SystemExit("Clean WebView mixed-content parity verification failed")
if 'replace("Version/4.0 "' in s:
    raise SystemExit("Unexpected removal of the Version/4.0 User-Agent token")

source.write_text(s, encoding="utf-8")
print("Build416: clean-app WebView User-Agent and mixed-content settings applied.")
