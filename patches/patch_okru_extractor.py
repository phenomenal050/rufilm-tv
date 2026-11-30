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
    "    private String selectedOkPageUrl = null;\n"
    "    private String capturedMediaMimeType = null;\n"
    "    private long okExtractorRequestSequence = 0L;",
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

tracking_method = r'''    private void installOkRuIframeTracking() {
        if (web == null) return;
        String js = "(function(){try{function hook(){var fs=[].slice.call(document.querySelectorAll('iframe')).filter(function(f){var u=f.src||f.getAttribute('src')||'';return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(u);});fs.forEach(function(f){if(f.__rufilmOkTracked)return;f.__rufilmOkTracked=true;var mark=function(){window.__rufilmLastInteractedOkIframe=f;window.__rufilmLastInteractedOkAt=Date.now();};['pointerdown','mousedown','touchstart','focus'].forEach(function(e){f.addEventListener(e,mark,true);});});}hook();if(!window.__rufilmOkObserver&&document.documentElement){window.__rufilmOkObserver=new MutationObserver(hook);window.__rufilmOkObserver.observe(document.documentElement,{childList:true,subtree:true});}}catch(e){}})()";
        web.evaluateJavascript(js, null);
    }

    private boolean isSameOkRuPlayerPage(String referer, String selected) {
        if (!isOkRuPageUrl(referer) || !isOkRuPageUrl(selected)) return false;
        try {
            Uri a = Uri.parse(referer), b = Uri.parse(selected);
            String ap = a.getPath(), bp = b.getPath();
            if (ap == null || bp == null) return false;
            while (ap.endsWith("/") && ap.length() > 1) ap = ap.substring(0, ap.length() - 1);
            while (bp.endsWith("/") && bp.length() > 1) bp = bp.substring(0, bp.length() - 1);
            return ap.equalsIgnoreCase(bp);
        } catch (Exception ignored) { return false; }
    }

    private void clearPreviousOkCaptureForNewSelection() {
        boolean hadOk;
        synchronized (mediaCaptureLock) {
            hadOk = selectedOkPageUrl != null || capturedOkPageUrl != null ||
                    capturedOkId != null || capturedOkVideoUrl != null ||
                    capturedOkAudioUrl != null || isOkRuPageUrl(capturedMediaReferer);
            if (!hadOk) return;
            selectedOkPageUrl = null;
            capturedMediaUrl = null;
            capturedMediaReferer = null;
            capturedMediaUserAgent = null;
            capturedMediaHeaders.clear();
            capturedMediaMimeType = null;
            capturedOkVideoUrl = null;
            capturedOkAudioUrl = null;
            capturedOkId = null;
            capturedOkPageUrl = null;
            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            capturedMediaPageUrl = web == null ? null : web.getUrl();
            mediaCaptureGeneration++;
        }
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = false;
        LocalStreamProxy.invalidateSession();
        android.util.Log.i("RuFilmTV-OKExtractor", "Cleared previous OK.ru tracks before new episode handoff");
    }

'''

if "private void installOkRuIframeTracking()" not in s:
    helper_anchor = "    private void startMedia3FromFullscreenButton() {"
    helper_index = s.find(helper_anchor)
    if helper_index < 0:
        raise SystemExit("Could not find OK.ru extractor method insertion anchor")
    s = s[:helper_index] + tracking_method + s[helper_index:]


pattern = re.compile(r"    private void startMedia3FromFullscreenButton\(\) \{.*?\n    \}\n\n    // App-level fullscreen", re.DOTALL)
replacement = r'''    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching) return;
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) { capturedMediaMimeType = null; }
        startOkRuExtractorOrFallback();
    }

    private void startOkRuExtractorOrFallback() {
        if (web == null) { armMxPlayIntent(); return; }
        resetCapturedMediaForPageIfNeeded();
        final String pageReferer = web.getUrl() == null ? BASE + "/" : web.getUrl();
        final long pageGeneration = mediaCaptureGeneration;
        final long requestSequence = ++okExtractorRequestSequence;
        final String userAgent;
        try { userAgent = web.getSettings().getUserAgentString(); }
        catch (Exception ignored) { armMxPlayIntent(); return; }
        final String js = "(function(){try{" +
            "var fs=[].slice.call(document.querySelectorAll('iframe')).filter(function(f){var u=f.src||f.getAttribute('src')||'';return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(u);});" +
            "if(!fs.length)return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(location.href)?location.href:'';" +
            "if(fs.length===1)return fs[0].src||fs[0].getAttribute('src')||'';" +
            "var active=document.activeElement,remembered=window.__rufilmLastInteractedOkIframe,age=Date.now()-(window.__rufilmLastInteractedOkAt||0);if(remembered&&fs.indexOf(remembered)>=0&&age<300000){var rr=remembered.getBoundingClientRect(),ss=getComputedStyle(remembered);if(rr.width>120&&rr.height>70&&ss.display!=='none'&&ss.visibility!=='hidden'&&ss.opacity!=='0')return remembered.src||remembered.getAttribute('src')||'';}if(fs.indexOf(active)>=0)return active.src||active.getAttribute('src')||'';var visible=fs.filter(function(f){var r=f.getBoundingClientRect(),s=getComputedStyle(f);return r.width>120&&r.height>70&&s.display!=='none'&&s.visibility!=='hidden'&&s.opacity!=='0';});if(visible.length===1)return visible[0].src||visible[0].getAttribute('src')||'';return '__AMBIGUOUS__';" +
            "}catch(e){return '';}})()";
        web.evaluateJavascript(js, value -> {
            String candidate = "";
            try {
                Object decoded = new org.json.JSONTokener(value == null ? "\"\"" : value).nextValue();
                if (decoded instanceof String) candidate = (String) decoded;
            } catch (Exception ignored) { }
            if ("__AMBIGUOUS__".equals(candidate)) {
                android.util.Log.w("RuFilmTV-OKExtractor", "Several OK.ru players are visible; refusing to guess the episode");
                Toast.makeText(MainActivity.this, "Не удалось определить выбранную серию OK.ru. Сфокусируйте нужный оригинальный плеер и повторите.", Toast.LENGTH_LONG).show();
                return;
            }
            if (candidate == null || candidate.isEmpty()) {
                synchronized (mediaCaptureLock) {
                    if (capturedMediaMimeType != null && isOkRuPageUrl(capturedMediaReferer)) {
                        capturedMediaUrl = null; capturedMediaReferer = null; capturedMediaUserAgent = null;
                        capturedMediaHeaders.clear(); capturedMediaMimeType = null;
                        capturedOkVideoUrl = null; capturedOkAudioUrl = null; capturedOkId = null; capturedOkPageUrl = null;
                        capturedMediaAt = 0L; capturedMediaPriority = 0;
                        LocalStreamProxy.invalidateSession();
                    }
                }
                android.util.Log.i("RuFilmTV-OKExtractor", "No OK.ru iframe on current page; using only current-page media capture");
                armMxPlayIntent();
                return;
            }
            final String okPage = candidate;
            final long extractionGeneration = pageGeneration;
            final long extractionSequence = requestSequence;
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
                    if (extractionSequence != okExtractorRequestSequence || extractionGeneration != mediaCaptureGeneration ||
                            web == null || !pageReferer.equals(web.getUrl())) {
                        android.util.Log.i("RuFilmTV-OKExtractor", "Discarded result from an obsolete page/episode selection");
                        return;
                    }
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
                        capturedMediaPageUrl = pageReferer;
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

once(
    "        if (okChunk) {\\n             Uri u=Uri.parse(url); String id=u.getQueryParameter(\"id\"), type=u.getQueryParameter(\"type\");",
    "        if (okChunk) {\\n             synchronized (mediaCaptureLock) {\\n                 if (selectedOkPageUrl != null && !isSameOkRuPlayerPage(referer, selectedOkPageUrl)) {\\n                     android.util.Log.i(\"RuFilmTV-DIAG\", \"Ignored CDN track from non-selected OK.ru iframe\");\\n                     return;\\n                 }\\n                 if (selectedOkPageUrl != null && capturedMediaMimeType != null) {\\n                     android.util.Log.i(\"RuFilmTV-DIAG\", \"Kept selected OK.ru extractor source\");\\n                     return;\\n                 }\\n             }\\n             Uri u=Uri.parse(url); String id=u.getQueryParameter(\"id\"), type=u.getQueryParameter(\"type\");",
    "selected OK.ru network track filter")
once(
    "        if (okChunk) {\\n            Uri u=Uri.parse(rawUrl);",
    "        if (okChunk) {\\n            synchronized (mediaCaptureLock) {\\n                if (selectedOkPageUrl != null && !isSameOkRuPlayerPage(referer, selectedOkPageUrl)) {\\n                    android.util.Log.i(\"RuFilmTV-DIAG\", \"Ignored JS CDN track from non-selected OK.ru iframe\");\\n                    return;\\n                }\\n                if (selectedOkPageUrl != null && capturedMediaMimeType != null) {\\n                    android.util.Log.i(\"RuFilmTV-DIAG\", \"Kept selected OK.ru extractor source\");\\n                    return;\\n                }\\n            }\\n            Uri u=Uri.parse(rawUrl);",
    "selected OK.ru JS track filter")
once(
    "        if (web == null) { armMxPlayIntent(); return; }\\n        resetCapturedMediaForPageIfNeeded();",
    "        if (web == null) { armMxPlayIntent(); return; }\\n        clearPreviousOkCaptureForNewSelection();\\n        resetCapturedMediaForPageIfNeeded();",
    "clear previous OK.ru capture on handoff")
once(
    "            final String okPage = candidate;",
    "            final String okPage = candidate;\\n            synchronized (mediaCaptureLock) {\\n                capturedMediaUrl = null; capturedMediaReferer = null; capturedMediaUserAgent = null;\\n                capturedMediaHeaders.clear(); capturedMediaMimeType = null;\\n                capturedOkVideoUrl = null; capturedOkAudioUrl = null; capturedOkId = null; capturedOkPageUrl = null;\\n                capturedMediaAt = 0L; capturedMediaPriority = 0; capturedMediaPageUrl = pageReferer;\\n                selectedOkPageUrl = okPage;\\n            }",
    "bind capture to selected OK.ru iframe")

path.write_text(s, encoding="utf-8")
print("Added yt-dlp-style OK.ru extractor handoff")
