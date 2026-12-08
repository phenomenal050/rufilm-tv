package tv.rufilm.webviewtest;

import android.app.Activity;
import android.os.Bundle;
import android.os.Build;
import android.content.pm.PackageInfo;
import android.graphics.Color;
import android.net.Uri;
import android.net.http.SslError;
import android.util.Log;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowInsets;
import android.webkit.*;
import android.widget.*;
import java.util.Locale;
import java.io.InputStream;
import java.io.ByteArrayOutputStream;
import android.media.AudioManager;
import android.media.MediaCodecList;

public final class MainActivity extends Activity {
    private static final String TAG = "WVTest";
    private WebView web;
    private long lastActionAt = -1000, attemptStartedAt;
    private int attempt, pageSeq;
    private Uri pageOrigin;
    private FrameLayout root;
    private LinearLayout main;
    private EditText address;
    private View fullscreen;
    private WebChromeClient.CustomViewCallback fullscreenCallback;
    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }
    private void event(String s) { Log.i(TAG, s); }
    private boolean beginAction(String kind) {
        long now = android.os.SystemClock.elapsedRealtime();
        if (now - lastActionAt < 800) {
            event("DUPLICATE_ACTION_IGNORED kind=" + kind + " attempt=" + attempt);
            return false;
        }
        lastActionAt = now;
        attemptStartedAt = now;
        attempt++;
        pageSeq = 0;
        pageOrigin = null;
        event("ACTION kind=" + kind + " attempt=" + attempt);
        return true;
    }
    private String context() {
        return " attempt=" + attempt + " currentPage=" + pageSeq +
                " elapsedMs=" + Math.max(0, android.os.SystemClock.elapsedRealtime() - attemptStartedAt);
    }
    private int effectivePort(Uri uri) {
        int port = uri.getPort();
        return port != -1 ? port : "https".equalsIgnoreCase(uri.getScheme()) ? 443 : 80;
    }
    private String originRelation(Uri uri) {
        if (pageOrigin == null || uri == null || uri.getHost() == null || pageOrigin.getHost() == null) return "unknown";
        return pageOrigin.getHost().equalsIgnoreCase(uri.getHost()) &&
            java.util.Objects.equals(pageOrigin.getScheme(), uri.getScheme()) &&
            effectivePort(pageOrigin) == effectivePort(uri) ? "same_origin" : "cross_origin";
    }
    private void audioSnapshot(String reason) {
        AudioManager am=(AudioManager)getSystemService(AUDIO_SERVICE);
        if(am==null)return;
        event("AUDIO_SYSTEM reason="+reason+" mediaVolume="+am.getStreamVolume(AudioManager.STREAM_MUSIC)+"/"+am.getStreamMaxVolume(AudioManager.STREAM_MUSIC)+" muted="+am.isStreamMute(AudioManager.STREAM_MUSIC)+" systemMusicActive="+am.isMusicActive());
    }
    private void listAacDecoders() {
        try {
            int count=0;
            for(android.media.MediaCodecInfo info:new MediaCodecList(MediaCodecList.REGULAR_CODECS).getCodecInfos()){
                if(info.isEncoder())continue;
                for(String type:info.getSupportedTypes())if("audio/mp4a-latm".equalsIgnoreCase(type)){event("AAC_DECODER_AVAILABLE name="+info.getName());count++;break;}
            }
            event("AAC_DECODER_COUNT "+count);
        }catch(RuntimeException e){event("AAC_DECODER_QUERY_ERROR");}
    }
    private void openLocalAv() {
        if (!beginAction("LOCAL_AV")) return;
        event("CONTROL_LOCAL_AV");
        audioSnapshot("open");listAacDecoders();
        try(InputStream in=getAssets().open("av-control.html");ByteArrayOutputStream out=new ByteArrayOutputStream()){
            byte[] b=new byte[8192];int n;
            while((n=in.read(b))!=-1)out.write(b,0,n);
            web.loadDataWithBaseURL(null,out.toString("UTF-8"),"text/html","UTF-8",null);
        }catch(java.io.IOException e){event("LOCAL_ASSET_ERROR");Toast.makeText(this,"Нет контрольного файла",Toast.LENGTH_LONG).show();}
    }
    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        setVolumeControlStream(AudioManager.STREAM_MUSIC);
        root = new FrameLayout(this);
        main = new LinearLayout(this); main.setOrientation(LinearLayout.VERTICAL);
        root.addView(main, new FrameLayout.LayoutParams(-1,-1));
        if (Build.VERSION.SDK_INT >= 23) root.setOnApplyWindowInsetsListener((v, insets) -> {
            if (Build.VERSION.SDK_INT >= 30) {
                android.graphics.Insets i = insets.getInsets(WindowInsets.Type.systemBars() | WindowInsets.Type.displayCutout());
                v.setPadding(i.left,i.top,i.right,i.bottom);
            } else v.setPadding(insets.getSystemWindowInsetLeft(),insets.getSystemWindowInsetTop(),insets.getSystemWindowInsetRight(),insets.getSystemWindowInsetBottom());
            return insets;
        });
        setContentView(root);
        TextView title=new TextView(this); title.setText("WebView Test 1.2 · независимая диагностика");
        title.setTextSize(18); title.setPadding(dp(10),dp(8),dp(10),dp(4)); main.addView(title);
        LinearLayout bar = new LinearLayout(this);
        Button mp4 = new Button(this); mp4.setText("MP4");
        Button hls = new Button(this); hls.setText("HLS.js");
        Button back = new Button(this); back.setText("Назад");
        bar.addView(mp4,new LinearLayout.LayoutParams(0,-2,1)); bar.addView(hls,new LinearLayout.LayoutParams(0,-2,1)); bar.addView(back,new LinearLayout.LayoutParams(0,-2,1)); main.addView(bar);
        Button av = new Button(this); av.setText("Локальный MP4 + AAC (звук)"); main.addView(av); av.setOnClickListener(v->openLocalAv());
        LinearLayout input = new LinearLayout(this);
        address=new EditText(this); address.setSingleLine(true); address.setHint("HTTPS-адрес разрешённого тестового сайта");
        address.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_URI);
        Button open=new Button(this); open.setText("Открыть");
        input.addView(address,new LinearLayout.LayoutParams(0,-2,1)); input.addView(open,new LinearLayout.LayoutParams(-2,-2)); main.addView(input);
        web=new WebView(this); main.addView(web,new LinearLayout.LayoutParams(-1,0,1));
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false); settings.setAllowContentAccess(false);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setSupportMultipleWindows(false);
        WebView.setWebContentsDebuggingEnabled(false);
        if (Build.VERSION.SDK_INT >= 26) settings.setSafeBrowsingEnabled(true);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request){
                if (!"https".equalsIgnoreCase(request.getUrl().getScheme())) { event("NAVIGATION_BLOCKED_NON_HTTPS"); return true; }
                return false;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view, String url) {
                return !"https".equalsIgnoreCase(Uri.parse(url).getScheme());
            }
            @Override public void onPageStarted(WebView view,String url,android.graphics.Bitmap icon){
                pageSeq++;
                pageOrigin = url == null ? null : Uri.parse(url);
                event("PAGE_START"+context());
            }
            @Override public void onPageFinished(WebView view,String url){event("PAGE_FINISH"+context());}
            @Override public boolean onRenderProcessGone(WebView view,RenderProcessGoneDetail detail) {
                event("RENDER_GONE crashed="+detail.didCrash()+context());
                closeFullscreen();
                if(view.getParent() instanceof ViewGroup)((ViewGroup)view.getParent()).removeView(view);
                if(web==view)web=null;
                view.destroy();
                finish();
                return true;
            }
            @Override public void onReceivedHttpError(WebView view,WebResourceRequest req,WebResourceResponse response){
                event("HTTP_ERROR code="+response.getStatusCode()+" mainFrame="+req.isForMainFrame()+" relation="+originRelation(req.getUrl())+context());
            }
            @Override public void onReceivedError(WebView view,WebResourceRequest req,WebResourceError error){
                event("RESOURCE_ERROR code="+error.getErrorCode()+" mainFrame="+req.isForMainFrame()+" relation="+originRelation(req.getUrl())+context());
            }
            @Override public void onReceivedSslError(WebView view,SslErrorHandler handler,SslError error){
                event("SSL_ERROR code="+error.getPrimaryError()+context()); handler.cancel();
            }
        });
        web.setWebChromeClient(new WebChromeClient(){
            @Override public boolean onConsoleMessage(ConsoleMessage m){
                String raw=m.message()==null?"":m.message().toLowerCase(Locale.ROOT);
                String kind="other";
                if(raw.contains("cors")||raw.contains("cross-origin"))kind="cross_origin";
                else if(raw.contains("typeerror")||raw.contains("uncaught")||raw.contains("syntaxerror"))kind="javascript";
                else if(raw.contains("content security policy"))kind="content_security_policy";
                else if(raw.contains("notallowederror")||raw.contains("autoplay"))kind="autoplay_policy";
                else if(raw.contains("failed to load resource")||raw.contains("net::err_"))kind="resource";
                else if(raw.equals("public_mp4_playing")||raw.equals("public_mp4_error"))kind=raw;
                if(raw.matches("local_av_(playing|paused|ended|error|advancing|muted|unmuted|volume_zero|volume_nonzero)")){event("LOCAL_AV_EVENT "+raw);audioSnapshot(raw);return true;}
                if(m.messageLevel()==ConsoleMessage.MessageLevel.ERROR||m.messageLevel()==ConsoleMessage.MessageLevel.WARNING||kind.startsWith("public_mp4_"))event("CONSOLE level="+m.messageLevel()+" category="+kind+context());
                return true;
            }
            @Override public void onShowCustomView(View view, CustomViewCallback cb){
                if(fullscreen!=null){cb.onCustomViewHidden();return;}
                fullscreen=view; fullscreenCallback=cb; main.setVisibility(View.GONE);
                root.addView(view,new FrameLayout.LayoutParams(-1,-1)); event("FULLSCREEN_ENTER");
            }
            @Override public void onHideCustomView(){closeFullscreen();}
        });
        if(Build.VERSION.SDK_INT>=26){PackageInfo p=WebView.getCurrentWebViewPackage();event("START sdk="+Build.VERSION.SDK_INT+" target="+getApplicationInfo().targetSdkVersion+" webview="+(p==null?"unknown":p.versionName));}
        else event("START sdk="+Build.VERSION.SDK_INT);
        mp4.setOnClickListener(v->{
            if (!beginAction("MP4")) return;
            event("CONTROL_MP4");
            web.loadDataWithBaseURL(null,"<!doctype html><html><meta name='viewport' content='width=device-width,initial-scale=1'><body style='background:#111;color:white'><h2>Public MP4 control</h2><video controls playsinline width='100%' src='https://mdn.github.io/shared-assets/videos/flower.mp4' onplaying=\"console.log('public_mp4_playing')\" onerror=\"console.log('public_mp4_error')\"></video></body></html>","text/html","UTF-8",null);
        });
        hls.setOnClickListener(v->{if(!beginAction("HLSJS"))return;event("CONTROL_HLSJS");web.loadUrl("https://hlsjs.video-dev.org/demo/");});
        back.setOnClickListener(v->{if(fullscreen!=null)closeFullscreen();else if(web.canGoBack())web.goBack();});
        open.setOnClickListener(v->{
            String value=address.getText().toString().trim();
            Uri uri=Uri.parse(value);
            if(!"https".equalsIgnoreCase(uri.getScheme())||uri.getHost()==null||uri.getUserInfo()!=null){Toast.makeText(this,"Введите HTTPS-адрес",Toast.LENGTH_SHORT).show();return;}
            if (!beginAction("AUTHORIZED_HTTPS")) return;
            event("AUTHORIZED_PAGE_OPEN");web.loadUrl(value);web.requestFocus();
        });
        audioSnapshot("start");
        mp4.requestFocus();
    }
    private void closeFullscreen(){
        if(fullscreen==null)return;
        root.removeView(fullscreen);fullscreen=null;main.setVisibility(View.VISIBLE);
        WebChromeClient.CustomViewCallback cb=fullscreenCallback;fullscreenCallback=null;
        if(cb!=null)cb.onCustomViewHidden();event("FULLSCREEN_EXIT");
    }
    @Override public void onBackPressed(){if(fullscreen!=null)closeFullscreen();else if(web.canGoBack())web.goBack();else super.onBackPressed();}
    @Override protected void onPause(){if(web!=null)web.onPause();event("ACTIVITY_PAUSE"+context());super.onPause();}
    @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();event("ACTIVITY_RESUME"+context());}
    @Override protected void onDestroy(){closeFullscreen();if(web!=null){web.stopLoading();((ViewGroup)web.getParent()).removeView(web);web.destroy();web=null;}event("STOP");super.onDestroy();}
}
