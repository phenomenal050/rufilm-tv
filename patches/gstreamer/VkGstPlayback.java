package tv.rufilm.app;
import android.app.Activity;
import android.net.Uri;
import android.os.Handler;
import android.os.HandlerThread;
import android.os.Looper;
import android.os.SystemClock;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.Surface;
import android.view.SurfaceHolder;
import android.view.SurfaceView;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import org.freedesktop.gstreamer.GStreamer;

final class VkGstPlayback {
    static final String TEST_URI="https://gstreamer.freedesktop.org/data/media/sintel_trailer-368p.ogv";
    private final Activity activity;
    private final String token;
    private final Handler ui=new Handler(Looper.getMainLooper());
    private HandlerThread thread;
    private Handler work;
    private long session;
    private volatile boolean closed;
    private boolean ready,desired=true;
    private long started,position,duration;
    private TextView status;
    private Button toggle;
    private static native long open(String uri,Surface surface);
    private static native long[] poll(long session);
    private static native void play(long session,boolean on);
    private static native void seek(long session,long ms);
    private static native void close(long session);
    VkGstPlayback(Activity activity,String token){this.activity=activity;this.token=token;}
    void start(String url){
        Uri uri=Uri.parse(url==null?"":url);
        if(!"https".equals(uri.getScheme()) || uri.getHost()==null || uri.getEncodedQuery()!=null || uri.getFragment()!=null){
            fail("invalid-source"); return;
        }
        try {
            System.loadLibrary("gstreamer_android");
            System.loadLibrary("rfgst");
            GStreamer.init(activity);
        } catch(Exception | LinkageError e){
            Log.e("RuFilmTV-DIAG","VK_GST_INIT_ERROR "+e.getClass().getSimpleName());
            fail("init");return;
        }
        thread=new HandlerThread("RuFilmTV-GStreamer");thread.start();work=new Handler(thread.getLooper());
        FrameLayout root=new FrameLayout(activity);
        root.setBackgroundColor(0xff000000);
        SurfaceView video=new SurfaceView(activity);
        root.addView(video,new FrameLayout.LayoutParams(-1,-1));
        LinearLayout controls=new LinearLayout(activity);
        controls.setGravity(Gravity.CENTER);controls.setBackgroundColor(0xdd202024);
        status=new TextView(activity);status.setTextColor(0xfff4c542);status.setText("GStreamer · Подключение…");
        controls.addView(status,new LinearLayout.LayoutParams(0,-2,1));
        controls.addView(button("−10 с",()->move(-10000)));
        toggle=button("Пауза",()->setPlaying(!desired));controls.addView(toggle);
        controls.addView(button("+10 с",()->move(10000)));
        controls.addView(button("Выход",activity::finish));
        root.addView(controls,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        video.getHolder().addCallback(new SurfaceHolder.Callback(){
            public void surfaceCreated(SurfaceHolder holder){
                Surface surface=holder.getSurface();
                if(closed)return;
                started=SystemClock.elapsedRealtime();
                work.post(()->{
                    if(closed||session!=0)return;
                    session=open(url,surface);
                    if(session==0){ui.post(()->fail("pipeline"));return;}
                    Log.i("RuFilmTV-DIAG","VK_GST_START test="+token.isEmpty());
                    work.post(tick);
                });
            }
            public void surfaceChanged(SurfaceHolder h,int f,int w,int hgt){}
            public void surfaceDestroyed(SurfaceHolder h){release();}
        });
        activity.setContentView(root);toggle.requestFocus();
    }
    private Button button(String label,Runnable action){Button b=new Button(activity);b.setText(label);b.setOnClickListener(v->action.run());return b;}
    private final Runnable tick=new Runnable(){
        public void run(){
            if(closed||session==0)return;
            long[] values=poll(session);
            if(values==null){ui.post(()->fail("poll"));return;}
            ui.post(()->update(values));
            if(values[0]==0&&!closed)work.postDelayed(this,350);
        }
    };
    private void update(long[] a){
        if(closed)return;
        if(a[0]==-1){fail("stream");return;}
        if(a[0]==2){activity.finish();return;}
        position=a[3];duration=a[4];
        if(!ready&&a[1]>0&&a[2]>0&&position>0){
            ready=true;
            if(!token.isEmpty())MainActivity.reportNativeVkButtonState(token,true);
            Log.i("RuFilmTV-DIAG","VK_GST_READY audio="+a[1]+" video="+a[2]+" ms="+(SystemClock.elapsedRealtime()-started));
        }
        if(!ready&&SystemClock.elapsedRealtime()-started>35000){fail("timeout");return;}
        if(ready){status.setTextColor(0xff8bd49a);status.setText("GStreamer · "+Math.max(0,position/1000)+" с");}
    }
    private void setPlaying(boolean on){desired=on;if(closed||work==null)return;toggle.setText(on?"Пауза":"Пуск");work.post(()->{if(session!=0)play(session,on);});}
    private void move(long delta){if(closed||work==null||duration<=0)return;long target=Math.max(0,Math.min(duration,position+delta));work.post(()->{if(session!=0)seek(session,target);});}
    boolean handleKey(KeyEvent e){
        if(e==null||closed||e.getAction()!=KeyEvent.ACTION_DOWN)return false;
        switch(e.getKeyCode()){
            case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE:setPlaying(!desired);return true;
            case KeyEvent.KEYCODE_MEDIA_PLAY:setPlaying(true);return true;
            case KeyEvent.KEYCODE_MEDIA_PAUSE:setPlaying(false);return true;
            case KeyEvent.KEYCODE_MEDIA_REWIND:move(-10000);return true;
            case KeyEvent.KEYCODE_MEDIA_FAST_FORWARD:move(10000);return true;
            default:return false;
        }
    }
    private void fail(String reason){
        if(closed)return;
        Log.w("RuFilmTV-DIAG","VK_GST_FAILED reason="+reason);
        if(!token.isEmpty())MainActivity.reportNativeVkButtonState(token,false);
        Toast.makeText(activity,"GStreamer: ошибка "+reason,Toast.LENGTH_LONG).show();
        release();activity.finish();
    }
    void release(){
        if(closed)return;closed=true;ui.removeCallbacksAndMessages(null);
        if(work!=null){work.removeCallbacksAndMessages(null);work.post(()->{if(session!=0){close(session);session=0;}thread.quitSafely();});}
        if(!token.isEmpty())MainActivity.syncOriginalPlayback(Math.max(0,position),false);
        Log.i("RuFilmTV-DIAG","VK_GST_RELEASE_REQUEST");
    }
}
