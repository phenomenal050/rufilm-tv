#!/usr/bin/env python3
"""Build418: use the observed Alloha media-request headers as a scoped fallback for unseen HLS segments."""
from pathlib import Path

base = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app")
main = base / "MainActivity.java"
s = main.read_text(encoding="utf-8")

def once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    return src.replace(old, new, 1)

# Keep a rolling template only from actual media-resource requests, never from playlists.
s = once(s,
    "    private final HashMap<String, HashMap<String, String>> allohaResourceHeaders = new HashMap<>();",
    "    private final HashMap<String, HashMap<String, String>> allohaResourceHeaders = new HashMap<>();\n"
    "    private HashMap<String, String> allohaMediaHeaderTemplate = new HashMap<>();\n"
    "    private String allohaMediaHeaderHost = \"\";",
    "media header template state")
s = once(s,
    "                    allohaResourceHeaders.clear();",
    "                    allohaResourceHeaders.clear();\n"
    "                    allohaMediaHeaderTemplate.clear();\n"
    "                    allohaMediaHeaderHost = \"\";",
    "clear media header template on navigation")
s = once(s,
    """            allohaResourceHeaders.put(uri.getPath(), transportHeaders);
        }
        android.util.Log.i("RuFilmTV-Alloha", "HLS resource captured file=" +""",
    """            allohaResourceHeaders.put(uri.getPath(), transportHeaders);
            if (isMediaResource &&
                headerValue(transportHeaders, "Authorizations") != null &&
                headerValue(transportHeaders, "Accepts-Controls") != null) {
                allohaMediaHeaderTemplate = new HashMap<>(transportHeaders);
                allohaMediaHeaderHost = uri.getHost() == null ? "" : uri.getHost();
            }
        }
        android.util.Log.i("RuFilmTV-Alloha", "HLS resource captured file=" +""",
    "capture rolling media-resource header template")
s = once(s,
    """        final HashMap<String, HashMap<String, String>> resourceHeaders;
        synchronized (allohaCaptureLock) {""",
    """        final HashMap<String, HashMap<String, String>> resourceHeaders;
        final HashMap<String, String> mediaHeaderTemplate;
        final String mediaHeaderHost;
        synchronized (allohaCaptureLock) {""",
    "template snapshot variables")
s = once(s,
    """            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                resourceHeaders.put(entry.getKey(), new HashMap<>(entry.getValue()));
        }""",
    """            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                resourceHeaders.put(entry.getKey(), new HashMap<>(entry.getValue()));
            mediaHeaderTemplate = new HashMap<>(allohaMediaHeaderTemplate);
            mediaHeaderHost = allohaMediaHeaderHost;
        }""",
    "snapshot media header template")
s = once(s,
    """            intent.putExtra(NativePlayerActivity.EXTRA_RESOURCE_HEADERS, resourceHeaders);
            startActivity(intent);""",
    """            intent.putExtra(NativePlayerActivity.EXTRA_RESOURCE_HEADERS, resourceHeaders);
            intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_TEMPLATE, mediaHeaderTemplate);
            intent.putExtra(NativePlayerActivity.EXTRA_MEDIA_HEADER_HOST, mediaHeaderHost);
            startActivity(intent);""",
    "pass media header template to native player")
main.write_text(s, encoding="utf-8")

player = base / "NativePlayerActivity.java"
p = player.read_text(encoding="utf-8")
p = once(p,
    '    public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";',
    '    public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";\n'
    '    public static final String EXTRA_MEDIA_HEADER_TEMPLATE = "media_header_template";\n'
    '    public static final String EXTRA_MEDIA_HEADER_HOST = "media_header_host";',
    "template intent keys")
p = once(p,
    "    private final HashMap<String, HashMap<String, String>> currentResourceHeaders = new HashMap<>();",
    "    private final HashMap<String, HashMap<String, String>> currentResourceHeaders = new HashMap<>();\n"
    "    private final HashMap<String, String> mediaHeaderTemplate = new HashMap<>();\n"
    "    private String mediaHeaderHost = \"\";",
    "template player state")
p = once(p,
    """        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);""",
    """        } catch (Exception ignored) { }
        try {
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
    "read media header template")
p = once(p,
    """                HashMap<String, String> exact = currentResourceHeaders.get(path);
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
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();""",
    """                HashMap<String, String> exact = currentResourceHeaders.get(path);
                String host = dataSpec.uri.getHost();
                boolean knownAllohaHost = host != null &&
                    (host.equals("userplay.live") || host.endsWith(".userplay.live") ||
                     host.equals("stravers.live") || host.endsWith(".stravers.live"));
                boolean isMediaResource = path != null &&
                    (path.endsWith(".m4s") || path.endsWith(".mp4"));
                boolean sameCapturedHost = mediaHeaderHost.isEmpty() ||
                    (host != null && mediaHeaderHost.equalsIgnoreCase(host));
                boolean templateFallback = isMediaResource && knownAllohaHost &&
                    sameCapturedHost &&
                    hasHeader(mediaHeaderTemplate, "Accepts-Controls") &&
                    hasHeader(mediaHeaderTemplate, "Authorizations") &&
                    (!hasHeader(exact, "Accepts-Controls") ||
                     !hasHeader(exact, "Authorizations"));
                if (templateFallback) {
                    HashMap<String, String> combined = new HashMap<>(mediaHeaderTemplate);
                    if (exact != null) combined.putAll(exact);
                    exact = combined;
                }
                if (exact == null || exact.isEmpty()) {
                    android.util.Log.w("RuFilmTV-Media3HTTP", "RESOURCE_HEADERS_MISS file=" +
                        safeMediaFile(dataSpec.uri));
                    return dataSpec;
                }
                HashMap<String, String> merged = new HashMap<>();
                if (dataSpec.httpRequestHeaders != null) merged.putAll(dataSpec.httpRequestHeaders);
                merged.putAll(exact);
                android.util.Log.i("RuFilmTV-Media3HTTP",
                    (templateFallback ? "RESOURCE_HEADERS_TEMPLATE" : "RESOURCE_HEADERS_MATCH") +
                    " file=" + safeMediaFile(dataSpec.uri) + " acceptsControls=" +
                    hasHeader(exact, "Accepts-Controls") + " authorizations=" +
                    hasHeader(exact, "Authorizations"));
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();""",
    "use scoped media header template for uncaptured segments")
player.write_text(p, encoding="utf-8")
print("Build418 patch: exact per-resource headers remain preferred; only missing custom headers on .m4s/.mp4 may inherit the last observed media-resource template, scoped to the same Alloha host.")
