from pathlib import Path
import json
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once("                installVideoEventObserver408(view);",'''                installVideoEventObserver408(view);
                installIframeObserver409(view);''')
once('        @android.webkit.JavascriptInterface public String ping() { return "ok"; }','''        @android.webkit.JavascriptInterface public String ping() { return "ok"; }
        private long window409;
        private int count409;
        @android.webkit.JavascriptInterface public synchronized void iframeEvent409(String event) {
            if (event == null) return;
            switch (event) {
                case "present_alloha": case "present_other": case "present_same_origin":
                case "load_alloha": case "load_other": case "load_same_origin": break;
                default: return;
            }
            long now = android.os.SystemClock.elapsedRealtime();
            if (now - window409 >= 60000L) { window409 = now; count409 = 0; }
            if (count409 >= 60) return;
            count409++;
            android.util.Log.i("RuFilmTV-Test409", "Iframe " + event);
        }''')
js="""(function(){try{
if(window.top!==window||location.protocol!=='https:'||
(location.hostname!=='rufilmtv.tv'&&location.hostname!=='www.rufilmtv.tv'))return 0;
function category(f){
try{
var u=new URL(f.getAttribute('src')||'about:blank',location.href);
if(u.protocol==='https:'&&(u.hostname==='alloha.tv'||u.hostname.endsWith('.alloha.tv')))return 'alloha';
if(u.origin===location.origin)return 'same_origin';
}catch(ignore){}
return 'other';
}
function report(kind,f){try{RuFilmDiagnostic405.iframeEvent409(kind+'_'+category(f));}catch(ignore){}}
if(!window.__rfPassiveIframe409){
document.addEventListener('load',function(e){
if(e.target instanceof HTMLIFrameElement)report('load',e.target);
},true);
window.__rfPassiveIframe409=true;
}
var frames=document.querySelectorAll('iframe');
var seen={};
for(var i=0;i<Math.min(frames.length,100);i++){
var c=category(frames[i]);
if(!seen[c]){report('present',frames[i]);seen[c]=true;}
}
return frames.length?2:1;
}catch(e){return -1;}})()"""
method='''    // Read only iframe element metadata; never access child frame documents.
    private void installIframeObserver409(WebView view) {
        if (view == null) return;
        view.evaluateJavascript('''+json.dumps(js)+''', result -> {
            String state = "2".equals(result) ? "installed_iframes_present" :
                ("1".equals(result) ? "installed_no_iframes" :
                ("0".equals(result) ? "outside_scope" : "unavailable"));
            android.util.Log.i("RuFilmTV-Test409", "Observer " + state);
        });
    }

    private void showAppMenu() {'''
once("    private void showAppMenu() {",method)
p.write_text(s,encoding="utf-8")
