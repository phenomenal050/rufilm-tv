package tv.rufilm.app;

import android.app.Activity;
import android.content.Intent;
import android.webkit.WebView;
import android.widget.Toast;
import android.util.Log;
import org.json.JSONObject;
import org.json.JSONTokener;
import java.net.URI;
import androidx.media3.common.MimeTypes;

/** Direct handoff only for a source explicitly exposed by the page.
 * No network observation, cross-origin frame access, credential export or JS bridge.
 */
public final class PublicMediaHandoff {
    private PublicMediaHandoff(){}
    static final String TAG="RuFilmTV-DIAG";
    private static final String SELECT =
        "(function(){"+
        "function find(w){try{var d=w.document;"+
        "var links=Array.from(d.querySelectorAll('link[rel~=\"alternate\"][type][href]'));"+
        "var videos=Array.from(d.querySelectorAll('video'));"+
        "for(var v of videos){if(v.paused||v.ended||!v.currentSrc)continue;"+
        "for(var a of links){var t=(a.type||'').toLowerCase();"+
        "if(!['video/mp4','video/webm','application/vnd.apple.mpegurl','application/x-mpegurl','application/dash+xml'].includes(t))continue;"+
        "var u=new URL(a.href,d.baseURI);"+
        "if(u.protocol!=='https:'||u.username||u.password||u.search||u.hash||u.href!==v.currentSrc)continue;"+
        "return {url:u.href,type:t,position:Math.max(0,v.currentTime||0)};"+
        "}}for(var i=0;i<w.frames.length;i++){var x=find(w.frames[i]);if(x)return x;}"+
        "}catch(e){}return null;}return JSON.stringify(find(window));})()";
    static String mime(String type){
        switch(type){
            case "video/mp4":return MimeTypes.VIDEO_MP4;
            case "video/webm":return MimeTypes.VIDEO_WEBM;
            case "application/vnd.apple.mpegurl":
            case "application/x-mpegurl":return MimeTypes.APPLICATION_M3U8;
            case "application/dash+xml":return MimeTypes.APPLICATION_MPD;
            default:return null;
        }
    }
    static boolean valid(String raw){
        try{
            URI u=new URI(raw);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&u.getHost().contains(".")&&u.getRawUserInfo()==null&&u.getRawQuery()==null&&u.getRawFragment()==null;
        }catch(Exception e){return false;}
    }
    public static void open(Activity owner, WebView web){
        if(web==null||owner.isFinishing())return;
        web.evaluateJavascript(SELECT, result->{
            try{
                Object decoded=new JSONTokener(result).nextValue();
                if(!(decoded instanceof String))throw new IllegalArgumentException();
                JSONObject data=new JSONObject((String)decoded);
                String url=data.getString("url");
                String type=data.getString("type");
                if(!valid(url)||mime(type)==null)throw new IllegalArgumentException();
                long position=(long)(Math.max(0,data.optDouble("position",0))*1000);
                if(owner.isFinishing()||owner.isDestroyed())return;
                Intent intent=new Intent(owner,PublicMediaPlayerActivity.class);
                intent.putExtra("url",url);
                intent.putExtra("type",type);
                intent.putExtra("position",position);
                // Pause only the matching video, in an accessible document.
                String pause="(function(){function p(w){try{for(var v of w.document.querySelectorAll('video')){if(v.currentSrc==="+JSONObject.quote(url)+"){v.pause();return true;}}for(var i=0;i<w.frames.length;i++)if(p(w.frames[i]))return true;}catch(e){}return false;}return p(window);})()";
                web.evaluateJavascript(pause, ok->{
                    if(!"true".equals(ok)||owner.isFinishing()||owner.isDestroyed())return;
                    Log.i(TAG,"M3380_HANDOFF positionMs="+position);
                    owner.startActivity(intent);
                });
            }catch(Exception e){
                Log.i(TAG,"M3380_UNAVAILABLE");
                Toast.makeText(owner,"Источник не предоставил открытый поток для Media3. Используется оригинальный плеер.",Toast.LENGTH_LONG).show();
            }
        });
    }
}
