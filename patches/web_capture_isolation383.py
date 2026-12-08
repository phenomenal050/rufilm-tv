#!/usr/bin/env python3
"""Privacy and original-only playback experiment. Preserve WebView security and access policies."""
from pathlib import Path
import re
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")

def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Expected exactly one anchor: "+a[:100])
    s=s.replace(a,b,1)

# Remove the runtime registration of the legacy document-start capture script.
once("installCrossFrameMediaCapture(web);","/* WEB375: legacy media capture is not registered. */")
# No media URL collection in resource callbacks or JS bridge.
once("captureMediaRequest(request);","/* WEB375: no media request collection. */")
def guard(pattern, statement):
    global s
    s,n=re.subn(pattern,lambda m:m.group(0)+"\n        if (true) { "+statement+" }",s,count=1)
    if n!=1: raise SystemExit("Missing guard anchor: "+pattern)
guard(r'private\s+void\s+captureMediaRequest\s*\(WebResourceRequest request\)\s*\{',"return;")
guard(r'@JavascriptInterface\s+public\s+void\s+captureMxMedia\s*\(String url, String referer, String userAgent\)\s*\{',"return;")
guard(r'private\s+boolean\s+launchCapturedMedia\s*\(\)\s*\{',"return false;")
guard(r'private\s+void\s+startMedia3FromFullscreenButton\s*\(\)\s*\{',
      'Toast.makeText(this,"Диагностика 384: используйте оригинальный плеер",Toast.LENGTH_SHORT).show(); return;')
# Defense in depth: remove path/header data from dormant legacy capture diagnostics.
s,n=re.subn(r'android\.util\.Log\.i\("RuFilmTV-DIAG", "Media capture source=[\s\S]*? \+ "\]"\);',
            'android.util.Log.i("RuFilmTV-DIAG", "WEB375_LEGACY_CAPTURE_DISABLED");',s)
if n!=2: raise SystemExit("Expected two legacy capture diagnostics, found "+str(n))
once("android.webkit.WebView.setWebContentsDebuggingEnabled(true);",
     "android.webkit.WebView.setWebContentsDebuggingEnabled(false);")
# Observe errors without changing the request/response. Never log URL, reason, headers or cookies.
once("public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse response) {",
     """public void onReceivedHttpError(WebView view, WebResourceRequest request, WebResourceResponse response) {
                if(request!=null && response!=null)
                    android.util.Log.i("RuFilmTV-DIAG","WEB375_HTTP status="+response.getStatusCode()+" mainFrame="+request.isForMainFrame());""")
once("public void onReceivedError(WebView view, WebResourceRequest request, android.webkit.WebResourceError error) {",
     """public void onReceivedError(WebView view, WebResourceRequest request, android.webkit.WebResourceError error) {
                if(request!=null && error!=null)
                    android.util.Log.i("RuFilmTV-DIAG","WEB375_RESOURCE code="+error.getErrorCode()+" mainFrame="+request.isForMainFrame());""")
once("public void onReceivedSslError(WebView view, android.webkit.SslErrorHandler handler, android.net.http.SslError error) {",
     """public void onReceivedSslError(WebView view, android.webkit.SslErrorHandler handler, android.net.http.SslError error) {
                if(error!=null)
                    android.util.Log.i("RuFilmTV-DIAG","WEB375_SSL code="+error.getPrimaryError());""")
assert "handler.cancel();" in s


# Prevent legacy launch/sync paths from acting on stale candidates.
guard(r'public\s+static\s+void\s+syncOriginalPlayback\s*\(long positionMs, boolean nativeActive\)\s*\{',"return;")
guard(r'private\s+void\s+armMxPlayIntent\s*\(\)\s*\{',"return;")
guard(r'private\s+void\s+installOkTripleTapFullscreenSupport\s*\(\)\s*\{',"return;")
s=s.replace("WEB375_HTTP","WEB383_HTTP").replace("WEB375_RESOURCE","WEB383_RESOURCE").replace("WEB375_SSL","WEB383_SSL")
# Match the original-only Build377 UI observer behavior; retain mark() and navigation.
once('"installMxOffer();mark();if(!window.__rufilmTvDpadObserver', '"mark();if(!window.__rufilmTvDpadObserver')
once('queued=false;installMxOffer();mark();','queued=false;mark();')
s=s.replace("WEB383_HTTP","WEB384_HTTP").replace("WEB383_RESOURCE","WEB384_RESOURCE").replace("WEB383_SSL","WEB384_SSL")
p.write_text(s,encoding="utf-8")
print("WEB384 legacy media offers disabled; navigation observer retained.")
