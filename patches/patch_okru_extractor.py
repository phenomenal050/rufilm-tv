#!/usr/bin/env python3
"""Add a yt-dlp-style OK.ru metadata extraction path before the existing Media3 capture fallback."""
import pathlib
import re
import sys

path = pathlib.Path(sys.argv[1])
s = path.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Required OK.ru extractor patch anchor missing: " + label)
    s = s.replace(old, new, 1)

once(
    "    private String capturedOkId = null;",
    "    private String capturedOkId = null;\n"
    "    private String capturedOkPageUrl = null;\n"
    "    private String capturedMediaMimeType = null;",
    "OK.ru extractor state")

# Record the OK.ru player iframe URL even if it is cross-origin and inaccessible to JS.
start = s.find("private void captureMediaRequest")
end = s.find("private boolean isMxPackageInstalled", start)
if start < 0 or end <= start:
    raise SystemExit("Could not locate captureMediaRequest")
block = s[start:end]
anchor = "        String lower = url.toLowerCase(Locale.ROOT);"
addition = anchor + """
        try {
            Uri pageUri = request.getUrl();
            String pageHost = pageUri.getHost();
            String pagePath = pageUri.getPath();
            if (pageHost != null && pageHost.toLowerCase(Locale.ROOT).endsWith("ok.ru") &&
                    pagePath != null && pagePath.matches("(?i).*/video(?:embed)?/[0-9-]+/?")) {
                synchronized (mediaCaptureLock) { capturedOkPageUrl = url; }
                android.util.Log.i("RuFilmTV-OKExtractor", "Remembered OK.ru player page " + pagePath);
            }
        } catch (Exception ignored) { }
"""
if "capturedOkPageUrl = url;" not in block:
    if anchor not in block:
        raise SystemExit("Could not locate media URL parsing in captureMediaRequest")
    block = block.replace(anchor, addition, 1)
    s = s[:start] + block + s[end:]

# Carry the extractor's explicit MIME type through the existing player launch.
once(
    "        final String url, referer, userAgent, audioUrl;",
    "        final String url, referer, userAgent, audioUrl, mimeType;",
    "MIME local")
once(
    "            headers = new HashMap<>(capturedMediaHeaders);",
    "            headers = new HashMap<>(capturedMediaHeaders);\n            mimeType = capturedMediaMimeType;",
    "MIME snapshot")
once(
    "                intent.putExtra(NativePlayerActivity.EXTRA_URL, url);",
    "                intent.putExtra(NativePlayerActivity.EXTRA_URL, url);\n"
    "                if (mimeType != null) intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE, mimeType);",
    "MIME intent")

pattern = re.compile(r"    private void startMedia3FromFullscreenButton\(\) \{.*?\n    \}\n\n    // App-level fullscreen", re.DOTALL)
replacement = r'''    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching) return;
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) { capturedMediaMimeType = null; }
        startOkRuExtractorOrFallback();
    }

    private void startOkRuExtractorOrFallback() {
        if (web == null) { armMxPlayIntent(); return; }
        final String pageReferer = web.getUrl() == null ? BASE + "/" : web.getUrl();
        final String userAgent;
        try { userAgent = web.getSettings().getUserAgentString(); }
        catch (Exception ignored) { armMxPlayIntent(); return; }
        final String js = "(function(){try{" +
            "var urls=[].slice.call(document.querySelectorAll('iframe')).map(function(f){return f.src||f.getAttribute('src')||'';});" +
            "urls=urls.filter(function(u){return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(u);});" +
            "if(urls.length)return urls[0];" +
            "return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(location.href)?location.href:'';" +
            "}catch(e){return '';}})()";
        web.evaluateJavascript(js, value -> {
            String candidate = "";
            try {
                Object decoded = new org.json.JSONTokener(value == null ? "\"\"" : value).nextValue();
                if (decoded instanceof String) candidate = (String) decoded;
            } catch (Exception ignored) { }
            if (candidate.isEmpty()) synchronized (mediaCaptureLock) { candidate = capturedOkPageUrl; }
            if (candidate == null || candidate.isEmpty()) {
                android.util.Log.i("RuFilmTV-OKExtractor", "No OK.ru page URL; falling back to WebView network capture");
                armMxPlayIntent();
                return;
            }
            final String okPage = candidate;
            final HashMap<String, String> requestHeaders = new HashMap<>();
            requestHeaders.put("User-Agent", userAgent);
            requestHeaders.put("Referer", pageReferer);
            try {
                String cookie = android.webkit.CookieManager.getInstance().getCookie(okPage);
                if (cookie != null && !cookie.isEmpty()) requestHeaders.put("Cookie", cookie);
            } catch (Exception ignored) { }
            android.util.Log.i("RuFilmTV-OKExtractor", "Starting metadata extraction for " + Uri.parse(okPage).getPath());
            new Thread(() -> {
                OkRuExtractor.Result result = OkRuExtractor.extract(okPage, requestHeaders);
                runOnUiThread(() -> {
                    if (isFinishing() || isDestroyed()) return;
                    if (result == null) {
                        android.util.Log.w("RuFilmTV-OKExtractor", "No supported format; using existing network capture");
                        armMxPlayIntent();
                        return;
                    }
                    requestHeaders.remove("Cookie"); // Media3 resolves cookies for the actual CDN host.
                    requestHeaders.put("Referer", okPage);
                    try {
                        Uri okUri = Uri.parse(okPage);
                        if (okUri.getScheme() != null && okUri.getHost() != null)
                            requestHeaders.put("Origin", okUri.getScheme() + "://" + okUri.getHost());
                    } catch (Exception ignored) { }
                    synchronized (mediaCaptureLock) {
                        capturedMediaUrl = result.url;
                        capturedMediaMimeType = result.mimeType;
                        capturedMediaReferer = okPage;
                        capturedMediaUserAgent = userAgent;
                        capturedMediaHeaders = new HashMap<>(requestHeaders);
                        capturedOkVideoUrl = null;
                        capturedOkAudioUrl = null;
                        capturedOkId = null;
                        capturedMediaAt = System.currentTimeMillis();
                        capturedMediaPriority = 5;
                    }
                    android.util.Log.i("RuFilmTV-OKExtractor", "Resolved " + result.mimeType +
                        "; formats=" + result.formatCount + "; title=" + result.title);
                    armMxPlayIntent();
                });
            }, "RuFilmTV-OKExtractor").start();
        });
    }

    // App-level fullscreen'''
s, count = pattern.subn(lambda match: replacement, s, count=1)
if count != 1:
    raise SystemExit("Could not replace startMedia3FromFullscreenButton")
path.write_text(s, encoding="utf-8")
print("Added yt-dlp-style OK.ru extractor handoff")
