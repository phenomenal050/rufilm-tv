package tv.rufilm.app;
import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import android.webkit.WebSettings;
import is.xyz.mpv.MPVLib;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

/** Dedicated libmpv screen for OK.ru's signed, separate audio/video tracks. */
public final class LibMpvPlayerActivity extends Activity implements SurfaceHolder.Callback, MPVLib.EventListener {
    public static final String EXTRA_URL="media_url";
    public static final String EXTRA_AUDIO_URL="media_audio_url";
    public static final String EXTRA_REFERER="media_referer";
    public static final String EXTRA_USER_AGENT="media_user_agent";
    public static final String EXTRA_HEADERS="media_headers";
    public static final String EXTRA_START_POSITION_MS="start_position_ms";
    private static final String TAG="RuFilmTV-MPV";
    private SurfaceView surface;
    private TextView status;
    private Button pauseButton;
    private boolean initialized,attached,started,audioAdded;
    private String videoUrl,audioUrl,referer,userAgent;
    private long startMs,lastPositionMs;
    private final HashMap<String,String> headers=new HashMap<>();

    @SuppressWarnings("unchecked")
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().setStatusBarColor(Color.BLACK);
        getWindow().setNavigationBarColor(Color.BLACK);
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY |
            View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
        videoUrl=getIntent().getStringExtra(EXTRA_URL);
        audioUrl=getIntent().getStringExtra(EXTRA_AUDIO_URL);
        referer=getIntent().getStringExtra(EXTRA_REFERER);
        userAgent=getIntent().getStringExtra(EXTRA_USER_AGENT);
        startMs=getIntent().getLongExtra(EXTRA_START_POSITION_MS,0L);
        try {
            Object value=getIntent().getSerializableExtra(EXTRA_HEADERS);
            if(value instanceof Map) headers.putAll((Map<String,String>)value);
        } catch(Exception ignored) {}
        if(!validUrl(videoUrl)||!validUrl(audioUrl)) {
            Toast.makeText(this,"OK.ru не передал обе дорожки видео",Toast.LENGTH_LONG).show();
            finish(); return;
        }
        try {
            initMpv();
            buildUi(); // Create the SurfaceView only after libmpv has initialized.
        } catch(Throwable error) {
            Log.e(TAG,"libmpv initialization failed",error);
            Toast.makeText(this,"Не удалось запустить libmpv: "+error.getClass().getSimpleName(),Toast.LENGTH_LONG).show();
            finish();
        }
    }

    private boolean validUrl(String value) {
        if(value==null) return false;
        Uri u=Uri.parse(value);
        return ("http".equalsIgnoreCase(u.getScheme())||"https".equalsIgnoreCase(u.getScheme()))&&u.getHost()!=null;
    }
    private int dp(int n) { return Math.round(n*getResources().getDisplayMetrics().density); }
    private Button button(String text) {
        Button b=new Button(this); b.setText(text); b.setAllCaps(false); b.setTextColor(Color.WHITE);
        b.setFocusable(false); b.setFocusableInTouchMode(false); return b;
    }
    private void buildUi() {
        FrameLayout root=new FrameLayout(this); root.setBackgroundColor(Color.BLACK); root.setFocusable(true); root.setFocusableInTouchMode(true);
        surface=new SurfaceView(this); surface.getHolder().addCallback(this); root.addView(surface,new FrameLayout.LayoutParams(-1,-1));
        status=new TextView(this); status.setTextColor(Color.WHITE); status.setTextSize(14);
        status.setPadding(dp(14),dp(8),dp(14),dp(8)); status.setBackgroundColor(0x99000000);
        status.setText("Подключение к OK.ru через libmpv…"); root.addView(status,new FrameLayout.LayoutParams(-1,-2,Gravity.TOP));
        LinearLayout bar=new LinearLayout(this); bar.setGravity(Gravity.CENTER); bar.setPadding(dp(8),dp(4),dp(8),dp(4)); bar.setBackgroundColor(0x99000000);
        Button back=button("Назад"); back.setOnClickListener(v->finish()); bar.addView(back,new LinearLayout.LayoutParams(dp(100),dp(48)));
        Button rewind=button("−10 сек"); rewind.setOnClickListener(v->seek(-10));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(100),dp(48)); lp.leftMargin=dp(8); bar.addView(rewind,lp);
        pauseButton=button("Ⅱ"); pauseButton.setOnClickListener(v->togglePause());
        lp=new LinearLayout.LayoutParams(dp(100),dp(48)); lp.leftMargin=dp(8); bar.addView(pauseButton,lp);
        Button forward=button("+10 сек"); forward.setOnClickListener(v->seek(10));
        lp=new LinearLayout.LayoutParams(dp(100),dp(48)); lp.leftMargin=dp(8); bar.addView(forward,lp);
        FrameLayout.LayoutParams bp=new FrameLayout.LayoutParams(-2,-2,Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        bp.bottomMargin=dp(18); root.addView(bar,bp); setContentView(root); root.requestFocus();
    }
    private void initMpv() {
        MPVLib.setEventListener(this); MPVLib.create(getApplicationContext());
        option("config","no"); option("profile","fast"); option("vo","gpu");
        option("gpu-context","android"); option("opengl-es","yes");
        option("hwdec","mediacodec,mediacodec-copy");
        option("hwdec-codecs","h264,hevc,mpeg4,mpeg2video,vp8,vp9,av1");
        option("ao","audiotrack,opensles"); option("audio-set-media-role","yes"); option("audio-file-auto","no");
        option("user-agent",userAgent==null||userAgent.isEmpty()?WebSettings.getDefaultUserAgent(this):userAgent);
        if(referer!=null&&!referer.isEmpty()) option("referrer",referer);
        option("http-header-fields",headerFields()); option("cookies","yes"); option("tls-verify","yes");
        option("network-timeout","30"); option("cache","yes"); option("demuxer-max-bytes","67108864");
        option("demuxer-max-back-bytes","16777216"); option("keep-open","no"); option("force-window","no");
        option("input-default-bindings","yes"); option("input-vo-keyboard","yes"); option("ytdl","no");
        option("video-sync","audio"); option("interpolation","no"); option("msg-level","all=info");
        MPVLib.init(); initialized=true;
        MPVLib.observeProperty("time-pos",MPVLib.MpvFormat.DOUBLE);
        MPVLib.observeProperty("pause",MPVLib.MpvFormat.FLAG);
        Log.i(TAG,"initialized videoHost="+Uri.parse(videoUrl).getHost()+" audioHost="+Uri.parse(audioUrl).getHost());
    }
    private void option(String name,String value) {
        int result=MPVLib.setOptionString(name,value); if(result<0) Log.w(TAG,"option rejected "+name+" result="+result);
    }
    private String headerFields() {
        ArrayList<String> list=new ArrayList<>();
        for(Map.Entry<String,String> e:headers.entrySet()) {
            String k=e.getKey(),v=e.getValue(); if(k==null||v==null) continue;
            String lower=k.toLowerCase(Locale.ROOT);
            if(lower.equals("user-agent")||lower.equals("referer")) continue;
            if(lower.equals("cookie")||lower.equals("origin")||lower.equals("authorization")||
               lower.equals("accept")||lower.equals("accept-language")||lower.startsWith("x-"))
                list.add("'"+(k+": "+v).replace("\\","\\\\").replace("'","\\'")+"'");
        }
        StringBuilder out=new StringBuilder();
        for(String item:list) { if(out.length()>0) out.append(','); out.append(item); }
        return out.toString();
    }
    @Override public void surfaceCreated(SurfaceHolder holder) {
        if(!initialized||started) return;
        try {
            MPVLib.attachSurface(holder.getSurface()); attached=true; option("force-window","yes");
            MPVLib.setPropertyString("android-surface-size","1280x720");
            MPVLib.command(new String[]{"loadfile",videoUrl,"replace"}); started=true; Log.i(TAG,"loadfile sent");
        } catch(Throwable error) {
            Log.e(TAG,"surface/loadfile failure",error);
            runOnUiThread(()->{Toast.makeText(this,"libmpv не смог открыть поток",Toast.LENGTH_LONG).show();finish();});
        }
    }
    @Override public void surfaceChanged(SurfaceHolder h,int format,int width,int height) {
        if(initialized&&attached) MPVLib.setPropertyString("android-surface-size",width+"x"+height);
    }
    @Override public void surfaceDestroyed(SurfaceHolder h) { detach(); }
    private void detach() {
        if(!attached||!initialized) return;
        try { MPVLib.setPropertyString("vo","null"); option("force-window","no"); MPVLib.detachSurface(); }
        catch(Throwable e) { Log.w(TAG,"surface detach warning",e); }
        attached=false;
    }
    @Override public void onEvent(int id) {
        if(id==MPVLib.MpvEvent.FILE_LOADED) runOnUiThread(()->{
            if(isFinishing()) return;
            status.setText("OK.ru • libmpv • видео загружено");
            if(!audioAdded) { audioAdded=true; MPVLib.command(new String[]{"audio-add",audioUrl,"select"}); Log.i(TAG,"audio-add sent"); }
            if(startMs>1500) MPVLib.command(new String[]{"seek",String.format(Locale.US,"%.3f",startMs/1000.0),"absolute+exact"});
        });
        else if(id==MPVLib.MpvEvent.END_FILE) runOnUiThread(()->{if(status!=null&&!isFinishing()) status.setText("Воспроизведение завершено");});
    }
    @Override public void onProperty(String name,Object value) {
        if("time-pos".equals(name)&&value instanceof Number) lastPositionMs=Math.max(0,(long)(((Number)value).doubleValue()*1000));
        if("pause".equals(name)&&value instanceof Boolean) {
            boolean paused=(Boolean)value; runOnUiThread(()->{if(pauseButton!=null) pauseButton.setText(paused?"▶":"Ⅱ");});
        }
    }
    @Override public void onLog(String prefix,int level,String message) {
        if(message==null) return;
        if(level<=30) Log.w(TAG,prefix+": "+message.trim()); else if(level<=40) Log.i(TAG,prefix+": "+message.trim()); else Log.d(TAG,prefix+": "+message.trim());
    }
    private void togglePause() { if(initialized) MPVLib.command(new String[]{"cycle","pause"}); }
    private void seek(int seconds) { if(initialized) MPVLib.command(new String[]{"seek",Integer.toString(seconds),"relative"}); }
    @Override public boolean dispatchKeyEvent(KeyEvent e) {
        if(e.getAction()!=KeyEvent.ACTION_DOWN) return super.dispatchKeyEvent(e);
        switch(e.getKeyCode()) {
            case KeyEvent.KEYCODE_BACK: finish(); return true;
            case KeyEvent.KEYCODE_DPAD_CENTER: case KeyEvent.KEYCODE_ENTER: case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE: togglePause(); return true;
            case KeyEvent.KEYCODE_DPAD_LEFT: seek(-10); return true;
            case KeyEvent.KEYCODE_DPAD_RIGHT: seek(10); return true;
            case KeyEvent.KEYCODE_MEDIA_REWIND: seek(-30); return true;
            case KeyEvent.KEYCODE_MEDIA_FAST_FORWARD: seek(30); return true;
            default: return super.dispatchKeyEvent(e);
        }
    }
    @Override protected void onDestroy() {
        detach(); MPVLib.setEventListener(null);
        if(initialized) try { MPVLib.destroy(); } catch(Throwable e) { Log.w(TAG,"destroy warning",e); }
        initialized=false; super.onDestroy();
    }
}
