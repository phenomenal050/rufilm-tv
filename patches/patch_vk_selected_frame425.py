#!/usr/bin/env python3
"""Build425: correlate VK media requests by the selected iframe's signed media ID."""
from pathlib import Path

path = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = path.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Build423 missing anchor: " + label)
    s = s.replace(old, new, 1)

# AndroidX WebKit provides document-start injection in cross-origin frames.
once("import android.webkit.JavascriptInterface;",
     "import android.webkit.JavascriptInterface;\nimport androidx.webkit.WebViewCompat;\nimport androidx.webkit.WebViewFeature;\nimport java.util.Collections;",
     "WebKit imports")

once('        web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");',
     '        web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");\n        installSelectedVkFrameCapture(web);',
     "install selected-frame bridge")

fields = r'''
    // Build423: VK requests are accepted only from the exact iframe selected by the user.
    private final Object selectedVkFrameLock = new Object();
    private String selectedVkFrameUrl = null;
    private String selectedVkMediaId = null;
    private final java.util.HashSet<String> selectedVkMediaUrls = new java.util.HashSet<>();
    private long selectedVkFrameAt = 0L;

    private boolean isVkPlayerHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.equals("vk.com") || h.endsWith(".vk.com") ||
            h.equals("vk.ru") || h.endsWith(".vk.ru") ||
            h.equals("vkvideo.ru") || h.endsWith(".vkvideo.ru") ||
            h.equals("userapi.com") || h.endsWith(".userapi.com") ||
            h.equals("vkuser.net") || h.endsWith(".vkuser.net") ||
            h.equals("vk-cdn.net") || h.endsWith(".vk-cdn.net") ||
            h.equals("vkuseraudio.net") || h.endsWith(".vkuseraudio.net") ||
            h.equals("mycdn.me") || h.endsWith(".mycdn.me");
    }

    private boolean isVkMediaHost(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        return h.endsWith(".vkuser.net") || h.equals("vkuser.net") ||
            h.endsWith(".vk-cdn.net") || h.equals("vk-cdn.net") ||
            h.endsWith(".vkuseraudio.net") || h.equals("vkuseraudio.net") ||
            h.endsWith(".mycdn.me") || h.equals("mycdn.me");
    }

    private boolean isSelectedVkMediaRequest(String mediaUrl) {
        if (mediaUrl == null || mediaUrl.isEmpty()) return false;
        synchronized (selectedVkFrameLock) {
            if (selectedVkFrameUrl == null ||
                System.currentTimeMillis() - selectedVkFrameAt > 120000L) return false;
            if (selectedVkMediaUrls.contains(mediaUrl)) return true;
            try {
                Uri u = Uri.parse(mediaUrl);
                String id = u.getQueryParameter("id");
                String type = u.getQueryParameter("type");
                return isVkMediaHost(u.getHost()) && selectedVkMediaId != null &&
                    selectedVkMediaId.equals(id) && u.getQueryParameter("bytes") != null &&
                    u.getQueryParameter("sig") != null &&
                    ("2".equals(type) || "3".equals(type) || "4".equals(type));
            } catch (Exception ignored) { return false; }
        }
    }

    private void resetMediaForSelectedVkFrame(String frameUrl) {
        synchronized (selectedVkFrameLock) {
            selectedVkFrameUrl = frameUrl;
            selectedVkMediaId = null;
            selectedVkMediaUrls.clear();
            selectedVkFrameAt = System.currentTimeMillis();
        }
        synchronized (mediaCaptureLock) {
            capturedMediaUrl = null;
            capturedMediaReferer = null;
            capturedMediaUserAgent = null;
            capturedMediaHeaders.clear();
            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            capturedMediaMimeType = null;
            capturedOkVideoUrl = null;
            capturedOkAudioUrl = null;
            capturedOkId = null;
            capturedOkPageUrl = null;
        }
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = false;
        android.util.Log.i("RuFilmVK", "Selected VK iframe; previous media candidates and old play intent cleared");
    }

    private void handleSelectedVkFrameMessage(String raw, android.net.Uri sourceOrigin, boolean isMainFrame) {
        if (raw == null || raw.length() > 1200000 || isMainFrame || sourceOrigin == null ||
            !isVkPlayerHost(sourceOrigin.getHost())) return;
        try {
            org.json.JSONObject data = new org.json.JSONObject(raw);
            String frameUrl = data.optString("frameUrl", "");
            android.net.Uri frame = android.net.Uri.parse(frameUrl);
            if (!isVkPlayerHost(frame.getHost()) ||
                !sourceOrigin.getHost().equalsIgnoreCase(frame.getHost())) return;
            String kind = data.optString("kind", "");
            if ("selected".equals(kind)) {
                resetMediaForSelectedVkFrame(frameUrl);
                android.util.Log.i("RuFilmVK", "User selected VK frame host=" +
                    frame.getHost() + " path=" + (frame.getPath() == null ? "/" : frame.getPath()));
                return;
            }
            if (!"media".equals(kind)) return;
            String mediaUrl = data.optString("url", "");
            if (!(mediaUrl.startsWith("https://") || mediaUrl.startsWith("http://"))) return;
            synchronized (selectedVkFrameLock) {
                if (selectedVkFrameUrl == null || !selectedVkFrameUrl.equals(frameUrl) ||
                    System.currentTimeMillis() - selectedVkFrameAt > 120000L) return;
                if (selectedVkMediaUrls.size() < 80) selectedVkMediaUrls.add(mediaUrl);
                try {
                    Uri media = Uri.parse(mediaUrl);
                    String id = media.getQueryParameter("id");
                    String type = media.getQueryParameter("type");
                    if (isVkMediaHost(media.getHost()) && id != null &&
                        media.getQueryParameter("bytes") != null && media.getQueryParameter("sig") != null &&
                        ("2".equals(type) || "3".equals(type) || "4".equals(type))) {
                        selectedVkMediaId = id;
                        android.util.Log.i("RuFilmVK", "Selected VK media id=" + id + " trackType=" + type);
                    }
                } catch (Exception ignored) { }
            }
            String ua = data.optString("userAgent", "");
            android.util.Log.i("RuFilmVK", "Media candidate from selected iframe host=" +
                Uri.parse(mediaUrl).getHost());
            captureMxMedia(mediaUrl, frameUrl, ua);
        } catch (Exception e) {
            android.util.Log.w("RuFilmVK", "Rejected selected-frame message", e);
        }
    }

    private void installSelectedVkFrameCapture(WebView target) {
        if (target == null) return;
        try {
            if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER) ||
                !WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
                android.util.Log.e("RuFilmVK", "Selected-frame capture unsupported by installed WebView");
                return;
            }
            WebViewCompat.addWebMessageListener(target, "RuFilmSelected",
                Collections.singleton("*"),
                (view, message, sourceOrigin, isMainFrame, replyProxy) -> {
                    try {
                        handleSelectedVkFrameMessage(
                            message == null ? null : message.getData(), sourceOrigin, isMainFrame);
                    } catch (Exception e) {
                        android.util.Log.w("RuFilmVK", "Selected-frame bridge failed", e);
                    }
                });

            String js = "(function(){try{\nvar h=String(location.hostname||'').toLowerCase();\nvar hosts=['vk.com','vk.ru','vkvideo.ru','userapi.com','vkuser.net','vk-cdn.net','vkuseraudio.net','mycdn.me'];\nif(!hosts.some(function(x){return h===x||h.endsWith('.'+x);}))return;\nif(window.__rufilmSelectedVkHook)return;window.__rufilmSelectedVkHook=true;\nvar selected=false,selectedAt=0,lastSent={},sentCount=0;\nfunction send(o){try{var b=window.RuFilmSelected;if(b&&b.postMessage)b.postMessage(JSON.stringify(o));}catch(e){}}\nfunction mark(){selected=true;selectedAt=Date.now();send({kind:'selected',frameUrl:String(location.href||'')});\ntry{performance.getEntriesByType('resource').slice(-120).forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}\nfunction isMedia(u){try{if(!u||typeof u!=='string')return false;var z=new URL(u),host=z.hostname.toLowerCase(),p=z.pathname.toLowerCase();\nvar ext=['.m3u8','.mpd','.mp4','.m4v','.webm'].some(function(x){return p.indexOf(x)>=0;});\nvar track=['vkuser.net','vk-cdn.net','vkuseraudio.net','mycdn.me'].some(function(x){return host===x||host.endsWith('.'+x);});\nreturn ext||(track&&(z.searchParams.has('bytes')||z.searchParams.has('sig')||z.searchParams.has('id')||z.searchParams.has('type')));\n}catch(e){return false;}}\nfunction candidate(u,kind){try{if(!selected||Date.now()-selectedAt>120000||!isMedia(u))return;\nif(lastSent[u]&&Date.now()-lastSent[u]<15000)return;if(sentCount>=80)return;lastSent[u]=Date.now();sentCount++;\nsend({kind:'media',frameUrl:String(location.href||''),url:u,userAgent:String(navigator.userAgent||''),source:kind||'resource'});}catch(e){}}\ndocument.addEventListener('click',function(e){var t=e.target;if(t&&document.documentElement.contains(t))mark();},true);\ndocument.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' ')mark();},true);\ndocument.addEventListener('play',function(e){var v=e.target;if(selected&&v&&v.tagName==='VIDEO')candidate(v.currentSrc||v.src,'video-play');},true);\ntry{new PerformanceObserver(function(l){l.getEntries().slice(-40).forEach(function(e){candidate(e.name,'resource');});}).observe({type:'resource',buffered:true});}catch(e){}\n\n}catch(e){}})();";

            WebViewCompat.addDocumentStartJavaScript(target, js, Collections.singleton("*"));
            android.util.Log.i("RuFilmVK", "Selected-frame-only VK capture installed");
        } catch (Exception e) {
            android.util.Log.e("RuFilmVK", "Could not install selected-frame capture", e);
        }
    }

'''
if "private void installSelectedVkFrameCapture" not in s:
    anchor = "    private class PlayerBridge {"
    if anchor not in s:
        raise SystemExit("Build423 PlayerBridge anchor missing")
    s = s.replace(anchor, fields + anchor, 1)

# WebView interception has no frame ID. Accept VK CDN requests only when their
# Referer exactly identifies the clicked iframe; origin-only Referer is ambiguous.
capture_anchor = '''        if (okChunk && capturedOkPageUrl != null &&'''
capture_replacement = '''        String mediaHost = requestUri.getHost();
        if (isVkMediaHost(mediaHost) && !isSelectedVkMediaRequest(url)) {
            android.util.Log.i("RuFilmVK", "Ignored uncorrelated VK CDN request host=" + mediaHost);
            return;
        }
        if (okChunk && capturedOkPageUrl != null &&'''
once(capture_anchor, capture_replacement, "VK request referer gate")
# The old generic JS bridge must not overwrite VK candidates without exact frame context.
capture_mx_anchor = '''        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) return;
        // JS/WebSocket discovery is useful for finding a URL, but the actual'''
capture_mx_replacement = '''        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) return;
        String candidateHost = Uri.parse(rawUrl).getHost();
        if (isVkMediaHost(candidateHost) && !isSelectedVkMediaRequest(rawUrl)) {
            android.util.Log.i("RuFilmVK", "Ignored JS VK candidate without selected iframe identity");
            return;
        }
        // JS/WebSocket discovery is useful for finding a URL, but the actual'''
once(capture_mx_anchor, capture_mx_replacement, "JS VK candidate referer gate")

path.write_text(s, encoding="utf-8")
print("Build423: selected-frame VK capture and fail-closed request correlation applied.")
