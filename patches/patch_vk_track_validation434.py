#!/usr/bin/env python3
"""Keep a same-episode VK alternate candidate; validate actual Media3 track roles.
No change to network/authentication, URL construction, or access-control handling.
"""
from pathlib import Path
import re

p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if s.count(old) != 1:
        raise SystemExit(f"Build434 {label}: expected one anchor, found {s.count(old)}")
    s = s.replace(old, new, 1)

once("private String capturedOkAudioUrl = null;",
     "private String capturedOkAudioUrl = null;\n    private String capturedVkAlternateAudioUrl = null;",
     "alternate field")
# Reset with every existing primary audio reset (page, provider, ID, handoff, return).
s, resets = re.subn(r"(?<!String )\bcapturedOkAudioUrl\s*=\s*null;", 
    "capturedOkAudioUrl = null; capturedVkAlternateAudioUrl = null;", s)
if resets < 5:
    raise SystemExit(f"Build434 insufficient reset anchors: {resets}")

for source in ("url", "rawUrl"):
    old = '''                    String currentAudioType = capturedOkAudioUrl == null ? null : Uri.parse(capturedOkAudioUrl).getQueryParameter("type");
                    if("3".equals(type) || !"3".equals(currentAudioType)) {
                        capturedOkAudioUrl=''' + source + ";"
    new = '''                    if ("4".equals(type) && isVkPlayerHost(Uri.parse(referer == null ? "" : referer).getHost())) {
                        capturedVkAlternateAudioUrl = ''' + source + ''';
                    }
''' + old
    once(old, new, "retain alternate " + source)

once("final String url, referer, userAgent, audioUrl, mimeType;",
     "final String url, referer, userAgent, audioUrl, mimeType, alternateAudioUrl;", "handoff declaration")
once('''            referer = capturedMediaReferer;
            userAgent = capturedMediaUserAgent;''',
     '''            referer = capturedMediaReferer;
            alternateAudioUrl = isVkPlayerHost(Uri.parse(referer == null ? "" : referer).getHost())
                ? capturedVkAlternateAudioUrl : null;
            userAgent = capturedMediaUserAgent;''', "handoff snapshot")
once('''                if (audioUrl != null) intent.putExtra(NativePlayerActivity.EXTRA_AUDIO_URL, audioUrl);''',
     '''                if (audioUrl != null) intent.putExtra(NativePlayerActivity.EXTRA_AUDIO_URL, audioUrl);
                boolean vkTrackValidation = isVkPlayerHost(Uri.parse(referer == null ? "" : referer).getHost());
                intent.putExtra(NativePlayerActivity.EXTRA_VK_TRACK_VALIDATION, vkTrackValidation);
                if (vkTrackValidation && alternateAudioUrl != null)
                    intent.putExtra(NativePlayerActivity.EXTRA_VK_ALTERNATE_AUDIO_URL, alternateAudioUrl);''',
     "handoff extras")

p.write_text(s, encoding="utf-8")
print("Build434: same-session alternate retained; reset anchors:", resets)
