from pathlib import Path
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
pause_simple = "    @Override protected void onPause(){applyAudioSyncOffset(0);if(web!=null)web.onPause();super.onPause();}"
pause_full = """    @Override protected void onPause(){
        if (nativePlayerLaunching && web != null) web.onPause();
        applyAudioSyncOffset(0);if(web!=null)web.onPause();super.onPause();}"""
if pause_simple in s:
    once(pause_simple, "    @Override protected void onPause(){stopSharedPlayer407();applyAudioSyncOffset(0);if(web!=null)web.onPause();super.onPause();}")
elif pause_full in s:
    once(pause_full, """    @Override protected void onPause(){
        stopSharedPlayer407();
        if (nativePlayerLaunching && web != null) web.onPause();
        applyAudioSyncOffset(0);if(web!=null)web.onPause();super.onPause();}""")
else:
    raise SystemExit("Could not locate supported MainActivity.onPause() form for shared Media3 lifecycle")

resume_simple = "    @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();applyAudioSyncOffset(getAudioSyncOffsetMs());}"
resume_full_anchor = "        super.onResume();\n        if(web!=null){"
if resume_simple in s:
    once(resume_simple, "    @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();applyAudioSyncOffset(getAudioSyncOffsetMs());startSharedPlayer407();}")
elif resume_full_anchor in s:
    once(resume_full_anchor, "        super.onResume();\n        startSharedPlayer407();\n        if(web!=null){")
else:
    raise SystemExit("Could not locate supported MainActivity.onResume() form for shared Media3 lifecycle")
once("    private void showAppMenu() {",'''    // One idle native player coexists with the original WebView in this activity.
    // It never receives a media source or changes the web player's state.
    private androidx.media3.exoplayer.ExoPlayer sharedPlayer407;
    private void startSharedPlayer407() {
        if (sharedPlayer407 != null) return;
        try {
            sharedPlayer407 = new androidx.media3.exoplayer.ExoPlayer.Builder(this).build();
            android.util.Log.i("RuFilmTV-Test407", "Shared Media3 initialized; idle=" +
                (sharedPlayer407.getPlaybackState() == androidx.media3.common.Player.STATE_IDLE));
        } catch (RuntimeException e) {
            android.util.Log.e("RuFilmTV-Test407", "Shared Media3 init failed: " + e.getClass().getSimpleName());
        }
    }
    private void stopSharedPlayer407() {
        if (sharedPlayer407 == null) return;
        try {
            sharedPlayer407.release();
            android.util.Log.i("RuFilmTV-Test407", "Shared Media3 released");
        } catch (RuntimeException e) {
            android.util.Log.e("RuFilmTV-Test407", "Shared Media3 release failed: " + e.getClass().getSimpleName());
        } finally {
            sharedPlayer407 = null;
        }
    }

    private void showAppMenu() {''')
p.write_text(s,encoding="utf-8")
