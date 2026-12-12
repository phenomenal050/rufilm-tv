#!/usr/bin/env python3
"""Build435: reduce VK selected-frame bridge churn and make same-episode audio fallback CDN-safe."""
from pathlib import Path

MAIN = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
PLAYER = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/NativePlayerActivity.java")

def replace_once(text, old, new, label):
    count = text.count(old)
    if count != 1:
        raise SystemExit(f"Build435 {label}: expected one anchor, found {count}")
    return text.replace(old, new, 1)

# VK WebView: a normal click must not re-select the iframe, clear captured
# media, or rescan the entire PerformanceResourceTiming buffer. Only the first
# selection and a new explicit handoff token reset the capture window.
s = MAIN.read_text(encoding="utf-8")
s = replace_once(
    s,
    "var selected=false,selectedAt=0,lastSent={},sentCount=0,activeHandoffToken=0;",
    "var selected=false,selectedAt=0,lastSent={},sentCount=0,activeHandoffToken=0,bufferedScanned=false;",
    "VK capture state",
)
old_mark = (
    "function mark(token){selected=true;selectedAt=Date.now();activeHandoffToken=Number(token)||0;"
    "if(activeHandoffToken){lastSent={};sentCount=0;}send({kind:'selected',frameUrl:String(location.href||''),"
    "handoffToken:activeHandoffToken});\\n"
    "try{performance.getEntriesByType('resource').slice(-120).forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}"
)
new_mark = (
    "function mark(token){var nextToken=Number(token)||0,firstSelection=!selected,"
    "newHandoff=nextToken>0&&nextToken!==activeHandoffToken;"
    "if(firstSelection||newHandoff){selected=true;selectedAt=Date.now();"
    "if(newHandoff){activeHandoffToken=nextToken;lastSent={};sentCount=0;bufferedScanned=false;}"
    "send({kind:'selected',frameUrl:String(location.href||''),handoffToken:activeHandoffToken});}"
    "else{selectedAt=Date.now();}"
    "if(!bufferedScanned){bufferedScanned=true;"
    "try{performance.getEntriesByType('resource').slice(-48).forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}}"
)
s = replace_once(s, old_mark, new_mark, "VK mark/rescan")
s = replace_once(s, "if(sentCount>=80)return;", "if(sentCount>=48)return;", "VK bridge message cap")
s = replace_once(
    s,
    "l.getEntries().slice(-40).forEach(function(e){candidate(e.name,'resource');});",
    "l.getEntries().slice(-24).forEach(function(e){candidate(e.name,'resource');});",
    "VK observer batch",
)
MAIN.write_text(s, encoding="utf-8")

# Media3: accept separate VK CDN hosts only when the signed media ID and
# track roles still prove that both audio candidates belong to this video.
s = PLAYER.read_text(encoding="utf-8")
old_method = '''    private static boolean sameVkEpisodeAlternate(String video, String primary, String alternate) {
        if (video == null || primary == null || alternate == null || alternate.equals(primary)) return false;
        try {
            Uri v = Uri.parse(video), a = Uri.parse(primary), b = Uri.parse(alternate);
            String id = v.getQueryParameter("id");
            String host = v.getHost();
            return id != null && !id.isEmpty() && id.equals(a.getQueryParameter("id"))
                && id.equals(b.getQueryParameter("id")) && host != null
                && host.equalsIgnoreCase(a.getHost()) && host.equalsIgnoreCase(b.getHost())
                && "https".equalsIgnoreCase(v.getScheme()) && "https".equalsIgnoreCase(a.getScheme())
                && "https".equalsIgnoreCase(b.getScheme())
                && "2".equals(v.getQueryParameter("type")) && "3".equals(a.getQueryParameter("type"))
                && "4".equals(b.getQueryParameter("type"));
        } catch (Exception ignored) {
            return false;
        }
    }'''
new_method = '''    private static boolean isVkCdnHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("vkuser.net") || h.endsWith(".vkuser.net")
            || h.equals("vkuseraudio.net") || h.endsWith(".vkuseraudio.net")
            || h.equals("vk-cdn.net") || h.endsWith(".vk-cdn.net")
            || h.equals("mycdn.me") || h.endsWith(".mycdn.me");
    }

    private static boolean sameVkEpisodeAlternate(String video, String primary, String alternate) {
        if (video == null || primary == null || alternate == null || alternate.equals(primary)) return false;
        try {
            Uri v = Uri.parse(video), a = Uri.parse(primary), b = Uri.parse(alternate);
            String id = v.getQueryParameter("id");
            return id != null && !id.isEmpty() && id.equals(a.getQueryParameter("id"))
                && id.equals(b.getQueryParameter("id"))
                && isVkCdnHost(v.getHost()) && isVkCdnHost(a.getHost()) && isVkCdnHost(b.getHost())
                && "https".equalsIgnoreCase(v.getScheme()) && "https".equalsIgnoreCase(a.getScheme())
                && "https".equalsIgnoreCase(b.getScheme())
                && "2".equals(v.getQueryParameter("type")) && "3".equals(a.getQueryParameter("type"))
                && "4".equals(b.getQueryParameter("type"));
        } catch (Exception ignored) {
            return false;
        }
    }'''
s = replace_once(s, old_method, new_method, "same-episode CDN validation")

# If the primary type-3 audio URL errors before Media3 reaches READY, retry
# once with the already-validated type-4 URL from the same signed video ID.
error_anchor = '''            @Override public void onPlayerError(androidx.media3.common.PlaybackException error) {
                String detail = "Ошибка потока, код: " + error.errorCode;'''
error_replacement = '''            @Override public void onPlayerError(androidx.media3.common.PlaybackException error) {
                if (vkTrackValidation && !startPositionApplied && !vkAlternateAttempted &&
                        sameVkEpisodeAlternate(rawUrl, audioRawUrl, vkAlternateUrl)) {
                    vkAlternateAttempted = true;
                    requestedStartPositionMs = Math.max(requestedStartPositionMs,
                        player == null ? 0L : player.getCurrentPosition());
                    try {
                        player.setPlayWhenReady(false);
                        player.stop();
                        String[] urls = LocalStreamProxy.startPair(rawUrl, vkAlternateUrl, headers);
                        ProgressiveMediaSource.Factory pf = new ProgressiveMediaSource.Factory(
                            new DefaultDataSource.Factory(NativePlayerActivity.this, httpFactory));
                        player.setMediaSource(vkRoleFilteredPair(pf,
                            MediaItem.fromUri(urls[0]), MediaItem.fromUri(urls[1])));
                        android.util.Log.w("RuFilmTV-AudioDiag",
                            "VK primary startup failed; retrying validated same-ID type-4 audio once");
                        player.prepare();
                        return;
                    } catch (Exception retryError) {
                        android.util.Log.w("RuFilmTV-AudioDiag",
                            "VK same-ID alternate startup retry failed: " +
                            retryError.getClass().getSimpleName());
                    }
                }
                String detail = "Ошибка потока, код: " + error.errorCode;'''
s = replace_once(s, error_anchor, error_replacement, "startup error alternate retry")
PLAYER.write_text(s, encoding="utf-8")
print("Build435 VK capture throttling and same-ID cross-CDN audio fallback applied.")
