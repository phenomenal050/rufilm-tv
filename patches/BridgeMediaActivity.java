package tv.rufilm.app;

import android.app.Activity;
import android.net.Uri;
import android.os.Bundle;
import android.util.Log;
import android.view.WindowManager;
import android.widget.Toast;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.datasource.DefaultHttpDataSource;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory;
import androidx.media3.ui.PlayerView;

public final class BridgeMediaActivity extends Activity {
    private static final String TAG="RuFilmTV-DIAG";
    private PlayerView view;
    private ExoPlayer player;
    private Uri source;
    private long position;
    private boolean wanted=true;
    @Override protected void onCreate(Bundle saved) {
        super.onCreate(saved);
        source=getIntent().getData();
        if(source==null || BridgeControlActivity.validated(source.toString())==null) {
            finish(); return;
        }
        if(saved!=null) {
            position=saved.getLong("position");
            wanted=saved.getBoolean("wanted",true);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        view=new PlayerView(this);
        view.setUseController(true);
        setContentView(view);
    }
    @Override protected void onStart() {
        super.onStart();
        if(source==null || view==null || player!=null) return;
        DefaultHttpDataSource.Factory http=new DefaultHttpDataSource.Factory()
            .setConnectTimeoutMs(10000).setReadTimeoutMs(15000)
            .setAllowCrossProtocolRedirects(false);
        player=new ExoPlayer.Builder(this)
            .setMediaSourceFactory(new DefaultMediaSourceFactory(http)).build();
        view.setPlayer(player);
        player.addListener(new Player.Listener(){
            @Override public void onPlaybackStateChanged(int state) {
                Log.i(TAG,"BRIDGE388_MEDIA3_STATE "+state);
            }
            @Override public void onPlayerError(PlaybackException error) {
                Log.i(TAG,"BRIDGE388_MEDIA3_ERROR "+error.errorCode);
                Toast.makeText(BridgeMediaActivity.this,"Ошибка Media3: "+error.errorCode,Toast.LENGTH_LONG).show();
                finish();
            }
        });
        player.setMediaItem(MediaItem.fromUri(source),position);
        player.prepare();
        player.setPlayWhenReady(wanted);
        Log.i(TAG,"BRIDGE388_MEDIA3_OPEN");
    }
    @Override protected void onSaveInstanceState(Bundle out) {
        if(player!=null) {position=player.getCurrentPosition();wanted=player.getPlayWhenReady();}
        out.putLong("position",position);out.putBoolean("wanted",wanted);
        super.onSaveInstanceState(out);
    }
    @Override protected void onStop() {
        if(player!=null) {
            position=player.getCurrentPosition();wanted=player.getPlayWhenReady();
            view.setPlayer(null);player.release();player=null;
            Log.i(TAG,"BRIDGE388_MEDIA3_RELEASE");
        }
        super.onStop();
    }
}
