package tv.rufilm.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.net.Uri;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.view.inputmethod.InputMethodManager;
import android.content.Context;
import android.widget.Button;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.Toast;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebResourceError;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.SslErrorHandler;
import android.net.http.SslError;

/**
 * Independent implementation of standard Android browser lifecycle and fullscreen
 * delegation. Architectural reference: EinkBro v16.7.1 EBWebView and
 * EBWebChromeClient. No upstream source copied; no media capture, request
 * rewriting, JS bridge, provider impersonation or access-policy overrides.
 */
public final class BrowserActivity extends Activity {
    private static final String TAG = "RuFilmBrowser";
    private WebView web;
    private FrameLayout root, full;
    private LinearLayout chrome;
    private EditText address;
    private View custom;
    private WebChromeClient.CustomViewCallback callback;
    private int priorSystemUi;
    private boolean priorKeepScreen;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        chrome = new LinearLayout(this);
        chrome.setOrientation(LinearLayout.HORIZONTAL);
        chrome.setBackgroundColor(0xff202124);
        address = new EditText(this);
        address.setSingleLine(true);
        address.setHint("HTTPS — разрешённый источник");
        address.setInputType(android.text.InputType.TYPE_CLASS_TEXT |
                android.text.InputType.TYPE_TEXT_VARIATION_URI);
        Button go = new Button(this);
        go.setText("Открыть");
        Button back = new Button(this);
        back.setText("Назад");
        Button close = new Button(this);
        close.setText("Закрыть");
        chrome.addView(back);
        chrome.addView(address, new LinearLayout.LayoutParams(0, -2, 1));
        chrome.addView(go);
        chrome.addView(close);
        content.addView(chrome, new LinearLayout.LayoutParams(-1, -2));

        web = new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        web.setLayerType(View.LAYER_TYPE_HARDWARE, null);
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setDatabaseEnabled(true);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        s.setCacheMode(WebSettings.LOAD_DEFAULT);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            s.setSafeBrowsingEnabled(true);
            web.setRendererPriorityPolicy(WebView.RENDERER_PRIORITY_IMPORTANT, true);
        }
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                return r.isForMainFrame() && !allowed(r.getUrl());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v, String url) {
                return !allowed(Uri.parse(url));
            }
            @Override public void onReceivedSslError(WebView v, SslErrorHandler h, SslError e) {
                h.cancel();
                android.util.Log.w(TAG, "TLS rejected");
            }
            @Override public void onReceivedHttpError(WebView v, WebResourceRequest r, WebResourceResponse response) {
                android.util.Log.w(TAG, "HTTP status=" + response.getStatusCode() + " main=" + r.isForMainFrame());
                if (r.isForMainFrame() && response.getStatusCode() == 403)
                    Toast.makeText(BrowserActivity.this, "Источник отказал в доступе (HTTP 403)", Toast.LENGTH_LONG).show();
            }
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                android.util.Log.w(TAG, "WEB_ERROR code=" + e.getErrorCode() + " main=" + r.isForMainFrame());
            }
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail detail) {
                hideFullscreen();
                android.util.Log.w(TAG, "RENDERER_GONE crash=" + detail.didCrash());
                ViewGroup parent = (ViewGroup) v.getParent();
                if (parent != null) parent.removeView(v);
                if (web == v) web = null;
                v.destroy();
                finish();
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onShowCustomView(View v, CustomViewCallback cb) {
                showFullscreen(v, cb);
            }
            @Override public void onHideCustomView() {
                hideFullscreen();
            }
        });
        content.addView(web, new LinearLayout.LayoutParams(-1, 0, 1));
        root.addView(content, new FrameLayout.LayoutParams(-1, -1));
        full = new FrameLayout(this);
        full.setBackgroundColor(Color.BLACK);
        full.setVisibility(View.GONE);
        root.addView(full, new FrameLayout.LayoutParams(-1, -1));
        setContentView(root);
        go.setOnClickListener(v -> openAddress());
        address.setOnEditorActionListener((v, action, event) -> {
            if (action == android.view.inputmethod.EditorInfo.IME_ACTION_GO ||
                    action == android.view.inputmethod.EditorInfo.IME_ACTION_DONE) {
                openAddress(); return true;
            }
            return false;
        });
        back.setOnClickListener(v -> onBackPressed());
        close.setOnClickListener(v -> finish());
        address.requestFocus();
        if (state != null && state.containsKey("browserState")) {
            Bundle saved = state.getBundle("browserState");
            if (saved != null) web.restoreState(saved);
        }
        web.post(() -> {
            if (web != null && web.isAttachedToWindow())
                android.util.Log.i(TAG, "ATTACHED hardware=" + web.isHardwareAccelerated());
        });
    }

    private static boolean allowed(Uri u) {
        return u != null && "https".equalsIgnoreCase(u.getScheme()) &&
                u.getHost() != null && !u.getHost().isEmpty() && u.getUserInfo() == null;
    }

    private void openAddress() {
        if (web == null) return;
        String value = address.getText().toString().trim();
        if (!allowed(Uri.parse(value))) {
            Toast.makeText(this, "Введите HTTPS-адрес без учётных данных", Toast.LENGTH_LONG).show();
            return;
        }
        InputMethodManager imm = (InputMethodManager) getSystemService(Context.INPUT_METHOD_SERVICE);
        if (imm != null) imm.hideSoftInputFromWindow(address.getWindowToken(), 0);
        web.loadUrl(value);
        web.requestFocus();
    }

    private void showFullscreen(View v, WebChromeClient.CustomViewCallback cb) {
        if (custom != null || isFinishing() || v.getParent() != null) {
            cb.onCustomViewHidden();
            return;
        }
        custom = v;
        callback = cb;
        priorSystemUi = getWindow().getDecorView().getSystemUiVisibility();
        priorKeepScreen = (getWindow().getAttributes().flags &
                WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON) != 0;
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        full.setVisibility(View.VISIBLE);
        full.addView(v, new FrameLayout.LayoutParams(-1, -1));
        full.bringToFront();
        v.setFocusable(true);
        v.requestFocus();
        android.util.Log.i(TAG, "FULLSCREEN_ENTER");
    }

    private void hideFullscreen() {
        if (custom == null) return;
        View previous = custom;
        WebChromeClient.CustomViewCallback cb = callback;
        custom = null;
        callback = null;
        full.removeView(previous);
        full.setVisibility(View.GONE);
        getWindow().getDecorView().setSystemUiVisibility(priorSystemUi);
        if (!priorKeepScreen)
            getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (cb != null) cb.onCustomViewHidden();
        if (web != null) web.requestFocus();
        android.util.Log.i(TAG, "FULLSCREEN_EXIT");
    }

    @Override protected void onResume() {
        super.onResume();
        if (web != null) web.onResume();
    }

    @Override protected void onPause() {
        if (web != null) web.onPause();
        super.onPause();
    }

    @Override public void onBackPressed() {
        if (custom != null) { hideFullscreen(); return; }
        if (web != null && web.canGoBack()) { web.goBack(); return; }
        super.onBackPressed();
    }

    @Override protected void onSaveInstanceState(Bundle out) {
        if (web != null) {
            Bundle state = new Bundle();
            web.saveState(state);
            out.putBundle("browserState", state);
        }
        super.onSaveInstanceState(out);
    }

    @Override protected void onDestroy() {
        hideFullscreen();
        if (web != null) {
            web.stopLoading();
            ViewGroup parent = (ViewGroup) web.getParent();
            if (parent != null) parent.removeView(web);
            web.destroy();
            web = null;
        }
        super.onDestroy();
    }
}
