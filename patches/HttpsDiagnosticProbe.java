package tv.rufilm.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.os.Handler;
import android.os.Looper;
import android.net.Uri;
import android.net.http.SslError;
import android.webkit.*;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.ByteArrayInputStream;
import java.net.URL;
import java.security.KeyStore;
import java.security.cert.Certificate;
import java.security.cert.X509Certificate;
import java.util.Enumeration;
import java.util.Locale;
import javax.net.ssl.HttpsURLConnection;

/** User-triggered HTTPS check of a public homepage only. Never changes trust policy. */
final class HttpsDiagnosticProbe {
    private static final String HOME="https://ren.tv/";
    private final Activity activity;
    private final Context context;
    private final Handler main=new Handler(Looper.getMainLooper());
    private volatile boolean closed;
    private boolean webDone,clientDone;
    private WebView web;
    private TextView status;
    private AlertDialog dialog;
    private volatile HttpsURLConnection connection;
    private final Runnable timeout=()->finishWeb("timeout",-1);
    private HttpsDiagnosticProbe(Activity a){activity=a;context=a.getApplicationContext();}
    static void show(Activity a){
        if(!RuFilmDiagnostics.isRecording(a))return;
        new HttpsDiagnosticProbe(a).open();
    }
    private void note(String event,String detail){
        if(!closed)RuFilmDiagnostics.tlsProbeEvent(context,event,detail);
    }
    private void append(String text){
        if(!closed&&status!=null)status.append("\n"+text);
    }
    private void open(){
        note("HTTPS_PROBE_START","target=official_homepage standardTrust=true");
        LinearLayout content=new LinearLayout(activity);
        content.setOrientation(LinearLayout.VERTICAL);
        int pad=(int)(20*activity.getResources().getDisplayMetrics().density);
        content.setPadding(pad,pad,pad,pad);
        status=new TextView(activity);
        status.setText("Проверка публичной главной страницы.\nAndroid HTTPS: проверяется…\nWebView: проверяется…");
        content.addView(status);
        web=new WebView(activity);
        content.addView(web,new LinearLayout.LayoutParams(1,1));
        WebSettings settings=web.getSettings();
        settings.setJavaScriptEnabled(false);
        settings.setDomStorageEnabled(false);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setBlockNetworkImage(true);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setCacheMode(WebSettings.LOAD_NO_CACHE);
        CookieManager.getInstance().setAcceptThirdPartyCookies(web,false);
        web.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest request){
                if(request.isForMainFrame()){
                    finishWeb("redirect_not_followed",-1);
                    return true;
                }
                return true;
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                if(r.isForMainFrame()&&HOME.equals(r.getUrl().toString()))return null;
                return new WebResourceResponse("text/plain","utf-8",new ByteArrayInputStream(new byte[0]));
            }
            @Override public void onReceivedSslError(WebView v,SslErrorHandler handler,SslError error){
                handler.cancel();
                if(!closed&&!webDone)RuFilmDiagnostics.sslEvent(context,error);
                finishWeb("ssl_error",error.getPrimaryError());
            }
            @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){
                if(r.isForMainFrame())finishWeb("resource_error",e.getErrorCode());
            }
            @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse response){
                if(r.isForMainFrame())finishWeb("http_response",response.getStatusCode());
            }
            @Override public void onPageFinished(WebView v,String url){
                if(HOME.equals(url))finishWeb("page_finished",-1);
            }
        });
        dialog=new AlertDialog.Builder(activity).setTitle("Проверка HTTPS")
            .setView(content).setNegativeButton("Закрыть",null).create();
        dialog.setOnDismissListener(d->close());
        dialog.show();
        main.postDelayed(timeout,20000);
        Thread worker=new Thread(this::checkClient,"RF-HTTPS-probe");
        worker.setDaemon(true);
        worker.start();
        web.loadUrl(HOME);
    }
    private void checkClient(){
        String result="unknown";
        int code=-1;
        HttpsURLConnection c=null;
        try{
            KeyStore store=KeyStore.getInstance("AndroidCAStore");
            store.load(null);
            int roots=0,globalSign=0;
            Enumeration<String> aliases=store.aliases();
            while(!closed&&aliases.hasMoreElements()){
                String alias=aliases.nextElement();
                if(!alias.startsWith("system:"))continue;
                Certificate cert=store.getCertificate(alias);
                if(cert instanceof X509Certificate){
                    roots++;
                    String subject=((X509Certificate)cert).getSubjectX500Principal().getName();
                    if(subject.toLowerCase(Locale.ROOT).contains("globalsign"))globalSign++;
                }
            }
            note("HTTPS_SYSTEM_CA","systemCertificates="+roots+" globalSignNamed="+globalSign);
        }catch(Exception e){note("HTTPS_SYSTEM_CA","available=false");}
        if(closed)return;
        try{
            c=(HttpsURLConnection)new URL(HOME).openConnection();
            connection=c;
            if(closed)return;
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setUseCaches(false);
            c.setRequestMethod("HEAD");
            code=c.getResponseCode();
            result="http_response";
            Certificate[] chain=c.getServerCertificates();
            note("HTTPS_CLIENT_CHAIN","certificates="+chain.length);
        }catch(javax.net.ssl.SSLException e){
            result="ssl_error";
        }catch(java.net.SocketTimeoutException e){
            result="timeout";
        }catch(java.io.IOException e){
            result="io_error";
        }catch(Exception e){
            result="unavailable";
        }finally{
            if(c!=null)c.disconnect();
            connection=null;
        }
        final String outcome=result;
        final int response=code;
        main.post(()->{
            if(closed)return;
            clientDone=true;
            note("HTTPS_CLIENT_RESULT","result="+outcome+" code="+response);
            append("Android HTTPS: "+outcome+" ("+response+")");
            completeIfDone();
        });
    }
    private void finishWeb(String result,int code){
        if(closed||webDone)return;
        webDone=true;
        main.removeCallbacks(timeout);
        note("HTTPS_WEBVIEW_RESULT","result="+result+" code="+code);
        append("WebView: "+result+" ("+code+")");
        completeIfDone();
    }
    private void completeIfDone(){
        if(clientDone&&webDone&&!closed){
            note("HTTPS_PROBE_COMPLETE","");
            append("Проверка завершена. Закройте окно и остановите запись.");
        }
    }
    private void close(){
        if(closed)return;
        note("HTTPS_PROBE_CLOSE","clientDone="+clientDone+" webDone="+webDone);
        closed=true;
        main.removeCallbacksAndMessages(null);
        HttpsURLConnection c=connection;
        if(c!=null)new Thread(c::disconnect,"RF-HTTPS-close").start();
        if(web!=null){
            web.stopLoading();
            if(web.getParent() instanceof android.view.ViewGroup)
                ((android.view.ViewGroup)web.getParent()).removeView(web);
            web.destroy();web=null;
        }
    }
}
