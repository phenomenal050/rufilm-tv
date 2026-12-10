#!/usr/bin/env python3
"""Build421: retain generic Media3 capture while removing legacy document-start cross-frame injection."""
from pathlib import Path
import re
import sys

path = Path(sys.argv[1])
s = path.read_text(encoding="utf-8")

# Keep the generic request/JS bridge for OK.ru and VK.ru, but remove the
# older WebViewCompat document-start injector and its wrapper.
s = s.replace("        installCrossFrameMediaCapture(web);\n", "")
s = s.replace("                    injectExternalPlayerHook(view);\n", "")
s = s.replace("    private void injectExternalPlayerHook(WebView view) { installEpisodeSelectorSupport(); }\n\n", "")

pattern = re.compile(
    r"    private void installCrossFrameMediaCapture\(WebView target\) \{.*?\n    \}\n(?=\s*private class PlayerBridge)",
    re.S,
)
s, count = pattern.subn("", s, count=1)
if count != 1:
    raise SystemExit("Build421 could not isolate the legacy cross-frame injector")

for line in (
    "import androidx.webkit.WebViewCompat;\n",
    "import androidx.webkit.WebViewFeature;\n",
    "import java.util.Collections;\n",
):
    s = s.replace(line, "")

required = [
    'web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");',
    "private class PlayerBridge",
    "private void captureMediaRequest(WebResourceRequest request)",
    "private void captureMxMedia(String rawUrl, String referer, String userAgent)",
    "private void armMxPlayIntent()",
    "private boolean launchCapturedMedia()",
    "private void startMedia3FromFullscreenButton()",
]
for item in required:
    if item not in s:
        raise SystemExit("Build421 generic Media3 component missing: " + item)

for forbidden in (
    "WebViewCompat.addDocumentStartJavaScript",
    "installCrossFrameMediaCapture",
    "injectExternalPlayerHook",
):
    if forbidden in s:
        raise SystemExit("Build421 legacy cross-frame injection remains: " + forbidden)

path.write_text(s, encoding="utf-8")
print("Build421: restored provider-independent Media3 capture; removed only legacy document-start cross-frame injection.")
