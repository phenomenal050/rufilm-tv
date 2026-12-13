#!/usr/bin/env python3
"""Port the passive Build433-era Alloha HLS handoff into the Native Media3 app.

This patch does not rewrite WebView responses or inject scripts into frames. It
captures the original WebView request metadata, keeps Alloha isolated from the
OK.ru/VK capture paths, and applies observed per-resource headers in Media3.
"""
from pathlib import Path
import re

ROOT = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app")
MAIN = ROOT / "MainActivity.java"
PLAYER = ROOT / "NativePlayerActivity.java"
m = MAIN.read_text(encoding="utf-8")
p = PLAYER.read_text(encoding="utf-8")

def once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    return src.replace(old, new, 1)

# MainActivity: dedicated Alloha capture state, separate from generic/OK/VK state.
fields = """    private final Object allohaCaptureLock = new Object();
    private String allohaCapturedUrl;
    private String allohaCapturedReferer;
    private String allohaCapturedUserAgent;
    private HashMap<String, String> allohaCapturedHeaders = new HashMap<>();
    private final HashMap<String, HashMap<String, String>> allohaResourceHeaders = new HashMap<>();
    private HashMap<String, String> allohaMediaHeaderTemplate = new HashMap<>();
    private String allohaMediaHeaderHost = "";
    private int allohaCapturedPriority = 0;
    private volatile String allohaCurrentPageUrl = "";
    private long allohaCapturedAt = 0L;
    private volatile boolean allohaEpisodeSelectionPending = false;
    private volatile boolean allohaLaunchRequested = false;
    private volatile long allohaSelectionGeneration = 0L;
    private volatile int allohaExpectedSeason = 0;
    private volatile int allohaExpectedEpisode = 0;
    private static final long ALLOHA_CAPTURE_TTL_MS = 5L * 60L * 1000L;

"""
if "allohaCaptureLock" not in m:
    m = once(m, "    private final Object mediaCaptureLock = new Object();",
             fields + "    private final Object mediaCaptureLock = new Object();",
             "Alloha state fields")

helpers = r'''
    private boolean isAllohaHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("userplay.live") || h.endsWith(".userplay.live") ||
               h.equals("stravers.live") || h.endsWith(".stravers.live");
    }

    private boolean isAllohaManifestUrl(String value) {
        try {
            Uri u = Uri.parse(value);
            String path = u.getPath();
            return isAllohaHost(u.getHost()) &&
                   path != null && path.toLowerCase(Locale.ROOT).endsWith(".m3u8");
        } catch (Exception ignored) { return false; }
    }

    private static String allohaHeader(Map<String, String> values, String wanted) {
        if (values == null) return null;
        for (Map.Entry<String, String> entry : values.entrySet())
            if (entry.getKey() != null && wanted.equalsIgnoreCase(entry.getKey())) return entry.getValue();
        return null;
    }

    private static boolean hasAllohaHeader(Map<String, String> values, String wanted) {
        String value = allohaHeader(values, wanted);
        return value != null && !value.trim().isEmpty();
    }

    private HashMap<String, String> allohaTransportHeaders(Map<String, String> source) {
        HashMap<String, String> out = new HashMap<>();
        if (source == null) return out;
        for (Map.Entry<String, String> entry : source.entrySet()) {
            String key = entry.getKey();
            String value = entry.getValue();
            if (key == null || value == null) continue;
            String lower = key.toLowerCase(Locale.ROOT);
            if (lower.equals("accept") || lower.equals("accepts-controls") ||
                lower.equals("authorizations") || lower.equals("origin") ||
                lower.equals("referer") || lower.equals("user-agent") ||
                lower.equals("range") || lower.equals("cache-control") ||
                lower.equals("pragma") || lower.equals("accept-language")) {
                out.put(key, value);
            }
        }
        return out;
    }

    private void resetAllohaCaptureForPage(String pageUrl) {
        allohaCurrentPageUrl = pageUrl == null ? "" : pageUrl;
        synchronized (allohaCaptureLock) {
            allohaSelectionGeneration++;
            allohaEpisodeSelectionPending = false;
            allohaLaunchRequested = false;
            allohaExpectedSeason = 0;
            allohaExpectedEpisode = 0;
            allohaCapturedUrl = null;
            allohaCapturedReferer = null;
            allohaCapturedUserAgent = null;
            allohaCapturedHeaders.clear();
            allohaResourceHeaders.clear();
            allohaMediaHeaderTemplate.clear();
            allohaMediaHeaderHost = "";
            allohaCapturedPriority = 0;
            allohaCapturedAt = 0L;
        }
        synchronized (mediaCaptureLock) {
            if (isAllohaManifestUrl(capturedMediaUrl)) {
                capturedMediaUrl = null;
                capturedMediaReferer = null;
                capturedMediaUserAgent = null;
                capturedMediaHeaders.clear();
                capturedMediaMimeType = null;
                capturedMediaAt = 0L;
                capturedMediaPriority = 0;
            }
        }
    }

    private void resetAllohaCaptureForEpisodeSelection(int season, int episode) {
        synchronized (allohaCaptureLock) {
            allohaSelectionGeneration++;
            allohaExpectedSeason = season;
            allohaExpectedEpisode = episode;
            allohaEpisodeSelectionPending = true;
            allohaLaunchRequested = false;
            allohaCapturedUrl = null;
            allohaCapturedReferer = null;
            allohaCapturedUserAgent = null;
            allohaCapturedHeaders.clear();
            allohaResourceHeaders.clear();
            allohaMediaHeaderTemplate.clear();
            allohaMediaHeaderHost = "";
            allohaCapturedPriority = 0;
            allohaCapturedAt = 0L;
        }
    }

    private boolean hasAllohaPlaybackContext() {
        synchronized (allohaCaptureLock) {
            long age = System.currentTimeMillis() - allohaCapturedAt;
            return allohaEpisodeSelectionPending ||
                (allohaCapturedUrl != null && age >= 0L &&
                 age <= ALLOHA_CAPTURE_TTL_MS && isAllohaManifestUrl(allohaCapturedUrl));
        }
    }

    private boolean isAllohaCaptureReadyForPlayback() {
        synchronized (allohaCaptureLock) {
            long age = System.currentTimeMillis() - allohaCapturedAt;
            if (allohaCapturedUrl == null || age < 0L || age > ALLOHA_CAPTURE_TTL_MS ||
                    !isAllohaManifestUrl(allohaCapturedUrl) ||
                    !hasAllohaHeader(allohaCapturedHeaders, "Authorizations") ||
                    !hasAllohaHeader(allohaCapturedHeaders, "Accepts-Controls")) return false;
            String masterPath = Uri.parse(allohaCapturedUrl).getPath();
            boolean childPlaylistReady = false;
            boolean mediaResourceReady = false;
            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet()) {
                String path = entry.getKey();
                if (path == null) continue;
                String lower = path.toLowerCase(Locale.ROOT);
                Map<String, String> values = entry.getValue();
                boolean auth = hasAllohaHeader(values, "Authorizations");
                boolean controls = hasAllohaHeader(values, "Accepts-Controls");
                if (lower.endsWith(".m3u8") && !path.equals(masterPath) && auth && controls)
                    childPlaylistReady = true;
                if ((lower.endsWith(".m4s") || lower.endsWith(".mp4") ||
                     lower.endsWith(".ts") || lower.endsWith(".aac")) && auth && controls)
                    mediaResourceReady = true;
            }
            return childPlaylistReady && mediaResourceReady &&
                hasAllohaHeader(allohaMediaHeaderTemplate, "Authorizations") &&
                hasAllohaHeader(allohaMediaHeaderTemplate, "Accepts-Controls");
        }
    }

    private void requestAllohaLaunchWhenReady() {
        final long generation;
        synchronized (allohaCaptureLock) {
            if (allohaLaunchRequested) return;
            allohaLaunchRequested = true;
            generation = allohaSelectionGeneration;
        }
        waitForAllohaLaunch(generation, 0);
    }

    private void waitForAllohaLaunch(long generation, int attempt) {
        if (generation != allohaSelectionGeneration) return;
        if (isAllohaCaptureReadyForPlayback()) {
            synchronized (allohaCaptureLock) {
                if (generation != allohaSelectionGeneration) return;
                allohaLaunchRequested = false;
                allohaEpisodeSelectionPending = false;
            }
            offerMxPlayer(0L);
            return;
        }
        if (attempt >= 40) {
            synchronized (allohaCaptureLock) {
                if (generation == allohaSelectionGeneration) allohaLaunchRequested = false;
                else return;
            }
            Toast.makeText(this,
                "Поток Alloha ещё не готов: ожидаются дочерний плейлист и заголовки ресурсов.",
                Toast.LENGTH_LONG).show();
            return;
        }
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
            () -> waitForAllohaLaunch(generation, attempt + 1), 500L);
    }

    // Passive observation only: the original WebView request and response are untouched.
    private void captureAllohaResourceRequest(WebResourceRequest request) {
        if (request == null || request.getUrl() == null ||
                !"GET".equalsIgnoreCase(request.getMethod())) return;
        // HLS manifests can be loaded as the main document of a provider iframe.
        // Do not discard them: Build433 observed these requests and their custom headers.
        boolean mainFrame = request.isForMainFrame();
        Uri uri = request.getUrl();
        if (!isAllohaHost(uri.getHost())) return;
        String path = uri.getPath();
        if (path == null) return;
        String lower = path.toLowerCase(Locale.ROOT);
        boolean manifest = lower.endsWith(".m3u8");
        boolean media = lower.endsWith(".m4s") || lower.endsWith(".mp4") ||
                        lower.endsWith(".ts") || lower.endsWith(".aac");
        if (!manifest && !media) return;

        String raw = uri.toString();
        HashMap<String, String> headers = new HashMap<>();
        try {
            Map<String, String> supplied = request.getRequestHeaders();
            if (supplied != null) {
                for (Map.Entry<String, String> entry : supplied.entrySet()) {
                    String key = entry.getKey();
                    String value = entry.getValue();
                    if (key == null || value == null) continue;
                    String k = key.toLowerCase(Locale.ROOT);
                    if (k.equals("referer") || k.equals("origin") || k.equals("user-agent") ||
                        k.equals("cookie") || k.equals("authorization") ||
                        k.equals("authorizations") || k.equals("accepts-controls") ||
                        k.equals("accept") || k.equals("accept-language") || k.startsWith("x-"))
                        headers.put(key, value);
                }
            }
        } catch (RuntimeException ignored) { }

        String referer = allohaHeader(headers, "Referer");
        if (allohaEpisodeSelectionPending && referer != null && !referer.isEmpty()) {
            try {
                Uri refUri = Uri.parse(referer);
                String refSeason = refUri.getQueryParameter("season");
                String refEpisode = refUri.getQueryParameter("episode");
                if ((refSeason != null && !refSeason.isEmpty() && allohaExpectedSeason > 0 &&
                        !String.valueOf(allohaExpectedSeason).equals(refSeason)) ||
                    (refEpisode != null && !refEpisode.isEmpty() && allohaExpectedEpisode > 0 &&
                        !String.valueOf(allohaExpectedEpisode).equals(refEpisode))) {
                    android.util.Log.i("RuFilmTV-Alloha", "Ignored resource from a different selected episode");
                    return;
                }
            } catch (RuntimeException ignored) { }
        }
        if (referer == null || referer.isEmpty()) referer = allohaCurrentPageUrl;
        if (referer != null && !referer.isEmpty()) headers.put("Referer", referer);

        String origin = allohaHeader(headers, "Origin");
        if ((origin == null || origin.isEmpty()) && referer != null && !referer.isEmpty()) {
            try {
                Uri page = Uri.parse(referer);
                if (page.getScheme() != null && page.getHost() != null)
                    origin = page.getScheme() + "://" + page.getHost();
            } catch (RuntimeException ignored) { }
        }
        if (origin != null && !origin.isEmpty()) headers.put("Origin", origin);

        String cookie = allohaHeader(headers, "Cookie");
        if (cookie == null || cookie.isEmpty()) {
            try { cookie = android.webkit.CookieManager.getInstance().getCookie(raw); }
            catch (RuntimeException ignored) { }
            if (cookie != null && !cookie.isEmpty()) headers.put("Cookie", cookie);
        }

        String ua = allohaHeader(headers, "User-Agent");
        if (ua == null || ua.isEmpty()) ua = cachedWebViewUserAgent;
        if (ua != null && !ua.isEmpty()) headers.put("User-Agent", ua);

        HashMap<String, String> transportHeaders = allohaTransportHeaders(headers);
        boolean accepted = false;
        boolean changed = false;
        int candidatePriority = manifest ?
            (lower.endsWith("/master.m3u8") || lower.equals("master.m3u8") ? 2 : 1) : 0;
        boolean candidateHasAuthorizations = hasAllohaHeader(headers, "Authorizations");
        boolean candidateHasControls = hasAllohaHeader(headers, "Accepts-Controls");
        int candidateHeaderQuality = (candidateHasAuthorizations ? 1 : 0) +
                                     (candidateHasControls ? 1 : 0);
        int capturedHeaderQuality = 0;
        String decision = "resource";
        synchronized (allohaCaptureLock) {
            if (manifest) {
                boolean manifestChanged = allohaCapturedUrl == null || !raw.equals(allohaCapturedUrl);
                capturedHeaderQuality =
                    (hasAllohaHeader(allohaCapturedHeaders, "Authorizations") ? 1 : 0) +
                    (hasAllohaHeader(allohaCapturedHeaders, "Accepts-Controls") ? 1 : 0);
                String capturedPath = null;
                try { if (allohaCapturedUrl != null) capturedPath = Uri.parse(allohaCapturedUrl).getPath(); }
                catch (RuntimeException ignored) { }
                boolean sameCapturedPath = path.equals(capturedPath);
                // A same-priority request may refresh the selected manifest only when
                // it is at least as complete as the current URL/header snapshot.
                boolean qualityAllowsReplacement = candidatePriority > allohaCapturedPriority ||
                    (candidatePriority == allohaCapturedPriority &&
                     candidateHeaderQuality >= capturedHeaderQuality);
                boolean shouldAccept = allohaCapturedUrl == null || qualityAllowsReplacement;
                if (shouldAccept) {
                    if (manifestChanged && allohaCapturedUrl != null) {
                        allohaResourceHeaders.clear();
                        allohaMediaHeaderTemplate.clear();
                        allohaMediaHeaderHost = "";
                    }
                    allohaResourceHeaders.put(path, transportHeaders);
                    allohaCapturedUrl = raw;
                    allohaCapturedReferer = referer;
                    allohaCapturedUserAgent = ua;
                    allohaCapturedHeaders = new HashMap<>(headers);
                    allohaCapturedAt = System.currentTimeMillis();
                    allohaCapturedPriority = candidatePriority;
                    accepted = true;
                    changed = manifestChanged;
                    decision = "accepted";
                } else {
                    // Keep headers for other child manifests, but never overwrite the
                    // selected URL's exact header entry with a weaker repeat request.
                    if (!sameCapturedPath) allohaResourceHeaders.put(path, transportHeaders);
                    decision = "kept-stronger-snapshot";
                }
            } else {
                // Preserve exact headers for child playlists and media resources.
                allohaResourceHeaders.put(path, transportHeaders);
                if (allohaCapturedUrl != null) {
                    String capturedHost = Uri.parse(allohaCapturedUrl).getHost();
                    if (capturedHost != null && capturedHost.equalsIgnoreCase(uri.getHost())) {
                        String authorizations = allohaHeader(transportHeaders, "Authorizations");
                        String controls = allohaHeader(transportHeaders, "Accepts-Controls");
                        if (media && authorizations != null && !authorizations.isEmpty() &&
                                controls != null && !controls.isEmpty()) {
                            allohaMediaHeaderTemplate = new HashMap<>(transportHeaders);
                            allohaMediaHeaderHost = uri.getHost();
                        }
                        if (media) allohaCapturedAt = System.currentTimeMillis();
                    }
                }
            }
        }
        if (media) {
            synchronized (mediaCaptureLock) {
                if (isAllohaManifestUrl(capturedMediaUrl)) capturedMediaAt = System.currentTimeMillis();
            }
        }
        if (manifest) {
            android.util.Log.i("RuFilmTV-Alloha", "HLS manifest " +
                (accepted ? (changed ? "selected" : "refreshed") : "ignored") +
                " priority=" + candidatePriority + " headerQuality=" + candidateHeaderQuality +
                " previousQuality=" + capturedHeaderQuality +
                " acceptsControls=" + candidateHasControls +
                " authorizations=" + candidateHasAuthorizations +
                " decision=" + decision + " host=" + uri.getHost());
        } else {
            android.util.Log.i("RuFilmTV-Alloha", "HLS resource captured file=" +
                path.substring(path.lastIndexOf('/') + 1) +
                " mainFrame=" + mainFrame +
                " acceptsControls=" + (allohaHeader(headers, "Accepts-Controls") != null) +
                " authorizations=" + (allohaHeader(headers, "Authorizations") != null));
        }
    }

'''
if "captureAllohaResourceRequest(WebResourceRequest request)" not in m:
    m = once(m, "    private void captureMediaRequest(WebResourceRequest request) {",
             helpers + "    private void captureMediaRequest(WebResourceRequest request) {",
             "Alloha capture helpers")
# Insert the observer only in the dedicated generic media-capture method.
# The same URL assignment also occurs in another WebView callback, so a global
# exact-anchor replacement is ambiguous and can attach capture to the wrong path.
method_sig = "    private void captureMediaRequest(WebResourceRequest request) {"
method_start = m.find(method_sig)
if method_start < 0:
    raise SystemExit("generic media capture method missing")
brace_start = m.find("{", method_start)
depth = 0
method_end = -1
for index in range(brace_start, len(m)):
    if m[index] == "{":
        depth += 1
    elif m[index] == "}":
        depth -= 1
        if depth == 0:
            method_end = index + 1
            break
if method_end < 0:
    raise SystemExit("generic media capture method is not balanced")
method = m[method_start:method_end]
url_anchor = '        String url = request.getUrl().toString();'
if method.count(url_anchor) != 1:
    raise SystemExit(f"observe Alloha requests inside captureMediaRequest: expected one anchor, found {method.count(url_anchor)}")
method = method.replace(url_anchor, url_anchor + "\n        captureAllohaResourceRequest(request);", 1)
m = m[:method_start] + method + m[method_end:]

# Reset the dedicated state on top-level navigation, not on episode selection.
if "resetAllohaCaptureForPage(url);" not in m:
    page_anchor = "                MainActivity.this.cachedWebViewUrl = url;"
    if page_anchor not in m:
        raise SystemExit("Alloha page lifecycle anchor missing")
    m = m.replace(page_anchor, page_anchor + "\n                MainActivity.this.resetAllohaCaptureForPage(url);", 1)

# Clear the previous episode's Alloha capture before changing the iframe URL.
m = once(m,
'''        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("AllohaTV");''',
'''        clearCapturedMediaForNativeSelection();
        resetAllohaCaptureForEpisodeSelection(season, episode);
        setNativeSelectedProvider("AllohaTV");''',
"reset stale Alloha capture on episode selection")

# The Alloha readiness gate below owns the delayed launch; keep the generic fullscreen timeout unchanged.

# Let Alloha wait for a complete selected stream, without depending on the generic capture.
m = once(m,
'''            if (!"native".equals(playerMode) || nativePlayerLaunching ||
                    capturedMediaUrl == null || now - capturedMediaAt > 90000L ||
                    ((capturedOkId != null || isOkRuPageUrl(capturedMediaReferer)) &&
                     capturedMediaPageUrl != null && activePage != null && !capturedMediaPageUrl.equals(activePage))) return false;
            if (!isNativeVkSourceCandidate(capturedMediaUrl, capturedMediaReferer)) return false;''',
'''            // Alloha must never fall through to the generic media URL. The generic
            // capture can see the master before the dedicated per-resource observer
            // has collected the child playlist and signed media headers.
            boolean allohaContextForGuard = hasAllohaPlaybackContext();
            boolean allohaSelectedForGuard = "AllohaTV".equalsIgnoreCase(nativeSelectedProvider) ||
                    "Alloha".equalsIgnoreCase(nativeSelectedProvider);
            if ((allohaSelectedForGuard || allohaContextForGuard) &&
                    !isAllohaCaptureReadyForPlayback()) {
                requestAllohaLaunchWhenReady();
                return true;
            }
            if (!"native".equals(playerMode) || nativePlayerLaunching ||
                    (!allohaContextForGuard && (capturedMediaUrl == null || now - capturedMediaAt > 90000L)) ||
                    (!allohaContextForGuard && (capturedOkId != null || isOkRuPageUrl(capturedMediaReferer)) &&
                     capturedMediaPageUrl != null && activePage != null && !capturedMediaPageUrl.equals(activePage))) return false;
            if (!allohaContextForGuard && !isNativeVkSourceCandidate(capturedMediaUrl, capturedMediaReferer)) return false;''',
"Alloha launch readiness guard")
snap_anchor = '                result.put("generation", a.mediaCaptureGeneration);\n                return result.toString();'
snap_repl = r'''                result.put("generation", a.mediaCaptureGeneration);
                synchronized (a.allohaCaptureLock) {
                    long age = System.currentTimeMillis() - a.allohaCapturedAt;
                    if (a.allohaCapturedUrl != null && age >= 0L && age <= ALLOHA_CAPTURE_TTL_MS) {
                        result.put("url", a.allohaCapturedUrl);
                        result.put("referer", a.allohaCapturedReferer);
                        result.put("userAgent", a.allohaCapturedUserAgent);
                        result.put("headers", new org.json.JSONObject(a.allohaCapturedHeaders));
                        result.put("capturedAt", a.allohaCapturedAt);
                        result.put("pageUrl", a.allohaCurrentPageUrl);
                        org.json.JSONObject resources = new org.json.JSONObject();
                        for (Map.Entry<String, HashMap<String, String>> entry : a.allohaResourceHeaders.entrySet())
                            resources.put(entry.getKey(), new org.json.JSONObject(entry.getValue()));
                        result.put("resourceHeaders", resources);
                        result.put("mediaHeaderTemplate", new org.json.JSONObject(a.allohaMediaHeaderTemplate));
                        result.put("mediaHeaderHost", a.allohaMediaHeaderHost);
                    }
                }
                return result.toString();'''
m = once(m, snap_anchor, snap_repl, "Alloha provider-aware snapshot")

# Expose the newest Alloha timestamp to the episode-switch freshness check.
m = once(m,
'''        if (a == null) return 0L;
        synchronized (a.mediaCaptureLock) { return a.capturedMediaAt; }
    }
    public static String getCapturedMediaSnapshot()''',
'''        if (a == null) return 0L;
        synchronized (a.allohaCaptureLock) {
            long age = System.currentTimeMillis() - a.allohaCapturedAt;
            if (a.allohaCapturedUrl != null && age >= 0L && age <= ALLOHA_CAPTURE_TTL_MS)
                return a.allohaCapturedAt;
        }
        synchronized (a.mediaCaptureLock) { return a.capturedMediaAt; }
    }
    public static String getCapturedMediaSnapshot()''',
"Alloha captured-at selection")

# Snapshot Alloha state at the same time as the selected manifest when launching Media3.
m = once(m,
'''        final HashMap<String, String> headers;
        synchronized (mediaCaptureLock) {''',
'''        final HashMap<String, String> headers;
        final boolean allohaLaunch;
        final HashMap<String, HashMap<String, String>> allohaResources = new HashMap<>();
        final HashMap<String, String> allohaTemplate = new HashMap<>();
        final String[] allohaHost = new String[] { "" };
        synchronized (mediaCaptureLock) {''',
"Alloha launch snapshot variables")
old = '''            if (capturedOkVideoUrl != null && capturedOkAudioUrl != null) {
                url = capturedOkVideoUrl; audioUrl = capturedOkAudioUrl;
            } else { url = capturedMediaUrl; audioUrl = null; }
            referer = capturedMediaReferer;
            userAgent = capturedMediaUserAgent;
            headers = new HashMap<>(capturedMediaHeaders);'''
new = '''            boolean freshAlloha;
            synchronized (allohaCaptureLock) {
                long allohaAge = System.currentTimeMillis() - allohaCapturedAt;
                freshAlloha = allohaCapturedUrl != null && allohaAge >= 0L &&
                    allohaAge <= ALLOHA_CAPTURE_TTL_MS && isAllohaManifestUrl(allohaCapturedUrl);
                if (freshAlloha) {
                    url = allohaCapturedUrl;
                    audioUrl = null;
                    referer = allohaCapturedReferer;
                    userAgent = allohaCapturedUserAgent;
                    headers = new HashMap<>(allohaCapturedHeaders);
                    allohaEpisodeSelectionPending = false;
                    allohaLaunchRequested = false;
                    for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                        allohaResources.put(entry.getKey(), new HashMap<>(entry.getValue()));
                    allohaTemplate.putAll(allohaMediaHeaderTemplate);
                    allohaHost[0] = allohaMediaHeaderHost;
                } else {
                    if (capturedOkVideoUrl != null && capturedOkAudioUrl != null) {
                        url = capturedOkVideoUrl; audioUrl = capturedOkAudioUrl;
                    } else { url = capturedMediaUrl; audioUrl = null; }
                    referer = capturedMediaReferer;
                    userAgent = capturedMediaUserAgent;
                    headers = new HashMap<>(capturedMediaHeaders);
                }
            }
            allohaLaunch = freshAlloha;'''
m = once(m, old, new, "Alloha launch selection")
m = once(m,
'''                intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
                if (web != null) {''',
'''                intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
                if (allohaLaunch) {
                    intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE, androidx.media3.common.MimeTypes.APPLICATION_M3U8);
                    intent.putExtra(NativePlayerActivity.EXTRA_RESOURCE_HEADERS, allohaResources);
                    intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_TEMPLATE, allohaTemplate);
                    intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_HOST, allohaHost[0]);
                }
                if (web != null) {''',
"pass Alloha resource headers to player")

MAIN.write_text(m, encoding="utf-8")

# NativePlayerActivity: pass per-resource headers through Media3's DataSpec resolver.
p = once(p, "import androidx.media3.datasource.DefaultHttpDataSource;",
         "import androidx.media3.datasource.DefaultHttpDataSource;\nimport androidx.media3.datasource.DataSpec;\nimport androidx.media3.datasource.DataSource;\nimport androidx.media3.datasource.ResolvingDataSource;\nimport java.io.IOException;",
         "Media3 resolving datasource imports")
p = once(p, '    public static final String EXTRA_HEADERS = "media_headers";',
'''    public static final String EXTRA_HEADERS = "media_headers";
    public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";
    public static final String EXTRA_MEDIA_HEADER_TEMPLATE = "media_header_template";
    public static final String EXTRA_MEDIA_HEADER_HOST = "media_header_host";''',
"Alloha intent keys")
p = once(p, '    private HashMap<String, String> currentHeaders = new HashMap<>();',
'''    private HashMap<String, String> currentHeaders = new HashMap<>();
    private final HashMap<String, HashMap<String, String>> currentResourceHeaders = new HashMap<>();
    private final HashMap<String, String> mediaHeaderTemplate = new HashMap<>();
    private String mediaHeaderHost = "";''',
"Alloha player state")

# Load nested header maps from the launch Intent before constructing Media3's source factory.
load_anchor = '''        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);'''
load_code = r'''        try {
            Object suppliedResources = getIntent().getSerializableExtra(EXTRA_RESOURCE_HEADERS);
            if (suppliedResources instanceof Map) {
                Map<?, ?> outer = (Map<?, ?>) suppliedResources;
                for (Map.Entry<?, ?> item : outer.entrySet()) {
                    if (!(item.getKey() instanceof String) || !(item.getValue() instanceof Map)) continue;
                    HashMap<String, String> one = new HashMap<>();
                    Map<?, ?> inner = (Map<?, ?>) item.getValue();
                    for (Map.Entry<?, ?> header : inner.entrySet())
                        if (header.getKey() instanceof String && header.getValue() instanceof String)
                            one.put((String) header.getKey(), (String) header.getValue());
                    currentResourceHeaders.put((String) item.getKey(), one);
                }
            }
            Object suppliedTemplate = getIntent().getSerializableExtra(EXTRA_MEDIA_HEADER_TEMPLATE);
            if (suppliedTemplate instanceof Map) {
                Map<?, ?> values = (Map<?, ?>) suppliedTemplate;
                for (Map.Entry<?, ?> entry : values.entrySet())
                    if (entry.getKey() instanceof String && entry.getValue() instanceof String)
                        mediaHeaderTemplate.put((String) entry.getKey(), (String) entry.getValue());
            }
            String suppliedHost = getIntent().getStringExtra(EXTRA_MEDIA_HEADER_HOST);
            if (suppliedHost != null) mediaHeaderHost = suppliedHost;
        } catch (RuntimeException ignored) { }
'''
p = once(p, load_anchor, load_code + load_anchor, "read Alloha intent headers")

# The Alloha source stays direct; the resolver adds only headers observed on matching WebView resources.
resolver = r'''
    private static void removeHeaderIgnoreCase(Map<String, String> values, String wanted) {
        if (values == null) return;
        java.util.Iterator<Map.Entry<String, String>> it = values.entrySet().iterator();
        while (it.hasNext()) {
            Map.Entry<String, String> entry = it.next();
            if (entry.getKey() != null && wanted.equalsIgnoreCase(entry.getKey())) it.remove();
        }
    }

    private boolean isKnownAllohaMediaHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("userplay.live") || h.endsWith(".userplay.live") ||
               h.equals("stravers.live") || h.endsWith(".stravers.live");
    }

    private static String headerFromMap(Map<String, String> values, String wanted) {
        if (values == null) return null;
        for (Map.Entry<String, String> entry : values.entrySet())
            if (entry.getKey() != null && wanted.equalsIgnoreCase(entry.getKey())) return entry.getValue();
        return null;
    }

    private DataSource.Factory createPlaybackDataSourceFactory(DefaultHttpDataSource.Factory httpFactory,
                                                                 boolean allohaPlayback) {
        DataSource.Factory base = new DefaultDataSource.Factory(this, httpFactory);
        if (!allohaPlayback) return base;
        return new ResolvingDataSource.Factory(base, new ResolvingDataSource.Resolver() {
            @Override public DataSpec resolveDataSpec(DataSpec dataSpec) throws IOException {
                Uri uri = dataSpec.uri;
                String path = uri.getPath();
                String host = uri.getHost();
                if (path == null || !isKnownAllohaMediaHost(host)) return dataSpec;
                HashMap<String, String> exact = currentResourceHeaders.get(path);
                String lowerPath = path.toLowerCase(Locale.ROOT);
                boolean mediaResource = lowerPath.endsWith(".m4s") || lowerPath.endsWith(".mp4") ||
                    lowerPath.endsWith(".ts") || lowerPath.endsWith(".aac");
                boolean sameHost = mediaHeaderHost.isEmpty() ||
                    (host != null && mediaHeaderHost.equalsIgnoreCase(host));
                boolean missingCustom = exact == null ||
                    headerFromMap(exact, "Authorizations") == null ||
                    headerFromMap(exact, "Accepts-Controls") == null;
                boolean useTemplate = mediaResource && sameHost && missingCustom &&
                    headerFromMap(mediaHeaderTemplate, "Authorizations") != null &&
                    headerFromMap(mediaHeaderTemplate, "Accepts-Controls") != null;
                if ((exact == null || exact.isEmpty()) && !useTemplate) return dataSpec;
                HashMap<String, String> merged = new HashMap<>();
                if (dataSpec.httpRequestHeaders != null) merged.putAll(dataSpec.httpRequestHeaders);
                if (useTemplate) merged.putAll(mediaHeaderTemplate);
                if (exact != null) merged.putAll(exact);
                android.util.Log.i("RuFilmTV-Alloha", "Media3 resource headers " +
                    (useTemplate ? "template" : "exact") + " host=" + host +
                    " file=" + path.substring(path.lastIndexOf('/') + 1));
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();
            }
            @Override public Uri resolveReportedUri(Uri uri) { return uri; }
        });
    }

'''
if "createPlaybackDataSourceFactory(DefaultHttpDataSource.Factory" not in p:
    p = once(p, "    private void syncEpisodeStreamAfterSelection() {",
             resolver + "    private void syncEpisodeStreamAfterSelection() {",
             "Alloha resolving datasource helper")

# Include userplay.live in the direct Alloha route classifier.
p = once(p,
'''        return context.contains("alloha") || context.contains("stravers");''',
'''        return context.contains("alloha") || context.contains("stravers") ||
               context.contains("userplay.live");''',
"Alloha direct host classification")

# Match Build433: keep Alloha on its original signed URL and resolve headers per resource.
p = once(p,
'''        android.util.Log.i("RuFilmTV-DIAG", "Media3 route=" + (useSignedProxy ? "SIGNED_CDN_LOCAL_PROXY" : "DIRECT_BETA30") +
            " source=" + diagnosticUrl(sourceUrl) +
            " refererHost=" + headerHost(headers, "Referer") +
            " originHost=" + headerHost(headers, "Origin"));
        if (!useSignedProxy) return sourceUrl;''',
'''        boolean allohaPlayback = isAllohaPlayback(sourceUrl, headers);
        android.util.Log.i("RuFilmTV-DIAG", "Media3 route=" +
            (allohaPlayback ? "ALLOHA_LOCAL_PROXY" : (useSignedProxy ? "SIGNED_CDN_LOCAL_PROXY" : "DIRECT_BETA30")) +
            " source=" + diagnosticUrl(sourceUrl) +
            " refererHost=" + headerHost(headers, "Referer") +
            " originHost=" + headerHost(headers, "Origin"));
        // Match the proven Build434 Sidecar route: Media3 reads the loopback URL,
        // while LocalStreamProxy fetches and rewrites the HLS master/child playlists
        // and forwards Alloha's exact per-resource headers plus the media template.
        if (allohaPlayback) {
            try {
                String proxyUrl = LocalStreamProxy.startAlloha(sourceUrl, headers,
                    currentResourceHeaders, mediaHeaderTemplate, mediaHeaderHost);
                android.util.Log.i("RuFilmTV-Alloha", "Alloha LocalStreamProxy started resources=" +
                    currentResourceHeaders.size() + " templateReady=" +
                    (headerFromMap(mediaHeaderTemplate, "Authorizations") != null &&
                     headerFromMap(mediaHeaderTemplate, "Accepts-Controls") != null));
                return proxyUrl;
            } catch (Exception e) {
                android.util.Log.e("RuFilmTV-Alloha", "Alloha LocalStreamProxy startup failed type=" +
                    e.getClass().getSimpleName());
                return sourceUrl;
            }
        }
        if (!useSignedProxy) return sourceUrl;''',
"Alloha Build433 direct route")

# Keep Alloha's custom authorization headers resource-specific, as in Build433.
p = once(p,
'''        currentUserAgent = effectiveUa;
        currentHeaders.putAll(headers);''',
'''        currentUserAgent = effectiveUa;
        if (isAllohaPlayback(rawUrl, headers)) {
            removeHeaderIgnoreCase(headers, "Accepts-Controls");
            removeHeaderIgnoreCase(headers, "Authorizations");
        }
        currentHeaders.putAll(headers);''',
"remove master-only headers from Media3 defaults")

p = once(p,
'''            if (!headers.containsKey("Origin")) {''',
'''            if (!isAllohaPlayback(rawUrl, headers) && !headers.containsKey("Origin")) {''',
"preserve captured Alloha Origin")

# Use the resolver for the initial item. Other providers retain the original data source.
p = once(p,
'''        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(
            new DefaultDataSource.Factory(this, httpFactory));''',
'''        DataSource.Factory playbackDataSourceFactory =
            createPlaybackDataSourceFactory(httpFactory, isAllohaPlayback(rawUrl, headers));
        DefaultMediaSourceFactory mediaSourceFactory =
            new DefaultMediaSourceFactory(playbackDataSourceFactory);''',
"initial Alloha Media3 source factory")

# Parse the fresh episode's exact headers/template and rebuild the resolver on episode switches.
p = once(p,
'''            String referer = snapshot.optString("referer", currentReferer == null ? "" : currentReferer);
            String ua = snapshot.optString("userAgent", currentUserAgent == null ? "" : currentUserAgent);
            switchCapturedStream(updated, referer, ua, headers);''',
'''            String referer = snapshot.optString("referer", currentReferer == null ? "" : currentReferer);
            String ua = snapshot.optString("userAgent", currentUserAgent == null ? "" : currentUserAgent);
            HashMap<String, HashMap<String, String>> resources = new HashMap<>();
            org.json.JSONObject jsonResources = snapshot.optJSONObject("resourceHeaders");
            if (jsonResources != null) {
                java.util.Iterator<String> paths = jsonResources.keys();
                while (paths.hasNext()) {
                    String path = paths.next();
                    org.json.JSONObject one = jsonResources.optJSONObject(path);
                    if (one == null) continue;
                    HashMap<String, String> values = new HashMap<>();
                    java.util.Iterator<String> keys = one.keys();
                    while (keys.hasNext()) {
                        String key = keys.next();
                        values.put(key, one.optString(key, ""));
                    }
                    resources.put(path, values);
                }
            }
            HashMap<String, String> template = new HashMap<>();
            org.json.JSONObject jsonTemplate = snapshot.optJSONObject("mediaHeaderTemplate");
            if (jsonTemplate != null) {
                java.util.Iterator<String> keys = jsonTemplate.keys();
                while (keys.hasNext()) {
                    String key = keys.next();
                    template.put(key, jsonTemplate.optString(key, ""));
                }
            }
            String templateHost = snapshot.optString("mediaHeaderHost", "");
            switchCapturedStream(updated, referer, ua, headers, resources, template, templateHost);''',
"episode switch resource snapshot")
p = once(p,
'''    private void switchCapturedStream(String url, String referer, String userAgent, HashMap<String, String> headers) {''',
'''    private void switchCapturedStream(String url, String referer, String userAgent,
                                      HashMap<String, String> headers,
                                      HashMap<String, HashMap<String, String>> resources,
                                      HashMap<String, String> template, String templateHost) {''',
"episode switch method signature")
p = once(p,
'''        String ua = (userAgent == null || userAgent.isEmpty())
            ? android.webkit.WebSettings.getDefaultUserAgent(this) : userAgent;
        headers.put("User-Agent", ua);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()''',
'''        String ua = (userAgent == null || userAgent.isEmpty())
            ? android.webkit.WebSettings.getDefaultUserAgent(this) : userAgent;
        headers.put("User-Agent", ua);
        if (isAllohaPlayback(url, headers)) {
            removeHeaderIgnoreCase(headers, "Accepts-Controls");
            removeHeaderIgnoreCase(headers, "Authorizations");
        }
        currentResourceHeaders.clear();
        if (resources != null) currentResourceHeaders.putAll(resources);
        mediaHeaderTemplate.clear();
        if (template != null) mediaHeaderTemplate.putAll(template);
        mediaHeaderHost = templateHost == null ? "" : templateHost;
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()''',
"refresh Alloha headers on episode switch")
p = once(p,
'''        DefaultMediaSourceFactory factory = new DefaultMediaSourceFactory(new DefaultDataSource.Factory(this, httpFactory));''',
'''        DataSource.Factory sourceFactory =
            createPlaybackDataSourceFactory(httpFactory, isAllohaPlayback(url, headers));
        DefaultMediaSourceFactory factory = new DefaultMediaSourceFactory(sourceFactory);''',
"episode switch resolving source factory")

PLAYER.write_text(p, encoding="utf-8")

# Package identity is preserved by app-build.gradle.kts (applicationId tv.rufilm.native).
print("Build433 Alloha HLS capture, per-resource headers, Media3 resolver and episode-switch refresh installed; Native package identity remains tv.rufilm.native.")
