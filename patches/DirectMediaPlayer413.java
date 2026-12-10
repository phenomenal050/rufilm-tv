package tv.rufilm.app;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Toast;
import androidx.media3.common.AudioAttributes;
import androidx.media3.common.MediaItem;
import androidx.media3.common.MimeTypes;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;
import java.util.Locale;

/** Private fullscreen player for direct, externally playable HTTPS media links. */
public final class DirectMediaPlayer413 extends Activity {
    private ExoPlayer player;
    private PlayerView view;
    private Uri source;
    private long position;
    private boolean play = true;

    static boolean isDirectLink(Uri uri) {
        if (uri == null || !"https".equalsIgnoreCase(uri.getScheme()) ||
            uri.getHost() == null || uri.getUserInfo() != null ||
            uri.getEncodedQuery() != null || uri.getEncodedFragment() != null) return false;
        String path = uri.getPath();
        if (path == null) return false;
        path = path.toLowerCase(Locale.ROOT);
        return path.endsWith(".mp4") || path.endsWith(".m3u8") || path.endsWith(".mpd");
    }

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        source = getIntent().getData();
        if (!isDirectLink(source)) { finish(); return; }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        view = new PlayerView(this);
        view.setUseController(true);
        view.setControllerShowTimeoutMs(5000);
        view.setFocusable(true);
        view.setFocusableInTouchMode(true);
        setContentView(view);
        if (state != null) {
            position = state.getLong("position", 0);
            play = state.getBoolean("play", true);
        }
    }

    @Override protected void onStart() {
        super.onStart();
        if (view == null || player != null) return;
        player = new ExoPlayer.Builder(this).setSeekBackIncrementMs(10000)
            .setSeekForwardIncrementMs(10000).build();
        player.setAudioAttributes(AudioAttributes.DEFAULT, true);
        view.setPlayer(player);
        player.addListener(new Player.Listener() {
            @Override public void onPlayerError(PlaybackException error) {
                android.util.Log.e("RuFilmTV-Media413", "Playback error=" + error.getErrorCodeName());
                Toast.makeText(DirectMediaPlayer413.this,
                    "Media3: " + error.getErrorCodeName(), Toast.LENGTH_LONG).show();
                view.showController();
            }
            @Override public void onPlaybackStateChanged(int state) {
                android.util.Log.i("RuFilmTV-Media413", "Playback state=" + state);
            }
            @Override public void onIsPlayingChanged(boolean playing) {
                android.util.Log.i("RuFilmTV-Media413", "Playing=" + playing);
            }
        });
        String path = source.getPath().toLowerCase(Locale.ROOT);
        MediaItem.Builder item = new MediaItem.Builder().setUri(source);
        if (path.endsWith(".m3u8")) item.setMimeType(MimeTypes.APPLICATION_M3U8);
        else if (path.endsWith(".mpd")) item.setMimeType(MimeTypes.APPLICATION_MPD);
        player.setMediaItem(item.build());
        player.seekTo(position);
        player.setPlayWhenReady(play);
        player.prepare();
        view.requestFocus();
        view.showController();
        android.util.Log.i("RuFilmTV-Media413", "Native direct player started");
    }

    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (player != null && view != null) {
            int key = event.getKeyCode();
            boolean hidden = !view.isControllerFullyVisible();
            boolean toggle = key == KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE ||
                (hidden && (key == KeyEvent.KEYCODE_DPAD_CENTER || key == KeyEvent.KEYCODE_ENTER));
            boolean back = key == KeyEvent.KEYCODE_MEDIA_REWIND || (hidden && key == KeyEvent.KEYCODE_DPAD_LEFT);
            boolean forward = key == KeyEvent.KEYCODE_MEDIA_FAST_FORWARD || (hidden && key == KeyEvent.KEYCODE_DPAD_RIGHT);
            if (toggle || back || forward || key == KeyEvent.KEYCODE_MEDIA_PLAY || key == KeyEvent.KEYCODE_MEDIA_PAUSE) {
                if (event.getAction() == KeyEvent.ACTION_DOWN && event.getRepeatCount() == 0) {
                    if (toggle) { if (player.getPlayWhenReady()) player.pause(); else player.play(); }
                    else if (back) player.seekBack();
                    else if (forward) player.seekForward();
                    else if (key == KeyEvent.KEYCODE_MEDIA_PLAY) player.play();
                    else player.pause();
                    view.showController();
                }
                return true;
            }
        }
        return super.dispatchKeyEvent(event);
    }

    @Override protected void onStop() { release(); super.onStop(); }
    @Override protected void onDestroy() { release(); super.onDestroy(); }
    @Override protected void onSaveInstanceState(Bundle out) {
        out.putLong("position", player == null ? position : player.getCurrentPosition());
        out.putBoolean("play", player == null ? play : player.getPlayWhenReady());
        super.onSaveInstanceState(out);
    }
    private void release() {
        if (player == null) return;
        position = player.getCurrentPosition();
        play = player.getPlayWhenReady();
        view.setPlayer(null);
        player.release();
        player = null;
        android.util.Log.i("RuFilmTV-Media413", "Native player released");
    }
}
