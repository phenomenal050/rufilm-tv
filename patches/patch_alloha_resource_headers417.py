#!/usr/bin/env python3
"""Build417: preserve Alloha's per-resource custom HTTP headers for Media3."""
from pathlib import Path
import re

base = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app")
main = base / "MainActivity.java"
s = main.read_text(encoding="utf-8")

def once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    return src.replace(old, new, 1)

# Keep request headers separately for every HLS playlist/init/segment URL.
s = once(s,
    "    private HashMap<String, String> allohaCapturedHeaders = new HashMap<>();",
    "    private HashMap<String, String> allohaCapturedHeaders = new HashMap<>();\n"
    "    private final HashMap<String, HashMap<String, String>> allohaResourceHeaders = new HashMap<>();",
    "per-resource header map field")
s = once(s,
    "                    allohaCapturedHeaders.clear();",
    "                    allohaCapturedHeaders.clear();\n                    allohaResourceHeaders.clear();",
    "clear per-resource headers on navigation")
s = once(s,
    """        boolean knownAllohaHost = h.equals("userplay.live") || h.endsWith(".userplay.live") ||
            h.equals("stravers.live") || h.endsWith(".stravers.live");
        if (!knownAllohaHost || !p.endsWith(".m3u8")) return;""",
    """        boolean knownAllohaHost = h.equals("userplay.live") || h.endsWith(".userplay.live") ||
            h.equals("stravers.live") || h.endsWith(".stravers.live");
        boolean isPlaylist = p.endsWith(".m3u8");
        boolean isMediaResource = p.endsWith(".m4s") || p.endsWith(".mp4");
        if (!knownAllohaHost || (!isPlaylist && !isMediaResource)) return;""",
    "observe HLS media resources as well as playlists")

# Keep only headers that can legitimately be replayed by the native HTTP client.
helper = r'''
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

    private static String allohaResourceName(String path) {
        if (path == null || path.isEmpty()) return "unknown";
        int slash = path.lastIndexOf('/');
        return slash >= 0 ? path.substring(slash + 1) : path;
    }

'''
s = once(s,
    "    private static String headerValue(Map<String, String> headers, String wanted) {",
    helper + "    private static String headerValue(Map<String, String> headers, String wanted) {",
    "transport header helpers")

# Capture exact URL-specific request headers before the manifest-only selection logic.
marker = """        int candidatePriority = p.endsWith("/master.m3u8") || p.equals("master.m3u8") ? 2 : 1;"""
insert = """        HashMap<String, String> transportHeaders = allohaTransportHeaders(headers);
        synchronized (allohaCaptureLock) {
            // Alloha assigns different Accepts-Controls values to the master playlist,
            // child playlist, and media resources. Keep the exact values by URL path.
            allohaResourceHeaders.put(uri.getPath(), transportHeaders);
        }
        android.util.Log.i("RuFilmTV-Alloha", "HLS resource captured file=" +
            allohaResourceName(uri.getPath()) + " acceptsControls=" +
            (headerValue(transportHeaders, "Accepts-Controls") != null) +
            " authorizations=" + (headerValue(transportHeaders, "Authorizations") != null));
        if (isMediaResource) return;

""" + marker
s = once(s, marker, insert, "capture per-resource headers before playlist selection")

# Pass the resource-header map to the native player alongside the master request.
s = once(s,
    """        final HashMap<String, String> headers;
        synchronized (allohaCaptureLock) {""",
    """        final HashMap<String, String> headers;
        final HashMap<String, HashMap<String, String>> resourceHeaders;
        synchronized (allohaCaptureLock) {""",
    "resource headers local variable")
s = once(s,
    """            headers = new HashMap<>(allohaCapturedHeaders);
        }""",
    """            headers = new HashMap<>(allohaCapturedHeaders);
            resourceHeaders = new HashMap<>();
            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                resourceHeaders.put(entry.getKey(), new HashMap<>(entry.getValue()));
        }""",
    "snapshot resource headers")
s = once(s,
    """            intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
            startActivity(intent);""",
    """            intent.putExtra(NativePlayerActivity.EXTRA_HEADERS, headers);
            intent.putExtra(NativePlayerActivity.EXTRA_RESOURCE_HEADERS, resourceHeaders);
            startActivity(intent);""",
    "pass resource headers to Media3")
main.write_text(s, encoding="utf-8")

# Apply per-URL request headers in Media3 using a ResolvingDataSource.
player = base / "NativePlayerActivity.java"
p = player.read_text(encoding="utf-8")
p = once(p,
    '    public static final String EXTRA_HEADERS = "media_headers";',
    '    public static final String EXTRA_HEADERS = "media_headers";\n'
    '    public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";',
    "resource headers intent key")
p = once(p,
    "import androidx.media3.datasource.DefaultDataSource;",
    "import androidx.media3.datasource.DefaultDataSource;\n"
    "import androidx.media3.datasource.DataSpec;\n"
    "import androidx.media3.datasource.ResolvingDataSource;",
    "ResolvingDataSource imports")
p = once(p,
    """    private HashMap<String, String> currentHeaders = new HashMap<>();""",
    """    private HashMap<String, String> currentHeaders = new HashMap<>();
    private final HashMap<String, HashMap<String, String>> currentResourceHeaders = new HashMap<>();""",
    "resource header state")
p = once(p,
    """        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);""",
    """        } catch (Exception ignored) { }
        try {
            Object suppliedResources = getIntent().getSerializableExtra(EXTRA_RESOURCE_HEADERS);
            if (suppliedResources instanceof Map) {
                Map<?, ?> map = (Map<?, ?>) suppliedResources;
                for (Map.Entry<?, ?> entry : map.entrySet()) {
                    if (entry.getKey() instanceof String && entry.getValue() instanceof Map) {
                        HashMap<String, String> item = new HashMap<>();
                        Map<?, ?> values = (Map<?, ?>) entry.getValue();
                        for (Map.Entry<?, ?> header : values.entrySet()) {
                            if (header.getKey() instanceof String && header.getValue() instanceof String)
                                item.put((String) header.getKey(), (String) header.getValue());
                        }
                        currentResourceHeaders.put((String) entry.getKey(), item);
                    }
                }
            }
        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);""",
    "read URL-specific headers")
p = once(p,
    """        currentHeaders.putAll(headers);
        currentHeaders.put("User-Agent", effectiveUa);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(effectiveUa)
            .setAllowCrossProtocolRedirects(true)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(
            new DefaultDataSource.Factory(this, httpFactory));""",
    """        // These two Alloha headers are URL-specific. Do not leak the master-playlist
        // values onto variant playlists or media segments.
        removeHeaderIgnoreCase(headers, "Accepts-Controls");
        removeHeaderIgnoreCase(headers, "Authorizations");
        currentHeaders.putAll(headers);
        currentHeaders.put("User-Agent", effectiveUa);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(effectiveUa)
            .setAllowCrossProtocolRedirects(true)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultDataSource.Factory upstreamFactory = new DefaultDataSource.Factory(this, httpFactory);
        ResolvingDataSource.Factory resolvingFactory = new ResolvingDataSource.Factory(
            upstreamFactory, dataSpec -> {
                String path = dataSpec.uri.getPath();
                HashMap<String, String> exact = currentResourceHeaders.get(path);
                if (exact == null || exact.isEmpty()) {
                    android.util.Log.w("RuFilmTV-Media3HTTP", "RESOURCE_HEADERS_MISS file=" +
                        safeMediaFile(dataSpec.uri));
                    return dataSpec;
                }
                HashMap<String, String> merged = new HashMap<>();
                if (dataSpec.httpRequestHeaders != null) merged.putAll(dataSpec.httpRequestHeaders);
                merged.putAll(exact);
                android.util.Log.i("RuFilmTV-Media3HTTP", "RESOURCE_HEADERS_MATCH file=" +
                    safeMediaFile(dataSpec.uri) + " acceptsControls=" +
                    hasHeader(exact, "Accepts-Controls") + " authorizations=" +
                    hasHeader(exact, "Authorizations"));
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();
            });
        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(resolvingFactory);""",
    "apply per-resource headers to Media3 requests")
# Keep diagnostics free of the long signed path token.
p = once(p,
    """    private static String safeMediaUrl(Uri uri) {
        if (uri == null) return "unknown";
        String host = uri.getHost();
        String path = uri.getPath();
        return (host == null ? "unknown" : host) + (path == null ? "" : path);
    }""",
    """    private static String safeMediaFile(Uri uri) {
        if (uri == null) return "unknown";
        String path = uri.getPath();
        if (path == null || path.isEmpty()) return "unknown";
        int slash = path.lastIndexOf('/');
        return path.substring(slash + 1);
    }

    private static String safeMediaUrl(Uri uri) {
        if (uri == null) return "unknown";
        String host = uri.getHost();
        return (host == null ? "unknown" : host) + "/" + safeMediaFile(uri);
    }

    private static boolean hasHeader(Map<String, String> headers, String wanted) {
        if (headers == null) return false;
        for (String key : headers.keySet())
            if (key != null && wanted.equalsIgnoreCase(key)) return true;
        return false;
    }

    private static void removeHeaderIgnoreCase(Map<String, String> headers, String wanted) {
        if (headers == null) return;
        java.util.Iterator<String> it = headers.keySet().iterator();
        while (it.hasNext()) {
            String key = it.next();
            if (key != null && wanted.equalsIgnoreCase(key)) it.remove();
        }
    }""",
    "redact signed URL paths and add header helpers")
player.write_text(p, encoding="utf-8")
print("Build417: captured and replayed Alloha custom headers per exact playlist/init/segment URL; signed paths redacted from logs.")
