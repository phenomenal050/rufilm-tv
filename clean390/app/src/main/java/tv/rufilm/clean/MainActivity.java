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
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebViewRenderProcess;
import android.webkit.WebViewRenderProcessClient;
import android.app.AlertDialog;
import android.os.Build;
import android.widget.FrameLayout;
import android.util.Log;

public final class MainActivity extends Activity {
    private static final String TAG="RuFilmTV-DIAG";
    private static final String HOME="https://rufilmtv.tv/";
    private FrameLayout root;
    private WebView web;
    private View fullscreen;
    private boolean foreground;
    private boolean destroyed;
    private AlertDialog recoveryDialog;
    private long pageStartedAt;
    private WebChromeClient.CustomViewCallback fullscreenCallback;

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        root=new FrameLayout(this);
        root.setBackgroundColor(Color.BLACK);
        setContentView(root);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        createWebView();
    }

    private void createWebView(){
        if(destroyed || web!=null)return;
        web=new WebView(this);
        web.setBackgroundColor(Color.BLACK);
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        // Leave UA, cookies, cache, media gesture and viewport policies at platform defaults.
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.setWebViewClient(new WebViewClient(){
            @Override public void onPageStarted(WebView view,String url,android.graphics.Bitmap icon){
                pageStartedAt=android.os.SystemClock.elapsedRealtime();
                Log.i(TAG,"CLEAN391_PAGE_START");
            }
            @Override public void onPageFinished(WebView view,String url){
                Log.i(TAG,"CLEAN391_PAGE_FINISH elapsedMs="+(android.os.SystemClock.elapsedRealtime()-pageStartedAt));
            }
            @Override public boolean onRenderProcessGone(WebView view,RenderProcessGoneDetail detail){
                Log.e(TAG,"CLEAN391_RENDER_GONE crashed="+detail.didCrash()+" priority="+detail.rendererPriorityAtExit());
                if(view!=web){root.removeView(view);view.destroy();return true;}
                // Never call the old renderer, or automatically retry a refused network request.
                if(fullscreen!=null){
                    root.removeView(fullscreen);fullscreen=null;fullscreenCallback=null;
                    getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
                    root.setSystemUiVisibility(0);
                }
                web=null;root.removeView(view);view.destroy();
                if(!destroyed&&!isFinishing()&&foreground) showRecovery();
                return true;
            }
            @Override public void onReceivedHttpError(WebView view,WebResourceRequest request,WebResourceResponse response){
                Log.i(TAG,"CLEAN391_HTTP status="+response.getStatusCode()+" main="+request.isForMainFrame());
            }
            @Override public void onReceivedError(WebView view,WebResourceRequest request,WebResourceError error){
                Log.i(TAG,"CLEAN391_ERROR code="+error.getErrorCode()+" main="+request.isForMainFrame());
            }
        });
        if(Build.VERSION.SDK_INT>=29){
            web.setWebViewRenderProcessClient(new WebViewRenderProcessClient(){
                @Override public void onRenderProcessUnresponsive(WebView view,WebViewRenderProcess renderer){
                    Log.w(TAG,"CLEAN391_RENDER_UNRESPONSIVE");
                }
                @Override public void onRenderProcessResponsive(WebView view,WebViewRenderProcess renderer){
                    Log.i(TAG,"CLEAN391_RENDER_RESPONSIVE");
                }
            });
        }
        web.setWebChromeClient(new WebChromeClient(){
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(fullscreen!=null){callback.onCustomViewHidden();return;}
                fullscreen=view;fullscreenCallback=callback;
                web.setVisibility(View.GONE);
                root.addView(view,new FrameLayout.LayoutParams(-1,-1));
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
                root.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                Log.i(TAG,"CLEAN391_FULLSCREEN_ON");
            }
            @Override public void onHideCustomView(){exitFullscreen();}
        });
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        web.requestFocus();
        Log.i(TAG,"CLEAN391_START");
        web.loadUrl(HOME);
        if(foreground){web.onResume();web.resumeTimers();}
    }

    private void showRecovery(){
        if(destroyed||isFinishing()||web!=null||recoveryDialog!=null)return;
        recoveryDialog=new AlertDialog.Builder(this)
            .setTitle("Сбой WebView")
            .setMessage("Процесс отображения завершился. Можно заново открыть главную страницу.")
            .setPositiveButton("Открыть",(d,w)->createWebView())
            .setNegativeButton("Закрыть",(d,w)->finish())
            .setCancelable(false)
            .create();
        recoveryDialog.setOnDismissListener(d->recoveryDialog=null);
        recoveryDialog.show();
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
        Log.i(TAG,"CLEAN391_FULLSCREEN_OFF");
    }
    @Override protected void onResume(){
        super.onResume();foreground=true;
        if(web!=null){web.onResume();web.resumeTimers();Log.i(TAG,"CLEAN391_RESUME");}
        else showRecovery();
    }
    @Override protected void onPause(){
        foreground=false;
        if(web!=null){web.onPause();web.pauseTimers();Log.i(TAG,"CLEAN391_PAUSE");}
        super.onPause();
    }
    @Override public void onBackPressed(){
        if(fullscreen!=null){exitFullscreen();return;}
        if(web!=null&&web.canGoBack()){web.goBack();return;}
        super.onBackPressed();
    }
    @Override protected void onDestroy(){
        destroyed=true;
        if(recoveryDialog!=null)recoveryDialog.dismiss();
        if(fullscreen!=null)exitFullscreen();
        if(web!=null){web.stopLoading();root.removeView(web);web.destroy();web=null;}
        super.onDestroy();
    }
}
