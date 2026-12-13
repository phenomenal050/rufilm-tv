package tv.rufilm.app;

import android.app.Activity;
import android.content.ClipData;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.widget.Toast;
import androidx.core.content.FileProvider;
import androidx.media3.common.C;
import androidx.media3.common.Format;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.Tracks;
import androidx.media3.common.VideoSize;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.analytics.AnalyticsListener;

import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.OutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * Explicit, bounded, app-local player telemetry. No raw logcat, URLs, metadata
 * titles, request headers, cookies, tokens, exception messages or stack traces.
 */
public final class RuFilmDiagnostics {
    private static final int LIMIT=256*1024;
    private static final int EXPORT_REQUEST=19339;
    private static final String PREF="rf_local_diagnostics";
    private static final String ACTIVE="recording";
    private static final String NAME="RuFilmTV-Diagnostics.txt";
    private RuFilmDiagnostics(){}
    private static SharedPreferences prefs(Context c){return c.getSharedPreferences(PREF,Context.MODE_PRIVATE);}
    private static File journal(Context c){return new File(c.getFilesDir(),NAME);}
    private static File exportFile(Context c){return new File(new File(c.getCacheDir(),"diagnostics"),NAME);}
    public static synchronized boolean isRecording(Context c){return prefs(c).getBoolean(ACTIVE,false);}
    public static synchronized long size(Context c){return journal(c).length();}
    public static synchronized boolean start(Context c){
        try {
            File f=journal(c);
            try(FileOutputStream out=new FileOutputStream(f,false)){}
            prefs(c).edit().putBoolean(ACTIVE,true).apply();
            String version="unknown";
            try{version=safe(c.getPackageManager().getPackageInfo(c.getPackageName(),0).versionName,40);}catch(Exception ignored){}
            record(c,"SESSION_START","version="+version+" sdk="+android.os.Build.VERSION.SDK_INT);
            if(android.os.Build.VERSION.SDK_INT>=26){
                try{
                    android.content.pm.PackageInfo web=android.webkit.WebView.getCurrentWebViewPackage();
                    if(web!=null)record(c,"WEBVIEW_VERSION","package="+safe(web.packageName,100)+" version="+safe(web.versionName,50));
                }catch(Exception ignored){}
            }
            return isRecording(c);
        }catch(Exception e){prefs(c).edit().putBoolean(ACTIVE,false).apply();return false;}
    }
    public static synchronized void stop(Context c){
        record(c,"SESSION_STOP","");
        prefs(c).edit().putBoolean(ACTIVE,false).apply();
    }
    public static synchronized void clear(Context c){
        prefs(c).edit().putBoolean(ACTIVE,false).apply();
        journal(c).delete();
        exportFile(c).delete();
    }
    private static String safe(String s,int max){
        if(s==null)return "unknown";
        String value=s.replaceAll("[^A-Za-z0-9._/+\\-]","_");
        return value.substring(0,Math.min(max,value.length()));
    }
    private static synchronized void record(Context c,String event,String detail){
        if(!isRecording(c))return;
        try{
            File f=journal(c);
            byte[] line=(new SimpleDateFormat("yyyy-MM-dd HH:mm:ss.SSS",Locale.US).format(new Date())+
                " elapsedMs="+SystemClock.elapsedRealtime()+" "+event+(detail.isEmpty()?"":" "+detail)+"\n").getBytes(StandardCharsets.UTF_8);
            byte[] end="LIMIT_REACHED recording stopped\n".getBytes(StandardCharsets.UTF_8);
            if(f.length()+line.length+end.length>LIMIT){
                if(f.length()+end.length<=LIMIT)try(FileOutputStream out=new FileOutputStream(f,true)){out.write(end);}
                prefs(c).edit().putBoolean(ACTIVE,false).apply();
                return;
            }
            try(FileOutputStream out=new FileOutputStream(f,true)){out.write(line);}
        }catch(Exception e){prefs(c).edit().putBoolean(ACTIVE,false).apply();}
    }
    public static void activityOpened(Context c){record(c,"PLAYER_ACTIVITY_OPEN","");}
    static void webEvent(Context c,String event,int code,boolean mainFrame){
        if(!isRecording(c))return;
        record(c,event,"code="+code+" mainFrame="+mainFrame);
    }
    private static String pageGroup(String url){
        try{
            String host=Uri.parse(url).getHost();
            if("ren.tv".equalsIgnoreCase(host))return "ren_home";
            if(host!=null&&host.toLowerCase(Locale.ROOT).endsWith(".ren.tv"))return "ren_subdomain";
        }catch(Exception ignored){}
        return "other";
    }
    static void pageEvent(Context c,String event,String url){
        if(!isRecording(c))return;
        record(c,event,"pageGroup="+pageGroup(url)+" mainFrame=true");
    }
    static void playStage(Context c,String event,String provider){
        if(!isRecording(c))return;
        String group="other";
        if(provider!=null){
            String n=provider.trim().toLowerCase(Locale.ROOT);
            if(n.equals("рен тв")||n.equals("рен-тв")||n.equals("ren tv")||n.equals("ren.tv")||n.equals("рентв"))group="ren";
            else if(n.equals("vk")||n.equals("ok.ru")||n.equals("alloha")||n.equals("вгтрк"))group="known_other";
        }
        record(c,event,"providerGroup="+group);
    }
    static void renMediaState(Context c,String raw){
        if(!isRecording(c))return;
        try{
            org.json.JSONArray a=new org.json.JSONArray(raw==null?"[]":raw);
            if(a.length()==0){record(c,"REN_MEDIA_STATE","video=not_found");return;}
            if(a.length()!=4)return;
            int ready=a.getInt(0),network=a.getInt(1),paused=a.getInt(2),error=a.getInt(3);
            if(ready<0||ready>4||network<0||network>3||paused<0||paused>1||error<0||error>4)return;
            record(c,"REN_MEDIA_STATE","ready="+ready+" network="+network+" paused="+paused+" error="+error);
        }catch(Exception ignored){}
    }
    static void consoleEvent(Context c,android.webkit.ConsoleMessage message){
        consoleEventInternal(c,message,"WEB_CONSOLE");
    }
    static void cleanConsoleEvent(Context c,android.webkit.ConsoleMessage message){
        consoleEventInternal(c,message,"CLEAN_WEBVIEW_CONSOLE");
    }
    private static void consoleEventInternal(Context c,android.webkit.ConsoleMessage message,String event){
        if(!isRecording(c)||message==null)return;
        android.webkit.ConsoleMessage.MessageLevel level=message.messageLevel();
        if(level!=android.webkit.ConsoleMessage.MessageLevel.ERROR&&level!=android.webkit.ConsoleMessage.MessageLevel.WARNING)return;
        String raw=message.message();
        String msg=raw==null?"":raw.toLowerCase(Locale.ROOT);
        String kind="other";
        if(msg.contains("uncaught")||msg.contains("referenceerror")||msg.contains("typeerror")||msg.contains("syntaxerror"))kind="javascript";
        else if(msg.contains("content security policy"))kind="content_security_policy";
        else if(msg.contains("cross-origin")||msg.contains("cors"))kind="cross_origin";
        else if(msg.contains("notallowederror")||msg.contains("autoplay"))kind="autoplay_policy";
        else if(msg.contains("notsupportederror")||msg.contains("media_err_src_not_supported"))kind="unsupported_media";
        else if(msg.contains("failed to load resource")||msg.contains("net::err_"))kind="resource";
        record(c,event,"level="+level.name()+" category="+kind+" sourceGroup="+pageGroup(message.sourceId()));
    }
    static void sslEvent(Context c,android.net.http.SslError error){
        if(!isRecording(c)||error==null)return;
        int flags=0;
        for(int i=0;i<=5;i++)if(error.hasError(i))flags|=1<<i;
        record(c,"WEB_SSL_ERROR","code="+error.getPrimaryError()+" flags="+flags+" mainFrame=unknown");
        try{
            android.net.http.SslCertificate cert=error.getCertificate();
            if(cert==null){record(c,"WEB_SSL_CERT","available=false");return;}
            String issuer=cert.getIssuedBy()==null?"unknown":safe(cert.getIssuedBy().getOName(),100);
            Date from=cert.getValidNotBeforeDate(), until=cert.getValidNotAfterDate();
            SimpleDateFormat utc=new SimpleDateFormat("yyyy-MM-dd",Locale.US);
            utc.setTimeZone(java.util.TimeZone.getTimeZone("UTC"));
            record(c,"WEB_SSL_CERT","issuerOrg="+issuer+" validFrom="+(from==null?"unknown":utc.format(from))+
                " validUntil="+(until==null?"unknown":utc.format(until)));
        }catch(Exception ignored){record(c,"WEB_SSL_CERT","available=false");}
    }
    static void tlsProbeEvent(Context c,String event,String detail){
        record(c,event,detail);
    }
    public static Session attach(Context c,ExoPlayer p){
        if(!isRecording(c))return null;
        return new Session(c.getApplicationContext(),p);
    }
    public static final class Session implements Player.Listener,AnalyticsListener{
        private final Context c;
        private final ExoPlayer p;
        private final Handler handler=new Handler(Looper.getMainLooper());
        private boolean closed;
        private boolean firstFrame;
        private int lastState=-1;
        private final Runnable ticker=new Runnable(){
            @Override public void run(){
                if(closed||!isRecording(c))return;
                snapshot("PLAYER_SAMPLE");
                handler.postDelayed(this,5000L);
            }
        };
        Session(Context c,ExoPlayer p){
            this.c=c;this.p=p;
            p.addListener(this);
            p.addAnalyticsListener(this);
            snapshot("PLAYER_ATTACHED");
            handler.postDelayed(ticker,5000L);
        }
        private String state(){
            return "state="+p.getPlaybackState()+" playing="+p.isPlaying()+
                " playWhenReady="+p.getPlayWhenReady()+" suppression="+p.getPlaybackSuppressionReason()+
                " posMs="+p.getCurrentPosition()+" bufferedMs="+p.getBufferedPosition()+
                " durationMs="+p.getDuration()+" firstFrame="+firstFrame;
        }
        private void snapshot(String event){
            if(!isRecording(c))return;
            try{record(c,event,state());}catch(RuntimeException ignored){}
        }
        @Override public void onPlaybackStateChanged(int state){
            if(lastState!=state){lastState=state;snapshot("STATE_CHANGED");}
        }
        @Override public void onIsPlayingChanged(boolean playing){snapshot("PLAYING_CHANGED");}
        @Override public void onPlaybackSuppressionReasonChanged(int reason){snapshot("SUPPRESSION_CHANGED");}
        @Override public void onRenderedFirstFrame(){firstFrame=true;snapshot("FIRST_VIDEO_FRAME");}
        @Override public void onVideoSizeChanged(VideoSize size){
            record(c,"VIDEO_SIZE","width="+size.width+" height="+size.height);
        }
        @Override public void onPlayerError(PlaybackException error){
            String cause=error.getCause()==null?"none":safe(error.getCause().getClass().getSimpleName(),80);
            record(c,"PLAYER_ERROR","code="+error.errorCode+" name="+safe(error.getErrorCodeName(),80)+" cause="+cause);
            snapshot("ERROR_STATE");
        }
        @Override public void onTracksChanged(Tracks tracks){
            if(!isRecording(c))return;
            int count=0;
            for(Tracks.Group group:tracks.getGroups()){
                if(group.getType()!=C.TRACK_TYPE_VIDEO&&group.getType()!=C.TRACK_TYPE_AUDIO)continue;
                for(int i=0;i<group.getMediaTrackGroup().length;i++){
                    if(count++>=48){record(c,"TRACK_LIMIT","max=48");return;}
                    Format f=group.getMediaTrackGroup().getFormat(i);
                    // Format identifiers, titles and arbitrary metadata are deliberately omitted.
                    String mime=f.sampleMimeType;
                    if(mime==null||!mime.matches("(audio|video)/[A-Za-z0-9._+\\-]{1,50}"))mime="unknown";
                    record(c,"TRACK","type="+group.getType()+" selected="+group.isTrackSelected(i)+
                        " supported="+group.isTrackSupported(i)+" mime="+mime+
                        " width="+f.width+" height="+f.height+" channels="+f.channelCount+
                        " sampleRate="+f.sampleRate+" bitrate="+f.averageBitrate);
                }
            }
            snapshot("TRACKS_CHANGED");
        }
        @Override public void onVideoDecoderInitialized(EventTime eventTime,String name,long initializedTimestampMs,long initializationDurationMs){
            record(c,"VIDEO_DECODER","name="+safe(name,100)+" initMs="+initializationDurationMs);
        }
        @Override public void onAudioDecoderInitialized(EventTime eventTime,String name,long initializedTimestampMs,long initializationDurationMs){
            record(c,"AUDIO_DECODER","name="+safe(name,100)+" initMs="+initializationDurationMs);
        }
        @Override public void onAudioPositionAdvancing(EventTime eventTime,long playoutStartSystemTimeMs){
            snapshot("AUDIO_ADVANCING");
        }
        @Override public void onAudioSinkError(EventTime eventTime,Exception error){
            record(c,"AUDIO_SINK_ERROR","cause="+safe(error.getClass().getSimpleName(),80));
        }
        public void close(){
            if(closed)return;
            snapshot("PLAYER_RELEASE");
            closed=true;
            handler.removeCallbacks(ticker);
            try{p.removeListener(this);p.removeAnalyticsListener(this);}catch(RuntimeException ignored){}
        }
    }
    private static void toast(Activity a,String text){Toast.makeText(a,text,Toast.LENGTH_LONG).show();}
    public static void requestExport(Activity a){
        if(size(a)==0){toast(a,"Журнал пуст");return;}
        Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);
        i.addCategory(Intent.CATEGORY_OPENABLE);
        i.setType("text/plain");
        i.putExtra(Intent.EXTRA_TITLE,NAME);
        try{a.startActivityForResult(i,EXPORT_REQUEST);}
        catch(Exception e){toast(a,"На устройстве нет окна сохранения. Используйте «Поделиться журналом».");}
    }
    public static boolean handleExportResult(Activity a,int request,int result,Intent data){
        if(request!=EXPORT_REQUEST)return false;
        if(result==Activity.RESULT_OK&&data!=null&&data.getData()!=null){
            try(OutputStream out=a.getContentResolver().openOutputStream(data.getData(),"wt")){
                if(out==null)throw new IOException();
                copy(a,out);
                toast(a,"TXT сохранён");
            }catch(Exception e){toast(a,"Не удалось сохранить TXT");}
        }
        return true;
    }
    static synchronized byte[] snapshotForTransfer(Context c)throws IOException{
        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
        copy(c,out);
        return out.toByteArray();
    }
    private static synchronized void copy(Context c,OutputStream out)throws IOException{
        try(FileInputStream in=new FileInputStream(journal(c))){
            byte[] buffer=new byte[8192];
            int n,total=0;
            while(total<LIMIT&&(n=in.read(buffer,0,Math.min(buffer.length,LIMIT-total)))!=-1){
                out.write(buffer,0,n);total+=n;
            }
        }
    }
    public static void share(Activity a){
        if(size(a)==0){toast(a,"Журнал пуст");return;}
        try{
            File file=exportFile(a);
            File parent=file.getParentFile();
            if(parent==null||(!parent.isDirectory()&&!parent.mkdirs()))throw new IOException();
            try(FileOutputStream out=new FileOutputStream(file,false)){copy(a,out);}
            Uri uri=FileProvider.getUriForFile(a,a.getPackageName()+".fileprovider",file);
            Intent send=new Intent(Intent.ACTION_SEND);
            send.setType("text/plain");
            send.putExtra(Intent.EXTRA_STREAM,uri);
            send.setClipData(ClipData.newRawUri(NAME,uri));
            send.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            a.startActivity(Intent.createChooser(send,"Поделиться журналом"));
        }catch(Exception e){toast(a,"Не удалось открыть меню отправки. Используйте сохранение TXT.");}
    }
}
