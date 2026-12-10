from pathlib import Path
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once("                installIframeObserver409(view);",'''                installIframeObserver409(view);
                closeSharedHls411("page_changed");''')
once("        if (sharedDialog410 != null) sharedDialog410.dismiss();",
     '        closeSharedHls411("activity_pause");')
once("    private android.app.AlertDialog sharedDialog410;",'''    private android.app.AlertDialog sharedDialog410;
    private Runnable sharedCleanup411;
    private void closeSharedHls411(String reason) {
        android.app.AlertDialog dialog = sharedDialog410;
        Runnable cleanup = sharedCleanup411;
        if (dialog == null && cleanup == null) return;
        sharedDialog410 = null;
        sharedCleanup411 = null;
        if (dialog != null) dialog.setOnDismissListener(null);
        try {
            if (cleanup != null) cleanup.run();
        } finally {
            if (dialog != null && dialog.isShowing()) dialog.dismiss();
            android.util.Log.i("RuFilmTV-Test411", "Native sample closed reason=" + reason);
        }
    }''')
once("        pv.setPlayer(sharedPlayer407);",'''        final androidx.media3.exoplayer.ExoPlayer sessionPlayer = sharedPlayer407;
        pv.setPlayer(sessionPlayer);''')
once('''        sharedDialog410.setOnDismissListener(d -> {
            pv.setPlayer(null);
            if (sharedPlayer407 != null) {
                sharedPlayer407.removeListener(listener);
                sharedPlayer407.stop();
                sharedPlayer407.clearMediaItems();
                sharedPlayer407.setVolume(1f);
            }
            sharedDialog410 = null;
            android.util.Log.i("RuFilmTV-Test410", "Shared HLS cleared");
        });''','''        sharedCleanup411 = () -> {
            pv.setPlayer(null);
            sessionPlayer.removeListener(listener);
            sessionPlayer.setPlayWhenReady(false);
            sessionPlayer.stop();
            sessionPlayer.clearMediaItems();
            sessionPlayer.setVolume(1f);
            android.util.Log.i("RuFilmTV-Test410", "Shared HLS cleared");
        };
        final android.app.AlertDialog sessionDialog = sharedDialog410;
        sessionDialog.setOnDismissListener(d -> {
            if (sharedDialog410 == sessionDialog) closeSharedHls411("dialog_dismiss");
        });''')
once("        sharedDialog410.show();",'''        sharedDialog410.show();
        android.util.Log.i("RuFilmTV-Test411", "Native sample opened; WebView unchanged");''')
once("            sharedDialog410.dismiss();", '            closeSharedHls411("start_failed");')
p.write_text(s,encoding="utf-8")
