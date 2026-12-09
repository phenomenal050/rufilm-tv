package tv.rufilm.clean;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.View;
import android.view.WindowManager;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.WebViewClient;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebResourceError;
import android.widget.FrameLayout;
import android.util.Log;

public final class MainActivity extends Activity {
    private static final String TAG="RuFilmTV-DIAG";
    private static final String HOME="https://rufilmtv.tv/";
    private FrameLayout root;
    private WebView web;
    private View fullscreen;
    private WebChromeClient.CustomViewCallback fullscreenCallback;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        root=new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        web=new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        setContentView(root);
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        // Leave UA, cookies, cache, media gesture and viewport policies at platform defaults.
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.setWebViewClient(new WebViewClient(){
            @Override public void onReceivedHttpError(WebView view,WebResourceRequest request,WebResourceResponse response){
                Log.i(TAG,"CLEAN390_HTTP status="+response.getStatusCode()+" main="+request.isForMainFrame());
            }
            @Override public void onReceivedError(WebView view,WebResourceRequest request,WebResourceError error){
                Log.i(TAG,"CLEAN390_ERROR code="+error.getErrorCode()+" main="+request.isForMainFrame());
            }
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(fullscreen!=null){callback.onCustomViewHidden();return;}
                fullscreen=view;fullscreenCallback=callback;
                web.setVisibility(View.GONE);
                root.addView(view,new FrameLayout.LayoutParams(-1,-1));
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
                root.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                Log.i(TAG,"CLEAN390_FULLSCREEN_ON");
            }
            @Override public void onHideCustomView(){exitFullscreen();}
        });
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        web.requestFocus();
        Log.i(TAG,"CLEAN390_START");
        web.loadUrl(HOME);
    }

    private void exitFullscreen(){
        if(fullscreen==null)return;
        root.removeView(fullscreen);fullscreen=null;
        web.setVisibility(View.VISIBLE);web.requestFocus();
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        root.setSystemUiVisibility(0);
        WebChromeClient.CustomViewCallback callback=fullscreenCallback;
        fullscreenCallback=null;
        if(callback!=null)callback.onCustomViewHidden();
        Log.i(TAG,"CLEAN390_FULLSCREEN_OFF");
    }
    @Override protected void onResume(){
        super.onResume();if(web!=null)web.onResume();
    }
    @Override protected void onPause(){
        if(web!=null)web.onPause();super.onPause();
    }
    @Override public void onBackPressed(){
        if(fullscreen!=null){exitFullscreen();return;}
        if(web!=null&&web.canGoBack()){web.goBack();return;}
        super.onBackPressed();
    }
    @Override protected void onDestroy(){
        if(fullscreen!=null)exitFullscreen();
        if(web!=null){root.removeView(web);web.destroy();web=null;}
        super.onDestroy();
    }
}
