#!/usr/bin/env python3
"""Build379: retain the authenticated repeat master request and robustly resolve its headers in Media3."""
from pathlib import Path

base = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app")
main = base / "MainActivity.java"
s = main.read_text(encoding="utf-8")

def once(src, old, new, label):
    n = src.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    return src.replace(old, new, 1)

# WebView commonly requests the same master.m3u8 twice: the first request can be
# unauthenticated, while the subsequent request carries Alloha's custom headers.
# Refresh the selected manifest snapshot even when its URL has not changed.
anchor = '        android.util.Log.i("RuFilmTV-Alloha", "HLS manifest "'
refresh = """        synchronized (allohaCaptureLock) {
            if (raw.equals(allohaCapturedUrl) &&
                headerValue(transportHeaders, "Accepts-Controls") != null &&
                headerValue(transportHeaders, "Authorizations") != null) {
                allohaCapturedHeaders = new HashMap<>(headers);
                allohaCapturedReferer = referer;
                allohaCapturedUserAgent = ua;
                allohaCapturedMime = androidx.media3.common.MimeTypes.APPLICATION_M3U8;
            }
        }
"""
s = once(s, anchor, refresh + anchor, "refresh authenticated repeat master request")

# Emit only safe counts/names; never print signed URLs or header values.
snapshot_anchor = """            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                resourceHeaders.put(entry.getKey(), new HashMap<>(entry.getValue()));
            mediaHeaderTemplate = new HashMap<>(allohaMediaHeaderTemplate);
            mediaHeaderHost = allohaMediaHeaderHost;
        }"""
snapshot_new = """            for (Map.Entry<String, HashMap<String, String>> entry : allohaResourceHeaders.entrySet())
                resourceHeaders.put(entry.getKey(), new HashMap<>(entry.getValue()));
            int authenticatedResourceCount = 0;
            for (HashMap<String, String> item : resourceHeaders.values()) {
                if (headerValue(item, "Accepts-Controls") != null &&
                    headerValue(item, "Authorizations") != null) authenticatedResourceCount++;
            }
            android.util.Log.i("RuFilmTV-Alloha", "HLS handoff resourceCount=" +
                resourceHeaders.size() + " authenticatedResourceCount=" + authenticatedResourceCount);
            mediaHeaderTemplate = new HashMap<>(allohaMediaHeaderTemplate);
            mediaHeaderHost = allohaMediaHeaderHost;
        }"""
s = once(s, snapshot_anchor, snapshot_new, "diagnose resource header handoff")
main.write_text(s, encoding="utf-8")

player = base / "NativePlayerActivity.java"
p = player.read_text(encoding="utf-8")

# Keep the per-resource map read from the intent, and add a manifest-only fallback
# from the refreshed selected master headers for path-normalization/lookup misses.
if 'public static final String EXTRA_RESOURCE_HEADERS = "media_resource_headers";' not in p:
    raise SystemExit("Build379 requires Build417 EXTRA_RESOURCE_HEADERS")
if "currentResourceHeaders" not in p:
    raise SystemExit("Build379 requires Build417 currentResourceHeaders")

fallback_anchor = """        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);"""
fallback_block = """        final HashMap<String, String> allohaPlaylistFallbackHeaders = new HashMap<>();
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            String key = entry.getKey();
            if (key != null && (key.equalsIgnoreCase("Accepts-Controls") ||
                key.equalsIgnoreCase("Authorizations"))) {
                allohaPlaylistFallbackHeaders.put(key, entry.getValue());
            }
        }
        android.util.Log.i("RuFilmTV-Media3HTTP", "RESOURCE_HEADERS_RECEIVED count=" +
            currentResourceHeaders.size() + " masterFallback=" +
            (allohaPlaylistFallbackHeaders.containsKey("Accepts-Controls") &&
             allohaPlaylistFallbackHeaders.containsKey("Authorizations")));
"""
p = once(p, fallback_anchor, fallback_block + fallback_anchor, "capture master fallback headers")

old_resolver = """                String path = dataSpec.uri.getPath();
                HashMap<String, String> exact = currentResourceHeaders.get(path);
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
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();"""
new_resolver = """                String path = dataSpec.uri.getPath();
                HashMap<String, String> exact = currentResourceHeaders.get(path);
                boolean normalizedMatch = false;
                if ((exact == null || exact.isEmpty()) && path != null) {
                    String decodedPath = Uri.decode(path);
                    for (Map.Entry<String, HashMap<String, String>> entry : currentResourceHeaders.entrySet()) {
                        String capturedPath = entry.getKey();
                        if (capturedPath != null && Uri.decode(capturedPath).equals(decodedPath)) {
                            exact = entry.getValue();
                            normalizedMatch = true;
                            break;
                        }
                    }
                }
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
                boolean masterFallback = false;
                String lowerPath = path == null ? "" : path.toLowerCase(Locale.ROOT);
                if ((exact == null || exact.isEmpty()) && lowerPath.endsWith(".m3u8") &&
                    allohaPlaylistFallbackHeaders.containsKey("Accepts-Controls") &&
                    allohaPlaylistFallbackHeaders.containsKey("Authorizations")) {
                    exact = allohaPlaylistFallbackHeaders;
                    masterFallback = true;
                }
                if (exact == null || exact.isEmpty()) {
                    android.util.Log.w("RuFilmTV-Media3HTTP", "RESOURCE_HEADERS_MISS file=" +
                        safeMediaFile(dataSpec.uri) + " captured=" + currentResourceHeaders.size());
                    return dataSpec;
                }
                HashMap<String, String> merged = new HashMap<>();
                if (dataSpec.httpRequestHeaders != null) merged.putAll(dataSpec.httpRequestHeaders);
                merged.putAll(exact);
                android.util.Log.i("RuFilmTV-Media3HTTP",
                    (masterFallback ? "RESOURCE_HEADERS_MASTER_FALLBACK" :
                     templateFallback ? "RESOURCE_HEADERS_TEMPLATE" :
                     normalizedMatch ? "RESOURCE_HEADERS_NORMALIZED_MATCH" : "RESOURCE_HEADERS_MATCH") +
                    " file=" + safeMediaFile(dataSpec.uri) + " acceptsControls=" +
                    hasHeader(exact, "Accepts-Controls") + " authorizations=" +
                    hasHeader(exact, "Authorizations"));
                return dataSpec.buildUpon().setHttpRequestHeaders(merged).build();"""

p = once(p, old_resolver, new_resolver, "robust resource header resolution")

# Mirror the first Media3 HTTP response failure into the app's exportable local
# diagnostics journal. The URL and response-header values are already reduced
# to a safe host/format and a small allowlist by NativePlayerActivity.
http_log = '''                        android.util.Log.e("RuFilmTV-DIAG", "Media3 HTTP " + http.responseCode +
                            " url=" + diagnosticUrl(http.dataSpec.uri.toString()) +
                            " responseHeaders=" + safeResponseHeaders(http.headerFields));'''
http_log_with_journal = http_log + '''
                        RuFilmDiagnostics.mediaHttpError(NativePlayerActivity.this, http.responseCode,
                            diagnosticUrl(http.dataSpec.uri.toString()),
                            safeResponseHeaders(http.headerFields));'''
p = once(p, http_log, http_log_with_journal, "export Media3 HTTP failures to local diagnostics")
player.write_text(p, encoding="utf-8")

# Add a bounded, opt-in journal record for the same HTTP failure. No signed URL,
# cookies, authorization values, query strings or response bodies are persisted.
diagnostics = base / "RuFilmDiagnostics.java"
d = diagnostics.read_text(encoding="utf-8")
method_anchor = "    public static void activityOpened(Context c){record(c,\"PLAYER_ACTIVITY_OPEN\",\"\");}"
method = """    static void mediaHttpError(Context c,int status,String target,String responseHeaders){
        if(!isRecording(c))return;
        record(c,"MEDIA3_HTTP_ERROR","status="+status+" target="+safe(target,100)+
            " response="+safe(responseHeaders,180));
    }
"""
if d.count(method_anchor) != 1:
    raise SystemExit("Media3 HTTP journal method anchor missing or ambiguous")
d = d.replace(method_anchor, method + method_anchor, 1)
diagnostics.write_text(d, encoding="utf-8")
print("Build434 Native: authenticated Alloha master/resource resolution retained; Media3 HTTP status now appears in the exportable local diagnostics journal.")
print("Build379: authenticated repeated master request refreshes the selected manifest; Media3 logs safe handoff counts and resolves normalized resource paths with a master-playlist-only fallback.")
