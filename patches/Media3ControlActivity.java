package tv.rufilm.app;

import android.app.Activity;
import android.os.Bundle;
import android.graphics.Color;
import android.util.Log;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import androidx.annotation.OptIn;
import androidx.media3.common.C;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.common.util.UnstableApi;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory;
import androidx.media3.exoplayer.upstream.DefaultLoadErrorHandlingPolicy;
import androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy;
import androidx.media3.ui.PlayerView;

/** User-initiated control fixture, unrelated to the active website. */
@UnstableApi
public final class Media3ControlActivity extends Activity {
    private static final String TAG="RuFilmTV-DIAG";
    private static final String SAMPLE="https://storage.googleapis.com/gtv-videos-bucket/sample/BigBuckBunny.mp4";
    private ExoPlayer player;
    private PlayerView video;
    private TextView status;
    private boolean started=false;
    @Override protected void onCreate(Bundle state) {
        super.onCreate(state);
        LinearLayout root=new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xff171717);
        status=new TextView(this);
        status.setTextColor(Color.WHITE);
        status.setText("Media3 1.5.1 · Big Buck Bunny · контроль");
        root.addView(status,new LinearLayout.LayoutParams(-1,-2));
        Button close=new Button(this);close.setText("Назад");
        close.setOnClickListener(v->finish());
        root.addView(close,new LinearLayout.LayoutParams(-1,-2));
        video=new PlayerView(this);
        video.setUseController(true);
        root.addView(video,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);
        video.requestFocus();
    }
    @Override protected void onStart(){
        super.onStart();
        if(started)return;
        started=true;
        DefaultLoadErrorHandlingPolicy policy=new DefaultLoadErrorHandlingPolicy(){
            @Override public long getRetryDelayMsFor(LoadErrorHandlingPolicy.LoadErrorInfo errorInfo){return C.TIME_UNSET;}
            @Override public LoadErrorHandlingPolicy.FallbackSelection getFallbackSelectionFor(LoadErrorHandlingPolicy.FallbackOptions options,LoadErrorHandlingPolicy.LoadErrorInfo errorInfo){return null;}
        };
        player=new ExoPlayer.Builder(this).setMediaSourceFactory(new DefaultMediaSourceFactory(this).setLoadErrorHandlingPolicy(policy)).build();
        video.setPlayer(player);
        player.addListener(new Player.Listener(){
            @Override public void onPlaybackStateChanged(int state){
                Log.i(TAG,"M3378_STATE "+state);
                status.setText("Media3 · "+(state==Player.STATE_READY?"Готов":state==Player.STATE_BUFFERING?"Буферизация":state==Player.STATE_ENDED?"Завершено":"Ожидание"));
            }
            @Override public void onIsPlayingChanged(boolean playing){Log.i(TAG,"M3378_PLAYING "+playing);}
            @Override public void onPlayerError(PlaybackException error){
                Log.w(TAG,"M3378_ERROR code="+error.errorCode);
                if(player!=null)player.setPlayWhenReady(false);
                status.setText("Ошибка Media3: "+error.errorCode+" · без повторов");
            }
        });
        Log.i(TAG,"M3378_OPEN fixture=bbb");
        player.setMediaItem(MediaItem.fromUri(SAMPLE));
        player.prepare();
        player.play();
    }
    @Override protected void onStop(){
        if(player!=null){video.setPlayer(null);player.release();player=null;Log.i(TAG,"M3378_RELEASE");}
        super.onStop();
    }
}
