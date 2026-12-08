package tv.rufilm.webview;

import android.app.Activity;
import android.content.Context;
import android.graphics.Color;
import android.net.Uri;
import android.net.http.SslError;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.webkit.*;
import android.widget.*;

public final class MainActivity extends Activity {
    private static final String TAG = "RuFilmWV";
    private static final String HOME = "https://rufilmtv.tv/";
    private FrameLayout root;
    private LinearLayout browser;
    private EditText address;
    private ProgressBar progress;
    private WebView web;
    private View full;
    private WebChromeClient.CustomViewCallback fullCallback;
    private long lastAction = -1000;
    private int navigation;
    private boolean destroyed;

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        browser = new LinearLayout(this);
        browser.setOrientation(LinearLayout.VERTICAL);
        browser.setBackgroundColor(0xff202124);
        root.addView(browser, new FrameLayout.LayoutParams(-1,-1));
        root.setOnApplyWindowInsetsListener((v, insets) -> {
            browser.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets;
        });
        LinearLayout bar = new LinearLayout(this);
        bar.setOrientation(LinearLayout.HORIZONTAL);
        browser.addView(bar, new LinearLayout.LayoutParams(-1,-2));
        button(bar, "←", () -> { if (web.canGoBack()) web.goBack(); });
        button(bar, "⌂", () -> open(HOME));
        address = new EditText(this);
        address.setSingleLine(true);
        address.setSaveEnabled(false);
        address.setText(HOME);
        address.setTextSize(14);
        address.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_URI);
        address.setImeOptions(EditorInfo.IME_ACTION_GO);
        bar.addView(address, new LinearLayout.LayoutParams(0,-2,1));
        button(bar, "ОК", () -> open(address.getText().toString().trim()));
        button(bar, "↻", () -> { if (allowAction()) web.reload(); });
        address.setOnEditorActionListener((v, action, event) -> {
            boolean enter = event != null && event.getKeyCode() == KeyEvent.KEYCODE_ENTER;
            if (enter) {
                if (event.getAction() == KeyEvent.ACTION_DOWN && event.getRepeatCount() == 0)
                    open(address.getText().toString().trim());
                return true;
            }
            if (action == EditorInfo.IME_ACTION_GO) {
                open(address.getText().toString().trim());
                return true;
            }
            return false;
        });
        progress = new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);
        browser.addView(progress,new LinearLayout.LayoutParams(-1,dp(3)));
        web = new WebView(this);
        web.setBackgroundColor(Color.WHITE);
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        browser.addView(web,new LinearLayout.LayoutParams(-1,0,1));
        configure();
        setContentView(root);
        boolean restored = saved != null && web.restoreState(saved) != null;
        if (!restored) open(HOME);
        else if (web.getUrl() != null) address.setText(web.getUrl());
        web.requestFocus();
        Log.i(TAG,"START sdk="+Build.VERSION.SDK_INT+" target="+getApplicationInfo().targetSdkVersion);
        if (Build.VERSION.SDK_INT >= 26 && WebView.getCurrentWebViewPackage() != null)
            Log.i(TAG,"WEBVIEW version="+WebView.getCurrentWebViewPackage().versionName);
    }

    private int dp(int n) { return Math.round(n*getResources().getDisplayMetrics().density); }
    private void button(LinearLayout bar,String title,Runnable run) {
        Button b=new Button(this);
        b.setText(title);
        b.setMinWidth(dp(48));
        b.setMinimumWidth(dp(48));
        b.setPadding(dp(4),0,dp(4),0);
        b.setFocusable(true);
        b.setOnClickListener(v -> run.run());
        bar.addView(b,new LinearLayout.LayoutParams(-2,-2));
    }
    private boolean allowAction() {
        long now=SystemClock.elapsedRealtime();
        if(destroyed || now-lastAction<450) return false;
        lastAction=now;
        return true;
    }
    private boolean https(String value) {
        if(value==null) return false;
        Uri uri=Uri.parse(value);
        return "https".equalsIgnoreCase(uri.getScheme()) && uri.getHost()!=null
                && uri.getUserInfo()==null;
    }
    private void open(String url) {
        if(!https(url)) {
            Toast.makeText(this,"Введите разрешённый HTTPS-адрес",Toast.LENGTH_SHORT).show();
            return;
        }
        if(!allowAction()) return;
        ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE))
                .hideSoftInputFromWindow(address.getWindowToken(),0);
        web.requestFocus();
        Log.i(TAG,"USER_OPEN");
        web.loadUrl(url);
    }
    private void configure() {
        WebSettings s=web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setUseWideViewPort(true);
        s.setLoadWithOverviewMode(true);
        if(Build.VERSION.SDK_INT>=26) s.setSafeBrowsingEnabled(true);
        // Keep stock UA, cookie policy, TLS validation and HTTP headers.
        // No resource interception, scripts, proxy, or native media engine.
        web.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r) {
                return r.isForMainFrame() && !https(r.getUrl().toString());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v,String url) {
                return !https(url);
            }
            @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon) {
                navigation++;
                if(https(url)) address.setText(url);
                Log.i(TAG,"PAGE_START nav="+navigation);
            }
            @Override public void onPageFinished(WebView v,String url) {
                Log.i(TAG,"PAGE_FINISH nav="+navigation);
                CookieManager.getInstance().flush();
            }
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse response) {
                Log.w(TAG,"HTTP nav="+navigation+" code="+response.getStatusCode()+" main="+r.isForMainFrame());
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e) {
                Log.w(TAG,"RESOURCE_ERROR nav="+navigation+" code="+e.getErrorCode()+" main="+r.isForMainFrame());
            }
            @Override public void onReceivedSslError(WebView v,SslErrorHandler h,SslError e) {
                Log.w(TAG,"SSL_ERROR nav="+navigation+" code="+e.getPrimaryError());
                h.cancel();
            }
            @Override public boolean onRenderProcessGone(WebView v,RenderProcessGoneDetail d) {
                Log.e(TAG,"RENDER_GONE crashed="+d.didCrash());
                finish();
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public void onProgressChanged(WebView v,int p) {
                progress.setProgress(p);
                progress.setVisibility(p>=100?View.INVISIBLE:View.VISIBLE);
            }
            @Override public void onShowCustomView(View view,CustomViewCallback callback) {
                if(full!=null) { callback.onCustomViewHidden(); return; }
                full=view;
                fullCallback=callback;
                browser.setVisibility(View.GONE);
                root.addView(full,new FrameLayout.LayoutParams(-1,-1));
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
                root.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                        |View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                full.requestFocus();
                Log.i(TAG,"FULLSCREEN_ENTER nav="+navigation);
            }
            @Override public void onHideCustomView() { closeFull(); }
            @Override public boolean onConsoleMessage(ConsoleMessage m) {
                if(m.messageLevel()==ConsoleMessage.MessageLevel.ERROR)
                    Log.w(TAG,"JS_ERROR nav="+navigation);
                return true;
            }
        });
    }
    private void closeFull() {
        if(full==null) return;
        root.removeView(full);
        full=null;
        browser.setVisibility(View.VISIBLE);
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        root.setSystemUiVisibility(0);
        WebChromeClient.CustomViewCallback callback=fullCallback;
        fullCallback=null;
        if(callback!=null) callback.onCustomViewHidden();
        web.requestFocus();
        Log.i(TAG,"FULLSCREEN_EXIT nav="+navigation);
    }
    @Override public void onBackPressed() {
        if(full!=null) closeFull();
        else if(web.canGoBack()) web.goBack();
        else super.onBackPressed();
    }
    @Override protected void onSaveInstanceState(Bundle out) {
        web.saveState(out);
        super.onSaveInstanceState(out);
    }
    @Override protected void onPause() {
        super.onPause();
        if(web!=null) web.onPause();
        CookieManager.getInstance().flush();
    }
    @Override protected void onResume() {
        super.onResume();
        if(web!=null) web.onResume();
    }
    @Override protected void onDestroy() {
        destroyed=true;
        closeFull();
        if(web!=null) {
            browser.removeView(web);
            web.stopLoading();
            web.destroy();
        }
        super.onDestroy();
    }
}
