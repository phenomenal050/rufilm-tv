from pathlib import Path
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once('Media3 HLS — открытый тест, без звука','Media3 HLS — тест звука и декодеров')
once("            sharedPlayer407.setVolume(0f);",'''            sharedPlayer407.setAudioAttributes(androidx.media3.common.AudioAttributes.DEFAULT, true);
            sharedPlayer407.setVolume(1f);
            android.util.Log.i("RuFilmTV-Test412", "Native audio focus enabled; sample unmuted");''')
once("        sharedPlayer407.addListener(listener);",'''        sharedPlayer407.addListener(listener);
        final androidx.media3.exoplayer.analytics.AnalyticsListener decoders412 =
            new androidx.media3.exoplayer.analytics.AnalyticsListener() {
                @Override public void onAudioDecoderInitialized(EventTime time, String name, long initializedTimestampMs, long initializationDurationMs) {
                    android.util.Log.i("RuFilmTV-Test412", "Audio decoder=" + name);
                }
                @Override public void onVideoDecoderInitialized(EventTime time, String name, long initializedTimestampMs, long initializationDurationMs) {
                    android.util.Log.i("RuFilmTV-Test412", "Video decoder=" + name);
                }
            };
        sessionPlayer.addAnalyticsListener(decoders412);''')
once('''            @Override public void onPlayerError(androidx.media3.common.PlaybackException e) {
                android.util.Log.e("RuFilmTV-Test410", "Shared HLS error=" + e.getErrorCodeName());
            }''','''            @Override public void onPlayerError(androidx.media3.common.PlaybackException e) {
                android.util.Log.e("RuFilmTV-Test410", "Shared HLS error=" + e.getErrorCodeName());
            }
            @Override public void onPlaybackSuppressionReasonChanged(int reason) {
                android.util.Log.i("RuFilmTV-Test412", "Playback suppression reason=" + reason);
            }
            @Override public void onPlayWhenReadyChanged(boolean ready, int reason) {
                android.util.Log.i("RuFilmTV-Test412", "PlayWhenReady=" + ready + " reason=" + reason);
            }''')
once("            sessionPlayer.removeListener(listener);",'''            sessionPlayer.removeListener(listener);
            sessionPlayer.removeAnalyticsListener(decoders412);''')
once("            sessionPlayer.clearMediaItems();",'''            sessionPlayer.clearMediaItems();
            sessionPlayer.setAudioAttributes(androidx.media3.common.AudioAttributes.DEFAULT, false);
            android.util.Log.i("RuFilmTV-Test412", "Native audio focus released");''')
p.write_text(s,encoding="utf-8")
