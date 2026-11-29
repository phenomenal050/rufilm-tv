package is.xyz.mpv;
import android.content.Context;
import android.graphics.Bitmap;
import android.view.Surface;

/** JNI-compatible MPVLib bridge for mpv-android 2026-09-17. */
public final class MPVLib {
    static { System.loadLibrary("mpv"); System.loadLibrary("player"); }
    private MPVLib() {}
    public interface EventListener {
        default void onEvent(int id) {}
        default void onProperty(String name,Object value) {}
        default void onLog(String prefix,int level,String message) {}
    }
    private static volatile EventListener listener;
    public static void setEventListener(EventListener value) { listener=value; }
    public static native void create(Context appContext);
    public static native void init();
    public static native void destroy();
    public static native void attachSurface(Surface surface);
    public static native void detachSurface();
    public static native void command(String[] args);
    public static native int setOptionString(String name,String value);
    public static native Bitmap grabThumbnail(int dimension);
    public static native Integer getPropertyInt(String name);
    public static native void setPropertyInt(String name,int value);
    public static native Double getPropertyDouble(String name);
    public static native void setPropertyDouble(String name,double value);
    public static native Boolean getPropertyBoolean(String name);
    public static native void setPropertyBoolean(String name,boolean value);
    public static native String getPropertyString(String name);
    public static native void setPropertyString(String name,String value);
    public static native void observeProperty(String name,int format);
    public static void eventProperty(String p) { EventListener l=listener; if(l!=null) l.onProperty(p,null); }
    public static void eventProperty(String p,boolean v) { EventListener l=listener; if(l!=null) l.onProperty(p,v); }
    public static void eventProperty(String p,long v) { EventListener l=listener; if(l!=null) l.onProperty(p,v); }
    public static void eventProperty(String p,double v) { EventListener l=listener; if(l!=null) l.onProperty(p,v); }
    public static void eventProperty(String p,String v) { EventListener l=listener; if(l!=null) l.onProperty(p,v); }
    public static void event(int id) { EventListener l=listener; if(l!=null) l.onEvent(id); }
    public static void logMessage(String p,int level,String msg) { EventListener l=listener; if(l!=null) l.onLog(p,level,msg); }
    public static final class MpvFormat {
        public static final int FLAG=3, INT64=4, DOUBLE=5;
        private MpvFormat() {}
    }
    public static final class MpvEvent {
        public static final int SHUTDOWN=1, END_FILE=7, FILE_LOADED=8;
        private MpvEvent() {}
    }
}
