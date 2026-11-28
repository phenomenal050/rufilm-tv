#!/usr/bin/env python3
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
        raise SystemExit("Missing patch anchor: " + label)
    s = s.replace(old, new, 1)

once(
    "    private boolean nativePlayerLaunching = false;",
    "    private boolean nativePlayerLaunching = false;\n"
    "    private String activeMxProxyUrl = null;",
    "MX proxy session field"
)

ok_method = r'''    private boolean isOkChunkUrl(String rawUrl) {
        try {
            Uri u = Uri.parse(rawUrl);
            String h = u.getHost();
            String contentType = u.getQueryParameter("ct");
            return h != null && h.toLowerCase(Locale.ROOT).endsWith(".vkuser.net") &&
                    u.getQueryParameter("bytes") != null &&
                    u.getQueryParameter("sig") != null &&
                    u.getQueryParameter("id") != null &&
                    ("11".equals(contentType) || "12".equals(contentType));
        } catch (Exception ignored) { return false; }
    }

    private boolean isOkDashManifestUrl(String rawUrl) {
        try {
            Uri u = Uri.parse(rawUrl);
            String h = u.getHost();
            return h != null && h.toLowerCase(Locale.ROOT).endsWith(".vkuser.net") &&
                    "6".equals(u.getQueryParameter("ct")) &&
                    u.getQueryParameter("sig") != null &&
                    u.getQueryParameter("id") != null &&
                    u.getQueryParameter("bytes") == null;
        } catch (Exception ignored) { return false; }
    }
'''
m = re.search(r'    private boolean isOkChunkUrl\(String rawUrl\) \{.*?\n    \}\n', s, re.S)
if not m:
    raise SystemExit("Missing OK chunk detector")
if "private boolean isOkDashManifestUrl(String rawUrl)" not in s:
    s = s[:m.start()] + ok_method + s[m.end():]

once(
    "        boolean okChunk = isOkChunkUrl(url);\n",
    "        boolean okChunk = isOkChunkUrl(url);\n"
    "        boolean okDashManifest = isOkDashManifestUrl(url);\n",
    "OK DASH manifest detection in WebView requests"
)
once(
    "        if (!(playlist || directVideo || okChunk) || (isAdRequest(url) && !isRuFilmMediaRequest(url))) return;",
    "        if (!(playlist || directVideo || okChunk || okDashManifest) || (isAdRequest(url) && !isRuFilmMediaRequest(url))) return;",
    "include query-only OK DASH manifest in capture"
)

manifest_capture = r'''        if (okDashManifest) {
            Uri u = Uri.parse(url);
            String id = u.getQueryParameter("id");
            long now = System.currentTimeMillis();
            synchronized (mediaCaptureLock) {
                if (capturedOkId == null || !capturedOkId.equals(id)) {
                    capturedOkId = id;
                    capturedOkVideoUrl = null;
                    capturedOkAudioUrl = null;
                }
                capturedMediaUrl = url;
                capturedMediaReferer = (referer == null || referer.isEmpty()) ? BASE + "/" : referer;
                capturedMediaUserAgent = userAgent;
                capturedMediaHeaders = safeHeaders;
                capturedMediaAt = now;
                capturedMediaPriority = 5;
            }
            android.util.Log.i("RuFilmTV", "Captured OK.ru DASH manifest id=" + id);
            maybeOfferMxPlayer(0L);
            return;
        }
'''
once(
    "        if (okChunk) {\n            Uri u=Uri.parse(url);",
    manifest_capture + "        if (okChunk) {\n            Uri u=Uri.parse(url);",
    "capture OK DASH manifest before chunk requests"
)
once(
    '            Uri u=Uri.parse(url); String id=u.getQueryParameter("id"), type=u.getQueryParameter("type");',
    '            Uri u=Uri.parse(url); String id=u.getQueryParameter("id"), ct=u.getQueryParameter("ct");',
    "OK request track classification"
)
once(
    '''                if("2".equals(type)){
                    capturedOkVideoUrl=url;capturedMediaUrl=url;capturedMediaHeaders=safeHeaders;
                    capturedMediaReferer=(referer==null||referer.isEmpty())?BASE+"/":referer;
                    capturedMediaUserAgent=userAgent;
                    android.util.Log.i("RuFilmTV","Captured OK video track id="+id);
                }else if("3".equals(type)||"4".equals(type)){
                    capturedOkAudioUrl=url;
                    android.util.Log.i("RuFilmTV","Captured OK audio track id="+id+" type="+type);
                }''',
    '''                if("11".equals(ct)){
                    capturedOkVideoUrl=url;
                    if (capturedMediaPriority < 5) {
                        capturedMediaUrl=url;capturedMediaHeaders=safeHeaders;
                        capturedMediaReferer=(referer==null||referer.isEmpty())?BASE+"/":referer;
                        capturedMediaUserAgent=userAgent;
                    }
                    android.util.Log.i("RuFilmTV","Captured OK video track id="+id);
                }else if("12".equals(ct)){
                    capturedOkAudioUrl=url;
                    android.util.Log.i("RuFilmTV","Captured OK audio track id="+id);
                }''',
    "OK request track classification by content type"
)
once(
    "                capturedMediaAt=now;capturedMediaPriority=4;",
    "                capturedMediaAt=now;if(capturedMediaPriority<5)capturedMediaPriority=4;",
    "preserve OK DASH manifest priority in WebView capture"
)

once(
    "        boolean okChunk = isOkChunkUrl(rawUrl);\n",
    "        boolean okChunk = isOkChunkUrl(rawUrl);\n"
    "        boolean okDashManifest = isOkDashManifestUrl(rawUrl);\n",
    "OK DASH manifest detection in JS capture"
)
once(
    '''                lower.contains(".m4v") || lower.contains(".webm") || okChunk)) return;''',
    '''                lower.contains(".m4v") || lower.contains(".webm") || okChunk || okDashManifest)) return;''',
    "include query-only OK DASH manifest in JS capture"
)
js_manifest_capture = r'''        if (okDashManifest) {
            Uri u = Uri.parse(rawUrl);
            String id = u.getQueryParameter("id");
            long now = System.currentTimeMillis();
            synchronized (mediaCaptureLock) {
                if (capturedOkId == null || !capturedOkId.equals(id)) {
                    capturedOkId = id;
                    capturedOkVideoUrl = null;
                    capturedOkAudioUrl = null;
                }
                capturedMediaUrl = rawUrl;
                capturedMediaReferer = (referer == null || referer.isEmpty()) ? BASE + "/" : referer;
                capturedMediaUserAgent = userAgent;
                if (capturedMediaPriority < 5) capturedMediaHeaders = headers;
                capturedMediaAt = now;
                capturedMediaPriority = 5;
            }
            android.util.Log.i("RuFilmTV", "Captured JS-discovered OK.ru DASH manifest id=" + id);
            maybeOfferMxPlayer(0L);
            return;
        }
'''
once(
    "        if (okChunk) {\n            Uri u=Uri.parse(rawUrl);",
    js_manifest_capture + "        if (okChunk) {\n            Uri u=Uri.parse(rawUrl);",
    "capture JS-discovered OK DASH manifest"
)
once(
    '            String id=u.getQueryParameter("id"), type=u.getQueryParameter("type");',
    '            String id=u.getQueryParameter("id"), ct=u.getQueryParameter("ct");',
    "OK JS track classification"
)
once(
    '''                if("2".equals(type)) {
                    capturedOkVideoUrl=rawUrl; capturedMediaUrl=rawUrl; capturedMediaHeaders=headers;
                    capturedMediaReferer=(referer==null||referer.isEmpty())?BASE+"/":referer;
                    capturedMediaUserAgent=userAgent;
                    android.util.Log.i("RuFilmTV","Captured JS-discovered OK video track id="+id);
                } else if("3".equals(type)||"4".equals(type)) {
                    capturedOkAudioUrl=rawUrl;
                    android.util.Log.i("RuFilmTV","Captured JS-discovered OK audio track id="+id+" type="+type);
                } else {
                    android.util.Log.w("RuFilmTV","Ignored unsupported JS-discovered OK track type="+type);
                    return;
                }''',
    '''                if("11".equals(ct)) {
                    capturedOkVideoUrl=rawUrl;
                    if (capturedMediaPriority < 5) {
                        capturedMediaUrl=rawUrl; capturedMediaHeaders=headers;
                        capturedMediaReferer=(referer==null||referer.isEmpty())?BASE+"/":referer;
                        capturedMediaUserAgent=userAgent;
                    }
                    android.util.Log.i("RuFilmTV","Captured JS-discovered OK video track id="+id);
                } else if("12".equals(ct)) {
                    capturedOkAudioUrl=rawUrl;
                    android.util.Log.i("RuFilmTV","Captured JS-discovered OK audio track id="+id);
                } else {
                    android.util.Log.w("RuFilmTV","Ignored unsupported JS-discovered OK track ct="+ct);
                    return;
                }''',
    "OK JS track classification by content type"
)
once(
    "                capturedMediaAt=now; capturedMediaPriority=4;",
    "                capturedMediaAt=now; if(capturedMediaPriority<5)capturedMediaPriority=4;",
    "preserve OK DASH manifest priority in JS capture"
)

once(
    '''            if (capturedOkVideoUrl != null && capturedOkAudioUrl == null) {
                android.util.Log.i("RuFilmTV", "Waiting for complete OK.ru A/V pair id=" + capturedOkId +
                    " video=" + (capturedOkVideoUrl != null) + " audio=" + (capturedOkAudioUrl != null));
                return;
            }''',
    '''            if (capturedOkId != null && !isOkDashManifestUrl(capturedMediaUrl)) {
                android.util.Log.i("RuFilmTV", "OK.ru byte tracks captured without a DASH manifest; keeping original player");
                return;
            }''',
    "require OK DASH manifest for external MX"
)

a = s.find("    private void offerMxPlayer(long positionMs) {")
b = s.find("\n    // ABP-style network filtering; the cinema origin and ordinary media requests are exempt.", a)
if a < 0 or b < 0:
    raise SystemExit("Could not locate old Media3 handoff block")
mx_block = r'''    // MX Player external handoff. The local proxy carries WebView session headers
    // and rewrites HLS/DASH child URLs so MX can request every segment independently.
    private void offerMxPlayer(long positionMs) {
        runOnUiThread(() -> {
            if (nativePlayerLaunching) return;
            playerMode = "native";
            boolean queued = launchCapturedMedia();
            playerMode = "original";
            if (!queued) {
                nativePlayerLaunching = false;
                syncOriginalPlayback(0L, false);
                Toast.makeText(this, "Не удалось подготовить поток для MX Player. Оригинальный плеер оставлен доступным.", Toast.LENGTH_LONG).show();
            }
        });
    }

    private boolean launchCapturedMedia() {
        final String url;
        final HashMap<String, String> headers;
        synchronized (mediaCaptureLock) {
            long now = System.currentTimeMillis();
            if (!"native".equals(playerMode) || nativePlayerLaunching ||
                    capturedMediaUrl == null || now - capturedMediaAt > 90000L) return false;
            url = capturedMediaUrl;
            if (isOkChunkUrl(url) || (capturedOkId != null && !isOkDashManifestUrl(url))) {
                android.util.Log.w("RuFilmTV", "MX handoff rejected: OK.ru manifest was not captured");
                return false;
            }
            headers = new HashMap<>(capturedMediaHeaders);
            nativePlayerLaunching = true;
            lastNativePlayerLaunchAt = now;
        }

        runOnUiThread(() -> {
            String proxyUrl = null;
            try {
                proxyUrl = LocalStreamProxy.start(url, headers);
                activeMxProxyUrl = proxyUrl;

                String lower = url.toLowerCase(Locale.ROOT);
                String mimeType = isOkDashManifestUrl(url) || lower.contains(".mpd")
                        ? "application/dash+xml"
                        : (lower.contains(".m3u8") ? "application/vnd.apple.mpegurl" : "video/*");

                Intent mxIntent = new Intent(Intent.ACTION_VIEW);
                mxIntent.setDataAndType(Uri.parse(proxyUrl), mimeType);
                mxIntent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);

                syncOriginalPlayback(0L, true);
                boolean started = false;
                String[] packages = {
                    "com.mxtech.videoplayer.pro",
                    "com.mxtech.videoplayer.ad"
                };
                for (String packageName : packages) {
                    mxIntent.setPackage(packageName);
                    try {
                        startActivity(mxIntent);
                        started = true;
                        android.util.Log.i("RuFilmTV", "Started MX Player package=" + packageName +
                                " protocol=" + (mimeType.equals("application/dash+xml") ? "DASH" :
                                (mimeType.contains("mpegurl") ? "HLS" : "direct")));
                        break;
                    } catch (Exception notInstalledOrUnable) {
                        android.util.Log.i("RuFilmTV", "MX package unavailable: " + packageName);
                    }
                }
                if (!started) throw new IllegalStateException("MX Player is not installed or cannot open this stream");
            } catch (Exception e) {
                if (proxyUrl != null) LocalStreamProxy.stop(proxyUrl);
                activeMxProxyUrl = null;
                nativePlayerLaunching = false;
                syncOriginalPlayback(0L, false);
                android.util.Log.e("RuFilmTV", "Cannot launch MX Player", e);
                Toast.makeText(MainActivity.this, "MX Player не найден или не смог открыть поток. Оригинальный плеер доступен.", Toast.LENGTH_LONG).show();
            }
        });
        return true;
    }

'''
s = s[:a] + mx_block + s[b:]

resume_start = s.find("        if (returningFromNativePlayer) {", s.find("onResume()"))
resume_end = s.find("        nativePlayerLaunching = false;", resume_start)
if resume_start < 0 or resume_end < 0:
    raise SystemExit("Could not locate onResume MX cleanup block")
cleanup = r'''        if (returningFromNativePlayer) {
            if (activeMxProxyUrl != null) {
                LocalStreamProxy.stop(activeMxProxyUrl);
                activeMxProxyUrl = null;
            }
            synchronized (mediaCaptureLock) {
                capturedMediaUrl = null;
                capturedMediaReferer = null;
                capturedMediaUserAgent = null;
                capturedMediaHeaders.clear();
                capturedOkVideoUrl = null;
                capturedOkAudioUrl = null;
                capturedOkId = null;
                capturedMediaAt = 0L;
                capturedMediaPriority = 0;
            }
            mxPlayIntentUntil = 0L;
            mxOfferTriggered = false;
        }
'''
s = s[:resume_start] + cleanup + s[resume_end:]

# Route the existing fullscreen button and fullscreen interception to MX Player.
s = s.replace("startMedia3FromFullscreenButton", "startMxPlayerFromFullscreenButton")
s = s.replace("Media3", "MX Player")
s = s.replace(
    'String[] names = {"Встроенный Android-плеер (MX Player)", "Плеер сайта (резервный режим)"};',
    'String[] names = {"MX Player (внешний плеер)", "Плеер сайта (резервный режим)"};'
)

path.write_text(s, encoding="utf-8")
print("Patched external MX Player handoff:", path)
