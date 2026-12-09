package tv.rufilm.clean;

import android.app.Activity;
import android.app.AlertDialog;
import android.os.Bundle;
import android.os.Build;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.CookieManager;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.FrameLayout;

public final class MainActivity extends Activity {
    private static final String HOME = "https://rufilmtv.tv";
    private static final String TAG = "RuFilmTV-DIAG";
    private WebView web;
    private FrameLayout root;
    private View fullView;
    private WebChromeClient.CustomViewCallback fullCallback;
    private boolean blockExternalNavigation;
    private volatile boolean adBlockEnabled;

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        root = new FrameLayout(this);
        web = new WebView(this);
        root.addView(web, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        blockExternalNavigation = getPreferences(MODE_PRIVATE).getBoolean("blockExternalNavigation", true);
        adBlockEnabled = getPreferences(MODE_PRIVATE).getBoolean("adBlockEnabled", true);

        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        // Retain the default browser identity and normal HTTPS security.
        // Optional cross-site cookies are standard browser storage, not copied credentials.
        CookieManager.getInstance().setAcceptThirdPartyCookies(web,
                getPreferences(MODE_PRIVATE).getBoolean("thirdPartyCookies", false));

        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                String host = r.getUrl().getHost();
                boolean own = host != null && (host.equalsIgnoreCase("rufilmtv.tv")
                        || host.toLowerCase(java.util.Locale.ROOT).endsWith(".rufilmtv.tv"));
                if (adBlockEnabled && r.isForMainFrame() && DisplayAdFilter.matches(host)) return true;
                return blockExternalNavigation && r.isForMainFrame() && !own && !r.hasGesture();
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
                // Only recognized third-party display advertising hosts; never main documents.
                String scheme = r.getUrl().getScheme();
                if (adBlockEnabled && !r.isForMainFrame()
                        && ("https".equalsIgnoreCase(scheme) || "http".equalsIgnoreCase(scheme))
                        && ("GET".equalsIgnoreCase(r.getMethod()) || "HEAD".equalsIgnoreCase(r.getMethod()))
                        && DisplayAdFilter.matches(r.getUrl().getHost())
                        && !DisplayAdFilter.isMedia(r.getUrl().getPath(), r.getRequestHeaders())) {
                    return new WebResourceResponse("text/plain", "UTF-8", 204, "No Content",
                            java.util.Collections.emptyMap(), new java.io.ByteArrayInputStream(new byte[0]));
                }
                return super.shouldInterceptRequest(v, r);
            }
            @Override public void onReceivedHttpError(WebView v, WebResourceRequest r, WebResourceResponse response) {
                Log.i(TAG,"CLEAN396_HTTP status="+response.getStatusCode()+" main="+r.isForMainFrame());
            }
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError error) {
                Log.i(TAG,"CLEAN396_ERROR code="+error.getErrorCode()+" main="+r.isForMainFrame());
            }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detail) {
                Log.e(TAG,"CLEAN396_RENDER_GONE crashed="+detail.didCrash());
                if (v == web) {
                    if (fullView != null) root.removeView(fullView);
                    fullView = null;
                    fullCallback = null;
                    web = null;
                }
                root.removeView(v);
                v.destroy();
                finish();
                return true;
            }
        });

        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onShowCustomView(View view, CustomViewCallback callback) {
                if (fullView != null || web == null) { callback.onCustomViewHidden(); return; }
                fullView = view;
                fullCallback = callback;
                root.addView(view, new FrameLayout.LayoutParams(
                        ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
                web.setVisibility(View.GONE);
                getWindow().getDecorView().setSystemUiVisibility(
                        View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
            }
            @Override public void onHideCustomView() { exitFullscreen(); }
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage message) {
                String msg = message.message();
                if (msg != null && (msg.contains("fatal NETWORK_ERROR")
                        || msg.contains("all manifest URLs exhausted"))) {
                    Log.i(TAG,"CLEAN396_PLAYER_NETWORK_ERROR");
                }
                return true;
            }
        });
        if (Build.VERSION.SDK_INT >= 26) {
            android.content.pm.PackageInfo provider = WebView.getCurrentWebViewPackage();
            if (provider != null) Log.i(TAG,"CLEAN396_PROVIDER version="+provider.versionName);
        }
        Log.i(TAG,"CLEAN396_START target="+getApplicationInfo().targetSdkVersion);
        if (state == null || web.restoreState(state) == null) web.loadUrl(HOME);
    }

    private void exitFullscreen() {
        if (fullView == null) return;
        root.removeView(fullView);
        fullView = null;
        if (web != null) { web.setVisibility(View.VISIBLE); web.requestFocus(); }
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_VISIBLE);
        WebChromeClient.CustomViewCallback callback = fullCallback;
        fullCallback = null;
        if (callback != null) callback.onCustomViewHidden();
    }

    @Override public boolean onKeyDown(int keyCode, KeyEvent event) {
        if (keyCode == KeyEvent.KEYCODE_MENU && web != null && event.getRepeatCount() == 0) {
            boolean[] checked = {blockExternalNavigation,
                    getPreferences(MODE_PRIVATE).getBoolean("thirdPartyCookies", false), adBlockEnabled};
            new AlertDialog.Builder(this).setTitle("Настройки WebView")
                    .setMultiChoiceItems(new String[]{"Блокировать нежелательные переходы",
                            "Разрешить сторонние cookies (для авторизованных встраиваний)",
                            "AdBlock — блокировать рекламные сети"}, checked,
                            (dialog, which, value) -> checked[which] = value)
                    .setNegativeButton("Отмена", null)
                    .setPositiveButton("Сохранить", (dialog, which) -> {
                        blockExternalNavigation = checked[0];
                        adBlockEnabled = checked[2];
                        getPreferences(MODE_PRIVATE).edit()
                                .putBoolean("blockExternalNavigation", checked[0])
                                .putBoolean("thirdPartyCookies", checked[1])
                                .putBoolean("adBlockEnabled", checked[2]).apply();
                        if (web != null) CookieManager.getInstance().setAcceptThirdPartyCookies(web, checked[1]);
                        android.widget.Toast.makeText(this, "Настройки сохранены. Для применения AdBlock откройте страницу заново.", android.widget.Toast.LENGTH_LONG).show();
                    }).show();
            return true;
        }
        return super.onKeyDown(keyCode, event);
    }
    @Override public void onBackPressed() {
        if (fullView != null) exitFullscreen();
        else if (web != null && web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
    @Override protected void onSaveInstanceState(Bundle out) {
        super.onSaveInstanceState(out);
        if (web != null) web.saveState(out);
    }
    @Override protected void onPause() { super.onPause(); if (web != null) web.onPause(); }
    @Override protected void onResume() { super.onResume(); if (web != null) web.onResume(); }
    @Override protected void onDestroy() {
        exitFullscreen();
        if (web != null) {
            web.stopLoading();
            root.removeView(web);
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }
}
