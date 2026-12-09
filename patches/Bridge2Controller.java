package tv.rufilm.app;

import android.app.Activity;
import android.util.Log;
import android.webkit.WebView;
import android.widget.Toast;

/** Native-only boundary for playback. No JavaScript interface, no URL capture,
 * no custom headers, no third-party frame injection or credential transfer. */
final class Bridge2Controller {
    private static final String TAG = "RuFilmTV-DIAG";
    private Bridge2Controller() {}
    static void attach(WebView web) {
        if (web == null) return;
        Log.i(TAG, "BRIDGE387_ATTACH original-only");
    }
    static void resume(WebView web) {
        if (web == null) return;
        web.onResume();
        Log.i(TAG, "BRIDGE387_RESUME");
    }
    static void pause(WebView web) {
        if (web == null) return;
        web.onPause();
        Log.i(TAG, "BRIDGE387_PAUSE");
    }
    static void onNativeRequested(Activity activity) {
        Log.i(TAG, "BRIDGE387_NATIVE_UNAVAILABLE");
        Toast.makeText(activity,
            "Bridge 2.0: используйте оригинальный плеер. Передача в Media3 пока отключена.",
            Toast.LENGTH_LONG).show();
    }
}
