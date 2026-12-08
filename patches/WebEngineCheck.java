package tv.rufilm.app;

import android.app.Activity;
import android.app.Dialog;
import android.webkit.WebView;
import android.webkit.WebSettings;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Button;
import android.util.Log;
import java.io.ByteArrayInputStream;
import java.util.Collections;

/** Offline standards check, not a provider request or playback workaround. */
final class WebEngineCheck {
    static void show(Activity owner, WebView main) {
        if(owner.isFinishing() || owner.isDestroyed() || main==null)return;
        WebSettings settings=main.getSettings();
        String report="Основной WebView: JavaScript="+settings.getJavaScriptEnabled()
            +"; DOM storage="+settings.getDomStorageEnabled()
            +"; hardware="+main.isHardwareAccelerated()
            +"; targetSdk="+owner.getApplicationInfo().targetSdkVersion
            +"; Android="+android.os.Build.VERSION.SDK_INT;
        Log.i("RuFilmTV-DIAG","WEB374_SETTINGS "+report);
        Dialog dialog=new Dialog(owner,android.R.style.Theme_Material_NoActionBar);
        LinearLayout layout=new LinearLayout(owner);layout.setOrientation(LinearLayout.VERTICAL);
        TextView text=new TextView(owner);text.setText(report+"\nАвтономная проверка API; внешние запросы запрещены.");text.setTextSize(16);
        layout.addView(text,new LinearLayout.LayoutParams(-1,-2));
        WebView test=new WebView(owner);
        test.getSettings().setJavaScriptEnabled(true);
        test.getSettings().setDomStorageEnabled(true);
        test.getSettings().setAllowFileAccess(false);
        test.getSettings().setAllowContentAccess(false);
        test.getSettings().setBlockNetworkLoads(true);
        test.getSettings().setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        test.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
            @Override public boolean shouldOverrideUrlLoading(WebView v,String u){return true;}
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
            }
            @Override public void onPageFinished(WebView v,String u){
                if(!dialog.isShowing())return;
                v.evaluateJavascript("document.getElementById('out').textContent",result->Log.i("RuFilmTV-DIAG","WEB374_FEATURES "+result));
            }
        });
        layout.addView(test,new LinearLayout.LayoutParams(-1,0,1));
        Button close=new Button(owner);close.setText("Закрыть");close.setOnClickListener(v->dialog.dismiss());layout.addView(close);
        dialog.setContentView(layout);
        dialog.setOnDismissListener(d->{test.stopLoading();layout.removeView(test);test.destroy();});
        dialog.show();
        test.loadDataWithBaseURL(null,"<!doctype html><meta name='viewport' content='width=device-width'><body style='background:#171717;color:white;font:16px sans-serif'><h3>WebView API</h3><pre id='out' style='white-space:pre-wrap'></pre><script>const v=document.createElement('video');const a={fetch:typeof fetch==='function',Promise:typeof Promise==='function',MediaSource:typeof MediaSource!=='undefined',HTMLVideoElement:typeof HTMLVideoElement!=='undefined',H264_AAC:v.canPlayType('video/mp4; codecs=\"avc1.42E01E, mp4a.40.2\"'),MSE_H264:typeof MediaSource!=='undefined'&&MediaSource.isTypeSupported('video/mp4; codecs=\"avc1.42E01E, mp4a.40.2\"'),fullscreen:typeof v.requestFullscreen==='function'};document.getElementById('out').textContent=JSON.stringify(a,null,2);</script></body>","text/html","UTF-8",null);
    }
}
