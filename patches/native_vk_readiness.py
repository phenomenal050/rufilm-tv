#!/usr/bin/env python3
"""Read-only readiness diagnostics. No playback or source-selection changes."""
from pathlib import Path
import sys

p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Readiness anchor missing or ambiguous: "+a[:120])
    s=s.replace(a,b,1)

once('" frameReady="+nativeVkFrameIsolated+', '" frameIsolated="+nativeVkFrameIsolated+')
once('                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_AUTOPLAY_ARMED index=" + frameIndex + " freshFrame=true");',
     '''                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_AUTOPLAY_ARMED index=" + frameIndex + " freshFrame=true");
                observeNativeVkWidgetReadiness(selection, page, frameIndex, 0, "");''')

# Observe an existing opt-in widget API only. Never modify the embed URL,
# load extra scripts, invoke playback, inspect cross-origin contents, or
# use the diagnostic result to change the existing playback route.
anchor='    private void startNativeFrameSource(int frameIndex, String provider) {'
methods=r'''    private void observeNativeVkWidgetReadiness(String selection, String page, int index,
                                                int attempt, String previous) {
        final WebView view = web;
        if (view == null || !selection.equals(nativeVkSelectionToken) ||
            !java.util.Objects.equals(page, view.getUrl()) || !nativeVkConnectionOpen() ||
            nativeVkHandoffStarted || attempt >= 30) return;
        final String js = "(function(i,token){try{" +
            "var r=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var f=r&&r.querySelectorAll('iframe')[i];if(!f)return 'frame-missing';" +
            "var u=new URL(f.getAttribute('src')||'',location.href);" +
            "if(u.protocol!=='https:'||!/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)||u.pathname!=='/video_ext.php')return 'not-widget';" +
            "if(u.searchParams.get('js_api')!=='1')return 'api-not-enabled';" +
            "if(!window.VK||typeof window.VK.VideoPlayer!=='function')return 'api-unavailable';" +
            "var p=window.__rfVkReadyObservation;" +
            "if(!p||p.token!==token||p.frame!==f){" +
            "if(p&&p.player&&typeof p.player.off==='function'){try{p.player.off('inited',p.init);p.player.off('started',p.start);p.player.off('error',p.error);}catch(e){}}" +
            "p={token:token,frame:f,status:'awaiting-event'};" +
            "window.__rfVkReadyObservation=p;p.player=window.VK.VideoPlayer(f);" +
            "p.init=function(){if(p.status!=='started')p.status='inited';};" +
            "p.start=function(){p.status='started';};p.error=function(){p.status='error';};" +
            "p.player.on('inited',p.init);p.player.on('started',p.start);p.player.on('error',p.error);" +
            "}return p.status;}catch(e){return 'observer-unavailable';}})("+
            index+","+org.json.JSONObject.quote(selection)+")";
        view.evaluateJavascript(js, raw -> {
            if (view != web || !selection.equals(nativeVkSelectionToken) ||
                !java.util.Objects.equals(page, view.getUrl()) || !nativeVkConnectionOpen() ||
                nativeVkHandoffStarted) return;
            String value = "unknown";
            try {
                Object parsed = new org.json.JSONTokener(raw == null ? "\"unknown\"" : raw).nextValue();
                if (parsed instanceof String) value = (String) parsed;
            } catch (Exception ignored) {}
            final String state = java.util.Arrays.asList("frame-missing","not-widget","api-not-enabled",
                "api-unavailable","awaiting-event","inited","started","error","observer-unavailable").contains(value)
                ? value : "unknown";
            if (!state.equals(previous)) android.util.Log.i("RuFilmTV-DIAG",
                "NATIVE_VK_WIDGET_READINESS index="+index+" state="+state+" observedAtMs="+
                android.os.SystemClock.elapsedRealtime());
            if ("started".equals(state) || "error".equals(state) ||
                "api-not-enabled".equals(state) || "not-widget".equals(state)) return;
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(
                () -> observeNativeVkWidgetReadiness(selection,page,index,attempt+1,state),2000L);
        });
    }

'''
once(anchor,methods+anchor)
p.write_text(s,encoding="utf-8")
print("VK widget readiness observation patched.")
