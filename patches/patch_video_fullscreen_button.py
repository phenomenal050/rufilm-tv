#!/usr/bin/env python3
"""Add a native app-level button that expands the embedded video frame."""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit(f"Required fullscreen-button anchor missing: {label}")
    s = s.replace(old, new, 1)

once(
    "    private Button cleanButton, filterButton, playerButton, moreButton, refreshButton;",
    "    private Button cleanButton, filterButton, playerButton, moreButton, refreshButton;\n"
    "    private View appHeader, appTitleBar;\n"
    "    private Button videoFullscreenButton, exitVideoFullscreenButton;\n"
    "    private FrameLayout videoFullscreenOverlay;\n"
    "    private int savedVideoFullscreenUi = 0;\n"
    "    private boolean videoFullscreenMode = false;\n"
    "    private WebView chromiumPlayerWebView;\n"
    "    private FrameLayout chromiumPlayerOverlay;\n"
    "    private View chromiumCustomView;\n"
    "    private WebChromeClient.CustomViewCallback chromiumCustomViewCallback;\n"
    "    private int savedChromiumSystemUi = 0;",    "fullscreen state fields")

once(
    '        Button search=button("⌕",true);search.setTextSize(20);search.setOnClickListener(v->searchDialog());',
    '        videoFullscreenButton=button("⛶",true);videoFullscreenButton.setTextSize(20);\n'
    '        videoFullscreenButton.setContentDescription("Открыть OK.ru в Chromium-плеере");\n'
    '        videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());\n'
    '        LinearLayout.LayoutParams vfp=new LinearLayout.LayoutParams(dp(48),dp(42));vfp.leftMargin=dp(6);header.addView(videoFullscreenButton,vfp);\n'
    '        Button search=button("⌕",true);search.setTextSize(20);search.setOnClickListener(v->searchDialog());',
    "fullscreen header button")
once("        root.addView(header);", "        appHeader=header;\n        root.addView(header);", "save header")
once("        root.addView(bar);", "        appTitleBar=bar;\n        root.addView(bar);", "save title bar")

methods = r'''    // Dedicated Chromium-backed screen for the original OK.ru/VK embed.
    // This deliberately bypasses media URL extraction and Media3 handoff.
    private void startMedia3FromFullscreenButton() {
        if (chromiumPlayerOverlay != null || web == null) return;
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = true;
        final String js = "(function(){try{" +
            "var all=[].slice.call(document.querySelectorAll('iframe'));var a=all.map(function(f){try{" +
            "var raw=f.getAttribute('src')||f.getAttribute('data-src')||f.getAttribute('data-original')||f.src||'';" +
            "var u=new URL(raw,location.href),h=u.hostname.toLowerCase(),p=u.pathname+u.search,r=f.getBoundingClientRect();" +
            "if(!raw||r.width<160||r.height<90)return null;" +
            "if((h==='ok.ru'||h.endsWith('.ok.ru'))&&( /video|embed/i.test(p)||true))return {url:u.href,area:r.width*r.height,kind:2};" +
            "if((h==='vk.com'||h.endsWith('.vk.com'))&&/video_ext/i.test(p))return {url:u.href,area:r.width*r.height,kind:1};" +
            "return null;}catch(e){return null;}}).filter(Boolean);" +
            "a.sort(function(x,y){return y.kind-x.kind||y.area-x.area;});" +
            "if(a.length)return a[0].url;" +
            "if((location.hostname==='ok.ru'||location.hostname.endsWith('.ok.ru'))&&/video|embed/i.test(location.pathname+location.search))return location.href;" +
            "return ''; }catch(e){return '';}})()";
        web.evaluateJavascript(js, raw -> {
            String target = "";
            try {
                Object value = new org.json.JSONTokener(raw == null ? "\"\"" : raw).nextValue();
                if (value instanceof String) target = (String)value;
            } catch (Exception ignored) { }
            if (target == null || target.isEmpty()) {
                mxOfferTriggered = false;
                Toast.makeText(this, "На странице не найден встроенный плеер OK.ru", Toast.LENGTH_LONG).show();
                return;
            }
            openChromiumPlayer(target, web.getUrl());
        });
    }

    private void openChromiumPlayer(String targetUrl, String refererUrl) {
        if (chromiumPlayerOverlay != null || isFinishing()) return;
        try {
            android.net.Uri uri = android.net.Uri.parse(targetUrl);
            String host = uri.getHost();
            String h = host == null ? "" : host.toLowerCase(java.util.Locale.ROOT);
            if (!(h.equals("ok.ru") || h.endsWith(".ok.ru") || h.equals("vk.com") || h.endsWith(".vk.com"))) {
                mxOfferTriggered = false;
                Toast.makeText(this, "Разрешены только видеоплееры OK.ru/VK", Toast.LENGTH_LONG).show();
                return;
            }
            savedChromiumSystemUi = getWindow().getDecorView().getSystemUiVisibility();
            getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_LAYOUT_STABLE |
                View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            FrameLayout decor = (FrameLayout)getWindow().getDecorView();
            chromiumPlayerOverlay = new FrameLayout(this);
            chromiumPlayerOverlay.setBackgroundColor(android.graphics.Color.BLACK);
            decor.addView(chromiumPlayerOverlay, new FrameLayout.LayoutParams(-1, -1));

            chromiumPlayerWebView = new WebView(this);
            chromiumPlayerWebView.setBackgroundColor(android.graphics.Color.BLACK);
            chromiumPlayerWebView.setFocusable(true);
            chromiumPlayerWebView.setFocusableInTouchMode(true);
            chromiumPlayerWebView.setWebViewClient(new android.webkit.WebViewClient() {
                @Override public boolean shouldOverrideUrlLoading(WebView view, android.webkit.WebResourceRequest request) {
                    String target = request == null || request.getUrl() == null ? "" : request.getUrl().toString();
                    String nextHost = android.net.Uri.parse(target).getHost();
                    String next = nextHost == null ? "" : nextHost.toLowerCase(java.util.Locale.ROOT);
                    return !(next.equals("ok.ru") || next.endsWith(".ok.ru") || next.equals("vk.com") ||
                        next.endsWith(".vk.com") || next.endsWith(".okcdn.ru") || next.endsWith(".vkuser.net") ||
                        next.endsWith(".mycdn.me") || next.endsWith(".vk-cdn.net") || next.endsWith(".vkuseraudio.net"));
                }
                @Override public void onReceivedError(WebView view, android.webkit.WebResourceRequest request, android.webkit.WebResourceError error) {
                    if (request != null && request.isForMainFrame()) {
                        android.util.Log.e("RuFilmTV-Chromium", "Main frame error=" + error.getErrorCode());
                        Toast.makeText(MainActivity.this, "Не удалось загрузить страницу плеера", Toast.LENGTH_LONG).show();
                    }
                }
                @Override public void onPageFinished(WebView view, String url) {
                    android.util.Log.i("RuFilmTV-Chromium", "Loaded host=" + android.net.Uri.parse(url).getHost());
                }
                @Override public boolean onRenderProcessGone(WebView view, android.webkit.RenderProcessGoneDetail detail) {
                    android.util.Log.e("RuFilmTV-Chromium", "Chromium renderer terminated");
                    closeChromiumPlayer();
                    return true;
                }
            });
            chromiumPlayerWebView.setWebChromeClient(new android.webkit.WebChromeClient() {
                @Override public void onShowCustomView(View view, CustomViewCallback callback) {
                    if (chromiumCustomView != null) {
                        try { callback.onCustomViewHidden(); } catch (Exception ignored) { }
                        return;
                    }
                    chromiumCustomView = view;
                    chromiumCustomViewCallback = callback;
                    chromiumPlayerWebView.setVisibility(View.GONE);
                    chromiumPlayerOverlay.addView(view, new FrameLayout.LayoutParams(-1, -1));
                    view.setFocusable(true);
                    view.setFocusableInTouchMode(true);
                    view.requestFocus();
                }
                @Override public void onHideCustomView() {
                    if (chromiumCustomView != null && chromiumPlayerOverlay != null) chromiumPlayerOverlay.removeView(chromiumCustomView);
                    chromiumCustomView = null;
                    chromiumCustomViewCallback = null;
                    if (chromiumPlayerWebView != null) {
                        chromiumPlayerWebView.setVisibility(View.VISIBLE);
                        chromiumPlayerWebView.requestFocus();
                    }
                }
            });
            android.webkit.WebSettings settings = chromiumPlayerWebView.getSettings();
            settings.setJavaScriptEnabled(true);
            settings.setDomStorageEnabled(true);
            settings.setDatabaseEnabled(true);
            settings.setMediaPlaybackRequiresUserGesture(false);
            settings.setJavaScriptCanOpenWindowsAutomatically(true);
            settings.setSupportMultipleWindows(false);
            settings.setLoadsImagesAutomatically(true);
            settings.setCacheMode(android.webkit.WebSettings.LOAD_DEFAULT);
            settings.setUserAgentString(android.webkit.WebSettings.getDefaultUserAgent(this));
            android.webkit.CookieManager cookies = android.webkit.CookieManager.getInstance();
            cookies.setAcceptCookie(true);
            cookies.setAcceptThirdPartyCookies(chromiumPlayerWebView, true);
            cookies.flush();
            chromiumPlayerOverlay.addView(chromiumPlayerWebView, new FrameLayout.LayoutParams(-1, -1));

            Button close = button("Назад", false);
            close.setOnClickListener(v -> closeChromiumPlayer());
            FrameLayout.LayoutParams closeParams = new FrameLayout.LayoutParams(dp(104), dp(58), Gravity.TOP | Gravity.END);
            closeParams.setMargins(0, dp(14), dp(18), 0);
            chromiumPlayerOverlay.addView(close, closeParams);
            close.bringToFront();

            java.util.HashMap<String,String> headers = new java.util.HashMap<>();
            if (refererUrl != null && !refererUrl.isEmpty()) headers.put("Referer", refererUrl);
            android.util.Log.i("RuFilmTV-Chromium", "Opening OK.ru player host=" + h);
            chromiumPlayerWebView.loadUrl(targetUrl, headers);
            chromiumPlayerWebView.requestFocus();
        } catch (Exception e) {
            android.util.Log.e("RuFilmTV-Chromium", "Open failed", e);
            closeChromiumPlayer();
            Toast.makeText(this, "Не удалось открыть Chromium-плеер", Toast.LENGTH_LONG).show();
        }
    }

    private void closeChromiumPlayer() {
        if (chromiumCustomViewCallback != null) {
            try { chromiumCustomViewCallback.onCustomViewHidden(); } catch (Exception ignored) { }
        }
        chromiumCustomViewCallback = null;
        chromiumCustomView = null;
        if (chromiumPlayerWebView != null) {
            try {
                chromiumPlayerWebView.stopLoading();
                chromiumPlayerWebView.loadUrl("about:blank");
                if (chromiumPlayerOverlay != null) chromiumPlayerOverlay.removeView(chromiumPlayerWebView);
                chromiumPlayerWebView.removeAllViews();
                chromiumPlayerWebView.destroy();
            } catch (Exception ignored) { }
            chromiumPlayerWebView = null;
        }
        if (chromiumPlayerOverlay != null) {
            ViewGroup parent = (ViewGroup)chromiumPlayerOverlay.getParent();
            if (parent != null) parent.removeView(chromiumPlayerOverlay);
            chromiumPlayerOverlay = null;
        }
        getWindow().getDecorView().setSystemUiVisibility(savedChromiumSystemUi);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        mxOfferTriggered = false;
        if (web != null) web.requestFocus();
    }

'''

once("    private int getAudioSyncOffsetMs() {", methods + "    private int getAudioSyncOffsetMs() {", "fullscreen methods")
once(
    "    @Override public void onBackPressed(){if(customView!=null){hideCustomView();return;}if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}",
    "    @Override public void onBackPressed(){if(chromiumPlayerOverlay!=null){closeChromiumPlayer();return;}if(customView!=null){hideCustomView();return;}if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}",
    "back exits app fullscreen")
p.write_text(s, encoding="utf-8")
print("Applied app-level video fullscreen button to", p)
