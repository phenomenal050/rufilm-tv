"""Gallery.71: accept only a validated, explicitly advertised public MP4; remove local picker."""
from pathlib import Path
import sys
main=Path(sys.argv[1])
native=main.with_name("NativePlayerActivity.java")
if not native.exists(): native=main.with_name("NativePlayer70.java")
s=main.read_text()
def once(a,b):
 global s
 if s.count(a)!=1: raise ValueError(f"Gallery.71 anchor {s.count(a)}: {a[:100]}")
 s=s.replace(a,b,1)
# No new discovery, URL inference, signed URLs or captured credentials.
once('    private void resolveNativeVkSelection(String embed, String selection, String page, int frameIndex) {','''    private boolean validateNativeVkPublicMp4(String value) {
    javax.net.ssl.HttpsURLConnection c = null;
    try {
        if (!isNativeVkStandaloneSource(value) && !isNativeVkPublicMediaUrl(value)) return false;
        Uri u = Uri.parse(value);
        if (u.getPort() != -1 && u.getPort() != 443) return false;
        String host = u.getHost() == null ? "" : u.getHost().toLowerCase(java.util.Locale.ROOT);
        boolean okHost = host.endsWith(".okcdn.ru") || host.endsWith(".vkuser.net") ||
                host.endsWith(".vk-cdn.net") || host.endsWith(".userapi.com");
        if (!okHost) return false;
        // Accept both path-style (.../file.mp4) and query-style (vkvdNNN.okcdn.ru/?type=4&sig=...)
        String path = u.getPath();
        boolean pathMp4 = path != null && path.toLowerCase(java.util.Locale.ROOT).endsWith(".mp4");
        boolean queryProgressive = (path == null || path.isEmpty() || "/".equals(path)) &&
                (u.getQueryParameter("type") != null || u.getQueryParameter("sig") != null ||
                 u.getQueryParameter("id") != null);
        if (!pathMp4 && !queryProgressive) return false;

        c = (javax.net.ssl.HttpsURLConnection) new java.net.URL(value).openConnection();
        c.setInstanceFollowRedirects(false);
        c.setRequestMethod("HEAD");
        c.setConnectTimeout(8000);
        c.setReadTimeout(8000);
        c.setRequestProperty("Accept", "video/mp4,video/*,*/*");
        int code = c.getResponseCode();
        String type = c.getContentType();
        String length = c.getHeaderField("Content-Length");
        String acceptRanges = c.getHeaderField("Accept-Ranges");
        boolean okType = type == null || type.toLowerCase(java.util.Locale.ROOT).startsWith("video/") ||
                type.toLowerCase(java.util.Locale.ROOT).contains("mp4") ||
                type.toLowerCase(java.util.Locale.ROOT).contains("octet-stream");
        long size = 0;
        try { if (length != null) size = Long.parseLong(length.trim()); } catch (Exception ignored) {}
        boolean ok = (code == 200 || code == 206) && okType &&
                (size > 0 || (acceptRanges != null && acceptRanges.toLowerCase(java.util.Locale.ROOT).contains("bytes")));
        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_PUBLIC_MP4_CHECK status=" + code +
                " accepted=" + ok + " size=" + size + " ranges=" + acceptRanges);
        return ok;
    } catch (Exception e) {
        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_PUBLIC_MP4_CHECK failed=" + e.getClass().getSimpleName());
        return false;
    } finally {
        if (c != null) c.disconnect();
    }
}

    private void resolveNativeVkSelection(String embed, String selection, String page, int frameIndex) {''')
once('''                "application/dash+xml".equals(candidate.mime) &&
                Uri.parse(candidate.url).getEncodedQuery()==null &&
                Uri.parse(candidate.url).getFragment()==null ? candidate : null;''','''                Uri.parse(candidate.url).getEncodedQuery()==null &&
                Uri.parse(candidate.url).getFragment()==null &&
                ("application/dash+xml".equals(candidate.mime) ||
                    ("video/mp4".equals(candidate.mime)&&validateNativeVkPublicMp4(candidate.url))) ? candidate : null;''')
once('        final String okLaunchSelection, vkLaunchSelection, vkLaunchPage;','        final String okLaunchSelection, vkLaunchSelection, vkLaunchPage;\n        final boolean vkPublicMp4, vkPublicDash;')
once('            vkLaunchPage = nativeVkSelectionPage;','''            vkLaunchPage = nativeVkSelectionPage;
            vkPublicMp4=!vkLaunchSelection.isEmpty()&&audioUrl==null&&
                "video/mp4".equals(mimeType)&&url.equals(nativeVkMetadataUrl);
            vkPublicDash=!vkLaunchSelection.isEmpty()&&audioUrl==null&&
                "application/dash+xml".equals(mimeType)&&url.equals(nativeVkMetadataUrl);''')
once('                if (audioUrl != null) intent.putExtra(NativePlayerActivity.EXTRA_AUDIO_URL, audioUrl);','''                if(vkPublicMp4)intent.putExtra(NativePlayerActivity.EXTRA_VK_PUBLIC_MP4,true);
                if(vkPublicDash)intent.putExtra(NativePlayerActivity.EXTRA_VK_PUBLIC_DASH,true);
                if (audioUrl != null) intent.putExtra(NativePlayerActivity.EXTRA_AUDIO_URL, audioUrl);''')
main.write_text(s)
# Local playback was not requested; restore the prior network-only interface.
s=native.read_text()
once('    public static final String EXTRA_LOCAL_VIDEO = "rf_local_video";','    public static final String EXTRA_VK_PUBLIC_MP4 = "rf_vk_public_mp4";\n    public static final String EXTRA_VK_PUBLIC_DASH = "rf_vk_public_dash";')
once('''        final boolean localVideo=getIntent().getBooleanExtra(EXTRA_LOCAL_VIDEO,false);
        final Uri localUri=localVideo?getIntent().getData():null;
        if(localVideo&&(localUri==null||!"content".equals(localUri.getScheme()))){
            Toast.makeText(this,"Выберите видео через файловый менеджер",Toast.LENGTH_LONG).show();
            finish();return;
        }
        String rawUrl = localVideo?localUri.toString():getIntent().getStringExtra(EXTRA_URL);''','''        final boolean vkPublicMp4=getIntent().getBooleanExtra(EXTRA_VK_PUBLIC_MP4,false);
        final boolean vkPublicDash=getIntent().getBooleanExtra(EXTRA_VK_PUBLIC_DASH,false);
        String rawUrl = getIntent().getStringExtra(EXTRA_URL);''')
once('if (rawUrl == null || (!localVideo&&!(rawUrl.startsWith("http://") || rawUrl.startsWith("https://"))))','if (rawUrl == null || !(rawUrl.startsWith("http://") || rawUrl.startsWith("https://")))')
once('if (!localVideo && !renPublicMp4','if (!vkPublicDash && !vkPublicMp4 && !renPublicMp4')
once('if (!renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic && supplied instanceof Map)','if (!vkPublicDash && !vkPublicMp4 && !renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic && supplied instanceof Map)')
once('if (referer != null && !referer.trim().isEmpty()) {','if (!vkPublicDash && !vkPublicMp4 && referer != null && !referer.trim().isEmpty()) {')
once('.setAllowCrossProtocolRedirects(!renPublicMp4', '.setAllowCrossProtocolRedirects(!vkPublicDash && !vkPublicMp4 && !renPublicMp4')
a=s.index('        if(localVideo){')
b=s.index('}else if (audioRawUrl',a)
s=s[:a]+'        if (audioRawUrl'+s[b+len('}else if (audioRawUrl'):]
once('android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_SOURCE local=false");','android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_SOURCE vkPublic="+vkPublicMp4);')
once('if(localVideo)android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_FIRST_FRAME local=true");','if(vkPublicMp4)android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_MP4_FIRST_FRAME");')
once('if(localVideo)android.util.Log.e("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_ERROR code="+error.errorCode);','if(vkPublicMp4)android.util.Log.e("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_MP4_ERROR code="+error.errorCode);')
# Keep independently validated MP4 on the standard progressive data source.
once('String playbackUrl = (renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);',
     'String playbackUrl = (vkPublicMp4||renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);')
# Validated public DASH uses the standard Media3 DASH source without a proxy
# or browser credentials. Keep the existing MP4 and split branches intact.
once('        currentUserAgent = effectiveUa;', '''        if(vkPublicDash||vkPublicMp4){headers.clear();effectiveUa="RuFilmTV/4.3.151";}
        if(vkPublicMp4&&java.net.CookieHandler.getDefault()!=null){
            android.util.Log.w("RuFilmTV-DIAG","GALLERY145_MP4_REJECT reason=global-cookie-handler");
            Toast.makeText(this,"VK: независимое MP4-воспроизведение недоступно.",Toast.LENGTH_LONG).show();
            finish();return;
        }
        currentUserAgent = effectiveUa;''')
once('            if("video/mp4".equalsIgnoreCase(explicitMime)&&!adaptiveManifest){','''            if(vkPublicDash){
                if(java.net.CookieHandler.getDefault()!=null){
                    android.util.Log.w("RuFilmTV-DIAG","GALLERY138_DASH_REJECT reason=global-cookie-handler");
                    showVkPlaybackFailure("VK: независимое DASH-воспроизведение недоступно.");
                    return;
                }
                MediaItem dashItem=new MediaItem.Builder().setUri(Uri.parse(rawUrl))
                    .setMimeType(MimeTypes.APPLICATION_MPD).build();
                player.setMediaSource(new androidx.media3.exoplayer.dash.DashMediaSource.Factory(
                    new DefaultDataSource.Factory(this,httpFactory)).createMediaSource(dashItem));
                android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_NATIVE_DASH");
                android.util.Log.i("RuFilmTV-DIAG","GALLERY138_DASH_NATIVE_START anonymous=true");
            }else if("video/mp4".equalsIgnoreCase(explicitMime)&&!adaptiveManifest){''')
assert "localVideo" not in s
native.write_text(s)
