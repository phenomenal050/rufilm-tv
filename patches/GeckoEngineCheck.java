package tv.rufilm.app;
import android.app.Activity;
import android.app.Dialog;
import android.graphics.Color;
import android.util.Log;
import android.view.View;
import android.widget.Button;
import android.widget.LinearLayout;
import android.widget.TextView;
import org.mozilla.geckoview.GeckoRuntime;
import org.mozilla.geckoview.GeckoSession;
import org.mozilla.geckoview.GeckoView;
import org.mozilla.geckoview.GeckoResult;
import org.mozilla.geckoview.AllowOrDeny;

/** Fixed, public browser-compatibility fixtures; no provider integration. */
final class GeckoEngineCheck {
    private static GeckoRuntime runtime;
    private static final String TAG="RuFilmTV-DIAG";
    private static final String PAGE="https://example.org/";
    private static final String VIDEO="https://mdn.github.io/shared-assets/videos/flower.mp4";
    static void show(Activity owner) {
        if(owner.isFinishing() || owner.isDestroyed())return;
        Dialog dialog=new Dialog(owner,android.R.style.Theme_Material_NoActionBar);
        LinearLayout root=new LinearLayout(owner);
        root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(0xff171717);
        TextView status=new TextView(owner);
        status.setTextColor(Color.WHITE);status.setTextSize(16);
        status.setText("GeckoView: контроль стандартного HTTPS и MP4");
        root.addView(status,new LinearLayout.LayoutParams(-1,-2));
        LinearLayout controls=new LinearLayout(owner);
        root.addView(controls,new LinearLayout.LayoutParams(-1,-2));
        GeckoView view=new GeckoView(owner);
        root.addView(view,new LinearLayout.LayoutParams(-1,0,1));
        GeckoSession session=new GeckoSession();
        session.setContentDelegate(new GeckoSession.ContentDelegate(){
            @Override public void onFullScreen(GeckoSession s,boolean full){
                status.setVisibility(full?View.GONE:View.VISIBLE);
                controls.setVisibility(full?View.GONE:View.VISIBLE);
                Log.i(TAG,"GECKO377_FULLSCREEN enabled="+full);
            }
            @Override public void onCrash(GeckoSession s){
                status.setText("Ошибка процесса Gecko");
                Log.e(TAG,"GECKO377_CONTENT_CRASH");
            }
        });
        session.setNavigationDelegate(new GeckoSession.NavigationDelegate(){
            @Override public GeckoResult<AllowOrDeny> onLoadRequest(GeckoSession s,LoadRequest r){
                return GeckoResult.fromValue(PAGE.equals(r.uri)||VIDEO.equals(r.uri)?AllowOrDeny.ALLOW:AllowOrDeny.DENY);
            }
        });
        session.setProgressDelegate(new GeckoSession.ProgressDelegate(){
            @Override public void onPageStart(GeckoSession s,String url){
                status.setText("Загрузка контрольного ресурса");Log.i(TAG,"GECKO377_PAGE_START");
            }
            @Override public void onPageStop(GeckoSession s,boolean success){
                status.setText(success?"Контрольный ресурс загружен":"Ошибка загрузки контрольного ресурса");
                Log.i(TAG,"GECKO377_PAGE_STOP success="+success);
            }
        });
        button(controls,"HTTPS",()->session.loadUri(PAGE));
        button(controls,"Видео MDN",()->session.loadUri(VIDEO));
        button(controls,"Закрыть",dialog::dismiss);
        dialog.setContentView(root);
        dialog.setOnDismissListener(d->{view.releaseSession();session.close();Log.i(TAG,"GECKO377_CLOSE");});
        try{
            if(runtime==null)runtime=GeckoRuntime.create(owner.getApplicationContext());
            session.open(runtime);view.setSession(session);dialog.show();view.requestFocus();
            Log.i(TAG,"GECKO377_START sdk="+android.os.Build.VERSION.SDK_INT+" abi="+String.join(",",android.os.Build.SUPPORTED_ABIS));
            session.loadUri(PAGE);
        }catch(RuntimeException | LinkageError e){
            if(dialog.isShowing())dialog.dismiss();
            else {try{view.releaseSession();session.close();}catch(RuntimeException ignored){}}
            android.widget.Toast.makeText(owner,"GeckoView не запустился: "+e.getClass().getSimpleName(),android.widget.Toast.LENGTH_LONG).show();
            Log.e(TAG,"GECKO377_INIT_ERROR "+e.getClass().getSimpleName());
        }
    }
    private static void button(LinearLayout bar,String text,Runnable action){
        Button b=new Button(bar.getContext());b.setText(text);b.setOnClickListener(v->action.run());bar.addView(b,new LinearLayout.LayoutParams(0,-2,1));
    }
}
