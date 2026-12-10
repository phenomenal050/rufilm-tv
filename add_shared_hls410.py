from pathlib import Path
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once('"Тест Media3", "Тест Media3 HLS"};', '"Тест Media3", "Тест Media3 HLS", "Media3 HLS в основном окне"};')
once('else if (which == 7) startActivity(new Intent(MainActivity.this, NativePlayerTest403.class).putExtra("test_hls", true));',
     'else if (which == 7) startActivity(new Intent(MainActivity.this, NativePlayerTest403.class).putExtra("test_hls", true));\n            else if (which == 8) showSharedHls410();')
once("    // It never receives a media source or changes the web player's state.",
     "    // Only an explicit native menu action may load the fixed public HLS sample.")
once("    private void stopSharedPlayer407() {\n", "    private void stopSharedPlayer407() {\n        if (sharedDialog410 != null) sharedDialog410.dismiss();\n")
once("    private void showAppMenu() {",'''    private android.app.AlertDialog sharedDialog410;
    private void showSharedHls410() {
        if (sharedDialog410 != null) return;
        startSharedPlayer407();
        if (sharedPlayer407 == null) {
            android.widget.Toast.makeText(this, "Media3 недоступен", android.widget.Toast.LENGTH_SHORT).show();
            return;
        }
        final androidx.media3.ui.PlayerView pv = new androidx.media3.ui.PlayerView(this);
        final int height = Math.round(220 * getResources().getDisplayMetrics().density);
        pv.setMinimumHeight(height);
        pv.setUseController(true);
        pv.setPlayer(sharedPlayer407);
        final androidx.media3.common.Player.Listener listener = new androidx.media3.common.Player.Listener() {
            @Override public void onPlaybackStateChanged(int state) {
                android.util.Log.i("RuFilmTV-Test410", "Shared HLS state=" + state);
            }
            @Override public void onIsPlayingChanged(boolean playing) {
                android.util.Log.i("RuFilmTV-Test410", "Shared HLS playing=" + playing);
            }
            @Override public void onPlayerError(androidx.media3.common.PlaybackException e) {
                android.util.Log.e("RuFilmTV-Test410", "Shared HLS error=" + e.getErrorCodeName());
            }
        };
        sharedPlayer407.addListener(listener);
        sharedDialog410 = new android.app.AlertDialog.Builder(this)
            .setTitle("Media3 HLS — открытый тест, без звука")
            .setView(pv)
            .setPositiveButton("Закрыть", null).create();
        sharedDialog410.setOnDismissListener(d -> {
            pv.setPlayer(null);
            if (sharedPlayer407 != null) {
                sharedPlayer407.removeListener(listener);
                sharedPlayer407.stop();
                sharedPlayer407.clearMediaItems();
                sharedPlayer407.setVolume(1f);
            }
            sharedDialog410 = null;
            android.util.Log.i("RuFilmTV-Test410", "Shared HLS cleared");
        });
        sharedDialog410.show();
        try {
            sharedPlayer407.setVolume(0f);
            sharedPlayer407.setMediaItem(new androidx.media3.common.MediaItem.Builder()
                .setUri("https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8")
                .setMimeType(androidx.media3.common.MimeTypes.APPLICATION_M3U8).build());
            sharedPlayer407.setPlayWhenReady(true);
            sharedPlayer407.prepare();
            android.util.Log.i("RuFilmTV-Test410", "Fixed public HLS source assigned");
        } catch (RuntimeException e) {
            android.util.Log.e("RuFilmTV-Test410", "Shared HLS start failed: " + e.getClass().getSimpleName());
            sharedDialog410.dismiss();
        }
    }

    private void showAppMenu() {''')
p.write_text(s,encoding="utf-8")
