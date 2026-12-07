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
    private static final String CONTROL="https://example.com/";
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
        note("HTTPS_PROBE_START","target=official_homepage control=example_com standardTrust=true");
        note("HTTPS_ENV","utcEpochMs="+System.currentTimeMillis()+" targetSdk="+context.getApplicationInfo().targetSdkVersion+
            " autoTime="+android.provider.Settings.Global.getInt(context.getContentResolver(),android.provider.Settings.Global.AUTO_TIME,-1)+
            " autoTimeZone="+android.provider.Settings.Global.getInt(context.getContentResolver(),android.provider.Settings.Global.AUTO_TIME_ZONE,-1));
        LinearLayout content=new LinearLayout(activity);
        content.setOrientation(LinearLayout.VERTICAL);
        int pad=(int)(20*activity.getResources().getDisplayMetrics().density);
        content.setPadding(pad,pad,pad,pad);
        status=new TextView(activity);
        status.setText("Проверка публичных страниц.\nAndroid HTTPS: проверяется…\nWebView: проверяется…\nКонтроль HTTPS: проверяется…");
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
                if(!closed&&!webDone){
                    RuFilmDiagnostics.sslEvent(context,error);
                    if(android.os.Build.VERSION.SDK_INT>=29){
                        try{
                            X509Certificate cert=error.getCertificate().getX509Certificate();
                            if(cert!=null)describeCert("web_rejected_leaf",0,cert);
                        }catch(Exception ignored){note("HTTPS_CERT","source=web_rejected_leaf available=false");}
                    }
                }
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
                    if(subject.toLowerCase(Locale.ROOT).contains("globalsign")){
                        globalSign++;
                        describeCert("system_globalsign",globalSign,(X509Certificate)cert);
                    }
                }
            }
            note("HTTPS_SYSTEM_CA","systemCertificates="+roots+" globalSignNamed="+globalSign);
        }catch(Exception e){note("HTTPS_SYSTEM_CA","available=false");}
        if(closed)return;
        checkEndpoint(HOME,"ren_home");
        if(!closed)checkEndpoint(CONTROL,"control");
        main.post(()->{
            if(closed)return;
            clientDone=true;
            completeIfDone();
        });
    }
    private void checkEndpoint(String endpoint,String label){
        String result="unknown";
        int code=-1;
        HttpsURLConnection c=null;
        try{
            c=(HttpsURLConnection)new URL(endpoint).openConnection();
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
            note("HTTPS_CLIENT_CHAIN","target="+label+" certificates="+chain.length);
            for(int i=0;i<Math.min(chain.length,12);i++)if(chain[i] instanceof X509Certificate)
                describeCert(label,i,(X509Certificate)chain[i]);
        }catch(javax.net.ssl.SSLException e){
            result="ssl_error";
            describeFailure(label,e);
        }catch(java.net.SocketTimeoutException e){
            result="timeout";
        }catch(java.io.IOException e){
            result="io_error";
            describeFailure(label,e);
        }catch(Exception e){
            result="unavailable";
            describeFailure(label,e);
        }finally{
            if(c!=null)c.disconnect();
            connection=null;
        }
        final String outcome=result;
        final int response=code;
        main.post(()->{
            if(closed)return;
            note("HTTPS_CLIENT_RESULT","target="+label+" result="+outcome+" code="+response);
            append((label.equals("control")?"Контроль HTTPS: ":"Android HTTPS: ")+outcome+" ("+response+")");
        });
    }
    private static String digest(byte[] data)throws Exception{
        byte[] bytes=java.security.MessageDigest.getInstance("SHA-256").digest(data);
        StringBuilder out=new StringBuilder(64);
        for(byte b:bytes)out.append(String.format(Locale.ROOT,"%02x",b&255));
        return out.toString();
    }
    private void describeCert(String source,int index,X509Certificate cert){
        try{
            String validity="valid";
            try{cert.checkValidity();}catch(java.security.cert.CertificateExpiredException e){validity="expired";}
            catch(java.security.cert.CertificateNotYetValidException e){validity="not_yet_valid";}
            note("HTTPS_CERT","source="+source+" index="+index+" sha256="+digest(cert.getEncoded())+
                " subjectDnHash="+digest(cert.getSubjectX500Principal().getEncoded())+
                " issuerDnHash="+digest(cert.getIssuerX500Principal().getEncoded())+
                " fromEpochMs="+cert.getNotBefore().getTime()+" untilEpochMs="+cert.getNotAfter().getTime()+
                " validity="+validity+" ca="+(cert.getBasicConstraints()>=0));
        }catch(Exception e){note("HTTPS_CERT","source="+source+" index="+index+" available=false");}
    }
    private void describeFailure(String target,Throwable failure){
        Throwable cause=failure;
        for(int depth=0;cause!=null&&depth<8;depth++){
            String kind=cause.getClass().getSimpleName().replaceAll("[^A-Za-z0-9_]","_");
            String message=cause.getMessage();
            String normalized=message==null?"":message.toLowerCase(Locale.ROOT);
            String category="unspecified";
            if(normalized.contains("trust anchor"))category="trust_anchor";
            else if(normalized.contains("certification path")||normalized.contains("certificate chain"))category="cert_path";
            else if(normalized.contains("hostname")||normalized.contains("subject alternative"))category="hostname";
            else if(normalized.contains("expired"))category="expired";
            else if(normalized.contains("not yet valid"))category="not_yet_valid";
            else if(normalized.contains("protocol"))category="protocol";
            note("HTTPS_CLIENT_CAUSE","target="+target+" depth="+depth+" kind="+kind+" category="+category);
            if(cause instanceof java.security.cert.CertPathValidatorException){
                java.security.cert.CertPathValidatorException path=(java.security.cert.CertPathValidatorException)cause;
                String reason=String.valueOf(path.getReason()).replaceAll("[^A-Za-z0-9_]","_");
                note("HTTPS_PATH_REASON","target="+target+" reason="+reason+" index="+path.getIndex());
                java.security.cert.CertPath certPath=path.getCertPath();
                if(certPath!=null){
                    java.util.List<? extends Certificate> chain=certPath.getCertificates();
                    for(int i=0;i<Math.min(chain.size(),12);i++)if(chain.get(i) instanceof X509Certificate)
                        describeCert(target+"_failed_path",i,(X509Certificate)chain.get(i));
                }
            }
            Throwable next=cause.getCause();
            if(next==cause)break;
            cause=next;
        }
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
