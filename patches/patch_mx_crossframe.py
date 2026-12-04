#!/usr/bin/env python3
import pathlib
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
    "import android.webkit.JavascriptInterface;",
    "import android.webkit.JavascriptInterface;\n"
    "import androidx.webkit.WebViewCompat;\n"
    "import androidx.webkit.WebViewFeature;\n"
    "import java.util.Collections;",
    "AndroidX WebKit imports"
)

once(
    '        web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");',
    '        web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");\n'
    '        installCrossFrameMediaCapture(web);',
    "install all-frame media bridge before first page load"
)

java = r"""
    // Inject into every frame at document start. Alloha/VK may resolve the real
    // media URL inside a cross-origin iframe and deliver it over WebSocket.
    private void installCrossFrameMediaCapture(WebView target) {
        if (target == null) return;
        try {
            if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
                android.util.Log.w("RuFilmMX", "WebMessageListener unsupported");
                return;
            }
            WebViewCompat.addWebMessageListener(target, "RuFilmCapture",
                Collections.singleton("*"),
                (sourceView, message, sourceOrigin, isMainFrame, replyProxy) -> {
                    try {
                        if (sourceOrigin == null ||
                            !"https".equalsIgnoreCase(sourceOrigin.getScheme())) return;
                        String data = message == null ? null : message.getData();
                        if (data == null || data.length() > 1200000) return;
                        org.json.JSONObject payload = new org.json.JSONObject(data);
                        String kind = payload.optString("kind", "");
                        if ("ok-dash-diagnostic".equals(kind)) {
                            if (isMainFrame || !isOkRuPageUrl(sourceOrigin.toString())) return;
                            String stage = payload.optString("stage", "");
                            if (java.util.Arrays.asList("installed", "selection-received", "cdn-response",
                                    "mime-rejected", "body-rejected", "protected-content", "manifest-valid",
                                    "bridge-submit", "body-read-error", "original-muted", "original-stopped").contains(stage)) {
                                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_OK_DASH_STAGE " + stage);
                            }
                            return;
                        }
                        if ("ok-selected-dash".equals(kind)) {
                            if (isMainFrame || !isOkRuPageUrl(sourceOrigin.toString())) {
                                android.util.Log.w("RuFilmTV-DIAG", "NATIVE_OK_DASH_REJECT origin");
                                return;
                            }
                            onNativeOkDashManifest(payload.optString("url", ""), payload.optString("selection", ""), sourceOrigin.toString());
                            return;
                        }
                        if ("vgtrk-selected-hls".equals(kind)) {
                            if (isMainFrame || !"player.smotrim.ru".equalsIgnoreCase(sourceOrigin.getHost())) return;
                            onNativeVgtrkManifest(payload.optString("url", ""), payload.optString("selection", ""));
                            return;
                        }
                        if ("alloha-episode-error".equals(kind)) {
                            String sourceHost = sourceOrigin.getHost();
                            if (sourceHost == null || !(sourceHost.equalsIgnoreCase("quartz-as.stravers.live") ||
                                    sourceHost.toLowerCase(java.util.Locale.ROOT).endsWith(".stravers.live"))) return;
                            String reason = payload.optString("error", "unknown");
                            if (reason.length() > 160) reason = reason.substring(0, 160);
                            android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_BROWSER_FETCH_ERROR reason=" + reason);
                            return;
                        }
                        String mediaUrl = payload.optString("url", "");
                        String referer = payload.optString("referer", sourceOrigin.toString());
                        String userAgent = payload.optString("userAgent",
                            target.getSettings().getUserAgentString());
                        if (!(mediaUrl.startsWith("https://") || mediaUrl.startsWith("http://"))) return;
                        android.util.Log.i("RuFilmMX", "Frame candidate origin=" +
                            sourceOrigin.getHost() + " kind=" + payload.optString("kind", "frame"));
                        captureMxMedia(mediaUrl, referer, userAgent);
                    } catch (Exception e) {
                        android.util.Log.w("RuFilmMX", "Rejected frame media message", e);
                    }
                });

            if (!WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
                android.util.Log.w("RuFilmMX", "Document-start script unsupported");
                return;
            }

            String js =
                "(function(){try{if(window.__rufilmCrossFrameHook)return;var h=String(location.hostname||'').toLowerCase();if(/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru|userapi\\.com|vkuser\\.net|vk-cdn\\.net|vkuseraudio\\.net|mycdn\\.me)$/.test(h))return;window.__rufilmCrossFrameHook=true;" +
                "function send(u,k){try{if(!u||!(u.indexOf('https://')===0||u.indexOf('http://')===0))return;" +
                "var x=u.toLowerCase(),ok=false;['.m3u8','.mpd','.mp4','.m4v','.webm'].forEach(function(e){" +
                "var p=x.indexOf(e);if(p>=0&&(p+e.length===x.length||['?','&','#'].indexOf(x.charAt(p+e.length))>=0))ok=true;});" +
                "var okChunk=/^https?:\\/\\/[^/]*\\.vkuser\\.net\\/\\?(?=[^#]*[?&]bytes=)(?=[^#]*[?&]sig=)(?=[^#]*[?&]id=)(?=[^#]*[?&]type=[234](?:&|#|$))/.test(x);" +
                "if(!ok&&!okChunk)return;var o=window.RuFilmCapture;if(o&&o.postMessage)o.postMessage(JSON.stringify({" +
                "url:u,referer:String(location.href||''),userAgent:String(navigator.userAgent||''),kind:k||'frame'}));" +
                "}catch(e){}}" +
                "function walk(v,d,k){if(d>4||v==null)return;if(typeof v==='string'){extract(v,k,d+1);return;}" +
                "if(Array.isArray(v)){v.slice(0,300).forEach(function(x){walk(x,d+1,k);});return;}" +
                "if(typeof v==='object'){Object.keys(v).slice(0,300).forEach(function(n){walk(v[n],d+1,k);});}}" +
                "function extract(t,k,d){if(d>4||t==null)return;if(typeof t!=='string')t=String(t);if(t.length>1000000)return;" +
                "var s=t.split('\\\\/').join('/').split('\\\\u0026').join('&').split('&amp;').join('&');" +
                "var i=0;while((i=s.indexOf('http',i))>=0){if(s.substr(i,7)!=='http://'&&s.substr(i,8)!=='https://'){i+=4;continue;}" +
                "var j=i;while(j<s.length&&' \\t\\r\\n\\\"\\'<>'.indexOf(s.charAt(j))<0)j++;var u=s.substring(i,j);" +
                "while(u.length&&'),.;]}'.indexOf(u.charAt(u.length-1))>=0)u=u.substring(0,u.length-1);send(u,k);i=Math.max(j,i+4);}" +
                "if(s.charAt(0)==='{'||s.charAt(0)==='['){try{walk(JSON.parse(s),d+1,k);}catch(e){}}" +
                "else if(s.length>48&&s.length<100000){try{extract(atob(s.replace(/-/g,'+').replace(/_/g,'/')),k+'-base64',d+1);}catch(e){}}}" +
                "function inspect(v,k){try{if(typeof Blob!=='undefined'&&v instanceof Blob){v.text().then(function(t){extract(t,k,0);});return;}" +
                "if(v instanceof ArrayBuffer){extract(new TextDecoder().decode(v),k,0);return;}" +
                "if(ArrayBuffer.isView(v)){extract(new TextDecoder().decode(v),k,0);return;}extract(v,k,0);}catch(e){}}" +
                "try{var N=window.WebSocket;if(N)window.WebSocket=new Proxy(N,{construct:function(C,a){var w=Reflect.construct(C,a,C);" +
                "try{w.addEventListener('message',function(e){inspect(e.data,'websocket-in');});var old=w.send;" +
                "w.send=function(v){inspect(v,'websocket-out');return old.apply(this,arguments);};}catch(e){}return w;}});}catch(e){}" +
                "try{var f=window.fetch;if(f)window.fetch=function(){return f.apply(this,arguments).then(function(r){" +
                "try{r.clone().text().then(function(t){extract(t,'fetch-response',0);});}catch(e){}return r;});};}catch(e){}" +
                "try{var o=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(){this.addEventListener('load',function(){" +
                "try{if(typeof this.responseText==='string')extract(this.responseText,'xhr-response',0);}catch(e){} });return o.apply(this,arguments);};}catch(e){}" +
                "try{if(window.PerformanceObserver)new PerformanceObserver(function(l){l.getEntries().forEach(function(e){send(e.name,'resource');});}).observe({type:'resource',buffered:true});}catch(e){}" +
                "try{document.addEventListener('play',function(e){var v=e.target;if(v&&v.tagName==='VIDEO')send(v.currentSrc||v.src,'video-element');},true);}catch(e){}" +
                "var __rfOriginalSuspended=false;var __rfNativePosition=-1;function notifyChildFrames(){try{var fs=document.querySelectorAll('iframe,frame'),msg=__rfOriginalSuspended?{__rufilmStopOriginal:true,__rufilmPosition:__rfNativePosition}:{__rufilmResumeOriginal:true,__rufilmPosition:__rfNativePosition};for(var i=0;i<fs.length;i++){var f=fs[i];if(!f.__rufilmStopBound){f.__rufilmStopBound=true;f.addEventListener('load',function(){try{var m=__rfOriginalSuspended?{__rufilmStopOriginal:true,__rufilmPosition:__rfNativePosition}:{__rufilmResumeOriginal:true,__rufilmPosition:__rfNativePosition};this.contentWindow.postMessage(m,'*');}catch(x){}});}try{f.contentWindow.postMessage(msg,'*');}catch(x){}}}catch(x){}}" +
                "function stopOriginal(){__rfOriginalSuspended=true;notifyChildFrames();try{[].slice.call(document.querySelectorAll('video,audio')).forEach(function(v){try{if(!v.__rufilmNativeSuspendState)v.__rufilmNativeSuspendState={style:v.getAttribute('style'),muted:v.muted,volume:v.volume};if(__rfNativePosition>=0&&isFinite(__rfNativePosition)&&Math.abs(v.currentTime-__rfNativePosition)>2){try{v.currentTime=__rfNativePosition;}catch(x){}}v.pause();v.muted=true;v.volume=0;v.style.opacity='0';v.style.pointerEvents='none';}catch(x){}});}catch(x){}if(!window.__rfStopAckSent){window.__rfStopAckSent=true;try{if(window.RuFilmPlayer&&window.RuFilmPlayer.originalPlayerStopped)window.RuFilmPlayer.originalPlayerStopped(String(location.href),document.querySelectorAll('video,audio').length);}catch(x){}}}" +
                "function resumeOriginal(position){__rfOriginalSuspended=false;if(typeof position==='number'&&isFinite(position)&&position>=0)__rfNativePosition=position;notifyChildFrames();try{[].slice.call(document.querySelectorAll('video,audio')).forEach(function(v){try{var st=v.__rufilmNativeSuspendState;if(st){if(__rfNativePosition>=0&&isFinite(__rfNativePosition)&&Math.abs(v.currentTime-__rfNativePosition)>1.25){try{v.currentTime=__rfNativePosition;}catch(x){}}if(st.style===null)v.removeAttribute('style');else v.setAttribute('style',st.style);v.muted=st.muted;v.volume=st.volume;delete v.__rufilmNativeSuspendState;}}catch(x){}});}catch(x){}}" +
                "function watchOriginal(){try{if(document.documentElement&&!window.__rufilmStopObserver){window.__rufilmStopObserver=new MutationObserver(function(){if(__rfOriginalSuspended){stopOriginal();notifyChildFrames();}});window.__rufilmStopObserver.observe(document.documentElement,{childList:true,subtree:true});}}catch(x){}}watchOriginal();document.addEventListener('DOMContentLoaded',watchOriginal,{once:true});" +
                "document.addEventListener('play',function(e){if(__rfOriginalSuspended)stopOriginal(__rfNativePosition);},true);document.addEventListener('playing',function(e){if(__rfOriginalSuspended)stopOriginal(__rfNativePosition);},true);document.addEventListener('visibilitychange',function(){if(__rfOriginalSuspended)stopOriginal(__rfNativePosition);},true);window.addEventListener('pageshow',function(){if(__rfOriginalSuspended)stopOriginal(__rfNativePosition);},true);" +
                "window.addEventListener('message',function(e){try{if(e.data&&e.data.__rufilmStopOriginal){var p=e.data.__rufilmPosition;if(typeof p==='number'&&isFinite(p)&&p>=0)__rfNativePosition=p;stopOriginal();[150,650,1400,2500].forEach(function(ms){setTimeout(function(){if(__rfOriginalSuspended)stopOriginal();},ms);});}else if(e.data&&e.data.__rufilmResumeOriginal){resumeOriginal(e.data.__rufilmPosition);}}catch(x){}});" +
                "function epText(e){return (e.innerText||e.textContent||'').replace(/\\s+/g,' ').trim();}" +
                "function epPath(e){if(!e||!e.parentElement)return '';if(e.id)return '#'+CSS.escape(e.id);var a=[],n=e;while(n&&n.nodeType===1&&n!==n.ownerDocument.documentElement){var t=n.tagName.toLowerCase(),k=1,p=n;while((p=p.previousElementSibling))if(p.tagName===n.tagName)k++;a.unshift(t+':nth-of-type('+k+')');n=n.parentElement;}return 'html>'+a.join('>');}" +
                "function epVisible(e){try{var r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>0&&r.height>0&&s.display!=='none'&&s.visibility!=='hidden'&&s.opacity!=='0';}catch(x){return false;}}" +
                "async function epScan(frameIndex){var out=[],sels=[].slice.call(document.querySelectorAll('select'));sels.forEach(function(x,i){if(!x.options||x.options.length<2)return;var p=x.parentElement,meta=[x.name,x.id,x.className,x.getAttribute('aria-label'),x.getAttribute('title'),p?epText(p):''].join(' ').toLowerCase(),o=[].map.call(x.options,function(q){return {text:epText(q),value:q.value,selected:q.selected};}),words=o.map(function(q){return q.text;}).join(' ').toLowerCase(),kind=/season|сезон/.test(meta+' '+words)?'season':(/episode|серия|эпизод/.test(meta+' '+words)?'episode':'');if(kind)out.push({frameIndex:frameIndex,index:i,kind:kind,selectedText:o[x.selectedIndex]?o[x.selectedIndex].text:'',options:o});});" +
                "for(var kind of ['season','episode']){if(out.some(function(x){return x.kind===kind;}))continue;var re=kind==='season'?/^сезон\\s*[:№]?\\s*\\d+$/i:/^(серия|эпизод)\\s*[:№]?\\s*\\d+$/i,tr=[].slice.call(document.querySelectorAll('button,[role=combobox],[aria-haspopup],[class*=select],[class*=dropdown]')).filter(function(x){return epVisible(x)&&re.test(epText(x))&&epText(x).length<40;});if(!tr.length)continue;var trigger=tr[0],selected=epText(trigger);try{trigger.click();}catch(x){}await new Promise(function(r){setTimeout(r,160);});" +
                "var optRe=/^(?:(?:серия|эпизод)\\s*)?\\d+(?:\\s*(?:серия|эпизод))?$/i,nodes=[].slice.call(document.querySelectorAll('[role=option],[role=menuitem],li,button,[class*=option],[class*=item],span,div')).filter(function(x){return epVisible(x)&&x.children.length<=1&&epText(x).length<24&&optRe.test(epText(x));}),groups=[];nodes.forEach(function(x){var p=x.parentElement;if(!p)return;var count=nodes.filter(function(y){return y.parentElement===p;}).length;if(count>=2&&!groups.some(function(g){return g.el===p;}))groups.push({el:p,count:count});});groups.sort(function(a,b){return b.count-a.count;});var pool=groups.length?nodes.filter(function(x){return x.parentElement===groups[0].el;}):nodes,options=[];pool.forEach(function(x){var t=epText(x),p=epPath(x),num=(t.match(/\\d+/)||[])[0],sel=(selected.match(/\\d+/)||[])[0];if(p&&!options.some(function(o){return o.path===p;}))options.push({text:t,value:num||t,path:p,selected:!!num&&num===sel});});if(options.length)out.push({frameIndex:frameIndex,index:-1,kind:kind,custom:true,selectedText:selected,options:options});try{trigger.click();}catch(x){}await new Promise(function(r){setTimeout(r,40);});}return out;}" +
                "window.addEventListener('message',function(e){try{var d=e.data||{};if(d.__rfGetEpisodeSelectors){var fp=Array.isArray(d.framePath)?d.framePath:(d.frameIndex>=0?[d.frameIndex]:[]);epScan(fp.length?fp[fp.length-1]:-1).then(function(a){a.forEach(function(x){x.framePath=fp;x.frameIndex=fp.length?fp[0]:-1;});try{e.source.postMessage({__rfEpisodeSelectors:a},'*');}catch(x){}});}if(d.__rfEpisodeSelect){var q=d.__rfEpisodeSelect;if(q.index>=0){var s=document.querySelectorAll('select')[q.index];if(s){s.value=q.value;s.dispatchEvent(new Event('input',{bubbles:true}));s.dispatchEvent(new Event('change',{bubbles:true}));}}else{var n=document.querySelector(q.value);if(n)n.click();}}}catch(x){}});" +
                "}catch(e){}})();";

            String allohaEpisodeJs =
                "(function(){try{var host=String(location.hostname||'').toLowerCase();" +
                "if(!/(^|\\.)stravers\\.live$/.test(host)||window.__rfAllohaEpisodeBridge)return;" +
                "window.__rfAllohaEpisodeBridge=true;window.addEventListener('message',function(e){try{" +
                "var d=e.data||{};if(!d.__rfAllohaEpisodeRequest||e.source!==window.parent)return;" +
                "var parentHost='';try{parentHost=new URL(e.origin).hostname.toLowerCase();}catch(x){}" +
                "if(!/(^|\\.)rufilmtv\\.tv$/.test(parentHost))return;" +
                "var id=String(d.mediaId||'');if(!/^\\d+$/.test(id))return;" +
                "var form=new URLSearchParams();form.set('token',String(d.token||''));form.set('av1','true');form.set('autoplay','0');" +
                "if(d.refToken)form.set('_ref',String(d.refToken));if(d.loadId)form.set('lid',String(d.loadId));" +
                "fetch('/bnsi/movies/'+encodeURIComponent(id),{method:'POST',credentials:'same-origin',cache:'no-store'," +
                "headers:{'Accept':'*/*','X-Requested-With':'XMLHttpRequest','Content-Type':'application/x-www-form-urlencoded; charset=UTF-8'}," +
                "body:form.toString()}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.json();}).then(function(data){" +
                "var sources=Array.isArray(data.hlsSource)?data.hlsSource:[],quality=null;" +
                "for(var i=0;i<sources.length;i++){if(sources[i]&&sources[i].quality){quality=sources[i].quality;break;}}" +
                "if(!quality)throw new Error('HLS quality map missing');var url='';" +
                "['1080','720','480','360'].some(function(k){var v=quality[k];if(typeof v==='string'&&v){url=v.split(/\\s+or\\s+/)[0].trim();return !!url;}return false;});" +
                "if(!/^https?:\\/\\//i.test(url)||!/(\\.m3u8|\\.mpd)(?:[?#]|$)/i.test(url))throw new Error('Playable manifest missing');" +
                "var bridge=window.RuFilmCapture;if(bridge&&bridge.postMessage)bridge.postMessage(JSON.stringify({" +
                "url:url,referer:String(location.href||''),userAgent:String(navigator.userAgent||''),kind:'alloha-episode-response'}));" +
                "}).catch(function(err){try{var bridge=window.RuFilmCapture;if(bridge&&bridge.postMessage)bridge.postMessage(JSON.stringify({" +
                "kind:'alloha-episode-error',error:String(err&&err.message||err).slice(0,160)}));}catch(x){}});" +
                "}catch(x){}},true); }catch(e){}})();";
            String vgtrkJs =
                "(function(){try{if(location.hostname!=='player.smotrim.ru'||window.__rfVgtrkHlsInstalled)return;" +
                "window.__rfVgtrkHlsInstalled=true;var master='',selection='';" +
                "function send(){if(!master||!selection)return;try{var b=window.RuFilmCapture;if(b&&b.postMessage)b.postMessage(JSON.stringify({kind:'vgtrk-selected-hls',url:master,selection:selection}));}catch(e){}}" +
                "function remember(url,body){try{var u=new URL(url,location.href);if(u.protocol!=='https:'||u.hostname!=='vod.smotrim.ru'||!u.pathname.toLowerCase().endsWith('.m3u8'))return;" +
                "if(typeof body!=='string'||body.indexOf('#EXTM3U')!==0||body.indexOf('#EXT-X-STREAM-INF:')<0||body.indexOf('#EXT-X-SESSION-KEY:')>=0)return;master=u.href;send();}catch(e){}}" +
                "window.addEventListener('message',function(e){try{if(e.source!==parent||new URL(e.origin).hostname!=='rufilmtv.tv')return;var d=e.data||{};if(typeof d.__rfVgtrkSelection!=='string'||d.__rfVgtrkSelection.length!==36)return;selection=d.__rfVgtrkSelection;send();}catch(x){}});" +
                "var oldFetch=window.fetch;if(oldFetch)window.fetch=function(){return oldFetch.apply(this,arguments).then(function(r){try{var u=new URL(r.url,location.href);if(r.ok&&u.hostname==='vod.smotrim.ru'&&u.pathname.toLowerCase().endsWith('.m3u8'))r.clone().text().then(function(t){remember(r.url,t);}).catch(function(){});}catch(e){}return r;});};" +
                "var oldOpen=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(){this.addEventListener('load',function(){try{if(this.status>=200&&this.status<300&&(!this.responseType||this.responseType==='text'))remember(this.responseURL,this.responseText);}catch(e){}});return oldOpen.apply(this,arguments);};" +
                "}catch(e){}})();";
            String okDashJs =
                "(function(){try{if(!/(^|\\.)(ok\\.ru|odnoklassniki\\.ru)$/.test(location.hostname)||window.__rfOkDashInstalled)return;" +
                "window.__rfOkDashInstalled=true;var manifest='',selection='',stages={};" +
                "function diag(s){if(stages[s])return;stages[s]=true;try{var b=window.RuFilmCapture;if(b&&b.postMessage)b.postMessage(JSON.stringify({kind:'ok-dash-diagnostic',stage:s}));}catch(e){}}" +
                "diag('installed');" +
                "var okOriginalStopped=false;function quietOriginal(){if(!selection)return;try{var a=Array.from(document.querySelectorAll('video,audio'));a.forEach(function(v){try{if(!v.muted)v.muted=true;if(v.volume!==0)v.volume=0;if(okOriginalStopped&&!v.paused)v.pause();}catch(x){}});if(a.length&&a.every(function(v){return v.muted&&v.volume===0;}))diag('original-muted');if(okOriginalStopped&&a.length&&a.every(function(v){return v.paused&&v.muted&&v.volume===0;}))diag('original-stopped');}catch(x){}}" +
                "['play','playing','volumechange','loadedmetadata'].forEach(function(k){document.addEventListener(k,quietOriginal,true);});" +
                "function watchOk(){try{if(document.documentElement&&!window.__rfOkQuietObserver){window.__rfOkQuietObserver=new MutationObserver(quietOriginal);window.__rfOkQuietObserver.observe(document.documentElement,{childList:true,subtree:true});}}catch(x){}}watchOk();document.addEventListener('DOMContentLoaded',watchOk,{once:true});" +
                "function emit(){if(!manifest||!selection)return;try{var b=window.RuFilmCapture;if(b&&b.postMessage){diag('bridge-submit');b.postMessage(JSON.stringify({kind:'ok-selected-dash',url:manifest,selection:selection}));}}catch(e){}}" +
                "function eligible(url,mime){try{var u=new URL(url,location.href);var trusted=u.protocol==='https:'&&/(^|\\.)okcdn\\.ru$/.test(u.hostname);if(!trusted)return false;diag('cdn-response');var ok=String(mime||'').toLowerCase().split(';')[0].trim()==='application/dash+xml';if(!ok)diag('mime-rejected');return ok;}catch(e){return false;}}" +
                "function remember(url,body){try{if(typeof body!=='string'||body.length>2000000||!/<MPD(?:\\s|>)/i.test(body) ){diag('body-rejected');return;}if(/ContentProtection|cenc:pssh/i.test(body)){diag('protected-content');return;}diag('manifest-valid');manifest=new URL(url,location.href).href;emit();}catch(e){}}" +
                "window.addEventListener('message',function(e){try{if(e.source!==parent||!/(^|\\.)rufilmtv\\.tv$/.test(new URL(e.origin).hostname))return;var d=e.data||{};if(selection&&d.__rfOkDashStop===selection){okOriginalStopped=true;quietOriginal();return;}if(typeof d.__rfOkDashSelection!=='string'||d.__rfOkDashSelection.length!==36)return;if(selection!==d.__rfOkDashSelection){selection=d.__rfOkDashSelection;okOriginalStopped=false;}quietOriginal();diag('selection-received');emit();}catch(x){}});" +
                "var f=window.fetch;if(f)window.fetch=function(){return f.apply(this,arguments).then(function(r){try{if(r.ok&&eligible(r.url,r.headers.get('Content-Type')))r.clone().text().then(function(t){remember(r.url,t);}).catch(function(){diag('body-read-error');});}catch(e){}return r;});};" +
                "var o=XMLHttpRequest.prototype.open;XMLHttpRequest.prototype.open=function(){this.addEventListener('load',function(){try{if(this.status>=200&&this.status<300&&eligible(this.responseURL,this.getResponseHeader('Content-Type'))&&(!this.responseType||this.responseType==='text'))remember(this.responseURL,this.responseText);}catch(e){}});return o.apply(this,arguments);};" +
                "}catch(e){}})();";
            WebViewCompat.addDocumentStartJavaScript(target, js + allohaEpisodeJs + vgtrkJs + okDashJs, Collections.singleton("*"));
            android.util.Log.i("RuFilmMX", "Cross-frame WebSocket/media capture installed");
        } catch (Exception e) {
            android.util.Log.e("RuFilmMX", "Cross-frame capture installation failed", e);
        }
    }

"""
if "private void installCrossFrameMediaCapture" not in s:
    marker = "    private class PlayerBridge {"
    if marker not in s:
        raise SystemExit("Missing PlayerBridge insertion anchor")
    s = s.replace(marker, java + marker, 1)

# Add the iframe origin required by some external stream servers.
origin_old = '        if (referer != null && !referer.isEmpty()) headers.put("Referer", referer);'
origin_new = origin_old + """
        try {
            Uri ref = Uri.parse(referer);
            if (ref.getScheme() != null && ref.getAuthority() != null)
                headers.put("Origin", ref.getScheme() + "://" + ref.getAuthority());
        } catch (Exception ignored) { }"""
once(origin_old, origin_new, "Origin header for external player handoff")

path.write_text(s, encoding="utf-8")
print("Patched", path)
