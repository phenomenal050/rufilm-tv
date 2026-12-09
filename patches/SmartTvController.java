package tv.rufilm.app;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Rect;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.os.SystemClock;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.webkit.WebView;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import android.widget.Toast;
import org.json.JSONArray;
import org.json.JSONTokener;
import java.util.HashSet;

/** Presentation and user-driven input only. Does not access iframe contents or media requests. */
final class SmartTvController {
    interface Host {
        WebView web();
        View target();
        boolean full();
        void expand();
        void collapse();
    }
    private final Activity activity;
    private final Host host;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private final HashSet<Integer> consumed = new HashSet<>();
    private FrameLayout layer;
    private LinearLayout panel;
    private TextView caption;
    private Button expand;
    private Cursor cursor;
    private boolean active, pointing, panelVisible, awaiting, knownFrame, singleFrame;
    private int generation;
    private float x, y;
    private Rect bounds = new Rect();
    private String page;
    private boolean previousFull;
    private final Runnable tick = new Runnable() {
        public void run() {
            if (!active) return;
            update();
            handler.postDelayed(this, 400);
        }
    };
    private final Runnable hide = this::hideWhenFull;

    private void hideWhenFull() {
        if (active && !pointing && host.full()) hidePanel();
    }

    SmartTvController(Activity activity, Host host) {
        this.activity = activity;
        this.host = host;
    }
    private int dp(float v) {
        return Math.round(v * activity.getResources().getDisplayMetrics().density);
    }
    private void toast(String s) { Toast.makeText(activity, s, Toast.LENGTH_SHORT).show(); }

    void open() {
        if (active) { showPanel(); return; }
        WebView w = host.web();
        if (w == null || !(activity.getWindow().getDecorView() instanceof FrameLayout)) return;
        active = true; pointing = false; panelVisible = true; awaiting = false;
        previousFull = host.full(); page = w.getUrl(); generation++;
        layer = new FrameLayout(activity);
        layer.setClipChildren(false);
        layer.setClickable(false);
        layer.setFocusable(false);
        FrameLayout decor = (FrameLayout) activity.getWindow().getDecorView();
        decor.addView(layer, new FrameLayout.LayoutParams(-1,-1));
        panel = new LinearLayout(activity);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setPadding(dp(8), dp(5), dp(8), dp(5));
        GradientDrawable background = new GradientDrawable();
        background.setColor(0xed15171c);
        background.setCornerRadius(dp(12));
        background.setStroke(dp(1), 0xffdc344b);
        panel.setBackground(background);
        caption = new TextView(activity);
        caption.setTextColor(Color.WHITE);
        caption.setTextSize(12);
        caption.setSingleLine();
        caption.setText("RuFilmTV • Smart Player");
        panel.addView(caption, new LinearLayout.LayoutParams(-1, dp(20)));
        LinearLayout row = new LinearLayout(activity);
        row.setOrientation(LinearLayout.HORIZONTAL);
        panel.addView(row, new LinearLayout.LayoutParams(-1, dp(44)));
        button(row, "◀◀", "Перемотка назад", () -> media(KeyEvent.KEYCODE_MEDIA_REWIND));
        button(row, "▶ / II", "Пауза или воспроизведение", () -> media(KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE));
        button(row, "▶▶", "Перемотка вперёд", () -> media(KeyEvent.KEYCODE_MEDIA_FAST_FORWARD));
        expand = button(row, "⛶", "Полный экран", () -> {
            if (host.full()) { host.collapse(); showPanel(); }
            else if (knownFrame && singleFrame) { host.expand(); showPanel(); }
            else { toast("Выберите полный экран в самом плеере с помощью курсора"); startCursor(); }
        });
        button(row, "Курсор", "Виртуальный курсор", this::startCursor);
        button(row, "×", "Закрыть Smart Player", this::close);
        layer.addView(panel, new FrameLayout.LayoutParams(dp(420), -2));
        cursor = new Cursor();
        layer.addView(cursor, new FrameLayout.LayoutParams(-1,-1));
        cursor.setVisibility(View.GONE);
        handler.removeCallbacks(tick);
        handler.post(tick);
        showPanel();
        toast("Smart Player: OK/меню — панель, курсор — стрелки и OK");
    }
    private Button button(LinearLayout row, String text, String description, Runnable action) {
        Button b = new Button(activity);
        b.setAllCaps(false); b.setText(text); b.setTextSize(13); b.setTextColor(Color.WHITE);
        b.setContentDescription(description);
        b.setMinWidth(0); b.setMinimumWidth(0); b.setMinHeight(0); b.setMinimumHeight(0);
        b.setPadding(dp(2),0,dp(2),0);
        b.setFocusable(true); b.setFocusableInTouchMode(true);
        android.graphics.drawable.StateListDrawable bg = new android.graphics.drawable.StateListDrawable();
        GradientDrawable selected = new GradientDrawable();
        selected.setColor(0xffb7253c); selected.setCornerRadius(dp(7)); selected.setStroke(dp(2),0xffff6272);
        GradientDrawable idle = new GradientDrawable();
        idle.setColor(0xff30333a); idle.setCornerRadius(dp(7));
        bg.addState(new int[]{android.R.attr.state_focused},selected);
        bg.addState(new int[]{},idle); b.setBackground(bg);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0,-1,1);
        lp.setMargins(dp(2),0,dp(2),0); row.addView(b,lp);
        b.setOnClickListener(v -> { action.run(); armHide(); });
        b.setOnFocusChangeListener((v, has) -> { if (has) armHide(); });
        return b;
    }

    private void update() {
        WebView w = host.web();
        View target = host.target();
        if (w == null || target == null || activity.isFinishing()) { close(); return; }
        boolean full = host.full();
        String now = w.getUrl();
        if (page != null && now != null && !page.equals(now) && !full) { close(); return; }
        page = now;
        if (previousFull != full) {
            previousFull = full;
            generation++; awaiting = false;
            knownFrame = false; singleFrame = false;
            pointing = false; cursor.setVisibility(View.GONE);
            layer.bringToFront();
            showPanel();
        }
        Rect available = targetRect(target);
        if (available.isEmpty()) return;
        if (full) {
            knownFrame = true;
            updateBounds(available);
            return;
        }
        if (awaiting) return;
        awaiting = true;
        final int token = generation;
        // Only top-level visible element geometry; never enter a cross-origin frame.
        String js = "(function(){var a=Array.from(document.querySelectorAll('iframe,video')).filter(function(e){"
          + "var r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width>=150&&r.height>=85&&r.bottom>0&&r.right>0&&r.top<innerHeight&&r.left<innerWidth&&s.visibility!=='hidden'&&s.display!=='none'&&(e.tagName==='VIDEO'||/alloha|vk|ok\\.ru|video|player|embed|stravers/i.test((e.getAttribute('src')||'')+' '+(e.title||'')));});"
          + "var e=a.indexOf(document.activeElement)>=0?document.activeElement:(a.length===1?a[0]:null);"
          + "if(!e)return [];var r=e.getBoundingClientRect();return [Math.max(0,r.left),Math.max(0,r.top),Math.min(innerWidth,r.right),Math.min(innerHeight,r.bottom),innerWidth,a.length];})()";
        w.evaluateJavascript(js, result -> {
            if (!active || generation != token) return;
            awaiting = false;
            if (host.full()) return;
            Rect frame = targetRect(w);
            knownFrame = false; singleFrame = false;
            try {
                Object value = new JSONTokener(result).nextValue();
                if (value instanceof JSONArray) {
                    JSONArray a = (JSONArray)value;
                    if (a.length() == 6 && a.getDouble(4)>0) {
                        // Convert CSS viewport geometry to the actual WebView's pixels.
                        int[] off = offset(w);
                        float scale = w.getWidth()/(float)a.getDouble(4);
                        Rect r = new Rect(off[0]+Math.round((float)a.getDouble(0)*scale),
                                off[1]+Math.round((float)a.getDouble(1)*scale),
                                off[0]+Math.round((float)a.getDouble(2)*scale),
                                off[1]+Math.round((float)a.getDouble(3)*scale));
                        if (r.intersect(frame) && r.width()>=dp(180) && r.height()>=dp(75)) {
                            frame = r; knownFrame = true; singleFrame = a.getInt(5)==1;
                        }
                    }
                }
            } catch (Exception ignored) {}
            updateBounds(frame);
        });
    }
    private int[] offset(View v) {
        int[] a = new int[2], b = new int[2];
        v.getLocationOnScreen(a); layer.getLocationOnScreen(b);
        return new int[]{a[0]-b[0],a[1]-b[1]};
    }
    private Rect targetRect(View v) {
        if (layer == null || v == null || !v.isShown()) return new Rect();
        int[] off = offset(v);
        Rect r = new Rect(off[0],off[1],off[0]+v.getWidth(),off[1]+v.getHeight());
        if (!r.intersect(0,0,layer.getWidth(),layer.getHeight())) return new Rect();
        return r;
    }
    private void updateBounds(Rect r) {
        if (!active || r.isEmpty()) return;
        boolean changed = !bounds.equals(r);
        bounds.set(r);
        if (changed) {
            x = Math.max(r.left+1,Math.min(r.right-1,x));
            y = Math.max(r.top+1,Math.min(r.bottom-1,y));
            if (!pointing) { x=r.centerX(); y=r.centerY(); }
        }
        caption.setText(host.full() ? "RuFilmTV • Smart Player • Полный экран" :
                knownFrame ? "RuFilmTV • Smart Player" : "Smart Player • Курсор страницы");
        expand.setText(host.full() ? "Свернуть" : "⛶");
        int margin = dp(4);
        int width = Math.min(r.width()-2*margin,dp(host.full()?650:460));
        if (width < dp(100)) { panel.setVisibility(View.GONE); return; }
        FrameLayout.LayoutParams lp = (FrameLayout.LayoutParams)panel.getLayoutParams();
        int left = r.centerX()-width/2;
        int top = Math.max(r.top+margin,r.bottom-dp(78)-margin);
        if (lp.width!=width || lp.leftMargin!=left || lp.topMargin!=top) {
            lp.width=width; lp.height=ViewGroup.LayoutParams.WRAP_CONTENT;
            lp.leftMargin=left; lp.topMargin=top;
            panel.setLayoutParams(lp);
        }
        panel.setVisibility(panelVisible&&!pointing?View.VISIBLE:View.GONE);
        cursor.invalidate();
    }
    private void showPanel() {
        if (!active) return;
        pointing=false; panelVisible=true;
        cursor.setVisibility(View.GONE); panel.setVisibility(View.VISIBLE);
        layer.bringToFront();
        LinearLayout row=(LinearLayout)panel.getChildAt(1);
        row.getChildAt(1).requestFocus();
        armHide();
    }
    private void hidePanel() {
        if (!active) return;
        panelVisible=false; panel.setVisibility(View.GONE);
        View v=host.target(); if (v!=null) v.requestFocus();
    }
    private void armHide() {
        handler.removeCallbacks(hide);
        if (active && !pointing && host.full()) handler.postDelayed(hide, 5000);
    }
    private void startCursor() {
        if (!active || bounds.isEmpty()) { toast("Область плеера ещё не определена"); return; }
        pointing=true; panelVisible=false; handler.removeCallbacks(hide);
        panel.setVisibility(View.GONE); cursor.setVisibility(View.VISIBLE);
        x=bounds.centerX();y=bounds.centerY();cursor.invalidate();
        toast("Стрелки — курсор, OK — нажатие, BACK — панель");
    }
    private void media(int code) {
        View t=host.target();
        if (t==null || !t.isShown()) return;
        long now=SystemClock.uptimeMillis();
        boolean handled=t.dispatchKeyEvent(new KeyEvent(now,now,KeyEvent.ACTION_DOWN,code,0));
        handled=t.dispatchKeyEvent(new KeyEvent(now,SystemClock.uptimeMillis(),KeyEvent.ACTION_UP,code,0))||handled;
        if (!handled) toast("Команда не обработана. Используйте курсор.");
    }
    private void click() {
        View t=host.target();
        if (t==null || !t.isShown() || layer==null) return;
        int[] off=offset(t);
        float tx=x-off[0],ty=y-off[1];
        if (tx<0 || ty<0 || tx>=t.getWidth() || ty>=t.getHeight()) return;
        long now=SystemClock.uptimeMillis();
        MotionEvent down=MotionEvent.obtain(now,now,MotionEvent.ACTION_DOWN,tx,ty,0);
        MotionEvent up=MotionEvent.obtain(now,SystemClock.uptimeMillis(),MotionEvent.ACTION_UP,tx,ty,0);
        down.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
        up.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
        try { t.dispatchTouchEvent(down); t.dispatchTouchEvent(up); }
        finally { down.recycle(); up.recycle(); }
    }
    boolean handleKey(KeyEvent e) {
        int k=e.getKeyCode();
        if(e.getAction()==KeyEvent.ACTION_UP) return consumed.remove(k);
        if(!active || e.getAction()!=KeyEvent.ACTION_DOWN) return false;
        boolean ok=k==KeyEvent.KEYCODE_DPAD_CENTER||k==KeyEvent.KEYCODE_ENTER||k==KeyEvent.KEYCODE_NUMPAD_ENTER;
        boolean direction=k==KeyEvent.KEYCODE_DPAD_LEFT||k==KeyEvent.KEYCODE_DPAD_RIGHT||k==KeyEvent.KEYCODE_DPAD_UP||k==KeyEvent.KEYCODE_DPAD_DOWN;
        if (k==KeyEvent.KEYCODE_BACK) {
            consumed.add(k);
            if(e.getRepeatCount()==0) {
                if(pointing) showPanel();
                else if(host.full()) {host.collapse();showPanel();}
                else close();
            }
            return true;
        }
        if(k==KeyEvent.KEYCODE_MENU) {
            consumed.add(k);if(e.getRepeatCount()==0) showPanel();return true;
        }
        if(pointing&&(direction||ok)) {
            consumed.add(k);
            if(ok) {if(e.getRepeatCount()==0)click();}
            else if(!bounds.isEmpty()) {
                float step=dp(e.getRepeatCount()>5?25:12);
                if(k==KeyEvent.KEYCODE_DPAD_LEFT)x-=step;
                if(k==KeyEvent.KEYCODE_DPAD_RIGHT)x+=step;
                if(k==KeyEvent.KEYCODE_DPAD_UP)y-=step;
                if(k==KeyEvent.KEYCODE_DPAD_DOWN)y+=step;
                x=Math.max(bounds.left+1,Math.min(bounds.right-1,x));
                y=Math.max(bounds.top+1,Math.min(bounds.bottom-1,y));cursor.invalidate();
            }
            return true;
        }
        if(!panelVisible&&ok) {consumed.add(k);showPanel();return true;}
        if(panelVisible)armHide();
        return false;
    }
    void close() {
        if(!active)return;
        active=false;generation++;awaiting=false;pointing=false;panelVisible=false;
        handler.removeCallbacks(tick);handler.removeCallbacks(hide);
        if(layer!=null&&layer.getParent() instanceof ViewGroup)((ViewGroup)layer.getParent()).removeView(layer);
        layer=null;panel=null;cursor=null;bounds.setEmpty();
        View v=host.target();if(v!=null&&v.isShown())v.requestFocus();
    }
    private final class Cursor extends View {
        private final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);
        Cursor(){super(activity);setClickable(false);setFocusable(false);}
        @Override protected void onDraw(Canvas c){
            if(!pointing)return;
            p.setStyle(Paint.Style.FILL);p.setColor(0xbb000000);
            c.drawCircle(x,y,dp(12),p);
            p.setStyle(Paint.Style.STROKE);p.setStrokeWidth(dp(2));p.setColor(Color.WHITE);
            c.drawCircle(x,y,dp(10),p);
            p.setColor(0xffff4057);c.drawLine(x-dp(5),y,x+dp(5),y,p);c.drawLine(x,y-dp(5),x,y+dp(5),p);
        }
    }
}
