package tv.rufilm.app;
import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import android.webkit.WebView;
import android.util.Log;
import org.json.JSONTokener;

/** Explicit public-media declaration only. No frame traversal or request interception. */
final class PublicHandoff389 {
    private PublicHandoff389(){}
    static void open(Activity activity,WebView web,Runnable unavailable){
        if(web==null||web.getUrl()==null){unavailable.run();return;}
        final String page=web.getUrl();
        // Only a publisher-declared alternate matching the active, same-origin HTML5 video.
        String js="(function(){try{var a=document.querySelectorAll('video');if(a.length!==1)return null;var v=a[0];if(!v.currentSrc)return null;var u=new URL(v.currentSrc,location.href);if(u.protocol!=='https:'||u.origin!==location.origin||u.search||u.hash||u.username||u.password)return null;var ls=document.querySelectorAll('link[rel=alternate][type][href]');for(var i=0;i<ls.length;i++){var l=ls[i];if(!/^(video\\/(mp4|webm)|application\\/(vnd.apple.mpegurl|x-mpegurl|dash\\+xml))$/i.test(l.type))continue;if(new URL(l.href,location.href).href===u.href)return u.href;}return null;}catch(e){return null;}})()";
        web.evaluateJavascript(js,result->{
            if(activity.isFinishing()||!page.equals(web.getUrl()))return;
            try{
                Object value=new JSONTokener(result==null?"null":result).nextValue();
                if(!(value instanceof String)){unavailable.run();return;}
                Uri source=BridgeControlActivity.validated((String)value);
                Uri origin=Uri.parse(page);
                if(source==null||!"https".equals(origin.getScheme())||!source.getHost().equalsIgnoreCase(origin.getHost())||effectivePort(source)!=effectivePort(origin)){
                    unavailable.run();return;
                }
                new android.app.AlertDialog.Builder(activity).setTitle("Media3")
                    .setMessage("Страница объявила прямой источник. Открывайте его только при наличии разрешения на внешнее воспроизведение.")
                    .setNegativeButton("Отмена",null).setPositiveButton("Открыть",(d,w)->{
                        if(!page.equals(web.getUrl()))return;
                        Log.i("RuFilmTV-DIAG","REMOTE389_DECLARED_MEDIA");
                        Intent intent=new Intent(activity,BridgeMediaActivity.class);
                        intent.setData(source);activity.startActivity(intent);
                    }).show();
            }catch(Exception e){unavailable.run();}
        });
    }
    private static int effectivePort(Uri uri){return uri.getPort()==-1?443:uri.getPort();}
}
