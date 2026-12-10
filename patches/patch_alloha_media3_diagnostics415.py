#!/usr/bin/env python3
"""Build415: preserve the Alloha master playlist and log safe Media3 HTTP failures."""
from pathlib import Path

main = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = main.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    s = s.replace(old, new, 1)

once("    private long allohaCapturedAtElapsed = 0L;",
     "    private long allohaCapturedAtElapsed = 0L;\n    private int allohaCapturedPriority = 0;",
     "capture priority field")
once("                    allohaCapturedAtElapsed = 0L;",
     "                    allohaCapturedAtElapsed = 0L;\n                    allohaCapturedPriority = 0;",
     "capture priority reset")
old = """        synchronized (allohaCaptureLock) {
            // Prefer a fresh master manifest. Do not replace it with later segment requests.
            allohaCapturedUrl = raw;
            allohaCapturedReferer = referer;
            allohaCapturedUserAgent = ua;
            allohaCapturedMime = androidx.media3.common.MimeTypes.APPLICATION_M3U8;
            allohaCapturedHeaders = headers;
            allohaCapturedAtElapsed = android.os.SystemClock.elapsedRealtime();
        }
        android.util.Log.i("RuFilmTV-Alloha", "HLS manifest captured host=" + h +
            " refererHost=" + safeHost(referer) + " cookie=" +
            (cookie != null && !cookie.isEmpty()));"""
new = """        int candidatePriority = p.endsWith("/master.m3u8") || p.equals("master.m3u8") ? 2 : 1;
        boolean accepted = false;
        synchronized (allohaCaptureLock) {
            // Keep the master playlist when child quality playlists arrive later.
            // If WebView exposes only a variant, keep the first one as a fallback.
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
            (cookie != null && !cookie.isEmpty()));"""
once(old, new, "master playlist selection")
main.write_text(s, encoding="utf-8")

player = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/NativePlayerActivity.java")
p = player.read_text(encoding="utf-8")
def p_once(old, new, label):
    global p
    n = p.count(old)
    if n != 1:
        raise SystemExit(f"{label}: expected one anchor, found {n}")
    p = p.replace(old, new, 1)

p_once("import androidx.media3.exoplayer.ExoPlayer;",
       "import androidx.media3.exoplayer.ExoPlayer;\nimport androidx.media3.exoplayer.analytics.AnalyticsListener;\nimport androidx.media3.exoplayer.source.LoadEventInfo;\nimport androidx.media3.exoplayer.source.MediaLoadData;\nimport androidx.media3.datasource.HttpDataSource;\nimport java.io.IOException;",
       "Media3 diagnostic imports")
p_once("""        player = new ExoPlayer.Builder(this, renderersFactory)
            .setMediaSourceFactory(mediaSourceFactory)
            .setTrackSelector(trackSelector)
            .build();""",
"""        player = new ExoPlayer.Builder(this, renderersFactory)
            .setMediaSourceFactory(mediaSourceFactory)
            .setTrackSelector(trackSelector)
            .build();
        installSafeHttpDiagnostics();""",
       "Media3 diagnostics installation")
# Add methods before the first UI helper method.
anchor = "    private void updateVolumeControls() {"
methods = r'''
    private static String safeMediaUrl(Uri uri) {
        if (uri == null) return "unknown";
        String host = uri.getHost();
        String path = uri.getPath();
        return (host == null ? "unknown" : host) + (path == null ? "" : path);
    }

    private void installSafeHttpDiagnostics() {
        player.addAnalyticsListener(new AnalyticsListener() {
            @Override public void onLoadError(EventTime eventTime, LoadEventInfo loadEventInfo,
                    MediaLoadData mediaLoadData, IOException error, boolean wasCanceled) {
                int responseCode = -1;
                Throwable cause = error;
                while (cause != null) {
                    if (cause instanceof HttpDataSource.InvalidResponseCodeException) {
                        responseCode = ((HttpDataSource.InvalidResponseCodeException) cause).responseCode;
                        break;
                    }
                    cause = cause.getCause();
                }
                Uri uri = loadEventInfo == null ? null : loadEventInfo.uri;
                int dataType = mediaLoadData == null ? -1 : mediaLoadData.dataType;
                android.util.Log.e("RuFilmTV-Media3HTTP",
                    "LOAD_ERROR http=" + responseCode + " type=" + dataType +
                    " canceled=" + wasCanceled + " uri=" + safeMediaUrl(uri) +
                    " error=" + error.getClass().getSimpleName());
            }
        });
    }

'''
p_once(anchor, methods + anchor, "safe Media3 HTTP diagnostics methods")
player.write_text(p, encoding="utf-8")
print("Build415 master-playlist priority and query-free Media3 HTTP error diagnostics applied.")
