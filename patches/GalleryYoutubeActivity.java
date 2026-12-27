package tv.rufilm.app;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.util.Log;
import android.view.Gravity;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.FrameLayout;
import android.widget.Toast;
import androidx.webkit.WebViewCompat;
import androidx.webkit.WebViewFeature;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Collections;
import java.util.Locale;

public final class GalleryYoutubeActivity extends Activity {
    public static final String EXTRA_SOURCE="gallery_youtube_embed";
    private static final String TAG="RuFilmTV-DIAG";
    private static boolean directoryReady;
    private FrameLayout host;
    private WebView player;
    private View custom;
    private WebChromeClient.CustomViewCallback customCallback;
    private Cursor cursor;
    private float px,py;
    private boolean pointerReady;
    private final Runnable hideCursor=()->{if(cursor!=null)cursor.setVisibility(View.INVISIBLE);};
    public static boolean validSource(String source){
        try{
            Uri u=Uri.parse(source);
            String h=u.getHost(),p=u.getPath();
            return "https".equalsIgnoreCase(u.getScheme())&&u.getUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)
                &&h!=null&&Arrays.asList("www.youtube.com","youtube.com","www.youtube-nocookie.com","youtube-nocookie.com").contains(h.toLowerCase(Locale.ROOT))
                &&p!=null&&p.matches("/embed/[A-Za-z0-9_-]{11}");
        }catch(Exception e){return false;}
    }
    @Override protected void onCreate(Bundle saved){
        super.onCreate(saved);
        if(Build.VERSION.SDK_INT<28){finish();return;}
        String source=getIntent().getStringExtra(EXTRA_SOURCE);
        if(!validSource(source)){finish();return;}
        try{
            if(!directoryReady){WebView.setDataDirectorySuffix("gallery_youtube99");directoryReady=true;}
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON|WindowManager.LayoutParams.FLAG_HARDWARE_ACCELERATED);
            immersive();
            host=new FrameLayout(this);
            host.setBackgroundColor(Color.BLACK);
            player=new WebView(this);
            player.setBackgroundColor(Color.BLACK);
            player.setOverScrollMode(View.OVER_SCROLL_NEVER);
            player.setHorizontalScrollBarEnabled(false);
            player.setVerticalScrollBarEnabled(false);
            player.setFocusable(true);player.setFocusableInTouchMode(true);
            WebSettings settings=player.getSettings();
            settings.setJavaScriptEnabled(true);
            settings.setDomStorageEnabled(true);
            settings.setAllowFileAccess(false);
            settings.setAllowContentAccess(false);
            settings.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
            settings.setMediaPlaybackRequiresUserGesture(true);
            settings.setSupportMultipleWindows(false);
            settings.setJavaScriptCanOpenWindowsAutomatically(false);
            CookieManager.getInstance().setAcceptThirdPartyCookies(player,true);
            if(WebViewFeature.isFeatureSupported(WebViewFeature.DOCUMENT_START_SCRIPT)){
                String codecJs="(function(){if(window.__rfGalleryCodec98)return;window.__rfGalleryCodec98=true;const av1=v=>/\\b(?:av01|av1)\\b/i.test(String(v||''));function wrap(o,k,f){try{const old=o&&o[k];if(typeof old==='function')o[k]=function(...a){return f.call(this,old,a);};}catch(e){}}wrap(window.MediaSource,'isTypeSupported',function(old,a){return av1(a[0])?false:old.apply(this,a);});wrap(window.ManagedMediaSource,'isTypeSupported',function(old,a){return av1(a[0])?false:old.apply(this,a);});wrap(window.HTMLMediaElement&&HTMLMediaElement.prototype,'canPlayType',function(old,a){return av1(a[0])?'':old.apply(this,a);});wrap(window.MediaCapabilities&&MediaCapabilities.prototype,'decodingInfo',function(old,a){return av1(a[0]&&a[0].video&&a[0].video.contentType)?Promise.resolve({supported:false,smooth:false,powerEfficient:false}):old.apply(this,a);});wrap(window.VideoDecoder,'isConfigSupported',function(old,a){return av1(a[0]&&a[0].codec)?Promise.resolve({supported:false,config:a[0]}):old.apply(this,a);});try{const m=window.MediaSource;console.info('GALLERY_CODEC99 av1='+m.isTypeSupported('video/mp4; codecs=\"av01.0.05M.08\"')+' vp9='+m.isTypeSupported('video/webm; codecs=\"vp9\"')+' h264='+m.isTypeSupported('video/mp4; codecs=\"avc1.42001E\"'));}catch(e){console.info('GALLERY_CODEC99 installed');}})();";
                WebViewCompat.addDocumentStartJavaScript(player,codecJs,new HashSet<>(Arrays.asList("https://youtube.com","https://*.youtube.com","https://youtube-nocookie.com","https://*.youtube-nocookie.com")));
                Log.i(TAG,"GALLERY_CODEC99_REGISTERED");
            }else Log.w(TAG,"GALLERY_CODEC99_UNSUPPORTED");
            player.setWebViewClient(new WebViewClient(){
                @Override public boolean shouldOverrideUrlLoading(WebView view,WebResourceRequest request){
                    if(!request.isForMainFrame())return false;
                    if(validSource(request.getUrl().toString()))return false;
                    if(request.hasGesture()&&"https".equalsIgnoreCase(request.getUrl().getScheme())){
                        try{startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW,request.getUrl()));}catch(Exception ignored){}
                    }
                    return true;
                }
                @Override public void onPageFinished(WebView v,String url){
                    Log.i(TAG,"GALLERY_YT99_DIRECT_READY hardware="+v.isHardwareAccelerated()+" size="+v.getWidth()+"x"+v.getHeight());
                }
                @Override public void onReceivedError(WebView v,WebResourceRequest req,WebResourceError error){
                    if(req.isForMainFrame())Log.w(TAG,"GALLERY_YT99_ERROR "+error.getErrorCode());
                }
                @Override public boolean onRenderProcessGone(WebView v,RenderProcessGoneDetail detail){
                    if(host!=null)host.removeView(v);
                    if(player==v)player=null;
                    v.destroy();finish();return true;
                }
            });
            player.setWebChromeClient(new WebChromeClient(){
                @Override public boolean onConsoleMessage(ConsoleMessage message){
                    if(message!=null&&message.message().startsWith("GALLERY_CODEC99 "))Log.i(TAG,message.message());
                    return super.onConsoleMessage(message);
                }
                @Override public void onShowCustomView(View view,CustomViewCallback callback){
                    if(custom!=null){callback.onCustomViewHidden();return;}
                    clearCursor();custom=view;customCallback=callback;
                    player.setVisibility(View.INVISIBLE);
                    host.addView(view,new FrameLayout.LayoutParams(-1,-1));
                    view.setFocusable(true);view.setFocusableInTouchMode(true);view.requestFocus();immersive();
                }
                @Override public void onHideCustomView(){exitCustom();}
            });
            host.addView(player,new FrameLayout.LayoutParams(-1,-1));
            setContentView(host);
            player.requestFocus();
            // Direct official embed; use this app's own identity, as documented by YouTube.
            player.loadUrl(source,Collections.singletonMap("Referer","https://"+getPackageName()+"/"));
            Log.i(TAG,"GALLERY_YT99_DIRECT_START pid="+android.os.Process.myPid());
        }catch(Exception e){
            Log.e(TAG,"GALLERY_YT99_INIT",e);
            Toast.makeText(this,"Не удалось открыть YouTube",Toast.LENGTH_SHORT).show();finish();
        }
    }
    private void immersive(){
        getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
    }
    @Override public void onWindowFocusChanged(boolean focused){super.onWindowFocusChanged(focused);if(focused)immersive();}
    private int dp(float n){return Math.round(n*getResources().getDisplayMetrics().density);}
    private final class Cursor extends View {
        final Paint paint=new Paint(Paint.ANTI_ALIAS_FLAG);
        Cursor(){super(GalleryYoutubeActivity.this);setClickable(false);setFocusable(false);}
        @Override protected void onDraw(Canvas c){
            float x=getWidth()/2f,y=getHeight()/2f,r=dp(7);
            paint.setColor(Color.BLACK);paint.setStrokeWidth(dp(4));c.drawLine(x-r,y,x+r,y,paint);c.drawLine(x,y-r,x,y+r,paint);
            paint.setColor(Color.WHITE);paint.setStrokeWidth(dp(2));c.drawLine(x-r,y,x+r,y,paint);c.drawLine(x,y-r,x,y+r,paint);
        }
    }
    private void clearCursor(){
        if(cursor!=null){cursor.removeCallbacks(hideCursor);if(cursor.getParent()==host)host.removeView(cursor);}
        cursor=null;pointerReady=false;
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e){
        int key=e.getKeyCode();
        boolean direction=key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT||key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_DPAD_DOWN;
        boolean ok=key==KeyEvent.KEYCODE_DPAD_CENTER||key==KeyEvent.KEYCODE_ENTER||key==KeyEvent.KEYCODE_NUMPAD_ENTER;
        View target=custom!=null?custom:player;
        if(!(direction||ok)||host==null||target==null||target.getWidth()==0||target.getHeight()==0)return super.dispatchKeyEvent(e);
        if(e.getAction()!=KeyEvent.ACTION_DOWN)return true;
        int w=target.getWidth(),h=target.getHeight();
        if(!pointerReady){px=w/2f;py=h/2f;pointerReady=true;}
        if(direction){
            float step=dp(e.getRepeatCount()>5?32:18);
            if(key==KeyEvent.KEYCODE_DPAD_LEFT)px-=step;
            if(key==KeyEvent.KEYCODE_DPAD_RIGHT)px+=step;
            if(key==KeyEvent.KEYCODE_DPAD_UP)py-=step;
            if(key==KeyEvent.KEYCODE_DPAD_DOWN)py+=step;
            px=Math.max(1,Math.min(w-1,px));py=Math.max(1,Math.min(h-1,py));
        }else if(e.getRepeatCount()==0){
            long now=SystemClock.uptimeMillis();
            for(int action:new int[]{MotionEvent.ACTION_DOWN,MotionEvent.ACTION_UP}){
                MotionEvent click=MotionEvent.obtain(now,now,action,px,py,0);
                click.setSource(InputDevice.SOURCE_TOUCHSCREEN);target.dispatchTouchEvent(click);click.recycle();
            }
        }
        if(cursor==null){cursor=new Cursor();host.addView(cursor,new FrameLayout.LayoutParams(dp(24),dp(24),Gravity.TOP|Gravity.LEFT));}
        cursor.setTranslationX(px-dp(12));cursor.setTranslationY(py-dp(12));
        cursor.setVisibility(View.VISIBLE);cursor.bringToFront();
        cursor.removeCallbacks(hideCursor);cursor.postDelayed(hideCursor,1600);
        return true;
    }
    private void exitCustom(){
        if(custom==null)return;
        clearCursor();host.removeView(custom);custom=null;
        if(player!=null){player.setVisibility(View.VISIBLE);player.requestFocus();}
        WebChromeClient.CustomViewCallback cb=customCallback;customCallback=null;if(cb!=null)cb.onCustomViewHidden();
        immersive();
    }
    @Override public void onBackPressed(){if(custom!=null)exitCustom();else finish();}
    @Override protected void onResume(){super.onResume();if(player!=null){player.resumeTimers();player.onResume();}}
    @Override protected void onPause(){if(player!=null){player.onPause();player.pauseTimers();}super.onPause();}
    @Override protected void onDestroy(){
        exitCustom();clearCursor();
        if(player!=null){if(player.getParent() instanceof ViewGroup)((ViewGroup)player.getParent()).removeView(player);player.stopLoading();player.destroy();player=null;}
        super.onDestroy();
    }
}
