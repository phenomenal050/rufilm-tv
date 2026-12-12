#!/usr/bin/env python3
"""Add a passive Alloha HLS capture to the exact Build412 WebView source.
No injected JavaScript, iframe inspection, request rewriting, or proxy for Alloha.
The existing fullscreen button hands the captured manifest and WebView headers to Media3.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path("rufilm-tv-2.9/app/src/main")
main = root / "java/tv/rufilm/app/MainActivity.java"
s = main.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    s = s.replace(old, new, 1)

# Guard against accidentally applying this to the old invasive WebView build.
for forbidden in ("addDocumentStartJavaScript", "installCrossFrameMediaCapture"):
    if forbidden in s:
        raise SystemExit("Refusing non-Build412 WebView source; found " + forbidden)
if ("videoFullscreenButton.setOnClickListener(v->enterVideoFullscreenMode());" not in s and
        "videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());" not in s):
    raise SystemExit("Build412 existing fullscreen button anchor not found")

# Capture state. Keep the full signed URL only in memory; never write it to logs.
once("    private boolean firstPageReady = false;", """    private boolean firstPageReady = false;
    private final Object allohaCaptureLock = new Object();
    private String allohaCapturedUrl;
    private String allohaCapturedReferer;
    private String allohaCapturedUserAgent;
    private String allohaCapturedMime;
    private HashMap<String, String> allohaCapturedHeaders = new HashMap<>();
    private volatile String allohaCurrentPageUrl = BASE + "/";
    private long allohaCapturedAtElapsed = 0L;
    private int allohaCapturedPriority = 0;
    private static final long ALLOHA_CAPTURE_TTL_MS = 5L * 60L * 1000L;
    private static volatile MainActivity allohaActiveInstance;""", "capture fields")

# Add a passive observer to the existing network interception callback. It does not
# return a custom response and does not alter the request sent by WebView.
once("""                String requestUrl = request == null ? null : request.getUrl().toString();
                boolean blocked = requestUrl != null && !isRuFilmMediaRequest(requestUrl) &&
                    (isAdFilteringEnabled() && (isKnownAdRequest(requestUrl) || isAdRequest(requestUrl)));
                logVkRequest(request, blocked);
                if (blocked) return emptyBlockedResponse();
                return super.shouldInterceptRequest(view, request);""",
"""                String requestUrl = request == null ? null : request.getUrl().toString();
                captureAllohaManifestRequest(request);
                boolean blocked = requestUrl != null && !isRuFilmMediaRequest(requestUrl) &&
                    (isAdFilteringEnabled() && (isKnownAdRequest(requestUrl) || isAdRequest(requestUrl)));
                logVkRequest(request, blocked);
                if (blocked) return emptyBlockedResponse();
                return super.shouldInterceptRequest(view, request);""", "WebView request observer")

# Track the current top-level page for a reliable Referer fallback and discard stale capture.
if "allohaCurrentPageUrl = url == null ? BASE + \"/\" : url;" not in s:
    page_start = s.find("@Override public void onPageStarted(WebView view,String url,Bitmap icon){")
    if page_start < 0:
        raise SystemExit("Could not find WebViewClient.onPageStarted for Alloha capture reset")
    page_anchor = "pageTitle.setText(titleFor(url));"
    page_pos = s.find(page_anchor, page_start)
    page_end = s.find("@Override", page_start + 1)
    if page_pos < 0 or (page_end >= 0 and page_pos > page_end):
        raise SystemExit("Could not find page title update inside onPageStarted")
    reset = """allohaCurrentPageUrl = url == null ? BASE + "/" : url;
                synchronized (allohaCaptureLock) {
                    allohaCapturedUrl = null;
                    allohaCapturedHeaders.clear();
                    allohaCapturedAtElapsed = 0L;
                    allohaCapturedPriority = 0;
                }
                """
    s = s[:page_pos] + reset + s[page_pos:]

# Existing button now hands off to Media3; the site fullscreen remains the safe fallback
# when no Alloha HLS manifest has been observed.
if "videoFullscreenButton.setOnClickListener(v->startMedia3FromAllohaCapture());" not in s:
    if "videoFullscreenButton.setOnClickListener(v->enterVideoFullscreenMode());" in s:
        once("videoFullscreenButton.setOnClickListener(v->enterVideoFullscreenMode());",
             "videoFullscreenButton.setOnClickListener(v->startMedia3FromAllohaCapture());",
             "existing fullscreen button handoff")
    elif "videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());" in s:
        once("videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());",
             "videoFullscreenButton.setOnClickListener(v->startMedia3FromAllohaCapture());",
             "existing generic Media3 fullscreen handoff")
    else:
        raise SystemExit("Existing fullscreen button handoff anchor missing")

methods = r'''
    // Passive capture of the actual HLS master manifest requested by the original
    // Alloha player. The WebView request itself is always allowed to continue unchanged.
    private void captureAllohaManifestRequest(WebResourceRequest request) {
        if (request == null || request.isForMainFrame()) return;
        Uri uri = request.getUrl();
        if (uri == null) return;
        String host = uri.getHost();
        String path = uri.getPath();
        if (host == null || path == null) return;
        String h = host.toLowerCase(Locale.ROOT);
        String p = path.toLowerCase(Locale.ROOT);
        boolean knownAllohaHost = h.equals("userplay.live") || h.endsWith(".userplay.live") ||
            h.equals("stravers.live") || h.endsWith(".stravers.live");
        if (!knownAllohaHost || !p.endsWith(".m3u8")) return;

        String raw = uri.toString();
        HashMap<String, String> headers = new HashMap<>();
        try {
            Map<String, String> supplied = request.getRequestHeaders();
            if (supplied != null) {
                for (Map.Entry<String, String> entry : supplied.entrySet()) {
                    if (entry.getKey() != null && entry.getValue() != null)
                        headers.put(entry.getKey(), entry.getValue());
                }
            }
        } catch (RuntimeException ignored) { }

        String referer = headerValue(headers, "Referer");
        if (referer == null || referer.isEmpty()) referer = allohaCurrentPageUrl;
        if (referer != null && !referer.isEmpty()) headers.put("Referer", referer);

        String origin = headerValue(headers, "Origin");
        if ((origin == null || origin.isEmpty()) && referer != null) {
            try {
                Uri page = Uri.parse(referer);
                if (page.getScheme() != null && page.getHost() != null)
                    origin = page.getScheme() + "://" + page.getHost();
            } catch (RuntimeException ignored) { }
        }
        if (origin != null && !origin.isEmpty()) headers.put("Origin", origin);

        String cookie = headerValue(headers, "Cookie");
        if (cookie == null || cookie.isEmpty()) {
            try { cookie = android.webkit.CookieManager.getInstance().getCookie(raw); }
            catch (RuntimeException ignored) { }
            if (cookie != null && !cookie.isEmpty()) headers.put("Cookie", cookie);
        }

        String ua = headerValue(headers, "User-Agent");
        if (ua == null || ua.isEmpty()) {
            try { ua = android.webkit.WebSettings.getDefaultUserAgent(getApplicationContext()); }
            catch (RuntimeException ignored) { }
            if (ua != null && !ua.isEmpty()) headers.put("User-Agent", ua);
        }

        int candidatePriority = p.endsWith("/master.m3u8") || p.equals("master.m3u8") ? 2 : 1;
        boolean accepted = false;
        synchronized (allohaCaptureLock) {
            // Keep the master playlist over later child quality playlists.
            if (allohaCapturedUrl == null || candidatePriority > allohaCapturedPriority) {
                allohaCapturedUrl = raw;
                allohaCapturedReferer = referer;
                allohaCapturedUserAgent = ua;
                allohaCapturedMime = androidx.media3.common.MimeTypes.APPLICATION_M3U8;
                allohaCapturedHeaders = headers;
                allohaCapturedAtElapsed = android.os.SystemClock.elapsedRealtime();
                allohaCapturedPriority = candidatePriority;
                accepted = true;
            }
        }
        android.util.Log.i("RuFilmTV-Alloha", "HLS manifest " + (accepted ? "selected" : "ignored") +
            " priority=" + candidatePriority + " host=" + h +
            " refererHost=" + safeHost(referer) + " cookie=" +
            (cookie != null && !cookie.isEmpty()));
    }

    private static String headerValue(Map<String, String> headers, String wanted) {
        if (headers == null) return null;
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            if (entry.getKey() != null && wanted.equalsIgnoreCase(entry.getKey()))
                return entry.getValue();
        }
        return null;
    }

    private static String safeHost(String value) {
        try { return Uri.parse(value).getHost(); }
        catch (RuntimeException ignored) { return "unknown"; }
    }

    private void startMedia3FromAllohaCapture() {
        final String url, referer, userAgent, mime;
        final HashMap<String, String> headers;
        synchronized (allohaCaptureLock) {
            long age = android.os.SystemClock.elapsedRealtime() - allohaCapturedAtElapsed;
            if (allohaCapturedUrl == null || allohaCapturedAtElapsed == 0L ||
                    age < 0L || age > ALLOHA_CAPTURE_TTL_MS) {
                Toast.makeText(this, "Поток Alloha ещё не обнаружен. Запустите видео и повторите.", Toast.LENGTH_LONG).show();
                enterVideoFullscreenMode();
                return;
            }
            url = allohaCapturedUrl;
            referer = allohaCapturedReferer;
            userAgent = allohaCapturedUserAgent;
            mime = allohaCapturedMime;
            headers = new HashMap<>(allohaCapturedHeaders);
        }
        try {
            allohaActiveInstance = this;
            Intent intent = new Intent(this, NativePlayerActivity.class);
            intent.putExtra(NativePlayerActivity.EXTRA_URL, url);
            intent.putExtra(NativePlayerActivity.EXTRA_REFERER, referer);
            intent.putExtra(NativePlayerActivity.EXTRA_USER_AGENT, userAgent);
            intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE, mime);
            intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
            startActivity(intent);
            android.util.Log.i("RuFilmTV-Alloha", "Launching Media3 from captured HLS manifest");
        } catch (RuntimeException e) {
            android.util.Log.e("RuFilmTV-Alloha", "Media3 launch failed type=" + e.getClass().getSimpleName());
            Toast.makeText(this, "Не удалось запустить Media3", Toast.LENGTH_LONG).show();
        }
    }

'''
once("    private void showAppMenu() {", methods + "    private void showAppMenu() {", "Alloha capture methods")

# Minimal callbacks expected by NativePlayerActivity; they do not inject or control page JavaScript.
# When the generic capture path is present, expose the freshest provider snapshot:
# Alloha's dedicated capture first, otherwise the original OK.ru/VK generic capture.
snapshot_method = r"""    public static String getCapturedMediaSnapshot() {
        MainActivity a = allohaActiveInstance != null ? allohaActiveInstance : rufilmActiveInstance;
        if (a == null) return "{}";
        long now = android.os.SystemClock.elapsedRealtime();
        synchronized (a.allohaCaptureLock) {
            if (a.allohaCapturedUrl != null && a.allohaCapturedAtElapsed > 0L &&
                    now >= a.allohaCapturedAtElapsed && now - a.allohaCapturedAtElapsed <= ALLOHA_CAPTURE_TTL_MS) {
                try {
                    org.json.JSONObject result = new org.json.JSONObject();
                    result.put("url", a.allohaCapturedUrl);
                    result.put("referer", a.allohaCapturedReferer);
                    result.put("userAgent", a.allohaCapturedUserAgent);
                    result.put("headers", new org.json.JSONObject(a.allohaCapturedHeaders));
                    result.put("capturedAt", a.allohaCapturedAtElapsed);
                    result.put("pageUrl", a.allohaCurrentPageUrl);
                    return result.toString();
                } catch (Exception ignored) { return "{}"; }
            }
        }
        synchronized (a.mediaCaptureLock) {
            try {
                org.json.JSONObject result = new org.json.JSONObject();
                result.put("url", a.capturedMediaUrl);
                result.put("referer", a.capturedMediaReferer);
                result.put("userAgent", a.capturedMediaUserAgent);
                result.put("headers", new org.json.JSONObject(a.capturedMediaHeaders));
                result.put("capturedAt", a.capturedMediaAt);
                result.put("pageUrl", a.capturedMediaPageUrl);
                result.put("generation", a.mediaCaptureGeneration);
                return result.toString();
            } catch (Exception ignored) { return "{}"; }
        }
    }"""
snapshot_pattern = re.compile(r"    public static String getCapturedMediaSnapshot\(\) \{.*?\n    \}", re.S)
if snapshot_pattern.search(s):
    s, count = snapshot_pattern.subn(snapshot_method, s, count=1)
    if count != 1:
        raise SystemExit("Could not update generic media snapshot for provider-aware capture")

captured_at_method = r"""    public static long getCapturedMediaAt() {
        MainActivity a = allohaActiveInstance != null ? allohaActiveInstance : rufilmActiveInstance;
        if (a == null) return 0L;
        long now = android.os.SystemClock.elapsedRealtime();
        synchronized (a.allohaCaptureLock) {
            if (a.allohaCapturedUrl != null && a.allohaCapturedAtElapsed > 0L &&
                    now >= a.allohaCapturedAtElapsed && now - a.allohaCapturedAtElapsed <= ALLOHA_CAPTURE_TTL_MS)
                return a.allohaCapturedAtElapsed;
        }
        synchronized (a.mediaCaptureLock) { return a.capturedMediaAt; }
    }"""
captured_at_pattern = re.compile(r"    public static long getCapturedMediaAt\(\) \{.*?\n    \}", re.S)
if captured_at_pattern.search(s):
    s, count = captured_at_pattern.subn(captured_at_method, s, count=1)
    if count != 1:
        raise SystemExit("Could not update generic capture timestamp for provider-aware capture")

callbacks = ""
if "public static String getCapturedMediaSnapshot()" not in s:
    callbacks += """
    public static String getCapturedMediaSnapshot() {
        MainActivity a = allohaActiveInstance;
        if (a == null) return "{}";
        synchronized (a.allohaCaptureLock) {
            try {
                org.json.JSONObject out = new org.json.JSONObject();
                out.put("url", a.allohaCapturedUrl);
                out.put("referer", a.allohaCapturedReferer);
                out.put("userAgent", a.allohaCapturedUserAgent);
                out.put("headers", new org.json.JSONObject(a.allohaCapturedHeaders));
                out.put("capturedAt", a.allohaCapturedAtElapsed);
                return out.toString();
            } catch (Exception ignored) { return "{}"; }
        }
    }
"""
if "public static void syncOriginalPlayback(" not in s:
    callbacks += """
    public static void syncOriginalPlayback(long positionMs, boolean nativeActive) { }
"""
callbacks += """
    @Override protected void onDestroy() {
        if (allohaActiveInstance == this) allohaActiveInstance = null;
        super.onDestroy();
    }
"""
# Insert lifecycle cleanup at a stable method boundary, not at a brace
# that may occur inside the embedded JavaScript snippets.
if "protected void onDestroy()" not in s:
    on_pause_anchor = "    @Override protected void onPause()"
    if s.count(on_pause_anchor) != 1:
        raise SystemExit("Could not find unique MainActivity.onPause() insertion point for cleanup")
    s = s.replace(on_pause_anchor, callbacks + "\n" + on_pause_anchor, 1)

main.write_text(s, encoding="utf-8")

# Register the real Media3 activity while leaving Build412's original WebView manifest intact.
android_ns = "{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android", android_ns[1:-1])
manifest = root / "AndroidManifest.xml"
tree = ET.parse(manifest)
app = tree.getroot().find("application")
if app is None:
    raise SystemExit("AndroidManifest application node missing")
if not any(child.tag == "activity" and child.get(android_ns + "name") == ".NativePlayerActivity" for child in app):
    ET.SubElement(app, "activity", {
        android_ns + "name": ".NativePlayerActivity",
        android_ns + "exported": "false",
        android_ns + "screenOrientation": "sensorLandscape",
        android_ns + "configChanges": "keyboard|keyboardHidden|orientation|screenSize"
    })
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Build412 WebView preserved; passive Alloha HLS capture and existing-button Media3 handoff installed.")
