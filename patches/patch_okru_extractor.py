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
    "    private String capturedMediaMimeType = null;\n"
    "    private long okExtractorRequestSequence = 0L;",
    "OK.ru extractor state")

# The selected iframe is set only by the explicit Media3 handoff, never by background requests.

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
        if ("OK.ru".equalsIgnoreCase(nativeSelectedProvider) && !nativeOkDashSelectionToken.isEmpty()) {
            if (!nativeOkDashExpired && !nativeOkDashDelivered && !nativeOkHandoffStarted) {
                startOkRuExtractorOrFallback(nativeOkDashFrameIndex, nativeOkDashSelectionToken);
            }
            return;
        }
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) { capturedMediaMimeType = null; }
        startOkRuExtractorOrFallback(-1, "");
    }

    private boolean isCurrentNativeOkMetadataSelection(String selection) {
        return web != null && "OK.ru".equalsIgnoreCase(nativeSelectedProvider) &&
            selection != null && !selection.isEmpty() && selection.equals(nativeOkDashSelectionToken) &&
            !nativeOkDashExpired && !nativeOkDashDelivered && !nativeOkHandoffStarted && !nativePlayerLaunching &&
            nativeOkDashSelectionGeneration == mediaCaptureGeneration &&
            java.util.Objects.equals(nativeOkDashSelectionPage, web.getUrl());
    }

    private void failNativeOkMetadataSelection(String selection) {
        if (!isCurrentNativeOkMetadataSelection(selection)) return;
        nativeOkDashExpired = true;
        mxPlayIntentUntil = 0L;
        unloadNativeOkOriginal();
        android.util.Log.w("RuFilmTV-DIAG", "NATIVE_OK_METADATA_UNAVAILABLE");
        Toast.makeText(this, "OK.ru: доступный формат видео не получен. Выберите источник повторно.", Toast.LENGTH_LONG).show();
    }

    private void startOkRuExtractorOrFallback(int selectedFrameIndex, String selection) {
        final boolean selected = selectedFrameIndex >= 0 && selection != null && !selection.isEmpty();
        if (selected && !isCurrentNativeOkMetadataSelection(selection)) return;
        if (web == null) { if (!selected) armMxPlayIntent(); return; }
        resetCapturedMediaForPageIfNeeded();
        final String pageReferer = web.getUrl() == null ? BASE + "/" : web.getUrl();
        final long pageGeneration = mediaCaptureGeneration;
        final long requestSequence = ++okExtractorRequestSequence;
        final String userAgent;
        try { userAgent = web.getSettings().getUserAgentString(); }
        catch (Exception ignored) { if (selected) failNativeOkMetadataSelection(selection); else armMxPlayIntent(); return; }
        final String js = "(function(){try{" +
            "var idx=" + selectedFrameIndex + ";if(idx>=0){var root=document.querySelector('main')||document.querySelector('article')||document.body;var f=root.querySelectorAll('iframe')[idx];if(!f)return '';var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);if(u.protocol!=='https:'||!/(^|\\.)(ok\\.ru|odnoklassniki\\.ru)$/.test(u.hostname)||!/^\\/video(?:embed)?\\/[0-9-]+\\/?$/i.test(u.pathname))return '';return u.href;}" +
            "var fs=[].slice.call(document.querySelectorAll('iframe')).filter(function(f){var u=f.src||f.getAttribute('src')||'';return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(u);});" +
            "if(!fs.length)return /(?:ok\\.ru|odnoklassniki\\.ru)\\/(?:video|videoembed)\\/[0-9-]+/i.test(location.href)?location.href:'';" +
            "if(fs.length===1)return fs[0].src||fs[0].getAttribute('src')||'';" +
            // Focus can remain on a previously used player. Use the exact iframe recorded under the user's touch.
            // If no recent, still-present iframe was touched, refuse to guess.
            "var touched=window.__rufilmTouchedOkIframe,at=window.__rufilmTouchedOkIframeAt||0,age=Date.now()-at;" +
            "if(touched&&fs.indexOf(touched)>=0&&age>=0&&age<120000)return touched.src||touched.getAttribute('src')||'';" +
            "return '__AMBIGUOUS__';" +
            "}catch(e){return '';}})()";
        web.evaluateJavascript(js, value -> {
            if (selected && (!isCurrentNativeOkMetadataSelection(selection) || requestSequence != okExtractorRequestSequence)) return;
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
                if (selected) { failNativeOkMetadataSelection(selection); return; }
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
            // A new handoff is a new episode selection: never reuse an earlier OK.ru stream.
            clearPreviousOkCaptureForSelection(okPage);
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
                    if (selected && !isCurrentNativeOkMetadataSelection(selection)) return;
                    if (result == null) {
                        if (selected) { failNativeOkMetadataSelection(selection); return; }
                        android.util.Log.w("RuFilmTV-OKExtractor", "No supported format; using existing network capture");
                        armMxPlayIntent();
                        return;
                    }
                    if (selected) {
                        Uri offered = Uri.parse(result.url);
                        String offeredHost = offered.getHost() == null ? "" : offered.getHost().toLowerCase(java.util.Locale.ROOT);
                        if (!"https".equalsIgnoreCase(offered.getScheme()) ||
                            !(offeredHost.equals("okcdn.ru") || offeredHost.endsWith(".okcdn.ru") ||
                              offeredHost.equals("vkuser.net") || offeredHost.endsWith(".vkuser.net")) ||
                            !java.util.Arrays.asList("video/mp4", "application/x-mpegURL",
                                "application/dash+xml", "video/webm").contains(result.mimeType)) {
                            failNativeOkMetadataSelection(selection);
                            return;
                        }
                        nativeOkDashDelivered = true;
                        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_OK_METADATA_READY format=" + result.mimeType);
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

# Bind OK.ru CDN capture to the iframe selected for this handoff. This guard is
# intentionally limited to OK.ru chunks; non-OK providers (including AllohaTV)
# keep the Beta96 capture path unchanged.
helper = r"""
    private boolean isSameOkRuPlayerPage(String referer, String selected) {
        if (referer == null || referer.isEmpty() || selected == null || selected.isEmpty()) return true;
        try {
            Uri a = Uri.parse(referer), b = Uri.parse(selected);
            String ah = a.getHost(), bh = b.getHost();
            if (ah == null || bh == null) return true;
            ah = ah.toLowerCase(Locale.ROOT); bh = bh.toLowerCase(Locale.ROOT);
            if (!isOkRuPageUrl(ah.equals(bh) ? referer : selected)) return true;
            String ap = a.getPath(), bp = b.getPath();
            return ah.equals(bh) && ap != null && bp != null && ap.equals(bp);
        } catch (Exception ignored) { return true; }
    }

    private void clearPreviousOkCaptureForSelection(String selectedPage) {
        boolean clearProxy = false;
        synchronized (mediaCaptureLock) {
            boolean hadOkCapture = capturedOkId != null || capturedOkVideoUrl != null ||
                    capturedOkAudioUrl != null || capturedOkPageUrl != null ||
                    isOkRuPageUrl(capturedMediaReferer);
            if (hadOkCapture) {
                capturedMediaUrl = null;
                capturedMediaReferer = null;
                capturedMediaUserAgent = null;
                capturedMediaHeaders.clear();
                capturedOkVideoUrl = null;
                capturedOkAudioUrl = null;
                capturedOkId = null;
                capturedMediaMimeType = null;
                capturedMediaAt = 0L;
                capturedMediaPriority = 0;
                clearProxy = true;
            }
            capturedOkPageUrl = selectedPage;
        }
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = false;
        if (clearProxy) LocalStreamProxy.invalidateSession();
        android.util.Log.i("RuFilmTV-OKExtractor", "Started fresh OK.ru handoff for " +
                (Uri.parse(selectedPage).getPath()));
    }
"""
if "private void clearPreviousOkCaptureForSelection" not in s:
    pos = s.find("    private void startMedia3FromFullscreenButton()")
    if pos < 0: raise SystemExit("Could not locate fullscreen handoff method for helper insertion")
    s = s[:pos] + helper + "\n" + s[pos:]

# Reject a CDN track only when both referers are OK.ru player pages and their
# paths do not match the selected iframe. Unknown/non-OK referers remain allowed.
capture_start = s.find("private void captureMediaRequest")
capture_end = s.find("private boolean isMxPackageInstalled", capture_start)
if capture_start < 0 or capture_end <= capture_start: raise SystemExit("captureMediaRequest block missing")
block = s[capture_start:capture_end]
guard = """
        if (okChunk && capturedOkPageUrl != null &&
                (!isOkRuPageUrl(referer) || !isSameOkRuPlayerPage(referer, capturedOkPageUrl))) {
            android.util.Log.i("RuFilmTV-OKExtractor", "Ignored OK CDN track from a different player iframe");
            return;
        }
"""
if "Ignored OK CDN track from a different player iframe" not in block:
    marker = "        if (okChunk) {\n            Uri u=Uri.parse(url);"
    if marker not in block: raise SystemExit("OK CDN capture branch missing")
    block = block.replace(marker, guard + marker, 1)
    s = s[:capture_start] + block + s[capture_end:]

js_start = s.find("private void captureMxMedia")
js_end = s.find("// Media3 is the only playback engine", js_start)
if js_start < 0 or js_end <= js_start: raise SystemExit("captureMxMedia block missing")
block = s[js_start:js_end]
guard_js = """
        if (okChunk && capturedOkPageUrl != null &&
                (!isOkRuPageUrl(referer) || !isSameOkRuPlayerPage(referer, capturedOkPageUrl))) {
            android.util.Log.i("RuFilmTV-OKExtractor", "Ignored JS OK CDN track from a different player iframe");
            return;
        }
"""
if "Ignored JS OK CDN track from a different player iframe" not in block:
    marker = "        if (okChunk) {\n            Uri u=Uri.parse(rawUrl);"
    if marker not in block: raise SystemExit("JS OK CDN capture branch missing")
    block = block.replace(marker, guard_js + marker, 1)
    s = s[:js_start] + block + s[js_end:]


# Clear stale OK.ru state on every top-level page load, including same-URL refreshes.
# This deliberately leaves WebView cookies, local storage and non-OK provider state alone.
reload_helper = r"""
    private void resetOkRuCaptureForPageReload(String pageUrl) {
        boolean invalidate = false;
        synchronized (mediaCaptureLock) {
            boolean hadOkState = capturedOkPageUrl != null || capturedOkId != null ||
                    capturedOkVideoUrl != null || capturedOkAudioUrl != null ||
                    isOkRuPageUrl(capturedMediaReferer);
            if (!hadOkState) return;
            capturedMediaUrl = null;
            capturedMediaReferer = null;
            capturedMediaUserAgent = null;
            capturedMediaHeaders.clear();
            capturedOkVideoUrl = null;
            capturedOkAudioUrl = null;
            capturedOkId = null;
            capturedOkPageUrl = null;
            capturedMediaMimeType = null;
            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            capturedMediaPageUrl = pageUrl;
            mediaCaptureGeneration++;
            invalidate = true;
        }
        if (invalidate) {
            okExtractorRequestSequence++;
            mxPlayIntentUntil = 0L;
            mxOfferTriggered = false;
            LocalStreamProxy.invalidateSession();
            android.util.Log.i("RuFilmTV-OKExtractor",
                    "Cleared stale OK.ru capture after page reload; generation=" + mediaCaptureGeneration);
        }
    }
"""
if "private void resetOkRuCaptureForPageReload" not in s:
    pos = s.find("    private void startMedia3FromFullscreenButton()")
    if pos < 0:
        raise SystemExit("Could not locate fullscreen handoff for reload reset helper")
    s = s[:pos] + reload_helper + "\n" + s[pos:]

if "resetOkRuCaptureForPageReload(url)" not in s:
    page_started = re.search(r'(public\s+void\s+onPageStarted\s*\([^)]*\)\s*\{)', s)
    if page_started:
        insert_at = page_started.end()
        s = s[:insert_at] + "\n                MainActivity.this.resetOkRuCaptureForPageReload(url);" + s[insert_at:]
    else:
        page_finished = re.search(r'(public\s+void\s+onPageFinished\s*\([^)]*\)\s*\{)', s)
        if not page_finished:
            raise SystemExit("Could not find WebViewClient page callback for OK.ru reload reset")
        callback = """            @Override public void onPageStarted(WebView view, String url, android.graphics.Bitmap favicon) {
                MainActivity.this.resetOkRuCaptureForPageReload(url);
                super.onPageStarted(view, url, favicon);
            }

            """
        s = s[:page_finished.start()] + callback + s[page_finished.start():]

path.write_text(s, encoding="utf-8")
print("Added yt-dlp-style OK.ru extractor handoff")
