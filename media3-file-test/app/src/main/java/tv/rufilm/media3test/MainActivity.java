package tv.rufilm.media3test;

import android.Manifest;
import android.app.Activity;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Color;
import android.media.MediaCodecInfo;
import android.media.MediaCodecList;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.Environment;
import android.util.Log;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.media3.common.C;
import androidx.media3.common.Format;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.Tracks;
import androidx.media3.common.VideoSize;
import androidx.media3.datasource.DefaultDataSource;
import androidx.media3.exoplayer.DecoderCounters;
import androidx.media3.exoplayer.DefaultRenderersFactory;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.analytics.AnalyticsListener;
import androidx.media3.exoplayer.source.ProgressiveMediaSource;
import androidx.media3.ui.PlayerView;
import java.io.File;

public class MainActivity extends Activity {
    private static final String TAG = "RF_MEDIA3_TEST";
    private static final String FILE = "RuFilmTV-Media3-Test-1280x704.mp4";
    private static final int PERMISSION = 71, PICK = 72;
    private PlayerView video;
    private TextView status;
    private ExoPlayer player;
    private long startedAt;
    private boolean firstFrame;
    private int dropped;
    private DecoderCounters videoCounters;
    private boolean resultLogged;
    private String videoDecoder = "—", audioDecoder = "—", size = "—", hw = "—";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN |
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        LinearLayout root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(Color.BLACK);
        root.setPadding(16, 12, 16, 12);
        LinearLayout actions = new LinearLayout(this);
        actions.setGravity(Gravity.CENTER);
        Button play = new Button(this); play.setText("Тест из Download");
        Button open = new Button(this); open.setText("Выбрать MP4");
        actions.addView(play); actions.addView(open);
        root.addView(actions, new LinearLayout.LayoutParams(-1,-2));
        video = new PlayerView(this);
        video.setUseController(false);
        root.addView(video, new LinearLayout.LayoutParams(-1,0,1f));
        status = new TextView(this);
        status.setTextColor(Color.WHITE); status.setTextSize(17);
        status.setGravity(Gravity.CENTER);
        root.addView(status,new LinearLayout.LayoutParams(-1,-2));
        setContentView(root);
        play.setOnClickListener(v -> openTest(true));
        open.setOnClickListener(v -> pickFile());
        play.requestFocus();
        show("Media3 1.11.1 · автономная проверка MP4");
        Log.i(TAG,"DEVICE sdk="+Build.VERSION.SDK_INT+" model="+Build.MODEL+" media3=1.11.1");
        // If the pushed test is available, play immediately. Otherwise give a clear prompt.
        openTest(false);
    }

    private void openTest(boolean request) {
        File appDir = getExternalFilesDir(null);
        File local = appDir == null ? null : new File(appDir, FILE);
        if (local != null && local.isFile() && local.canRead()) { start(Uri.fromFile(local)); return; }
        File download = new File(Environment.getExternalStoragePublicDirectory(Environment.DIRECTORY_DOWNLOADS),FILE);
        if (download.isFile() && download.canRead()) { start(Uri.fromFile(download)); return; }
        if(request && checkSelfPermission(Manifest.permission.READ_EXTERNAL_STORAGE)!=PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{Manifest.permission.READ_EXTERNAL_STORAGE}, PERMISSION);
            return;
        }
        show("Файл Download пока недоступен. Нажмите «Выбрать MP4».");
        Log.i(TAG,"DOWNLOAD_UNAVAILABLE");
        if(request) pickFile();
    }
    private void pickFile() {
        Intent pick = new Intent(Intent.ACTION_OPEN_DOCUMENT);
        pick.addCategory(Intent.CATEGORY_OPENABLE); pick.setType("video/mp4");
        pick.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try { startActivityForResult(pick, PICK); }
        catch (android.content.ActivityNotFoundException ex) {
            show("Нет системного выбора файлов. Передайте файл в папку Android/data/tv.rufilm.media3test/files через ADB.");
            Log.i(TAG,"PICKER_UNAVAILABLE");
        }
    }
    @Override public void onRequestPermissionsResult(int requestCode,String[] permissions,int[] results) {
        super.onRequestPermissionsResult(requestCode,permissions,results);
        if(requestCode==PERMISSION) {
            if(results.length>0&&results[0]==PackageManager.PERMISSION_GRANTED) openTest(true);
            else pickFile();
        }
    }
    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data) {
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode==PICK&&resultCode==RESULT_OK&&data!=null&&data.getData()!=null&&"content".equals(data.getData().getScheme())) start(data.getData());
    }
    private void start(Uri uri) {
        if(!"file".equals(uri.getScheme())&&!"content".equals(uri.getScheme())) return;
        release();
        firstFrame=false; dropped=0; videoCounters=null; resultLogged=false;
        videoDecoder="—"; audioDecoder="—"; size="—"; hw="—";
        startedAt=android.os.SystemClock.elapsedRealtime();
        ExoPlayer p = new ExoPlayer.Builder(this,new DefaultRenderersFactory(this).setEnableDecoderFallback(true)).build();
        player=p; video.setPlayer(p);
        p.addAnalyticsListener(new AnalyticsListener() {
            @Override public void onVideoDecoderInitialized(EventTime t,String name,long time,long ms) {
                if(player!=p)return;
                videoDecoder=name; hw=hardware(name);
                Log.i(TAG,"VIDEO_DECODER name="+name+" hardware="+hw+" initMs="+ms);
                showStats("Воспроизведение");
            }
            @Override public void onAudioDecoderInitialized(EventTime t,String name,long time,long ms) {
                if(player!=p)return;
                audioDecoder=name; Log.i(TAG,"AUDIO_DECODER name="+name+" initMs="+ms);
            }
            @Override public void onVideoEnabled(EventTime t,DecoderCounters counters){
                if(player==p)videoCounters=counters;
            }
            @Override public void onDroppedVideoFrames(EventTime t,int count,long ms) {
                if(player!=p)return;
                dropped+=count; Log.i(TAG,"DROPPED count="+count+" total="+dropped+" intervalMs="+ms);
                showStats("Воспроизведение");
            }
        });
        p.addListener(new Player.Listener(){
            @Override public void onRenderedFirstFrame(){
                if(player!=p)return;
                firstFrame=true;
                Log.i(TAG,"FIRST_FRAME elapsedMs="+(android.os.SystemClock.elapsedRealtime()-startedAt));
                showStats("Воспроизведение");
            }
            @Override public void onVideoSizeChanged(VideoSize s){
                if(player!=p)return;
                size=s.width+"x"+s.height; Log.i(TAG,"SIZE "+size);
                showStats("Воспроизведение");
            }
            @Override public void onTracksChanged(Tracks tracks){
                if(player!=p)return;
                for(Tracks.Group g:tracks.getGroups()) for(int i=0;i<g.length;i++){
                    Format f=g.getTrackFormat(i);
                    Log.i(TAG,"TRACK type="+g.getType()+" mime="+f.sampleMimeType+" codecs="+f.codecs+
                        " size="+f.width+"x"+f.height+" selected="+g.isTrackSelected(i)+" supported="+g.isTrackSupported(i));
                }
            }
            @Override public void onPlaybackStateChanged(int state){
                if(player!=p)return;
                Log.i(TAG,"STATE "+state);
                if(state==Player.STATE_ENDED) finishResult("ENDED");
            }
            @Override public void onPlayerError(PlaybackException e){
                if(player!=p)return;
                Log.e(TAG,"ERROR code="+e.errorCode+" name="+e.getErrorCodeName());
                finishResult("ERROR "+e.getErrorCodeName());
            }
        });
        show("Запуск MP4…");
        Log.i(TAG,"START scheme="+uri.getScheme()+" windowHardware="+video.isHardwareAccelerated());
        MediaItem item=new MediaItem.Builder().setUri(uri).setMimeType("video/mp4").build();
        p.setMediaSource(new ProgressiveMediaSource.Factory(new DefaultDataSource.Factory(this)).createMediaSource(item));
        p.setPlayWhenReady(true); p.prepare();
    }
    private String hardware(String name){
        if(Build.VERSION.SDK_INT>=29) try {
            for(MediaCodecInfo info:new MediaCodecList(MediaCodecList.ALL_CODECS).getCodecInfos())
                if(info.getName().equals(name))return info.isHardwareAccelerated()?"yes":"no";
        } catch(Exception ignored){}
        return "unknown(API<29 or codec not listed)";
    }
    private void finishResult(String state){
        if(resultLogged)return; resultLogged=true;
        int rendered=-1, actualDropped=dropped;
        if(videoCounters!=null){
            videoCounters.ensureUpdated();
            rendered=videoCounters.renderedOutputBufferCount; actualDropped=videoCounters.droppedBufferCount;
        }
        dropped=actualDropped;
        Log.i(TAG,"RESULT state="+state+" firstFrame="+firstFrame+" size="+size+" rendered="+rendered+" dropped="+actualDropped+" decoder="+videoDecoder+" hardware="+hw+" audioDecoder="+audioDecoder);
        showStats(state);
    }
    private void showStats(String state){show(state+" | "+size+" | "+videoDecoder+" | HW: "+hw+" | Пропущено: "+dropped);}
    private void show(String value){status.setText(value);}
    private void release(){if(player!=null){ExoPlayer old=player;player=null;video.setPlayer(null);old.release();}}
    @Override protected void onStop(){super.onStop();release();}
    @Override protected void onDestroy(){release();super.onDestroy();}
}
