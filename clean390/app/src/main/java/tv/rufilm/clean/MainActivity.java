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
    private boolean initialNavigationPending;
    private boolean destroyed;
    private AlertDialog recoveryDialog;
    private long pageStartedAt;
    private long playerReadyAt;
    private boolean playerReady;
    private static long now(){return android.os.SystemClock.elapsedRealtime();}
    private String timing(){return " pageMs="+(pageStartedAt>0?now()-pageStartedAt:-1)+" playerReadyMs="+(playerReady?now()-playerReadyAt:-1);}
    // Never log path, query, fragment, headers, response body or cookie values.
    private static String host(android.net.Uri uri){
        String h=uri==null?null:uri.getHost();
        return h!=null && h.length()<=253 && h.matches("[A-Za-z0-9.:-]+")?h:"unknown";
    }
    private static String mimeClass(String mime){
        if(mime==null)return "unknown";
        String m=mime.toLowerCase(java.util.Locale.ROOT).split(";",2)[0].trim();
        if(m.equals("application/vnd.apple.mpegurl")||m.equals("application/x-mpegurl")||m.equals("application/dash+xml"))return "manifest";
        if(m.startsWith("video/"))return "video";
        if(m.startsWith("audio/"))return "audio";
        if(m.startsWith("image/"))return "image";
        if(m.equals("text/html"))return "html";
        if(m.contains("javascript"))return "script";
        if(m.equals("application/json"))return "json";
        if(m.equals("text/css"))return "style";
        return "other";
    }
    private static String networkError(int code){
        switch(code){case WebViewClient.ERROR_HOST_LOOKUP:return "DNS";case WebViewClient.ERROR_CONNECT:return "CONNECT";case WebViewClient.ERROR_TIMEOUT:return "TIMEOUT";case WebViewClient.ERROR_FAILED_SSL_HANDSHAKE:return "TLS";case WebViewClient.ERROR_IO:return "IO";default:return "OTHER";}
    }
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
        if(Build.VERSION.SDK_INT>=26){
            android.content.pm.PackageInfo provider=WebView.getCurrentWebViewPackage();
            if(provider!=null)Log.i(TAG,"CLEAN393_PROVIDER package="+provider.packageName+" version="+provider.versionName+" sdk="+Build.VERSION.SDK_INT);
        }
        web.setBackgroundColor(Color.BLACK);
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        // Standard layout compatibility only; UA, cookies, media gesture and network policies unchanged.
        settings.setUseWideViewPort(true);
        settings.setLoadWithOverviewMode(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        web.setWebViewClient(new WebViewClient(){
            @Override public void onPageStarted(WebView view,String url,android.graphics.Bitmap icon){
                pageStartedAt=now();playerReady=false;playerReadyAt=0L;
                Log.i(TAG,"CLEAN393_PAGE_START");
            }
            @Override public void onPageFinished(WebView view,String url){
                Log.i(TAG,"CLEAN393_PAGE_FINISH elapsedMs="+(android.os.SystemClock.elapsedRealtime()-pageStartedAt));
            }
            @Override public boolean onRenderProcessGone(WebView view,RenderProcessGoneDetail detail){
                Log.e(TAG,"CLEAN393_RENDER_GONE crashed="+detail.didCrash()+" priority="+detail.rendererPriorityAtExit());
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
                Log.i(TAG,"CLEAN393_HTTP status="+response.getStatusCode()+" host="+host(request.getUrl())+" main="+request.isForMainFrame()+" responseClass="+mimeClass(response.getMimeType())+timing());
            }
            @Override public void onReceivedError(WebView view,WebResourceRequest request,WebResourceError error){
                Log.i(TAG,"CLEAN393_ERROR code="+error.getErrorCode()+" kind="+networkError(error.getErrorCode())+" host="+host(request.getUrl())+" main="+request.isForMainFrame()+timing());
            }
            @Override public void onReceivedSslError(WebView view,android.webkit.SslErrorHandler handler,android.net.http.SslError error){
                Log.w(TAG,"CLEAN393_TLS primary="+error.getPrimaryError()+" host="+host(android.net.Uri.parse(error.getUrl()))+timing());
                handler.cancel();
            }
        });
        if(Build.VERSION.SDK_INT>=29){
            web.setWebViewRenderProcessClient(new WebViewRenderProcessClient(){
                @Override public void onRenderProcessUnresponsive(WebView view,WebViewRenderProcess renderer){
                    Log.w(TAG,"CLEAN393_RENDER_UNRESPONSIVE");
                }
                @Override public void onRenderProcessResponsive(WebView view,WebViewRenderProcess renderer){
                    Log.i(TAG,"CLEAN393_RENDER_RESPONSIVE");
                }
            });
        }
        web.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage message){
                String m=message.message();
                if(m==null)return true;
                // Emit only fixed diagnostic labels, never raw console strings or source URLs.
                if(m.equals("test ready")){
                    playerReady=true;playerReadyAt=now();
                    Log.i(TAG,"CLEAN393_PLAYER_READY"+timing());
                }else if(m.contains("fatal NETWORK_ERROR")){
                    Log.i(TAG,"CLEAN393_PLAYER_NETWORK_ERROR"+timing());
                }else if(m.contains("all manifest URLs exhausted")){
                    Log.i(TAG,"CLEAN393_PLAYER_MANIFEST_EXHAUSTED"+timing());
                }else if(m.contains("Invalid VAST XMLDocument")){
                    Log.i(TAG,"CLEAN393_VAST_INVALID"+timing());
                }else if(m.contains("blocked by CORS policy")){
                    Log.i(TAG,"CLEAN393_CORS"+timing());
                }
                return true;
            }
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(fullscreen!=null){callback.onCustomViewHidden();return;}
                fullscreen=view;fullscreenCallback=callback;
                web.setVisibility(View.INVISIBLE);
                root.addView(view,new FrameLayout.LayoutParams(-1,-1));
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
                root.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                Log.i(TAG,"CLEAN393_FULLSCREEN_ON");
            }
            @Override public void onHideCustomView(){exitFullscreen();}
        });
        root.addView(web,new FrameLayout.LayoutParams(-1,-1));
        web.setFocusable(true);
        web.setFocusableInTouchMode(true);
        web.requestFocus();
        Log.i(TAG,"CLEAN393_START");
        initialNavigationPending=true;
        if(foreground)resumeAndStart();
    }

    private void resumeAndStart(){
        if(web==null || destroyed)return;
        web.onResume();
        web.resumeTimers();
        if(initialNavigationPending){
            initialNavigationPending=false;
            web.loadUrl(HOME);
        }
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
        Log.i(TAG,"CLEAN393_FULLSCREEN_OFF");
    }
    @Override protected void onResume(){
        super.onResume();foreground=true;
        if(web!=null){resumeAndStart();Log.i(TAG,"CLEAN393_RESUME");}
        else showRecovery();
    }
    @Override protected void onPause(){
        foreground=false;
        if(web!=null){web.onPause();web.pauseTimers();Log.i(TAG,"CLEAN393_PAUSE");}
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
