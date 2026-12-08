package tv.rufilm.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.view.View;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.Toast;
import android.util.Log;
import androidx.media3.common.C;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.util.UnstableApi;
import androidx.media3.datasource.DefaultHttpDataSource;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory;
import androidx.media3.exoplayer.upstream.DefaultLoadErrorHandlingPolicy;
import androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy;
import androidx.media3.ui.PlayerView;

@UnstableApi
public final class PublicMediaPlayerActivity extends Activity {
    private ExoPlayer player;
    private PlayerView view;
    private boolean started;
    @Override protected void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
          View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|
          View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|
          View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        view=new PlayerView(this);
        view.setBackgroundColor(Color.BLACK);
        view.setUseController(true);
        view.setFocusable(true);
        setContentView(view);
        view.requestFocus();
    }
    @Override protected void onStart(){
        super.onStart();
        if(started){finish();return;}
        started=true;
        String url=getIntent().getStringExtra("url");
        String type=getIntent().getStringExtra("type");
        if(url==null||type==null||!PublicMediaHandoff.valid(url)||PublicMediaHandoff.mime(type)==null){finish();return;}
        // This activity runs in its own app process; never import browser cookies or headers.
        java.net.CookieHandler.setDefault(null);
        DefaultLoadErrorHandlingPolicy errors=new DefaultLoadErrorHandlingPolicy(){
            @Override public long getRetryDelayMsFor(LoadErrorHandlingPolicy.LoadErrorInfo info){return C.TIME_UNSET;}
            @Override public LoadErrorHandlingPolicy.FallbackSelection getFallbackSelectionFor(LoadErrorHandlingPolicy.FallbackOptions options,LoadErrorHandlingPolicy.LoadErrorInfo info){return null;}
        };
        DefaultHttpDataSource.Factory http=new DefaultHttpDataSource.Factory().setAllowCrossProtocolRedirects(false);
        player=new ExoPlayer.Builder(this).setMediaSourceFactory(
          new DefaultMediaSourceFactory(http).setLoadErrorHandlingPolicy(errors)).build();
        view.setPlayer(player);
        player.addListener(new Player.Listener(){
            @Override public void onPlaybackStateChanged(int state){Log.i(PublicMediaHandoff.TAG,"M3380_STATE "+state);}
            @Override public void onIsPlayingChanged(boolean playing){Log.i(PublicMediaHandoff.TAG,"M3380_PLAYING "+playing);}
            @Override public void onPlayerError(PlaybackException error){
                Log.w(PublicMediaHandoff.TAG,"M3380_ERROR code="+error.errorCode);
                if(player!=null)player.setPlayWhenReady(false);
                Toast.makeText(PublicMediaPlayerActivity.this,"Media3: ошибка "+error.errorCode+". Возврат к исходному плееру.",Toast.LENGTH_LONG).show();
                finish();
            }
        });
        player.setMediaItem(new MediaItem.Builder().setUri(url).setMimeType(PublicMediaHandoff.mime(type)).build(),Math.max(0,getIntent().getLongExtra("position",0)));
        player.prepare();
        player.play();
    }
    @Override protected void onStop(){
        if(player!=null){view.setPlayer(null);player.release();player=null;Log.i(PublicMediaHandoff.TAG,"M3380_RELEASE");}
        super.onStop();
    }
}
