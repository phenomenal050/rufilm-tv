#!/usr/bin/env python3
"""Keep Alloha Media3 HLS/DASH on the proven Build434 LocalStreamProxy transport."""
from pathlib import Path
import sys

if len(sys.argv) != 3:
    raise SystemExit("usage: patch_native_alloha_resources.py MainActivity.java NativePlayerActivity.java")

main = Path(sys.argv[1])
player = Path(sys.argv[2])
s = main.read_text(encoding="utf-8")
p = player.read_text(encoding="utf-8")

def once(src, old, new, label):
    count = src.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return src.replace(old, new, 1)

s = once(s,
    "    private String capturedMediaPageUrl = null;",
    """    private String capturedMediaPageUrl = null;
    private String allohaCapturedUrl = null;
    private long allohaCapturedAt = 0L;
    private int allohaCapturedPriority = 0;
    private final HashMap<String, HashMap<String, String>> allohaResourceHeaders = new HashMap<>();
    private HashMap<String, String> allohaMediaHeaderTemplate = new HashMap<>();
    private String allohaMediaHeaderHost = "";""",
    "Alloha capture state")

s = once(s,
    """            if (!page.equals(capturedMediaPageUrl)) {
                // Preserve the Beta79 capture lifecycle for non-OK providers such as Alloha.""",
    """            if (!page.equals(capturedMediaPageUrl)) {
                allohaCapturedUrl = null;
                allohaCapturedAt = 0L;
                allohaCapturedPriority = 0;
                allohaResourceHeaders.clear();
                allohaMediaHeaderTemplate.clear();
                allohaMediaHeaderHost = "";
                // Preserve the Beta79 capture lifecycle for non-OK providers such as Alloha.""",
    "clear Alloha state on page navigation")

helpers = r'''
    private static boolean isNativeAllohaHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("userplay.live") || h.endsWith(".userplay.live") ||
            h.equals("stravers.live") || h.endsWith(".stravers.live");
    }

    private static boolean isNativeAllohaSelected(String provider) {
        return provider != null && (provider.equalsIgnoreCase("AllohaTV") ||
            provider.equalsIgnoreCase("Alloha"));
    }

    private static HashMap<String, String> allohaTransportHeaders(Map<String, String> source) {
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

    private static String allohaHeaderValue(Map<String, String> headers, String wanted) {
        if (headers == null) return null;
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            if (entry.getKey() != null && wanted.equalsIgnoreCase(entry.getKey()))
                return entry.getValue();
        }
        return null;
    }

    private void captureNativeAllohaResource(Uri uri, String rawUrl, Map<String, String> requestHeaders) {
        if (!isNativeAllohaSelected(nativeSelectedProvider) || uri == null ||
                !"https".equalsIgnoreCase(uri.getScheme()) || !isNativeAllohaHost(uri.getHost())) return;
        String path = uri.getPath();
        if (path == null) return;
        String lower = path.toLowerCase(Locale.ROOT);
        boolean manifest = lower.endsWith(".m3u8");
        boolean mediaResource = lower.endsWith(".m4s") || lower.endsWith(".mp4");
        if (!manifest && !mediaResource) return;

        HashMap<String, String> transport = allohaTransportHeaders(requestHeaders);
        synchronized (mediaCaptureLock) {
            if (manifest) {
                int candidatePriority = lower.endsWith("/master.m3u8") || lower.equals("master.m3u8") ? 2 : 1;
                if (allohaCapturedUrl == null || candidatePriority >= allohaCapturedPriority) {
                    boolean changed = allohaCapturedUrl == null || !rawUrl.equals(allohaCapturedUrl);
                    if (changed && allohaCapturedUrl != null) {
                        allohaResourceHeaders.clear();
                        allohaMediaHeaderTemplate.clear();
                        allohaMediaHeaderHost = "";
                    }
                    allohaCapturedUrl = rawUrl;
                    allohaCapturedAt = System.currentTimeMillis();
                    allohaCapturedPriority = candidatePriority;
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_MANIFEST_SELECTED priority=" +
                        candidatePriority + " changed=" + changed + " host=" + uri.getHost());
                } else {
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_MANIFEST_IGNORED priority=" +
                        candidatePriority + " selectedPriority=" + allohaCapturedPriority);
                }
            }

            allohaResourceHeaders.put(path, transport);
            if (mediaResource &&
                    allohaHeaderValue(transport, "Authorizations") != null &&
                    allohaHeaderValue(transport, "Accepts-Controls") != null) {
                allohaMediaHeaderTemplate = new HashMap<>(transport);
                allohaMediaHeaderHost = uri.getHost() == null ? "" : uri.getHost();
            }
        }
        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_RESOURCE_CAPTURED file=" +
            path.substring(path.lastIndexOf('/') + 1) +
            " media=" + mediaResource +
            " acceptsControls=" + (allohaHeaderValue(transport, "Accepts-Controls") != null) +
            " authorizations=" + (allohaHeaderValue(transport, "Authorizations") != null));
    }

'''
s = once(s, "    private void captureMediaRequest(WebResourceRequest request) {",
    helpers + "    private void captureMediaRequest(WebResourceRequest request) {",
    "Alloha resource helpers")

s = once(s,
    """        try {
            String cookie = android.webkit.CookieManager.getInstance().getCookie(url);""",
    """        captureNativeAllohaResource(requestUri, url, headers);
        try {
            String cookie = android.webkit.CookieManager.getInstance().getCookie(url);""",
    "capture Alloha per-resource request headers")

s = once(s,
    """        int priority = playlist ? 3 : 1;
        synchronized (mediaCaptureLock) {""",
    """        int priority = playlist ? 3 : 1;
        if (isNativeAllohaSelected(nativeSelectedProvider) && isNativeAllohaHost(requestHost)) {
            String path = requestUri.getPath() == null ? "" : requestUri.getPath().toLowerCase(Locale.ROOT);
            if (path.endsWith(".m3u8"))
                priority = path.endsWith("/master.m3u8") || path.equals("master.m3u8") ? 4 : 3;
        }
        synchronized (mediaCaptureLock) {""",
    "Alloha manifest priority")

s = once(s,
    """            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            capturedMediaPageUrl = cachedWebViewUrl;
            mediaCaptureGeneration++;""",
    """            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            allohaCapturedUrl = null;
            allohaCapturedAt = 0L;
            allohaCapturedPriority = 0;
            allohaResourceHeaders.clear();
            allohaMediaHeaderTemplate.clear();
            allohaMediaHeaderHost = "";
            capturedMediaPageUrl = cachedWebViewUrl;
            mediaCaptureGeneration++;""",
    "clear Alloha state on explicit source/episode change")

s = once(s,
    """            if (capturedOkVideoUrl != null && capturedOkAudioUrl != null) {
                url = capturedOkVideoUrl; audioUrl = capturedOkAudioUrl;
            } else { url = capturedMediaUrl; audioUrl = null; }
            referer = capturedMediaReferer;
            userAgent = capturedMediaUserAgent;
            headers = new HashMap<>(capturedMediaHeaders);""",
    """            boolean freshAllohaManifest = isNativeAllohaSelected(nativeSelectedProvider) &&
                allohaCapturedUrl != null && allohaCapturedAt > 0L &&
                now >= allohaCapturedAt && now - allohaCapturedAt <= 90000L;
            if (freshAllohaManifest) {
                url = allohaCapturedUrl;
                audioUrl = null;
            } else if (capturedOkVideoUrl != null && capturedOkAudioUrl != null) {
                url = capturedOkVideoUrl; audioUrl = capturedOkAudioUrl;
            } else { url = capturedMediaUrl; audioUrl = null; }
            referer = capturedMediaReferer;
            userAgent = capturedMediaUserAgent;
            headers = new HashMap<>(capturedMediaHeaders);
            allohaResources = new HashMap<>();
            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                allohaResources.put(entry.getKey(), new HashMap<>(entry.getValue()));
            allohaTemplate = new HashMap<>(allohaMediaHeaderTemplate);
            allohaTemplateHost = allohaMediaHeaderHost;""",
    "snapshot Alloha resources at handoff")

s = once(s,
    "        final HashMap<String, String> headers;\n        synchronized (mediaCaptureLock) {",
    "        final HashMap<String, String> headers;\n        final HashMap<String, HashMap<String, String>> allohaResources;\n        final HashMap<String, String> allohaTemplate;\n        final String allohaTemplateHost;\n        synchronized (mediaCaptureLock) {",
    "Alloha handoff snapshot declarations")

s = once(s,
    "                intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);",
    """                intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
                intent.putExtra(NativePlayerActivity.EXTRA_RESOURCE_HEADERS, allohaResources);
                intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_TEMPLATE, allohaTemplate);
                intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_HOST, allohaTemplateHost);""",
    "pass Alloha resource headers to Media3")

main.write_text(s, encoding="utf-8")

p = once(p,
    '    public static final String EXTRA_HEADERS = "media_headers";',
    '    public static final String EXTRA_HEADERS = "media_headers";\n'
    '    public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";\n'
    '    public static final String EXTRA_MEDIA_HEADER_TEMPLATE = "media_header_template";\n'
    '    public static final String EXTRA_MEDIA_HEADER_HOST = "media_header_host";',
    "Alloha Media3 intent keys")
p = once(p,
    """        String playbackUrl = createPlaybackUrl(url, headers, false);
        MediaItem.Builder item = new MediaItem.Builder().setUri(Uri.parse(playbackUrl));
        String lower = url.toLowerCase(Locale.ROOT);""",
    """        String lower = url.toLowerCase(Locale.ROOT);
        boolean allohaAdaptiveSwitch = (isAllohaPlayback(url, headers) ||
            isNativeAllohaMediaHost(Uri.parse(url).getHost())) &&
            (lower.contains(".m3u8") || lower.contains(".mpd"));
        String playbackUrl = createPlaybackUrl(url, headers, allohaAdaptiveSwitch);
        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_SWITCH_ROUTE=" +
            (allohaAdaptiveSwitch ? "BUILD434_LOCAL_PROXY" : "STANDARD"));
        MediaItem.Builder item = new MediaItem.Builder().setUri(Uri.parse(playbackUrl));""",
    "restore Build434 proxy route on Alloha episode switch")

p = once(p,
    "import androidx.media3.datasource.DefaultHttpDataSource;",
    "import androidx.media3.datasource.DefaultHttpDataSource;\n"
    "import androidx.media3.datasource.DataSpec;\n"
    "import androidx.media3.datasource.ResolvingDataSource;",
    "ResolvingDataSource imports")
p = once(p,
    "    private HashMap<String, String> currentHeaders = new HashMap<>();",
    """    private HashMap<String, String> currentHeaders = new HashMap<>();
    private final HashMap<String, HashMap<String, String>> currentResourceHeaders = new HashMap<>();
    private final HashMap<String, String> mediaHeaderTemplate = new HashMap<>();
    private String mediaHeaderHost = "";""",
    "Alloha Media3 header state")

p = once(p,
    """        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);""",
    """        } catch (Exception ignored) { }
        try {
            Object suppliedResources = getIntent().getSerializableExtra(EXTRA_RESOURCE_HEADERS);
            if (suppliedResources instanceof Map) {
                Map<?, ?> map = (Map<?, ?>) suppliedResources;
                for (Map.Entry<?, ?> entry : map.entrySet()) {
                    if (!(entry.getKey() instanceof String) || !(entry.getValue() instanceof Map)) continue;
                    HashMap<String, String> item = new HashMap<>();
                    Map<?, ?> values = (Map<?, ?>) entry.getValue();
                    for (Map.Entry<?, ?> header : values.entrySet()) {
                        if (header.getKey() instanceof String && header.getValue() instanceof String)
                            item.put((String) header.getKey(), (String) header.getValue());
                    }
                    currentResourceHeaders.put((String) entry.getKey(), item);
                }
            }
            Object suppliedTemplate = getIntent().getSerializableExtra(EXTRA_MEDIA_HEADER_TEMPLATE);
            if (suppliedTemplate instanceof Map) {
                Map<?, ?> values = (Map<?, ?>) suppliedTemplate;
                for (Map.Entry<?, ?> entry : values.entrySet()) {
                    if (entry.getKey() instanceof String && entry.getValue() instanceof String)
                        mediaHeaderTemplate.put((String) entry.getKey(), (String) entry.getValue());
                }
            }
            String suppliedHost = getIntent().getStringExtra(EXTRA_MEDIA_HEADER_HOST);
            if (suppliedHost != null) mediaHeaderHost = suppliedHost;
        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);""",
    "read Alloha resource header extras")

factoryOld = """        currentHeaders.putAll(headers);
        currentHeaders.put("User-Agent", effectiveUa);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(effectiveUa)
            .setAllowCrossProtocolRedirects(!renPublicMp4)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(
            new DefaultDataSource.Factory(this, httpFactory));"""
factoryNew = """        boolean allohaPlayback = isAllohaPlayback(rawUrl, headers);
        currentHeaders.putAll(headers);
        currentHeaders.put("User-Agent", effectiveUa);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(effectiveUa)
            .setAllowCrossProtocolRedirects(!renPublicMp4)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultDataSource.Factory upstreamFactory = new DefaultDataSource.Factory(this, httpFactory);
        ResolvingDataSource.Factory resolvingFactory = new ResolvingDataSource.Factory(
            upstreamFactory, dataSpec -> {
                // Alloha is transported by the Build434 loopback proxy. Its child requests
                // receive host/path-scoped WebView cookies in LocalStreamProxy.
                if (allohaPlayback) return dataSpec;
                String path = dataSpec.uri.getPath();
                HashMap<String, String> exact = currentResourceHeaders.get(path);
                String host = dataSpec.uri.getHost();
                String lowerPath = path == null ? "" : path.toLowerCase(Locale.ROOT);
                boolean knownAllohaHost = isNativeAllohaMediaHost(host);
                boolean mediaResource = lowerPath.endsWith(".m4s") || lowerPath.endsWith(".mp4");
                boolean sameCapturedHost = mediaHeaderHost != null && !mediaHeaderHost.isEmpty() &&
                    host != null && mediaHeaderHost.equalsIgnoreCase(host);
                boolean templateFallback = allohaPlayback && mediaResource && knownAllohaHost &&
                    sameCapturedHost &&
                    hasAllohaHeader(mediaHeaderTemplate, "Accepts-Controls") &&
                    hasAllohaHeader(mediaHeaderTemplate, "Authorizations") &&
                    (!hasAllohaHeader(exact, "Accepts-Controls") ||
                     !hasAllohaHeader(exact, "Authorizations"));
                if (templateFallback) {
                    HashMap<String, String> combined = new HashMap<>(mediaHeaderTemplate);
                    if (exact != null) combined.putAll(exact);
                    exact = combined;
                }
                if (!allohaPlayback || exact == null || exact.isEmpty()) return dataSpec;
                HashMap<String, String> merged = new HashMap<>();
                if (dataSpec.httpRequestHeaders != null) merged.putAll(dataSpec.httpRequestHeaders);
                merged.putAll(exact);
                android.util.Log.i("RuFilmTV-Media3HTTP",
                    (templateFallback ? "ALLOHA_RESOURCE_HEADERS_TEMPLATE" : "ALLOHA_RESOURCE_HEADERS_MATCH") +
                    " file=" + safeAllohaMediaFile(dataSpec.uri) +
                    " acceptsControls=" + hasAllohaHeader(exact, "Accepts-Controls") +
                    " authorizations=" + hasAllohaHeader(exact, "Authorizations"));
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();
            });
        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(
            allohaPlayback ? upstreamFactory : resolvingFactory);"""
p = once(p, factoryOld, factoryNew, "Media3 resolving data source")

p = once(p,
    "            String playbackUrl = (renPublicMp4) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);",
    """            // Build434's verified Alloha path sends HLS/DASH through LocalStreamProxy.
            // VK's own DASH path and public REN MP4 remain unchanged.
            boolean useLocalProxy = adaptiveManifest && !vkManifest;
            String playbackUrl = renPublicMp4 ? rawUrl :
                createPlaybackUrl(rawUrl, headers, useLocalProxy);
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_ROUTE=" +
                (allohaPlayback ? (useLocalProxy ? "BUILD434_LOCAL_PROXY" : "DIRECT_NON_ADAPTIVE") :
                    (useLocalProxy ? "STANDARD_LOCAL_PROXY" : "STANDARD_DIRECT")));""",
    "restore Build434 Alloha LocalStreamProxy route")

extraHelpers = r'''
    private static boolean isNativeAllohaMediaHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("userplay.live") || h.endsWith(".userplay.live") ||
            h.equals("stravers.live") || h.endsWith(".stravers.live");
    }

    private static boolean hasAllohaHeader(Map<String, String> headers, String wanted) {
        if (headers == null) return false;
        for (String key : headers.keySet())
            if (key != null && wanted.equalsIgnoreCase(key)) return true;
        return false;
    }

    private static void removeAllohaHeaderIgnoreCase(Map<String, String> headers, String wanted) {
        if (headers == null) return;
        java.util.Iterator<String> it = headers.keySet().iterator();
        while (it.hasNext()) {
            String key = it.next();
            if (key != null && wanted.equalsIgnoreCase(key)) it.remove();
        }
    }

    private static String safeAllohaMediaFile(Uri uri) {
        if (uri == null || uri.getPath() == null) return "unknown";
        String path = uri.getPath();
        return path.substring(path.lastIndexOf('/') + 1);
    }

'''
p = once(p, "    private boolean hasVideoTracks() {",
    extraHelpers + "    private boolean hasVideoTracks() {",
    "Alloha Media3 helpers")

player.write_text(p, encoding="utf-8")
print("Build371 Alloha: restored Build434 LocalStreamProxy transport for HLS/DASH; VK DASH and REN MP4 routes preserved.")
