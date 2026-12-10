from pathlib import Path
import re
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
pattern=r'(\s*web\.setWebViewClient\(new WebViewClient\(\)\s*\{)'
s,n=re.subn(pattern,lambda m:'\n        web.addJavascriptInterface(new DiagnosticBridge405(), "RuFilmDiagnostic405");'+m.group(1),s,count=1)
if n!=1: raise SystemExit("WebViewClient anchor missing")
once("                MainActivity.this.installPremiumTopNavigation();",'''                MainActivity.this.installPremiumTopNavigation();
                if (url != null) {
                    android.net.Uri page = android.net.Uri.parse(url);
                    String host = page.getHost();
                    if ("https".equalsIgnoreCase(page.getScheme()) && ("rufilmtv.tv".equalsIgnoreCase(host) || "www.rufilmtv.tv".equalsIgnoreCase(host))) {
                        view.evaluateJavascript("(function(){try{return (location.hostname==='rufilmtv.tv'||location.hostname==='www.rufilmtv.tv')&&location.protocol==='https:'&&RuFilmDiagnostic405.ping()==='ok';}catch(e){return false;}})()", result ->
                            android.util.Log.i("RuFilmTV-Test405", "Diagnostic bridge ping=" + ("true".equals(result) ? "OK" : "FAIL")));
                    }
                }''')
once("    private void showAppMenu() {",'''    // Deliberately inert even when called by an embedded page.
    // No data access, network operations, player commands or logging from the exposed method.
    private static final class DiagnosticBridge405 {
        @android.webkit.JavascriptInterface public String ping() { return "ok"; }
    }

    private void showAppMenu() {''')
p.write_text(s,encoding="utf-8")
