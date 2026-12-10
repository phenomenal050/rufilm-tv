package tv.rufilm.app;

import android.app.Activity;
import android.os.Bundle;
import android.view.View;
import android.view.WindowManager;
import android.widget.Toast;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;

/** Diagnostic player. Fixed local asset or public Apple developer HLS example. No WebView integration. */
public final class NativePlayerTest403 extends Activity {
    private ExoPlayer player;
    private PlayerView view;
    private long position;
    private boolean play = true;
    private boolean network;
    private static final String PUBLIC_HLS = "https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8";

    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        network = getIntent().getBooleanExtra("test_hls", false);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
        view = new PlayerView(this);
        view.setUseController(true);
        view.setFocusable(true);
        setContentView(view);
        if (state != null) {
            position = state.getLong("position", 0);
            play = state.getBoolean("play", true);
        }
    }

    @Override protected void onStart() {
        super.onStart();
        if (player != null) return;
        player = new ExoPlayer.Builder(this).build();
        android.util.Log.i("RuFilmTV-Test403", network ? "Public HTTPS HLS test" : "Local MP4 test");
        view.setPlayer(player);
        player.addListener(new Player.Listener() {
            @Override public void onPlayerError(PlaybackException error) {
                android.util.Log.e("RuFilmTV-Test403", (network ? "HLS" : "Local") + " Media3 error " + error.getErrorCodeName(), error);
                Toast.makeText(NativePlayerTest403.this, "Media3: " + error.getErrorCodeName(), Toast.LENGTH_LONG).show();
            }
            @Override public void onPlaybackStateChanged(int state) {
                android.util.Log.i("RuFilmTV-Test403", "Playback state=" + state);
            }
        });
        player.setMediaItem(network
            ? new MediaItem.Builder().setUri(PUBLIC_HLS)
                .setMimeType(androidx.media3.common.MimeTypes.APPLICATION_M3U8).build()
            : MediaItem.fromUri("asset:///media3-test403.mp4"));
        player.setRepeatMode(Player.REPEAT_MODE_ONE);
        player.seekTo(position);
        player.setPlayWhenReady(play);
        player.prepare();
        view.requestFocus();
    }

    @Override protected void onStop() {
        release();
        super.onStop();
    }

    @Override protected void onDestroy() {
        release();
        super.onDestroy();
    }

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
    }
}
