package tv.rufilm.app;

import android.app.Activity;
import android.os.Bundle;
import android.net.Uri;
import android.graphics.Color;
import android.view.View;
import android.view.WindowManager;
import android.widget.Toast;
import androidx.media3.common.MediaItem;
import androidx.media3.common.PlaybackException;
import androidx.media3.common.Player;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.ui.PlayerView;

/** Offline decoder and UI check using only app-generated original media. */
@androidx.media3.common.util.UnstableApi
public final class LocalCodecTestActivity extends Activity {
    private PlayerView view;
    private ExoPlayer player;
    private RuFilmDiagnostics.Session diagnostics;
    private long resumePosition;
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|
            View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|
            View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        view=new PlayerView(this);
        view.setBackgroundColor(Color.BLACK);
        view.setUseController(true);
        view.setControllerAutoShow(true);
        view.setControllerShowTimeoutMs(4000);
        setContentView(view);
        view.setFocusable(true);
        view.requestFocus();
    }
    @Override protected void onStart(){
        super.onStart();
        try {
            RuFilmDiagnostics.localTestOpened(this);
            player=new ExoPlayer.Builder(this).build();
            diagnostics=RuFilmDiagnostics.attach(this,player);
            view.setPlayer(player);
            player.addListener(new Player.Listener(){
                @Override public void onPlayerError(PlaybackException e){
                    Toast.makeText(LocalCodecTestActivity.this,"Ошибка теста: "+e.getErrorCodeName(),Toast.LENGTH_LONG).show();
                    view.showController();
                }
                @Override public void onPlaybackStateChanged(int state){
                    if(state==Player.STATE_ENDED){
                        view.showController();
                        Toast.makeText(LocalCodecTestActivity.this,"Тест завершён. Назад — выход, Play — повтор.",Toast.LENGTH_LONG).show();
                    }
                }
            });
            Uri source=Uri.parse("android.resource://"+getPackageName()+"/"+R.raw.rf_codec_test);
            player.setMediaItem(MediaItem.fromUri(source));
            if(resumePosition>0)player.seekTo(resumePosition);
            player.prepare();
            player.play();
            view.showController();
        }catch(RuntimeException e){
            release();
            Toast.makeText(this,"Не удалось открыть локальный тест",Toast.LENGTH_LONG).show();
            finish();
        }
    }
    @Override protected void onPause(){
        if(player!=null)player.pause();
        super.onPause();
    }
    @Override protected void onResume(){
        super.onResume();
        if(player!=null&&player.getPlaybackState()!=Player.STATE_ENDED)player.play();
    }
    @Override protected void onStop(){
        if(player!=null)resumePosition=player.getCurrentPosition();
        release();
        super.onStop();
    }
    @Override protected void onDestroy(){
        release();
        super.onDestroy();
    }
    private void release(){
        if(diagnostics!=null){diagnostics.close();diagnostics=null;}
        if(view!=null)view.setPlayer(null);
        if(player!=null){player.release();player=null;}
    }
}
