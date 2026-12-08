package tv.rufilm.geckotest;

import android.app.Activity;
import android.content.Context;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.view.inputmethod.EditorInfo;
import android.view.inputmethod.InputMethodManager;
import android.widget.*;
import org.mozilla.geckoview.GeckoView;
import org.mozilla.geckoview.GeckoRuntime;
import org.mozilla.geckoview.GeckoSession;
import org.mozilla.geckoview.GeckoResult;
import org.mozilla.geckoview.AllowOrDeny;

public final class MainActivity extends Activity {
    private static final String TAG = "RuFilmGecko";
    private static final String HOME = "https://example.org/";
    private static GeckoRuntime runtime;
    private GeckoView view;
    private GeckoSession session;
    private LinearLayout root, bar;
    private EditText address;
    private TextView status;
    private boolean canBack, fullscreen;
    private long lastOpen = -1000;
    private int navigation;

    @Override public void onCreate(Bundle saved) {
        super.onCreate(saved);
        root = new LinearLayout(this);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setBackgroundColor(0xff202124);
        root.setOnApplyWindowInsetsListener((v, insets) -> {
            root.setPadding(insets.getSystemWindowInsetLeft(), insets.getSystemWindowInsetTop(),
                    insets.getSystemWindowInsetRight(), insets.getSystemWindowInsetBottom());
            return insets;
        });
        bar = new LinearLayout(this);
        root.addView(bar,new LinearLayout.LayoutParams(-1,-2));
        button("←", () -> { if (canBack) session.goBack(); });
        address = new EditText(this);
        address.setSingleLine(true);
        address.setTextSize(14);
        address.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_URI);
        address.setImeOptions(EditorInfo.IME_ACTION_GO);
        address.setText(HOME);
        bar.addView(address,new LinearLayout.LayoutParams(0,-2,1));
        button("ОК", () -> open(address.getText().toString().trim()));
        button("↻", () -> { if (allowAction()) session.reload(); });
        address.setOnEditorActionListener((v, action, e) -> {
            if (e != null && e.getKeyCode() == KeyEvent.KEYCODE_ENTER) {
                if (e.getAction() == KeyEvent.ACTION_DOWN && e.getRepeatCount()==0)
                    open(address.getText().toString().trim());
                return true;
            }
            if (action == EditorInfo.IME_ACTION_GO) {
                open(address.getText().toString().trim());
                return true;
            }
            return false;
        });
        status = new TextView(this);
        status.setTextColor(Color.WHITE);
        status.setText("GeckoView 161 • тест разрешённых HTTPS-страниц");
        root.addView(status,new LinearLayout.LayoutParams(-1,-2));
        view = new GeckoView(this);
        view.setFocusable(true);
        view.setFocusableInTouchMode(true);
        root.addView(view,new LinearLayout.LayoutParams(-1,0,1));
        setContentView(root);
        session = new GeckoSession();
        session.setContentDelegate(new GeckoSession.ContentDelegate() {
            @Override public void onFullScreen(GeckoSession s, boolean enabled) {
                setFullscreen(enabled);
                Log.i(TAG,"FULLSCREEN enabled="+enabled);
            }
            @Override public void onCrash(GeckoSession s) {
                Log.e(TAG,"CONTENT_CRASH");
                status.setText("Сбой движка. Перезапустите тест.");
                setFullscreen(false);
            }
        });
        session.setNavigationDelegate(new GeckoSession.NavigationDelegate() {
            @Override public void onCanGoBack(GeckoSession s, boolean value) { canBack=value; }
            @Override public GeckoResult<AllowOrDeny> onLoadRequest(GeckoSession s, LoadRequest r) {
                return GeckoResult.fromValue(isHttps(r.uri) ? AllowOrDeny.ALLOW : AllowOrDeny.DENY);
            }
        });
        session.setProgressDelegate(new GeckoSession.ProgressDelegate() {
            @Override public void onPageStart(GeckoSession s,String url) {
                navigation++;
                status.setText("Загрузка…");
                if(isHttps(url)) address.setText(url);
                Log.i(TAG,"PAGE_START nav="+navigation);
            }
            @Override public void onPageStop(GeckoSession s,boolean success) {
                status.setText(success ? "Страница загружена" : "Ошибка загрузки страницы");
                Log.i(TAG,"PAGE_STOP nav="+navigation+" success="+success);
            }
        });
        if(runtime==null) runtime=GeckoRuntime.create(getApplicationContext());
        session.open(runtime);
        view.setSession(session);
        Log.i(TAG,"START sdk="+Build.VERSION.SDK_INT+" abi="+String.join(",",Build.SUPPORTED_ABIS)+" gecko=161.0.20261130185826");
        open(HOME);
    }

    private void button(String title,Runnable action) {
        Button b=new Button(this);
        b.setText(title);
        b.setFocusable(true);
        b.setOnClickListener(v -> action.run());
        bar.addView(b,new LinearLayout.LayoutParams(-2,-2));
    }
    private boolean allowAction() {
        long now=SystemClock.elapsedRealtime();
        if(now-lastOpen<450) return false;
        lastOpen=now;
        return true;
    }
    private boolean isHttps(String text) {
        if(text==null) return false;
        Uri uri=Uri.parse(text);
        return "https".equalsIgnoreCase(uri.getScheme()) && uri.getHost()!=null && uri.getUserInfo()==null;
    }
    private void open(String url) {
        if(!isHttps(url)) {
            Toast.makeText(this,"Введите разрешённый HTTPS-адрес",Toast.LENGTH_SHORT).show();
            return;
        }
        if(!allowAction()) return;
        ((InputMethodManager)getSystemService(Context.INPUT_METHOD_SERVICE))
            .hideSoftInputFromWindow(address.getWindowToken(),0);
        view.requestFocus();
        Log.i(TAG,"USER_OPEN");
        session.loadUri(url);
    }
    private void setFullscreen(boolean enabled) {
        fullscreen=enabled;
        bar.setVisibility(enabled?View.GONE:View.VISIBLE);
        status.setVisibility(enabled?View.GONE:View.VISIBLE);
        if(enabled) getWindow().addFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_FULLSCREEN);
        root.setSystemUiVisibility(enabled ? View.SYSTEM_UI_FLAG_FULLSCREEN |
            View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY : 0);
        view.requestFocus();
    }
    @Override public void onBackPressed() {
        if(fullscreen) session.exitFullScreen();
        else if(canBack) session.goBack();
        else super.onBackPressed();
    }
    @Override protected void onDestroy() {
        if(view!=null) view.releaseSession();
        if(session!=null) session.close();
        super.onDestroy();
    }
}
