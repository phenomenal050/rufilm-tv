#!/usr/bin/env python3
"""Build426: wait for a fresh selected VK iframe A/V pair before Media3 handoff."""
from pathlib import Path
p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = p.read_text(encoding="utf-8")
def once(old, new, label):
    global s
    if new in s: return
    if old not in s: raise SystemExit("Build426 missing anchor: " + label)
    s = s.replace(old, new, 1)

once("    private String capturedMediaPageUrl = null;\n    private long mediaCaptureGeneration = 0L;",
     "    private String capturedMediaPageUrl = null;\n    private volatile String mediaCaptureCurrentPageUrl = null;\n    private long mediaCaptureGeneration = 0L;", "page cache field")
once("""    private void resetCapturedMediaForPageIfNeeded() {
        String page = null;
        try { if (web != null) page = web.getUrl(); } catch (Exception ignored) { }
        if (page == null || page.isEmpty()) return;""",
     """    private void resetCapturedMediaForPageIfNeeded() {
        String page = mediaCaptureCurrentPageUrl;
        if (page == null || page.isEmpty()) return;""", "background WebView URL read")
once("""            @Override public void onPageStarted(WebView view,String url,Bitmap icon){
                MainActivity.this.resetOkRuCaptureForPageReload(url);""",
     """            @Override public void onPageStarted(WebView view,String url,Bitmap icon){
                mediaCaptureCurrentPageUrl = url == null ? BASE + "/" : url;
                MainActivity.this.resetOkRuCaptureForPageReload(url);""", "page-start cache")
once("""            @Override public void onPageFinished(WebView view,String url){
                MainActivity.this.installPremiumTopNavigation();""",
     """            @Override public void onPageFinished(WebView view,String url){
                mediaCaptureCurrentPageUrl = url == null ? BASE + "/" : url;
                MainActivity.this.installPremiumTopNavigation();""", "page-finish cache")
once("""            String activePage = null;
            try { if (web != null) activePage = web.getUrl(); } catch (Exception ignored) { }
            if (!"native".equals(playerMode)""",
     """            String activePage = mediaCaptureCurrentPageUrl;
            if (!"native".equals(playerMode)""", "launch cached page")

once("    private long selectedVkFrameAt = 0L;\n",
     "    private long selectedVkFrameAt = 0L;\n    private volatile boolean vkFullscreenHandoffPending = false;\n    private long vkFullscreenHandoffToken = 0L;\n    private static final long VK_FULLSCREEN_HANDOFF_TIMEOUT_MS = 12000L;\n",
     "VK pending state")
old = """    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching) return;
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) { capturedMediaMimeType = null; }
        startOkRuExtractorOrFallback();
    }
"""
new = r'''    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching || vkFullscreenHandoffPending) return;
        if (web == null) { startGenericFullscreenHandoff(); return; }
        final String probe = "(function(){try{var hs=['vk.com','vk.ru','vkvideo.ru'];function isVk(u){try{var h=new URL(u,location.href).hostname.toLowerCase();return hs.some(function(x){return h===x||h.endsWith('.'+x);});}catch(e){return false;}}if(isVk(location.href))return 'vk';var fs=[].slice.call(document.querySelectorAll('iframe')).filter(function(f){return isVk(f.src||f.getAttribute('src')||'');});return fs.length?'vk':'other';}catch(e){return 'other';}})()";
        web.evaluateJavascript(probe, value -> {
            if (isFinishing() || isDestroyed()) return;
            String provider = "other";
            try { Object d = new org.json.JSONTokener(value == null ? "\"other\"" : value).nextValue(); if (d instanceof String) provider = (String)d; } catch (Exception ignored) { }
            if ("vk".equals(provider)) startVkFullscreenHandoff(); else startGenericFullscreenHandoff();
        });
    }

    private void startGenericFullscreenHandoff() {
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) { capturedMediaMimeType = null; }
        startOkRuExtractorOrFallback();
    }

    private void startVkFullscreenHandoff() {
        if (nativePlayerLaunching || vkFullscreenHandoffPending || web == null) return;
        vkFullscreenHandoffPending = true;
        final long token = ++vkFullscreenHandoffToken;
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = false;
        synchronized (mediaCaptureLock) {
            capturedMediaUrl = null; capturedMediaReferer = null; capturedMediaUserAgent = null;
            capturedMediaHeaders.clear(); capturedMediaAt = 0L; capturedMediaPriority = 0;
            capturedMediaMimeType = null; capturedOkVideoUrl = null; capturedOkAudioUrl = null;
            capturedOkId = null; capturedOkPageUrl = null;
            capturedMediaPageUrl = mediaCaptureCurrentPageUrl;
        }
        final String selectedFrame;
        synchronized (selectedVkFrameLock) { selectedFrame = selectedVkFrameUrl; }
        final String selectedLiteral = org.json.JSONObject.quote(selectedFrame == null ? "" : selectedFrame);
        final String js = "(function(){try{var hs=['vk.com','vk.ru','vkvideo.ru'];function isVk(u){try{var h=new URL(u,location.href).hostname.toLowerCase();return hs.some(function(x){return h===x||h.endsWith('.'+x);});}catch(e){return false;}}function same(a,b){try{var x=new URL(a,location.href),y=new URL(b,location.href);return x.origin===y.origin&&x.pathname===y.pathname;}catch(e){return false;}}var fs=[].slice.call(document.querySelectorAll('iframe')).filter(function(f){return isVk(f.src||f.getAttribute('src')||'');});var chosen=null;var old=" + selectedLiteral + ";if(old)chosen=fs.find(function(f){return same(f.src||f.getAttribute('src')||'',old);})||null;if(!chosen&&fs.length===1)chosen=fs[0];if(!chosen)return fs.length>1?'ambiguous':'missing';chosen.contentWindow.postMessage({__rufilmVkRescan:true,token:" + token + "},'*');return 'targeted';}catch(e){return 'error';}})()";
        web.evaluateJavascript(js, value -> {
            if (token != vkFullscreenHandoffToken || !vkFullscreenHandoffPending) return;
            String status = "error";
            try { Object d = new org.json.JSONTokener(value == null ? "\"error\"" : value).nextValue(); if (d instanceof String) status = (String)d; } catch (Exception ignored) { }
            if (!"targeted".equals(status)) {
                vkFullscreenHandoffPending = false; mxPlayIntentUntil = 0L;
                String message = "ambiguous".equals(status)
                    ? "На странице несколько VK-плееров. Нажмите нужный плеер, затем повторите запуск Media3."
                    : "Не удалось определить VK-плеер. Запустите видео и повторите запуск Media3.";
                Toast.makeText(MainActivity.this, message, Toast.LENGTH_LONG).show();
                android.util.Log.w("RuFilmVK", "VK handoff could not target a unique iframe: " + status);
            } else android.util.Log.i("RuFilmVK", "VK handoff waiting for fresh selected-frame video/audio pair; token=" + token);
        });
        web.postDelayed(() -> {
            if (token == vkFullscreenHandoffToken && vkFullscreenHandoffPending) {
                vkFullscreenHandoffPending = false; mxPlayIntentUntil = 0L; mxOfferTriggered = false;
                Toast.makeText(MainActivity.this, "VK не передал полный видеопоток со звуком. Исходный плеер оставлен доступным.", Toast.LENGTH_LONG).show();
                android.util.Log.w("RuFilmVK", "VK handoff timed out waiting for fresh A/V pair; token=" + token);
            }
        }, VK_FULLSCREEN_HANDOFF_TIMEOUT_MS);
    }
'''
once(old, new, "VK-aware fullscreen handoff")
once("""            String kind = data.optString("kind", "");
            if ("selected".equals(kind)) {
                resetMediaForSelectedVkFrame(frameUrl);""",
     """            String kind = data.optString("kind", "");
            long handoffToken = data.optLong("handoffToken", 0L);
            if ("selected".equals(kind)) {
                if (vkFullscreenHandoffPending && handoffToken != vkFullscreenHandoffToken) return;
                resetMediaForSelectedVkFrame(frameUrl);
                if (vkFullscreenHandoffPending && handoffToken == vkFullscreenHandoffToken) {
                    android.util.Log.i("RuFilmVK", "Fresh selected-frame handshake accepted; arming Media3 capture");
                    armMxPlayIntent();
                }""", "tokened selected frame")
once("""            if (!(mediaUrl.startsWith("https://") || mediaUrl.startsWith("http://"))) return;
            synchronized (selectedVkFrameLock) {""",
     """            if (!(mediaUrl.startsWith("https://") || mediaUrl.startsWith("http://"))) return;
            long mediaHandoffToken = data.optLong("handoffToken", 0L);
            if (vkFullscreenHandoffPending && mediaHandoffToken != vkFullscreenHandoffToken) return;
            synchronized (selectedVkFrameLock) {""", "tokened media candidate")
once(r"var selected=false,selectedAt=0,lastSent={},sentCount=0;\nfunction send(o)",
     r"var selected=false,selectedAt=0,lastSent={},sentCount=0,activeHandoffToken=0;\nfunction send(o)", "JS token state")
once(r"function mark(){selected=true;selectedAt=Date.now();send({kind:'selected',frameUrl:String(location.href||'')});\ntry{performance.getEntriesByType('resource').slice(-120).forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}",
     r"function mark(token){selected=true;selectedAt=Date.now();activeHandoffToken=Number(token)||0;if(activeHandoffToken){lastSent={};sentCount=0;}send({kind:'selected',frameUrl:String(location.href||''),handoffToken:activeHandoffToken});\ntry{performance.getEntriesByType('resource').slice(-120).forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}", "JS selected token")
once("send({kind:'media',frameUrl:String(location.href||''),url:u,userAgent:String(navigator.userAgent||''),source:kind||'resource'});",
     "send({kind:'media',frameUrl:String(location.href||''),url:u,userAgent:String(navigator.userAgent||''),source:kind||'resource',handoffToken:activeHandoffToken});", "JS media token")
once("document.addEventListener('click',function(e){var t=e.target;if(t&&document.documentElement.contains(t))mark();},true);",
     r"window.addEventListener('message',function(e){try{var d=e.data||{};if(d.__rufilmVkRescan)mark(d.token||0);}catch(x){}},true);\ndocument.addEventListener('click',function(e){var t=e.target;if(t&&document.documentElement.contains(t))mark(0);},true);", "JS rescan listener")
once("document.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' ')mark();},true);",
     "document.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' ')mark(0);},true);", "JS keydown")
once("""            nativePlayerLaunching = true;
            lastNativePlayerLaunchAt = now;""",
     """            nativePlayerLaunching = true;
            vkFullscreenHandoffPending = false;
            lastNativePlayerLaunchAt = now;""", "clear pending after launch")

checks = ["private void startVkFullscreenHandoff()",
          "private void startGenericFullscreenHandoff()", "VK handoff waiting for fresh selected-frame video/audio pair",
          "Fresh selected-frame handshake accepted; arming Media3 capture", "handoffToken:activeHandoffToken",
          "__rufilmVkRescan", "private volatile String mediaCaptureCurrentPageUrl = null;",
          "String page = mediaCaptureCurrentPageUrl;", "String activePage = mediaCaptureCurrentPageUrl;",
          "capturedMediaPageUrl = mediaCaptureCurrentPageUrl;"]
for item in checks:
    if item not in s: raise SystemExit("Build426 verification failed: " + item)
if "try { if (web != null) page = web.getUrl(); }" in s:
    raise SystemExit("Build426 still calls WebView.getUrl() from capture reset")
p.write_text(s, encoding="utf-8")
print("Build426 VK handoff and thread-safe capture patch applied.")
