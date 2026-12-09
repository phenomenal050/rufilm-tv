package tv.rufilm.app;

import android.app.Activity;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.StateListDrawable;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;
import android.widget.Toast;

import androidx.webkit.JavaScriptReplyProxy;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;

import org.json.JSONArray;
import org.json.JSONObject;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/**
 * Native TV UI for existing HTML5 playback. State fields and media actions adapted
 * from Luna Browser (MIT, Nguyen Anh Luan, commit 3833506).
 * Uses explicitly scoped AndroidX WebView messaging rather than a wildcard frame relay.
 */
final class LunaVideoAssistant {
    interface Host { boolean full(); void collapse(); }
    private static final String OBJECT = "RuFilmLuna399";
    private static final String TAG = "RuFilmTV-LUNA399";
    private static final Set<String> ORIGINS = new HashSet<>(Arrays.asList(
        "https://rufilmtv.tv", "https://*.rufilmtv.tv",
        "https://alloha.tv", "https://*.alloha.tv"));
    private final Activity activity;
    private final WebView web;
    private final Host host;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final Map<String,State> frames = new HashMap<>();
    private final HashSet<Integer> consumed = new HashSet<>();
    private boolean supported, enabled, rowMode;
    private FrameLayout layer;
    private LinearLayout panel, row;
    private TextView status, time;
    private ProgressBar progress;
    private Button back10, play, forward10, exit;
    private State selected;
    private int pending;
    private String pendingId;
    private final Runnable settle = this::commitSeek;
    private final Runnable hide = this::hideIfIdle;
    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (!enabled) return;
            refresh();
            if (enabled) handler.postDelayed(this,350);
        }
    };
    private static final class State {
        String id;
        JavaScriptReplyProxy proxy;
        long seen;
        boolean paused, buffering, failed, seekable;
        double pos, duration, area;
    }
    LunaVideoAssistant(Activity activity, WebView web, Host host) {
        this.activity=activity; this.web=web; this.host=host;
        install();
    }
    private void install() {
        if (!WebViewFeature.isFeatureSupported(WebViewFeature.WEB_MESSAGE_LISTENER)
            || !WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)) {
            android.util.Log.i(TAG,"Unsupported WebView document-start/message API"); return;
        }
        try {
            String script;
            try (InputStream in=activity.getAssets().open("luna-video-control.js");
                 ByteArrayOutputStream out=new ByteArrayOutputStream()) {
                byte[] bytes=new byte[4096]; int n;
                while((n=in.read(bytes))!=-1) out.write(bytes,0,n);
                script=out.toString("UTF-8");
            }
            WebViewCompat.addWebMessageListener(web,OBJECT,ORIGINS,
                (view,message,sourceOrigin,isMainFrame,replyProxy)-> {
                    if (!supported || !enabled || !allowed(sourceOrigin)) return;
                    try { receive(sourceOrigin,message.getData(),replyProxy); }
                    catch (RuntimeException ignored) {}
                });
            try {
                WebViewCompat.addDocumentStartJavaScript(web,script,ORIGINS);
                supported=true;
                android.util.Log.i(TAG,"Scoped HTML5 controller registered");
            } catch (RuntimeException e) {
                WebViewCompat.removeWebMessageListener(web,OBJECT);
                throw e;
            }
        } catch (Exception e) {
            android.util.Log.w(TAG,"Controller registration failed: "+e.getClass().getSimpleName());
        }
    }
    private static boolean allowed(Uri u) {
        if (u==null || !"https".equalsIgnoreCase(u.getScheme()) ||
                (u.getPort()!=-1 && u.getPort()!=443) || u.getHost()==null) return false;
        String h=u.getHost().toLowerCase(Locale.ROOT);
        return h.equals("rufilmtv.tv") || h.endsWith(".rufilmtv.tv")
            || h.equals("alloha.tv") || h.endsWith(".alloha.tv");
    }
    private void receive(Uri origin,String raw,JavaScriptReplyProxy reply) {
        if(raw==null||raw.length()>512||reply==null)return;
        try {
            JSONObject o=new JSONObject(raw);
            String local=o.getString("id");
            if(!local.matches("[a-z0-9]{5,48}"))return;
            JSONArray a=o.getJSONArray("s");
            if(a.length()!=8)return;
            State s=new State();
            s.id=origin.toString()+"|"+local; s.proxy=reply; s.seen=SystemClock.uptimeMillis();
            s.paused=a.getBoolean(0); s.pos=a.getDouble(1);s.duration=a.getDouble(2);
            s.buffering=a.getBoolean(3);s.failed=a.getBoolean(4);s.area=a.getDouble(5);
            s.seekable=a.getBoolean(7);
            if(!Double.isFinite(s.pos)||!Double.isFinite(s.duration)||!Double.isFinite(s.area)
                ||s.pos<0||s.duration<0||s.pos>1e9||s.duration>1e9||s.area<12000||s.area>1e8)return;
            if(frames.size()>=24&&!frames.containsKey(s.id))return;
            frames.put(s.id,s);
        }catch(Exception ignored){}
    }
    boolean enable() {
        if(!supported){toast("WebView не поддерживает видеоассистент Luna");return false;}
        if(!allowed(Uri.parse(web.getUrl()==null?"":web.getUrl()))){
            toast("Видеоассистент доступен на разрешённых страницах");return false;
        }
        enabled=true;rowMode=false;frames.clear();selected=null;cancelSeek();
        handler.removeCallbacks(tick);handler.post(tick);
        toast("Видеоассистент Luna: откройте оригинальное видео на весь экран");
        return true;
    }
    void pageChanged(){frames.clear();selected=null;cancelSeek();removePanel();}
    private void refresh(){
        if(activity.isFinishing()||activity.isDestroyed()){disable();return;}
        if(!host.full()){removePanel();cancelSeek();return;}
        if(layer==null) createPanel();
        if(layer==null)return;
        long now=SystemClock.uptimeMillis();
        Iterator<State> it=frames.values().iterator();
        while(it.hasNext())if(now-it.next().seen>2300)it.remove();
        State best=null,second=null;
        for(State s:frames.values()){
            if(s.failed)continue;
            if(best==null||s.area>best.area){second=best;best=s;}
            else if(second==null||s.area>second.area)second=s;
        }
        // If there are two comparably sized videos, don't guess which one to operate.
        if(best!=null&&second!=null&&second.area>best.area*.8)best=null;
        if(pendingId!=null&&(best==null||!pendingId.equals(best.id)))cancelSeek();
        selected=best;
        if(best==null){
            status.setText("Видеоассистент • ожидание HTML5-видео");
            time.setText("Нет подтверждённого состояния плеера");
            progress.setProgress(0); setControls(false,false);
            return;
        }
        boolean seek=best.seekable&&best.duration>0;
        setControls(true,seek);
        status.setText(best.buffering?"RuFilmTV • Буферизация":best.paused?"RuFilmTV • Пауза":"RuFilmTV • Воспроизведение");
        play.setText(best.paused?"▶":"Ⅱ");
        double pos=Math.max(0,Math.min(best.duration>0?best.duration:1e9,best.pos+pending));
        time.setText(format(pos)+" / "+(best.duration>0?format(best.duration):"—"));
        progress.setProgress(best.duration>0?(int)Math.round(1000*pos/best.duration):0);
    }
    private int dp(float n){return Math.round(n*activity.getResources().getDisplayMetrics().density);}
    private void toast(String s){Toast.makeText(activity,s,Toast.LENGTH_SHORT).show();}
    private String format(double n){
        long s=Math.max(0,(long)n);
        return s>=3600?String.format(Locale.ROOT,"%d:%02d:%02d",s/3600,s/60%60,s%60)
                     :String.format(Locale.ROOT,"%02d:%02d",s/60,s%60);
    }
    private GradientDrawable shape(int c,int radius,int border){
        GradientDrawable d=new GradientDrawable();d.setColor(c);d.setCornerRadius(dp(radius));
        if(border!=0)d.setStroke(dp(2),border);return d;
    }
    private void createPanel(){
        if(!(activity.getWindow().getDecorView() instanceof FrameLayout))return;
        FrameLayout decor=(FrameLayout)activity.getWindow().getDecorView();
        layer=new FrameLayout(activity);layer.setClickable(false);layer.setFocusable(false);
        decor.addView(layer,new FrameLayout.LayoutParams(-1,-1));
        panel=new LinearLayout(activity);panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(18),dp(12),dp(18),dp(12));
        panel.setBackground(shape(0xf015171c,12,0xff373a42));
        int width=Math.max(dp(240),Math.min(dp(860),decor.getWidth()-dp(36)));
        FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(width,-2,Gravity.BOTTOM|Gravity.CENTER_HORIZONTAL);
        lp.bottomMargin=dp(22);layer.addView(panel,lp);
        status=new TextView(activity);status.setTextColor(Color.WHITE);status.setTextSize(17);
        status.setText("RuFilmTV • Видеоассистент");panel.addView(status);
        progress=new ProgressBar(activity,null,android.R.attr.progressBarStyleHorizontal);
        progress.setMax(1000);progress.setProgressTintList(ColorStateList.valueOf(0xffe4374c));
        panel.addView(progress,new LinearLayout.LayoutParams(-1,dp(18)));
        time=new TextView(activity);time.setTextColor(0xffdddddf);time.setTextSize(13);
        panel.addView(time);
        row=new LinearLayout(activity);row.setOrientation(LinearLayout.HORIZONTAL);
        row.setGravity(Gravity.CENTER);panel.addView(row,new LinearLayout.LayoutParams(-1,dp(50)));
        back10=button("−10 с",()->queue(-10));
        play=button("▶ / Ⅱ",()->command("toggle",0));
        forward10=button("+10 с",()->queue(10));
        exit=button("Выход",this::exit);
        TextView hint=new TextView(activity);hint.setTextSize(12);hint.setTextColor(0xffaeb0b8);
        hint.setText("← → перемотка   •   OK пауза   •   ↓ кнопки   •   BACK выход");
        panel.addView(hint);
        setControls(false,false);rowMode=false;show();
    }
    private Button button(String label,Runnable action){
        Button b=new Button(activity);b.setText(label);b.setTextColor(Color.WHITE);b.setTextSize(15);
        b.setAllCaps(false);b.setMinWidth(0);b.setMinimumWidth(0);b.setMinHeight(0);b.setMinimumHeight(0);
        StateListDrawable bg=new StateListDrawable();
        bg.addState(new int[]{-android.R.attr.state_enabled},shape(0xff22242a,7,0));
        bg.addState(new int[]{android.R.attr.state_focused},shape(0xffa91f35,7,0xffff6272));
        bg.addState(new int[]{},shape(0xff30323a,7,0));b.setBackground(bg);
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(0,-1,1);lp.setMargins(dp(3),dp(3),dp(3),dp(3));
        row.addView(b,lp);b.setOnClickListener(v->{action.run();show();});return b;
    }
    private void setControls(boolean available,boolean seek){
        if(play==null)return;
        play.setEnabled(available);back10.setEnabled(seek);forward10.setEnabled(seek);
    }
    private void show(){
        if(layer==null||panel==null)return;
        layer.bringToFront();panel.setVisibility(View.VISIBLE);
        handler.removeCallbacks(hide);handler.postDelayed(hide,5000);
    }
    private void hideIfIdle(){
        if(panel!=null&&!rowMode&&pending==0)panel.setVisibility(View.GONE);
    }
    private void command(String action,int value){
        State s=selected;
        if(s==null||SystemClock.uptimeMillis()-s.seen>2300){toast("Видео не обнаружено");return;}
        if("seek".equals(action)&&(!s.seekable||s.duration<=0))return;
        try{
            JSONObject o=new JSONObject();o.put("id",s.id.substring(s.id.lastIndexOf('|')+1));o.put("a",action);o.put("v",value);
            s.proxy.postMessage(o.toString());
            android.util.Log.i(TAG,"User media command "+action);
        }catch(Exception e){toast("Команда недоступна в этом плеере");}
    }
    private void queue(int delta){
        if(selected==null||!selected.seekable||selected.duration<=0)return;
        pendingId=selected.id;pending=Math.max(-300,Math.min(300,pending+delta));
        handler.removeCallbacks(settle);handler.postDelayed(settle,550);show();
    }
    private void commitSeek(){
        int v=pending;String id=pendingId;pending=0;pendingId=null;
        if(v!=0&&selected!=null&&selected.id.equals(id))command("seek",v);
    }
    private void cancelSeek(){handler.removeCallbacks(settle);pending=0;pendingId=null;}
    boolean handleKey(KeyEvent e){
        int k=e.getKeyCode();
        if(e.getAction()==KeyEvent.ACTION_UP)return consumed.remove(k);
        if(!enabled||!host.full()||e.getAction()!=KeyEvent.ACTION_DOWN)return false;
        if(layer==null)refresh();
        if(layer==null)return false;
        boolean ok=k==KeyEvent.KEYCODE_DPAD_CENTER||k==KeyEvent.KEYCODE_ENTER||k==KeyEvent.KEYCODE_NUMPAD_ENTER;
        if(k==KeyEvent.KEYCODE_BACK){
            consumed.add(k);
            if(e.getRepeatCount()==0){if(rowMode){rowMode=false;panel.clearFocus();show();}else exit();}
            return true;
        }
        if(k==KeyEvent.KEYCODE_DPAD_DOWN&&!rowMode){
            consumed.add(k);rowMode=true;show();if(play.isEnabled())play.requestFocus();else exit.requestFocus();return true;
        }
        if(k==KeyEvent.KEYCODE_DPAD_UP||k==KeyEvent.KEYCODE_MENU){
            consumed.add(k);rowMode=false;panel.clearFocus();show();return true;
        }
        if(rowMode){show();return false;}
        if(k==KeyEvent.KEYCODE_DPAD_LEFT||k==KeyEvent.KEYCODE_DPAD_RIGHT||
           k==KeyEvent.KEYCODE_MEDIA_REWIND||k==KeyEvent.KEYCODE_MEDIA_FAST_FORWARD){
            consumed.add(k);show();queue(k==KeyEvent.KEYCODE_DPAD_LEFT||k==KeyEvent.KEYCODE_MEDIA_REWIND?-10:10);return true;
        }
        if(ok||k==KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE){
            consumed.add(k);if(e.getRepeatCount()==0){boolean visible=panel.isShown();show();if(visible||!ok)command("toggle",0);}return true;
        }
        return false;
    }
    private void exit(){disable();host.collapse();}
    private void removePanel(){
        handler.removeCallbacks(hide);rowMode=false;
        if(layer!=null&&layer.getParent() instanceof ViewGroup)((ViewGroup)layer.getParent()).removeView(layer);
        layer=null;panel=null;row=null;status=null;time=null;progress=null;back10=null;play=null;forward10=null;exit=null;
    }
    void disable(){
        enabled=false;handler.removeCallbacks(tick);cancelSeek();removePanel();frames.clear();selected=null;
    }
}
