package tv.rufilm.app;

import android.app.Activity;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.util.Log;
import android.view.Gravity;
import android.view.KeyEvent;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import org.videolan.libvlc.LibVLC;
import org.videolan.libvlc.Media;
import org.videolan.libvlc.MediaPlayer;
import org.videolan.libvlc.util.VLCVideoLayout;
import java.util.ArrayList;
import java.util.Locale;

/** Isolated experiment: only already validated, public standalone media.
 * No WebView session credentials, headers, proxy or media URL rewriting. */
final class VkVlcPlayback {
    private final Activity activity;
    private final String selection;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private LibVLC lib;
    private MediaPlayer player;
    private TextView status;
    private Button toggle;
    private boolean released, ready, videoOutput;
    private long started;
    VkVlcPlayback(Activity activity, String selection) {
        this.activity = activity;
        this.selection = selection;
    }
    void start(String url) {
        try {
            Uri uri = Uri.parse(url == null ? "" : url);
            String path = uri.getPath();
            if (!"https".equals(uri.getScheme()) || uri.getHost() == null ||
                uri.getEncodedQuery() != null || uri.getFragment() != null || path == null ||
                !(path.toLowerCase(Locale.ROOT).endsWith(".mpd") ||
                  path.toLowerCase(Locale.ROOT).endsWith(".m3u8") ||
                  path.toLowerCase(Locale.ROOT).endsWith(".mp4") ||
                  path.toLowerCase(Locale.ROOT).endsWith(".webm"))) {
                fail("invalid-public-source"); return;
            }
            started = android.os.SystemClock.elapsedRealtime();
            FrameLayout root = new FrameLayout(activity);
            root.setBackgroundColor(0xff000000);
            VLCVideoLayout layout = new VLCVideoLayout(activity);
            root.addView(layout,new FrameLayout.LayoutParams(-1,-1));
            LinearLayout controls = new LinearLayout(activity);
            controls.setGravity(Gravity.CENTER);
            controls.setPadding(12,8,12,8);
            controls.setBackgroundColor(0xdd202024);
            status = new TextView(activity);
            status.setTextColor(0xfff4c542);
            status.setText("VK · LibVLC · Подключение…");
            controls.addView(status,new LinearLayout.LayoutParams(0,-2,1));
            Button back = button("−10 с", () -> seek(-10000));
            controls.addView(back);
            toggle = button("Пауза", () -> {
                if (player != null) { if(player.isPlaying()) player.pause(); else player.play(); }
            });
            controls.addView(toggle);
            controls.addView(button("+10 с", () -> seek(10000)));
            controls.addView(button("Выход", activity::finish));
            root.addView(controls,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
            activity.setContentView(root);
            toggle.requestFocus();
            lib = new LibVLC(activity,new ArrayList<String>());
            player = new MediaPlayer(lib);
            player.attachViews(layout,null,false,false);
            player.setEventListener(event -> {
                final int type = event.type;
                final int outputs = type == MediaPlayer.Event.Vout ? event.getVoutCount() : 0;
                handler.post(() -> {
                    if (released) return;
                    if (type == MediaPlayer.Event.Vout) videoOutput = outputs > 0;
                    if (type == MediaPlayer.Event.EncounteredError) fail("playback-error");
                    if (type == MediaPlayer.Event.EndReached) activity.finish();
                });
            });
            Media media = new Media(lib,uri);
            try { player.setMedia(media); } finally { media.release(); }
            Log.i("RuFilmTV-DIAG","VK_VLC_START public=true");
            player.play();
            handler.post(poll);
        } catch (RuntimeException | LinkageError e) {
            Log.e("RuFilmTV-DIAG","VK_VLC_INIT_ERROR "+e.getClass().getSimpleName());
            fail("initialization");
        }
    }
    private Button button(String title,Runnable action) {
        Button button = new Button(activity);
        button.setText(title);
        button.setOnClickListener(v -> action.run());
        return button;
    }
    private final Runnable poll = new Runnable() {
        @Override public void run() {
            if (released || player == null) return;
            boolean playing = player.isPlaying();
            boolean audio = player.getAudioTrack() >= 0;
            boolean video = player.getVideoTrack() >= 0 && videoOutput;
            if (!ready && playing && audio && video && player.getTime() > 0) {
                ready = true;
                MainActivity.reportNativeVkButtonState(selection,true);
                Log.i("RuFilmTV-DIAG","VK_VLC_READY audio=true video=true ms="+
                    (android.os.SystemClock.elapsedRealtime()-started));
            }
            if (!ready && android.os.SystemClock.elapsedRealtime()-started > 30000) {
                Log.w("RuFilmTV-DIAG","VK_VLC_TRACK_TIMEOUT audio="+audio+" video="+video);
                fail("track-timeout"); return;
            }
            if (ready) {
                status.setTextColor(0xff8bd49a);
                status.setText("VK · LibVLC · "+Math.max(0,player.getTime()/1000)+" с");
            }
            toggle.setText(playing ? "Пауза" : "Пуск");
            handler.postDelayed(this,500);
        }
    };
    private void seek(long delta) {
        if (player != null && player.isSeekable())
            player.setTime(Math.max(0,Math.min(player.getLength(),player.getTime()+delta)));
    }
    boolean handleKey(KeyEvent event) {
        if (event == null || player == null || released || event.getAction()!=KeyEvent.ACTION_DOWN) return false;
        switch (event.getKeyCode()) {
            case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE: if(player.isPlaying()) player.pause(); else player.play(); return true;
            case KeyEvent.KEYCODE_MEDIA_PLAY: player.play(); return true;
            case KeyEvent.KEYCODE_MEDIA_PAUSE: player.pause(); return true;
            case KeyEvent.KEYCODE_MEDIA_REWIND: seek(-10000); return true;
            case KeyEvent.KEYCODE_MEDIA_FAST_FORWARD: seek(10000); return true;
            default: return false;
        }
    }
    private void fail(String reason) {
        if (released) return;
        Log.w("RuFilmTV-DIAG","VK_VLC_FAILED reason="+reason);
        MainActivity.reportNativeVkButtonState(selection,false);
        Toast.makeText(activity,"LibVLC: не удалось воспроизвести видео",Toast.LENGTH_LONG).show();
        release();
        activity.finish();
    }
    void release() {
        if (released) return;
        released = true;
        handler.removeCallbacksAndMessages(null);
        if (player != null) {
            long position = Math.max(0,player.getTime());
            player.setEventListener(null);
            player.stop();
            player.detachViews();
            player.release();
            player = null;
            MainActivity.syncOriginalPlayback(position,false);
        }
        if (lib != null) { lib.release(); lib = null; }
        Log.i("RuFilmTV-DIAG","VK_VLC_RELEASED");
    }
}
