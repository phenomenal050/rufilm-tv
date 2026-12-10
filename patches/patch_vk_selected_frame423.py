#!/usr/bin/env python3
"""Build423: bind VK media capture to the exact cross-origin iframe the user clicked."""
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

    private boolean isSelectedVkFrameReferer(String referer) {
        if (referer == null || referer.isEmpty()) return false;
        synchronized (selectedVkFrameLock) {
            if (selectedVkFrameUrl == null ||
                System.currentTimeMillis() - selectedVkFrameAt > 120000L) return false;
            // Exact URL comparison is intentional. Origin-only Referer values cannot
            // distinguish several video_ext.php iframes and must fail closed.
            return selectedVkFrameUrl.equals(referer);
        }
    }

    private void resetMediaForSelectedVkFrame(String frameUrl) {
        synchronized (selectedVkFrameLock) {
            selectedVkFrameUrl = frameUrl;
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
            synchronized (selectedVkFrameLock) {
                if (selectedVkFrameUrl == null || !selectedVkFrameUrl.equals(frameUrl) ||
                    System.currentTimeMillis() - selectedVkFrameAt > 120000L) return;
            }
            String mediaUrl = data.optString("url", "");
            if (!(mediaUrl.startsWith("https://") || mediaUrl.startsWith("http://"))) return;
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

            String js =
                "(function(){try{" +
                "var h=String(location.hostname||'').toLowerCase();" +
                "if(!/(^|\\\\.)(vk\\\\.com|vk\\\\.ru|vkvideo\\\\.ru|userapi\\\\.com|vkuser\\\\.net|vk-cdn\\\\.net|vkuseraudio\\\\.net|mycdn\\\\.me)$/.test(h))return;" +
                "if(window.__rufilmSelectedVkHook)return;window.__rufilmSelectedVkHook=true;" +
                "var selected=false,selectedAt=0,lastSent={};" +
                "function send(o){try{var b=window.RuFilmSelected;if(b&&b.postMessage)b.postMessage(JSON.stringify(o));}catch(e){}}" +
                "function mark(){selected=true;selectedAt=Date.now();send({kind:'selected',frameUrl:String(location.href||'')});" +
                "try{var p=performance.getEntriesByType('resource');p.forEach(function(x){candidate(x.name,'buffered-resource');});}catch(e){}}" +
                "function isMedia(u){if(!u||typeof u!=='string'||!/^https?:\\\\/\\\\//i.test(u))return false;" +
                "var x=u.toLowerCase(),host='';try{host=new URL(u).hostname.toLowerCase();}catch(e){}" +
                "return /\\\\.(m3u8|mpd|mp4|m4v|webm)(?:$|[?#])/.test(x)||" +
                "(/(^|\\\\.)vkuser\\\\.net$|(^|\\\\.)vk-cdn\\\\.net$|(^|\\\\.)vkuseraudio\\\\.net$|(^|\\\\.)mycdn\\\\.me$/).test(host)&&/[?&](?:bytes|sig|id|type)=/.test(x);}" +
                "function candidate(u,kind){try{if(!selected||Date.now()-selectedAt>120000||!isMedia(u))return;" +
                "if(lastSent[u]&&Date.now()-lastSent[u]<15000)return;lastSent[u]=Date.now();" +
                "send({kind:'media',frameUrl:String(location.href||''),url:u,userAgent:String(navigator.userAgent||''),source:kind||'resource'});}catch(e){}}" +
                "document.addEventListener('click',function(e){var t=e.target;if(!t)return;" +
                "var p=t.closest?t.closest('video,button,[role=button],[aria-label],[title],[class*=play],[id*=play]'):null;" +
                "if(p||t===document.documentElement||t===document.body||document.documentElement.contains(t))mark();},true);" +
                "document.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){mark();}},true);" +
                "document.addEventListener('play',function(e){var v=e.target;if(v&&v.tagName==='VIDEO'){mark();candidate(v.currentSrc||v.src,'video-play');}},true);" +
                "try{new PerformanceObserver(function(l){l.getEntries().forEach(function(e){candidate(e.name,'resource');});}).observe({type:'resource',buffered:true});}catch(e){}" +
                "function extract(v,depth){if(depth>3||v==null)return;if(typeof v==='object'){if(Array.isArray(v)){v.slice(0,250).forEach(function(x){extract(x,depth+1);});return;}" +
                "Object.keys(v).slice(0,250).forEach(function(k){extract(v[k],depth+1);});return;}var s=String(v);if(s.length>900000)return;" +
                "s=s.split('\\\\\\\\/').join('/').split('\\\\\\\\u0026').join('&').split('&amp;').join('&');var re=/https?:\\\\/\\\\/[^\\\\s\\\\\\\"'<>\\\\\\\\]+/g,m;" +
                "while((m=re.exec(s))!==null)candidate(m[0].replace(/[),.;]}]+$/,''),'socket-payload');}" +
                "try{var W=window.WebSocket;if(W)window.WebSocket=new Proxy(W,{construct:function(C,a){var w=Reflect.construct(C,a,C);" +
                "try{w.addEventListener('message',function(e){extract(e.data,0);});var old=w.send;w.send=function(v){extract(v,0);return old.apply(this,arguments);};}catch(e){}return w;}});}catch(e){}" +
                "try{var f=window.fetch;if(f)window.fetch=function(){return f.apply(this,arguments).then(function(r){try{r.clone().text().then(function(t){extract(t,0);});}catch(e){}return r;});};}catch(e){}" +
                "try{var xo=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(){this.addEventListener('load',function(){try{extract(this.responseText,0);}catch(e){}});return xo.apply(this,arguments);};}catch(e){}" +
                "}catch(e){}})();";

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
capture_anchor = '''        if ((userAgent == null || userAgent.isEmpty()) && web != null) {
            try { userAgent = web.getSettings().getUserAgentString(); } catch (Exception ignored) { }
        }
        if (okChunk) {'''
capture_replacement = '''        if ((userAgent == null || userAgent.isEmpty()) && web != null) {
            try { userAgent = web.getSettings().getUserAgentString(); } catch (Exception ignored) { }
        }
        String mediaHost = requestUri.getHost();
        if (isVkMediaHost(mediaHost) && !isSelectedVkFrameReferer(referer)) {
            android.util.Log.i("RuFilmVK", "Ignored uncorrelated VK CDN request host=" + mediaHost);
            return;
        }
        if (okChunk) {'''
once(capture_anchor, capture_replacement, "VK request referer gate")

# The old generic JS bridge must not overwrite VK candidates without exact frame context.
capture_mx_anchor = '''        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) return;
        // JS/WebSocket discovery is useful for finding a URL, but the actual'''
capture_mx_replacement = '''        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) return;
        String candidateHost = Uri.parse(rawUrl).getHost();
        if (isVkMediaHost(candidateHost) && !isSelectedVkFrameReferer(referer)) {
            android.util.Log.i("RuFilmVK", "Ignored JS VK candidate without selected iframe identity");
            return;
        }
        // JS/WebSocket discovery is useful for finding a URL, but the actual'''
once(capture_mx_anchor, capture_mx_replacement, "JS VK candidate referer gate")

path.write_text(s, encoding="utf-8")
print("Build423: selected-frame VK capture and fail-closed request correlation applied.")
