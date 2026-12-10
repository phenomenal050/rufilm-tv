from pathlib import Path
import re
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
# Preserve existing error callbacks when present, adding observation only.
def callback(name, args, body, fallback):
    global s
    pat=r'(public\s+void\s+'+name+r'\s*\('+args+r'\)\s*\{)'
    m=re.search(pat,s)
    if m:
        s=s[:m.end()]+"\n                "+body(m)+s[m.end():]
    else:
        # If a different signature exists, fail closed rather than introduce a duplicate.
        if re.search(r'public\s+void\s+'+name+r'\s*\(',s):
            raise SystemExit("Unexpected callback signature: "+name)
        anchor="web.setWebViewClient(new WebViewClient(){"
        if anchor not in s:
            anchor="web.setWebViewClient(new WebViewClient() {"
        once(anchor,anchor+"\n"+fallback)
callback("onReceivedHttpError",r'WebView\s+(\w+)\s*,\s*(?:android\.webkit\.)?WebResourceRequest\s+(\w+)\s*,\s*(?:android\.webkit\.)?WebResourceResponse\s+(\w+)',
 lambda m:"diagnosticHttp406("+m.group(2)+", "+m.group(3)+".getStatusCode());",
 '''            @Override public void onReceivedHttpError(WebView view, android.webkit.WebResourceRequest request, android.webkit.WebResourceResponse errorResponse) {
                diagnosticHttp406(request, errorResponse.getStatusCode());
                super.onReceivedHttpError(view, request, errorResponse);
            }''')
callback("onReceivedError",r'WebView\s+(\w+)\s*,\s*(?:android\.webkit\.)?WebResourceRequest\s+(\w+)\s*,\s*(?:android\.webkit\.)?WebResourceError\s+(\w+)',
 lambda m:"diagnosticLoad406("+m.group(2)+", "+m.group(3)+".getErrorCode());",
 '''            @Override public void onReceivedError(WebView view, android.webkit.WebResourceRequest request, android.webkit.WebResourceError error) {
                diagnosticLoad406(request, error.getErrorCode());
                super.onReceivedError(view, request, error);
            }''')
once("                MainActivity.this.installPremiumTopNavigation();",'''                MainActivity.this.installPremiumTopNavigation();
                android.util.Log.i("RuFilmTV-Test406", "Page finished category=" + diagnosticCategory406(url == null ? null : android.net.Uri.parse(url)));''')
once("    private void showAppMenu() {",'''    // Read-only, coarse diagnostics. Never log paths, query strings or headers.
    private static String diagnosticCategory406(android.net.Uri uri) {
        String host = uri == null ? null : uri.getHost();
        if (host == null) return "unknown";
        host = host.toLowerCase(java.util.Locale.ROOT);
        if (host.equals("alloha.tv") || host.endsWith(".alloha.tv")) return "Alloha";
        if (host.equals("rufilmtv.tv") || host.endsWith(".rufilmtv.tv")) return "RuFilmTV";
        return "other";
    }
    private static void diagnosticHttp406(android.webkit.WebResourceRequest request, int status) {
        if (request == null) return;
        android.util.Log.i("RuFilmTV-Test406", "HTTP " + status + " category=" + diagnosticCategory406(request.getUrl()) + " mainFrame=" + request.isForMainFrame());
    }
    private static void diagnosticLoad406(android.webkit.WebResourceRequest request, int code) {
        if (request == null) return;
        android.util.Log.i("RuFilmTV-Test406", "WebView error=" + code + " category=" + diagnosticCategory406(request.getUrl()) + " mainFrame=" + request.isForMainFrame());
    }

    private void showAppMenu() {''')
p.write_text(s,encoding="utf-8")
