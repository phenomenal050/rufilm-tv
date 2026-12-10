from pathlib import Path
import json
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once("                MainActivity.this.installPremiumTopNavigation();",'''                MainActivity.this.installPremiumTopNavigation();
                installVideoEventObserver408(view);''')
once('        @android.webkit.JavascriptInterface public String ping() { return "ok"; }','''        @android.webkit.JavascriptInterface public String ping() { return "ok"; }
        private long window408;
        private int count408;
        @android.webkit.JavascriptInterface public synchronized void videoEvent408(String event) {
            if (event == null) return;
            switch (event) {
                case "loadedmetadata": case "playing": case "pause": case "waiting":
                case "stalled": case "ended": case "error": break;
                default: return;
            }
            long now = android.os.SystemClock.elapsedRealtime();
            if (now - window408 >= 60000L) { window408 = now; count408 = 0; }
            if (count408 >= 60) return;
            count408++;
            // Bridge callers are not authenticated; this is diagnostic telemetry only.
            android.util.Log.i("RuFilmTV-Test408", "HTML5 event=" + event);
        }''')
js="""(function(){try{
if(window.top!==window||location.protocol!=='https:'||
(location.hostname!=='rufilmtv.tv'&&location.hostname!=='www.rufilmtv.tv'))return 0;
if(!window.__rfPassiveObserver408){
['loadedmetadata','playing','pause','waiting','stalled','ended','error'].forEach(function(name){
document.addEventListener(name,function(e){
if(e.target instanceof HTMLVideoElement){
try{RuFilmDiagnostic405.videoEvent408(name);}catch(ignore){}
}
},true);
});
window.__rfPassiveObserver408=true;
}
return document.querySelector('video')?2:1;
}catch(e){return -1;}})()"""
method='''    // Observes only the current top-level document. No iframe or media source access.
    private void installVideoEventObserver408(WebView view) {
        if (view == null) return;
        view.evaluateJavascript('''+json.dumps(js)+''', result -> {
            String state = "2".equals(result) ? "installed_video_present" :
                ("1".equals(result) ? "installed_no_top_level_video" :
                ("0".equals(result) ? "outside_scope" : "unavailable"));
            android.util.Log.i("RuFilmTV-Test408", "Observer " + state);
        });
    }

    private void showAppMenu() {'''
once("    private void showAppMenu() {",method)
p.write_text(s,encoding="utf-8")
