package tv.rufilm.app;

import android.app.Activity;
import android.app.Dialog;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.media3.common.MediaItem;
import androidx.media3.common.MimeTypes;
import androidx.media3.common.Player;
import androidx.media3.common.PlaybackException;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory;
import androidx.media3.datasource.DefaultDataSource;
import androidx.media3.datasource.DefaultHttpDataSource;
import java.net.ServerSocket;
import java.net.Socket;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.ByteArrayInputStream;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;

/** Synthetic requests only. No external traffic, credentials or provider integration. */
@androidx.media3.common.util.UnstableApi
final class LocalNetworkProbe {
    private static final String TAG="RuFilmTV-DIAG";
    static void show(Activity owner,String mainUa) {
        if(owner.isFinishing()||owner.isDestroyed())return;
        try { new LocalNetworkProbe(owner,mainUa).open(); }
        catch(Exception e){android.widget.Toast.makeText(owner,"Локальный тест недоступен: "+e.getClass().getSimpleName(),android.widget.Toast.LENGTH_LONG).show();}
    }
    private final Activity owner;
    private final ServerSocket server;
    private final String origin;
    private final boolean mainUaStandard;
    private final ConcurrentHashMap<String,AtomicInteger> counts=new ConcurrentHashMap<>();
    private final Handler ui=new Handler(Looper.getMainLooper());
    private volatile boolean closed=false;
    private WebView browser;
    private ExoPlayer player;
    private TextView status;
    private Button start403,start429;
    private int result403=-1,result429=-1;
    private String webResult="ожидание";
    private final Runnable refresh=new Runnable(){public void run(){
        if(closed)return;
        if(browser!=null)browser.evaluateJavascript("document.getElementById('result') ? document.getElementById('result').textContent : ''",v->{
            if(!closed && v!=null && v.matches("\"[0-9, ]+\""))webResult=v.replace("\"","");
        });
        status.setText(report());
        ui.postDelayed(this,500);
    }};
    private LocalNetworkProbe(Activity owner,String mainUa)throws Exception{
        this.owner=owner;
        mainUaStandard=android.webkit.WebSettings.getDefaultUserAgent(owner).equals(mainUa);
        server=new ServerSocket();
        server.bind(new InetSocketAddress(InetAddress.getByName("127.0.0.1"),0));
        origin="http://127.0.0.1:"+server.getLocalPort();
    }
    private void open(){
        final Dialog panel=new Dialog(owner,android.R.style.Theme_Material_NoActionBar);
        panel.setOnDismissListener(di->close());
        try{
            Thread thread=new Thread(this::serve,"RuFilm-local-fixture");
            thread.setDaemon(true);thread.start();
            LinearLayout layout=new LinearLayout(owner);layout.setOrientation(LinearLayout.VERTICAL);
            status=new TextView(owner);status.setTextSize(17);status.setText(report());
            layout.addView(status,new LinearLayout.LayoutParams(-1,-2));
            browser=new WebView(owner);
            browser.getSettings().setJavaScriptEnabled(true);
            browser.getSettings().setAllowFileAccess(false);
            browser.getSettings().setAllowContentAccess(false);
            browser.getSettings().setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
            browser.getSettings().setJavaScriptCanOpenWindowsAutomatically(false);
            browser.setWebViewClient(new WebViewClient(){
                @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return !r.getUrl().toString().startsWith(origin+"/");}
                @Override public boolean shouldOverrideUrlLoading(WebView v,String url){return !url.startsWith(origin+"/");}
                @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){
                    if(r.getUrl().toString().startsWith(origin+"/"))return null;
                    return new WebResourceResponse("text/plain","UTF-8",403,"Forbidden",java.util.Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));
                }
            });
            layout.addView(browser,new LinearLayout.LayoutParams(-1,0,1));
            start403=new Button(owner);start403.setText("Media3: один тест HTTP 403");
            start429=new Button(owner);start429.setText("Media3: один тест HTTP 429");
            start403.setOnClickListener(v->runMedia(403));start429.setOnClickListener(v->runMedia(429));
            layout.addView(start403);layout.addView(start429);
            Button done=new Button(owner);done.setText("Записать итог и закрыть");done.setOnClickListener(v->panel.dismiss());layout.addView(done);
            panel.setContentView(layout);panel.show();
            browser.loadUrl(origin+"/page");
            ui.post(refresh);
            Log.i(TAG,"LOCAL372_BEGIN mainUaStandard="+mainUaStandard+" loopbackOnly=true");
        }catch(RuntimeException e){close();throw e;}
    }
    private void runMedia(int code){
        if(closed||player!=null)return;
        if(code==403&&result403!=-1||code==429&&result429!=-1)return;
        start403.setEnabled(false);start429.setEnabled(false);
        DefaultHttpDataSource.Factory http=new DefaultHttpDataSource.Factory().setConnectTimeoutMs(3000).setReadTimeoutMs(3000);
        DefaultMediaSourceFactory factory=new DefaultMediaSourceFactory(new DefaultDataSource.Factory(owner,http));
        factory.setLoadErrorHandlingPolicy(NativePlayerActivity.newGenericLoadPolicy());
        player=new ExoPlayer.Builder(owner).setMediaSourceFactory(factory).build();
        final ExoPlayer active=player;
        player.addListener(new Player.Listener(){
            @Override public void onPlayerError(PlaybackException error){
                int status=-2;
                Throwable cause=error;
                for(int i=0;cause!=null&&i<16;i++,cause=cause.getCause()){
                    if(cause instanceof androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException){
                        status=((androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException)cause).responseCode;break;
                    }
                }
                finishMedia(active,code,status);
            }
        });
        player.setMediaItem(new MediaItem.Builder().setUri(origin+"/media-"+code+".m3u8").setMimeType(MimeTypes.APPLICATION_M3U8).build());
        player.prepare();
        ui.postDelayed(()->finishMedia(active,code,-3),12000);
    }
    private void finishMedia(ExoPlayer active,int expected,int actual){
        if(closed||player!=active)return;
        if(expected==403)result403=actual;else result429=actual;
        player=null;
        ui.post(()->{active.release();if(!closed){start403.setEnabled(result403==-1);start429.setEnabled(result429==-1);Log.i(TAG,"LOCAL372_MEDIA expected="+expected+" observed="+actual+" requests="+count("/media-"+expected+".m3u8"));}});
    }
    private int count(String p){AtomicInteger a=counts.get(p);return a==null?0:a.get();}
    private String report(){
        return "Локальный HTTP, без внешних сайтов и без проверки TLS\n"
            +"Основной UA совпадает со стандартным: "+(mainUaStandard?"да":"нет")+"\n"
            +"WebView 200/403/429: "+webResult+"; запросы "+count("/web-ok")+"/"+count("/web-denied")+"/"+count("/web-limit")+"\n"
            +"Media3 403: "+result403+"; запросов "+count("/media-403.m3u8")+"\n"
            +"Media3 429: "+result429+"; запросов "+count("/media-429.m3u8")+"\n"
            +"-1: не запускался; -2: другая ошибка; -3: тайм-аут";
    }
    private void close(){
        if(closed)return;
        closed=true;ui.removeCallbacks(refresh);
        // Release any pending player cleanup via its queued task; do not cancel that task.
        if(player!=null){player.release();player=null;}
        if(browser!=null){browser.stopLoading();android.view.ViewParent p=browser.getParent();if(p instanceof android.view.ViewGroup)((android.view.ViewGroup)p).removeView(browser);browser.destroy();browser=null;}
        try{server.close();}catch(Exception ignored){}
        Log.i(TAG,"LOCAL372_SUMMARY uaStandard="+mainUaStandard+" web="+count("/web-ok")+"/"+count("/web-denied")+"/"+count("/web-limit")+" media403="+result403+" requests403="+count("/media-403.m3u8")+" media429="+result429+" requests429="+count("/media-429.m3u8"));
    }
    private void serve(){
        while(!closed){try(Socket client=server.accept()){
            client.setSoTimeout(3000);
            InputStream in=client.getInputStream();
            StringBuilder req=new StringBuilder();
            int b;
            while(req.length()<16384&&(b=in.read())!=-1){
                req.append((char)b);
                int len=req.length();
                if(len>=4&&req.substring(len-4).equals("\r\n\r\n"))break;
            }
            String[] fields=req.toString().split("\r\n",2)[0].split(" ");
            String path=fields.length>=2&&"GET".equals(fields[0])?fields[1]:"";
            String body="";String mime="text/plain; charset=utf-8";int code=404;
            if("/page".equals(path)){
                code=200;mime="text/html; charset=utf-8";
                body="<!doctype html><meta name='viewport' content='width=device-width'><body style='background:#161616;color:white'><p>Синтетический контроль WebView</p><p id='result'>...</p><script>Promise.all(['/web-ok','/web-denied','/web-limit'].map(p=>fetch(p,{cache:'no-store'}).then(r=>r.status).catch(()=>0))).then(x=>document.getElementById('result').textContent=x.join(','));</script></body>";
            }else if("/web-ok".equals(path)){code=200;body="OK";}
            else if("/web-denied".equals(path)||"/media-403.m3u8".equals(path)){code=403;body="Synthetic forbidden";}
            else if("/web-limit".equals(path)||"/media-429.m3u8".equals(path)){code=429;body="Synthetic rate limit";}
            if(code!=404)counts.computeIfAbsent(path,k->new AtomicInteger()).incrementAndGet();
            String reason=code==200?"OK":code==403?"Forbidden":code==429?"Too Many Requests":"Not Found";
            byte[] data=body.getBytes(StandardCharsets.UTF_8);
            OutputStream out=client.getOutputStream();
            out.write(("HTTP/1.1 "+code+" "+reason+"\r\nContent-Type: "+mime+"\r\nContent-Length: "+data.length+"\r\nCache-Control: no-store\r\nConnection: close\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
            out.write(data);out.flush();
        }catch(Exception e){if(!closed)Log.w(TAG,"LOCAL372_FIXTURE_IO "+e.getClass().getSimpleName());}}
    }
}
