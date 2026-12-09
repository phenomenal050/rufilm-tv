package tv.rufilm.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Toast;
import androidx.webkit.WebViewAssetLoader;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;
import java.io.ByteArrayInputStream;
import java.util.Collections;
import java.util.Locale;

public final class BridgeControlActivity extends Activity {
    private static final String ORIGIN = "https://appassets.androidplatform.net";
    private static final String PAGE = ORIGIN + "/assets/bridge388.html";
    private WebView control;
    private boolean pending;
    private static final String TAG="RuFilmTV-DIAG";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        control = new WebView(this);
        control.setBackgroundColor(Color.rgb(17,19,22));
        setContentView(control);
        control.getSettings().setJavaScriptEnabled(true);
        control.getSettings().setAllowFileAccess(false);
        control.getSettings().setAllowContentAccess(false);
        control.getSettings().setDomStorageEnabled(false);
        control.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        control.getSettings().setBlockNetworkLoads(true);
        WebViewAssetLoader loader = new WebViewAssetLoader.Builder()
            .addPathHandler("/assets/", new WebViewAssetLoader.AssetsPathHandler(this)).build();
        control.setWebViewClient(new WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view, WebResourceRequest request) {
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView view, WebResourceRequest request) {
                if (PAGE.equals(request.getUrl().toString())) {
                    WebResourceResponse result=loader.shouldInterceptRequest(request.getUrl());
                    if (result!=null) return result;
                }
                return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",
                    Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
            }
        });
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)) {
            Toast.makeText(this,"WebView не поддерживает новый мост",Toast.LENGTH_LONG).show();
            finish(); return;
        }
        WebViewCompat.addWebMessageListener(control,"NativeBridge",Collections.singleton(ORIGIN),
            (view,message,sourceOrigin,isMainFrame,reply)-> {
                if (!isMainFrame || !ORIGIN.equals(sourceOrigin.toString()) ||
                    !PAGE.equals(view.getUrl())) return;
                String data=message.getData();
                if(data==null || data.length()>2048 || !data.startsWith("open:")) return;
                Uri uri=validated(data.substring(5).trim());
                if(uri==null) {
                    Toast.makeText(this,"Нужна прямая разрешённая HTTPS-ссылка MP4, HLS или DASH",Toast.LENGTH_LONG).show();
                    return;
                }
                if(pending) return;
                pending=true;
                new AlertDialog.Builder(this)
                    .setTitle("Открыть в Media3")
                    .setMessage("Используйте только свой источник или источник с разрешением на внешнее воспроизведение.")
                    .setNegativeButton("Отмена",(d,w)->pending=false)
                    .setPositiveButton("Открыть",(d,w)->{
                        pending=false;
                        Log.i(TAG,"BRIDGE388_NATIVE_REQUEST");
                        Intent intent=new Intent(this,BridgeMediaActivity.class);
                        intent.setData(uri);
                        startActivity(intent);
                    }).setOnCancelListener(d->pending=false).show();
            });
        Log.i(TAG,"BRIDGE388_LOCAL_BRIDGE_READY");
        control.loadUrl(PAGE);
    }

    static Uri validated(String value) {
        try {
            Uri uri=Uri.parse(value);
            if(!"https".equals(uri.getScheme()) || uri.getHost()==null ||
               uri.getUserInfo()!=null || uri.getQuery()!=null || uri.getFragment()!=null) return null;
            String path=uri.getPath();
            if(path==null) return null;
            path=path.toLowerCase(Locale.ROOT);
            if(!path.endsWith(".mp4") && !path.endsWith(".m3u8") && !path.endsWith(".mpd") && !path.endsWith(".webm")) return null;
            return uri;
        } catch(RuntimeException e) { return null; }
    }

    @Override protected void onDestroy() {
        if(control!=null) {
            if(WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER))
                WebViewCompat.removeWebMessageListener(control,"NativeBridge");
            control.destroy(); control=null;
        }
        super.onDestroy();
    }
}
