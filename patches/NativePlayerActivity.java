package tv.rufilm.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.pm.ActivityInfo;
import android.net.Uri;
import android.os.Bundle;
import android.view.Gravity;
import android.view.KeyEvent;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.Toast;
import android.webkit.CookieManager;

import androidx.media3.common.C;
import androidx.media3.common.Format;
import androidx.media3.common.MediaItem;
import androidx.media3.common.MimeTypes;
import androidx.media3.common.Player;
import androidx.media3.common.TrackGroup;
import androidx.media3.common.TrackSelectionOverride;
import androidx.media3.exoplayer.ExoPlayer;
import androidx.media3.exoplayer.DefaultRenderersFactory;
import androidx.media3.exoplayer.source.DefaultMediaSourceFactory;
import androidx.media3.exoplayer.source.MergingMediaSource;
import androidx.media3.exoplayer.source.ProgressiveMediaSource;
import androidx.media3.exoplayer.trackselection.DefaultTrackSelector;
import androidx.media3.exoplayer.trackselection.MappingTrackSelector;
import androidx.media3.datasource.DefaultDataSource;
import androidx.media3.datasource.DefaultHttpDataSource;
import androidx.media3.ui.AspectRatioFrameLayout;
import androidx.media3.ui.PlayerView;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Locale;
import java.util.Map;

public class NativePlayerActivity extends Activity {
    public static final String EXTRA_RUTUBE_PUBLIC="rf_rutube_public";
    private boolean rutubePublic;
    public static boolean isRutubePublicMedia(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost(),path=u.getPath();
            return "https".equalsIgnoreCase(u.getScheme())&&h!=null&&
                (h.equalsIgnoreCase("rutube.ru")||h.toLowerCase(Locale.ROOT).endsWith(".rutube.ru"))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                u.getRawQuery()==null&&u.getRawFragment()==null&&path!=null&&
                path.toLowerCase(Locale.ROOT).endsWith(".m3u8");
        }catch(Exception ignored){return false;}
    }
    public static final String EXTRA_FIRST_CHANNEL_PUBLIC = "rf_first_channel_public";
    private boolean firstChannelPublic;
    public static boolean isFirstChannelPublicMedia(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost(),p=u.getPath();
            return "https".equalsIgnoreCase(u.getScheme())&&h!=null&&
                (h.equalsIgnoreCase("1tv.ru")||h.toLowerCase(Locale.ROOT).endsWith(".1tv.ru"))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                u.getRawQuery()==null&&u.getRawFragment()==null&&p!=null&&
                (p.toLowerCase(Locale.ROOT).endsWith(".mp4")||p.toLowerCase(Locale.ROOT).endsWith(".m3u8"));
        }catch(Exception ignored){return false;}
    }
    public static final String EXTRA_PEERTUBE_PUBLIC = "rf_peertube_public";
    private boolean peerTubePublic;
    public static boolean isPeerTubePublicMedia(String value,String mime){
        try{
            java.net.URI u=new java.net.URI(value);
            String host=u.getHost(),path=u.getPath();
            return "https".equalsIgnoreCase(u.getScheme())&&
                ("tankie.tube".equalsIgnoreCase(host)||"medias.tankie.tube".equalsIgnoreCase(host))&&
                u.getUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&u.getRawQuery()==null&&u.getRawFragment()==null&&
                path!=null&&(("application/x-mpegURL".equalsIgnoreCase(mime)&&path.endsWith(".m3u8"))||
                ("video/mp4".equalsIgnoreCase(mime)&&path.endsWith(".mp4")));
        }catch(Exception e){return false;}
    }
    public static final String EXTRA_REN_PUBLIC_MP4 = "rf_ren_public_mp4";
    private boolean renPublicMp4;
    public static final String EXTRA_REN_SELECTION_TOKEN = "rf_ren_selection_token";
    private String renSelectionToken = "";
    private boolean renFirstFrame, renConnectedReported;

    // Deliberately limited to the public HTTPS MP4 format observed in the
    // official player; do not accept signed URLs or userinfo.
    public static boolean isRenPublicMp4(String value) {
        try {
            java.net.URI u = new java.net.URI(value);
            return "https".equalsIgnoreCase(u.getScheme()) &&
                "vod2ren.cdnvideo.ru".equalsIgnoreCase(u.getHost()) &&
                u.getRawUserInfo()==null && (u.getPort()==-1 || u.getPort()==443) &&
                u.getRawQuery()==null && u.getRawFragment()==null &&
                u.getRawPath()!=null && u.getRawPath().matches("/ren2/tertium/[0-9]{4}/(?:0?[1-9]|1[0-2])/(?:0?[1-9]|[12][0-9]|3[01])/[A-Za-z0-9_-]+[.]mp4");
        } catch (Exception ignored) { return false; }
    }
    public static final String EXTRA_LOCAL_VIDEO = "rf_local_video";
    public static final String EXTRA_URL = "media_url";
    public static final String EXTRA_AUDIO_URL = "media_audio_url";
    public static final String EXTRA_MIME_TYPE = "media_mime_type";
    public static final String EXTRA_REFERER = "media_referer";
    public static final String EXTRA_USER_AGENT = "media_user_agent";
    public static final String EXTRA_HEADERS = "media_headers";
    public static final String EXTRA_EPISODE_SELECTORS = "episode_selectors";
    public static final String EXTRA_START_POSITION_MS = "start_position_ms";
    public static final String EXTRA_VK_SELECTION_TOKEN = "vk_selection_token";
    public static final String EXTRA_VK_VIDEO_VARIANTS = "vk_video_variants";
    public static final String EXTRA_VK_AUDIO_VARIANTS = "vk_audio_variants";

    private ExoPlayer player;
    private RuFilmDiagnostics.Session diagnosticSession;
    private boolean fallbackToOriginalScheduled;
    private boolean okAudioHandoff;
    private boolean vkAudioHandoff;
    private String vkValidationToken = "";
    private boolean vkTrackValidationFailed;
    private boolean vkRangeRecoveryAttempted;
    private boolean vkFirstFrameRendered;
    private boolean vkPlaybackConfirmed;
    private boolean vkFailureDialogShown;
    private int vkStartupGeneration;
    private final ArrayList<String> vkVideoVariants = new ArrayList<>();
    private final ArrayList<String> vkAudioVariants = new ArrayList<>();
    private final HashSet<String> vkTriedPairs = new HashSet<>();
    private String vkCurrentVideo, vkCurrentAudio;
    private DefaultDataSource.Factory vkDataSourceFactory;
    private int vkAlternativeAttempts = 0;
    // Gallery136: remember only the actual formats reported by prepared Media3 children.
    private final java.util.HashMap<String,Integer> vk136Roles = new java.util.HashMap<>();
    private final java.util.HashMap<String,Integer> vk136Heights = new java.util.HashMap<>();
    private String vk136BestVideo, vk136BestAudio;
    private int vk136BestHeight=0;
    private boolean vk136QualityProbe=false, vk136InventoryFinished=false;
    private boolean vkAudioAdvancing;
    private boolean vkAudioRecoveryAttempted;
    private boolean vkAudioRecoveryScheduled;
    private boolean playerReleased;
    private PlayerView playerView;
    private DefaultTrackSelector trackSelector;
    private Button qualityButton;
    // Quality choices refer exclusively to supported tracks of the current Media3 item.
    private static final int VK_QUALITY_MAX = -1;
    private static final int VK_QUALITY_AUTO = 0;
    private int vkQualityPreference = VK_QUALITY_MAX;
    private int vkActualVideoHeight = 0;
    private android.widget.TextView vkQualityStatus;
    private String vkQualityInventory = "";
    private boolean vkQualityUpdatePosted;
    private boolean vkPreflightChosen;
    private QualityOption vkPreflightTrack;
    private String vkPreflightPreviousChoice = "";
    private AlertDialog vkPreflightDialog;
    private boolean vkPreflightWaiting(){return vkAudioHandoff&&!vkPreflightChosen;}
    private String vkQualityWaitState = "";
    private Button volumeButton;
    private android.widget.SeekBar volumeSeekBar;
    private float volumeBeforeMute = 1.0f;
    private android.widget.SeekBar timelineSeek;
    private android.widget.TextView currentTimeText, durationTimeText, playPauseButton;
    private android.widget.TextView displayButton;
    private android.widget.LinearLayout assistantControls, assistantTopBar;
    private boolean controlsVisible = true;
    private boolean remoteDialogVisible = false;
    private boolean zoomMode = false;
    private final android.os.Handler assistantHandler = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable updateTimeline = new Runnable() {
        @Override public void run() {
            if (player != null && timelineSeek != null) {
                long duration = player.getDuration();
                long position = player.getCurrentPosition();
                boolean waitingForAV=vkAudioHandoff&&!vkValidationToken.isEmpty()&&!vkPlaybackConfirmed;
                if(waitingForAV){
                    currentTimeText.setText("Подготовка…");
                    playPauseButton.setText("▶");
                    assistantHandler.postDelayed(this,500L);
                    return;
                }
                if (duration > 0 && duration != C.TIME_UNSET) {
                    if (!timelineSeek.isPressed()) timelineSeek.setProgress((int)Math.min(1000L, position * 1000L / duration));
                    durationTimeText.setText(formatTime(duration));
                }
                currentTimeText.setText(formatTime(position));
                playPauseButton.setText(player.isPlaying() ? "Ⅱ" : "▶");
                assistantHandler.postDelayed(this, 500L);
            }
        }
    };

    private String currentMediaUrl;
    private String currentReferer;
    private String currentUserAgent;
    private HashMap<String, String> currentHeaders = new HashMap<>();
    private long captureBaselineForSelection = 0L;
    private long requestedStartPositionMs = 0L;
    private boolean startPositionApplied = false;
    private final android.os.Handler syncHandler = new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable syncRunnable = new Runnable() { public void run() { if (player != null && !isFinishing()) { if(!vkAudioHandoff||vkValidationToken.isEmpty()||vkPlaybackConfirmed) MainActivity.syncOriginalPlayback(player.getCurrentPosition(), true); syncHandler.postDelayed(this, 650L); } } };

    private static class QualityOption {
        final TrackGroup group;
        final int trackIndex;
        final int height;
        QualityOption(TrackGroup group, int trackIndex, int height) {
            this.group = group; this.trackIndex = trackIndex; this.height = height;
        }
        String label() { return height > 0 ? height + "p" : "Неизвестно"; }
    }

    @SuppressWarnings("unchecked")
    @Override protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        RuFilmDiagnostics.activityOpened(this);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        getWindow().setStatusBarColor(android.graphics.Color.BLACK);
        getWindow().setNavigationBarColor(android.graphics.Color.BLACK);
        if (android.os.Build.VERSION.SDK_INT >= 19) {
            getWindow().getDecorView().setSystemUiVisibility(
                View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION |
                View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN |
                View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        }
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);

        renPublicMp4 = getIntent().getBooleanExtra(EXTRA_REN_PUBLIC_MP4,false);
        if (renPublicMp4) {
            String token = getIntent().getStringExtra(EXTRA_REN_SELECTION_TOKEN);
            renSelectionToken = token == null ? "" : token;
        }
        final boolean localVideo=getIntent().getBooleanExtra(EXTRA_LOCAL_VIDEO,false);
        final Uri localUri=localVideo?getIntent().getData():null;
        if(localVideo&&(localUri==null||!"content".equals(localUri.getScheme()))){
            Toast.makeText(this,"Выберите видео через файловый менеджер",Toast.LENGTH_LONG).show();
            finish();return;
        }
        String rawUrl = localVideo?localUri.toString():getIntent().getStringExtra(EXTRA_URL);
        rutubePublic=getIntent().getBooleanExtra(EXTRA_RUTUBE_PUBLIC,false);
        if(rutubePublic&&!isRutubePublicMedia(rawUrl)){
            Toast.makeText(this,"RUTUBE: публичный источник не подтверждён",Toast.LENGTH_LONG).show();
            finish();return;
        }
        firstChannelPublic=getIntent().getBooleanExtra(EXTRA_FIRST_CHANNEL_PUBLIC,false);
        if(firstChannelPublic&&!isFirstChannelPublicMedia(rawUrl)){
            Toast.makeText(this,"Первый канал: прямой источник не подтверждён",Toast.LENGTH_LONG).show();
            finish();return;
        }
        peerTubePublic=getIntent().getBooleanExtra(EXTRA_PEERTUBE_PUBLIC,false);
        if(peerTubePublic&&!isPeerTubePublicMedia(rawUrl,getIntent().getStringExtra(EXTRA_MIME_TYPE))){
            Toast.makeText(this,"PeerTube: неподдерживаемый адрес потока",Toast.LENGTH_LONG).show();
            finish();return;
        }
        if (renPublicMp4 && !isRenPublicMp4(rawUrl)) {
            MainActivity.reportNativeRenButtonState(renSelectionToken,false);
            Toast.makeText(this,"РЕН ТВ: публичный MP4 не подтверждён",Toast.LENGTH_LONG).show();
            finish(); return;
        }
        currentMediaUrl = rawUrl;
        String referer = (renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? null : getIntent().getStringExtra(EXTRA_REFERER);
        String userAgent = (renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? null : getIntent().getStringExtra(EXTRA_USER_AGENT);
        currentReferer = referer;
        currentUserAgent = userAgent;
        String audioHost = referer == null ? "" : Uri.parse(referer).getHost();
        audioHost = audioHost == null ? "" : audioHost.toLowerCase(Locale.ROOT);
        okAudioHandoff = audioHost.equals("ok.ru") || audioHost.endsWith(".ok.ru") ||
            audioHost.equals("odnoklassniki.ru") || audioHost.endsWith(".odnoklassniki.ru");
        vkAudioHandoff = audioHost.equals("vkvideo.ru") || audioHost.endsWith(".vkvideo.ru") ||
            audioHost.equals("vk.com") || audioHost.endsWith(".vk.com") ||
            audioHost.equals("vk.ru") || audioHost.endsWith(".vk.ru");
        String validationToken = getIntent().getStringExtra(EXTRA_VK_SELECTION_TOKEN);
        vkValidationToken = validationToken == null ? "" : validationToken;
        if (!vkValidationToken.isEmpty()) vkAudioHandoff = true;
        if (vkAudioHandoff) {
            vkQualityPreference = Math.max(VK_QUALITY_MAX,
                getSharedPreferences("rf_video_quality", MODE_PRIVATE).getInt("vk_height", VK_QUALITY_MAX));
        }
        if (okAudioHandoff) setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC);
        if (rawUrl == null || (!localVideo&&!(rawUrl.startsWith("http://") || rawUrl.startsWith("https://")))) {
            Toast.makeText(this, "Не удалось получить прямую ссылку на видео", Toast.LENGTH_LONG).show();
            finish(); return;
        }

        Map<String, String> headers = new HashMap<>();
        try {
            Object supplied = getIntent().getSerializableExtra(EXTRA_HEADERS);
            if (!renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic && supplied instanceof Map) headers.putAll((Map<String, String>) supplied);
        } catch (Exception ignored) { }
        if (userAgent != null && !userAgent.trim().isEmpty()) headers.put("User-Agent", userAgent);
        if (referer != null && !referer.trim().isEmpty()) {
            headers.put("Referer", referer);
            if (!headers.containsKey("Origin")) {
                try {
                    Uri page = Uri.parse(referer);
                    if (page.getScheme() != null && page.getHost() != null)
                        headers.put("Origin", page.getScheme() + "://" + page.getHost());
                } catch (Exception ignored) { }
            }
        }
        if (!localVideo && !renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic) try {
            String cookie = CookieManager.getInstance().getCookie(rawUrl);
            if ((headers.get("Cookie") == null || headers.get("Cookie").isEmpty()) && cookie != null && !cookie.isEmpty())
                headers.put("Cookie", cookie);
        } catch (Exception ignored) { }

        String effectiveUa = userAgent == null || userAgent.isEmpty()
            ? android.webkit.WebSettings.getDefaultUserAgent(this)
            : userAgent;
        if(firstChannelPublic||rutubePublic)effectiveUa="RuFilmTV/4.3.151";
        currentUserAgent = effectiveUa;
        currentHeaders.putAll(headers);
        currentHeaders.put("User-Agent", effectiveUa);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(effectiveUa)
            .setAllowCrossProtocolRedirects(!renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultMediaSourceFactory mediaSourceFactory = new DefaultMediaSourceFactory(
            new DefaultDataSource.Factory(this, httpFactory));
        trackSelector = new DefaultTrackSelector(this);
        trackSelector.setParameters(trackSelector.buildUponParameters()
            .setTunnelingEnabled(false)
            .setTrackTypeDisabled(C.TRACK_TYPE_VIDEO, false)
            .setTrackTypeDisabled(C.TRACK_TYPE_AUDIO, false));
        if (!vkValidationToken.isEmpty()) {
            trackSelector.setParameters(trackSelector.buildUponParameters()
                .setPreferredVideoMimeTypes(MimeTypes.VIDEO_H264, MimeTypes.VIDEO_VP9, MimeTypes.VIDEO_AV1)
                .setPreferredAudioMimeTypes(MimeTypes.AUDIO_AAC).build());
        }
        DefaultRenderersFactory renderersFactory = new DefaultRenderersFactory(this)
            .setEnableDecoderFallback(true);
        if (!vkValidationToken.isEmpty()) {
            // Use the bundled, independent Opus decoder for VK. The platform
            // Codec2 Opus service crashes on this Android TV firmware.
            boolean opusAvailable = androidx.media3.decoder.opus.OpusLibrary.isAvailable();
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_LIBOPUS available="+opusAvailable+
                " version="+androidx.media3.decoder.opus.OpusLibrary.getVersion());
            if (opusAvailable) {
                renderersFactory.setExtensionRendererMode(DefaultRenderersFactory.EXTENSION_RENDERER_MODE_PREFER);
                renderersFactory.setMediaCodecSelector((mime, secure, tunneling) -> {
                    // Avoid the known crashing platform decoder when the
                    // application supplies its own clear-content Opus renderer.
                    if (MimeTypes.AUDIO_OPUS.equals(mime) && !secure)
                        return java.util.Collections.emptyList();
                    return androidx.media3.exoplayer.mediacodec.MediaCodecSelector.DEFAULT
                        .getDecoderInfos(mime,secure,tunneling);
                });
            }
        }
        player = new ExoPlayer.Builder(this, renderersFactory)
            .setMediaSourceFactory(mediaSourceFactory)
            .setTrackSelector(trackSelector)
            .build();
        diagnosticSession = RuFilmDiagnostics.attach(this, player);
        if (okAudioHandoff) {
            player.setAudioAttributes(new androidx.media3.common.AudioAttributes.Builder()
                .setUsage(C.USAGE_MEDIA)
                .setContentType(C.AUDIO_CONTENT_TYPE_MOVIE)
                .build(), true);
        }
        if (okAudioHandoff || vkAudioHandoff) {
            android.util.Log.i("RuFilmTV-DIAG", "Media3 audio policy=" + (vkAudioHandoff ? "VK_BUILD261_DEFAULT" : "OK_MEDIA_FOCUS"));
            player.addAnalyticsListener(new androidx.media3.exoplayer.analytics.AnalyticsListener() {
                @Override public void onVideoDecoderInitialized(EventTime eventTime, String decoderName,
                        long initializedTimestampMs, long initializationDurationMs) {
                    android.util.Log.i("RuFilmTV-DIAG","Media3 video decoder="+decoderName);
                }
                @Override public void onAudioDecoderInitialized(EventTime eventTime, String decoderName,
                        long initializedTimestampMs, long initializationDurationMs) {
                    android.util.Log.i("RuFilmTV-DIAG", "Media3 audio decoder=" + decoderName);
                }
                @Override public void onAudioPositionAdvancing(EventTime eventTime, long playoutStartSystemTimeMs) {
                    if (vkAudioHandoff) { vkAudioAdvancing = true; confirmVkPlayback(); }
                    logOkAudioOutput("position-advancing");
                }
                @Override public void onAudioSinkError(EventTime eventTime, Exception audioSinkError) {
                    android.util.Log.e("RuFilmTV-DIAG", "Media3 audio sink error=" +
                        audioSinkError.getClass().getSimpleName());
                }
            });
            logOkAudioOutput("configured");
        }

        FrameLayout root = new FrameLayout(this);
        // VK only: use a TextureView surface to avoid a black SurfaceView layer on
        // affected Android TV devices. Other providers keep their existing surface.
        playerView = vkAudioHandoff
            ? (PlayerView)getLayoutInflater().inflate(R.layout.rf_native_vk_player, root, false)
            : new PlayerView(this);
        if (vkAudioHandoff) android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_VIDEO_SURFACE="+
            (playerView.getVideoSurfaceView() == null ? "none" : playerView.getVideoSurfaceView().getClass().getSimpleName()));
        playerView.setUseController(true);
        playerView.setControllerAutoShow(true);
        playerView.setResizeMode(AspectRatioFrameLayout.RESIZE_MODE_FIT);
        playerView.setKeepScreenOn(true);
        playerView.setBackgroundColor(android.graphics.Color.BLACK);
        playerView.setPlayer(player);
        root.addView(playerView, new FrameLayout.LayoutParams(-1, -1));


        playerView.setUseController(false);
        FrameLayout overlay = new FrameLayout(this);
        overlay.setClickable(false);
        root.addView(overlay, new FrameLayout.LayoutParams(-1, -1));

        android.widget.LinearLayout top = new android.widget.LinearLayout(this);
        top.setGravity(Gravity.CENTER_VERTICAL);
        top.setPadding(dp(22), dp(10), dp(22), dp(10));
        top.setBackgroundColor(0x55000000);
        assistantTopBar = top;
        FrameLayout.LayoutParams topParams = new FrameLayout.LayoutParams(-1, dp(54), Gravity.TOP);
        overlay.addView(top, topParams);
        android.widget.TextView title = new android.widget.TextView(this);
        title.setText("RUFILM TV");
        title.setTextColor(android.graphics.Color.WHITE);
        title.setTextSize(16);
        title.setTypeface(null, android.graphics.Typeface.BOLD);
        top.addView(title, new android.widget.LinearLayout.LayoutParams(0, -2, 1f));
        if (vkAudioHandoff) {
            vkQualityStatus = controlText("Качество", 13);
            vkQualityStatus.setContentDescription("Выбор качества видео");
            top.addView(vkQualityStatus, new android.widget.LinearLayout.LayoutParams(dp(154), dp(44)));
            vkQualityStatus.setOnClickListener(v -> showQualityDialog());
            updateVkQualityStatus();
        }
        android.widget.TextView exitFullscreen = controlText("Выход", 14);
        exitFullscreen.setContentDescription("Выйти из полноэкранного режима");
        top.addView(exitFullscreen, new android.widget.LinearLayout.LayoutParams(dp(76), dp(46)));
        exitFullscreen.setOnClickListener(v -> { releasePlayer(); finish(); });
        android.widget.TextView menu = controlText("⋮", 30);
        top.addView(menu, new android.widget.LinearLayout.LayoutParams(dp(48), dp(46)));
        menu.setOnClickListener(v -> showAssistantMenu());

        assistantControls = new android.widget.LinearLayout(this);
        assistantControls.setOrientation(android.widget.LinearLayout.VERTICAL);
        assistantControls.setPadding(dp(18), dp(8), dp(18), dp(12));
        assistantControls.setBackgroundColor(0x55000000);
        FrameLayout.LayoutParams bottomParams = new FrameLayout.LayoutParams(-1, dp(124), Gravity.BOTTOM);
        overlay.addView(assistantControls, bottomParams);

        android.widget.LinearLayout timelineRow = new android.widget.LinearLayout(this);
        timelineRow.setGravity(Gravity.CENTER_VERTICAL);
        assistantControls.addView(timelineRow, new android.widget.LinearLayout.LayoutParams(-1, dp(34)));
        currentTimeText = controlText("0:00", 11);
        currentTimeText.setFocusable(false);
        currentTimeText.setClickable(false);
        currentTimeText.setBackgroundColor(0x00000000);
        timelineRow.addView(currentTimeText, new android.widget.LinearLayout.LayoutParams(dp(64), -2));
        timelineSeek = new android.widget.SeekBar(this);
        timelineSeek.setMax(1000);
        timelineSeek.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffa78bfa));
        timelineSeek.setThumbTintList(android.content.res.ColorStateList.valueOf(0xffb49aff));
        timelineSeek.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0x99ffffff));
        timelineSeek.setPadding(dp(4), 0, dp(4), 0);
        timelineSeek.setFocusable(true);
        timelineSeek.setBackground(focusableControlBackground());
        timelineRow.addView(timelineSeek, new android.widget.LinearLayout.LayoutParams(0, dp(32), 1f));
        durationTimeText = controlText("0:00", 11);
        durationTimeText.setFocusable(false);
        durationTimeText.setClickable(false);
        durationTimeText.setBackgroundColor(0x00000000);
        durationTimeText.setGravity(Gravity.RIGHT | Gravity.CENTER_VERTICAL);
        timelineRow.addView(durationTimeText, new android.widget.LinearLayout.LayoutParams(dp(64), -2));
        timelineSeek.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar, int progress, boolean fromUser) {
                if (fromUser && player != null) {
                    long duration = player.getDuration();
                    if (duration > 0 && duration != C.TIME_UNSET) currentTimeText.setText(formatTime(duration * progress / 1000L));
                }
            }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) { showAssistantControls(); }
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) {
                if (player != null) {
                    long duration = player.getDuration();
                    if (duration > 0 && duration != C.TIME_UNSET) player.seekTo(duration * seekBar.getProgress() / 1000L);
                }
                scheduleAssistantHide();
            }
        });

        android.widget.FrameLayout controlRow = new android.widget.FrameLayout(this);
        assistantControls.addView(controlRow, new android.widget.LinearLayout.LayoutParams(-1, dp(62)));
        android.widget.LinearLayout transport = new android.widget.LinearLayout(this);
        transport.setGravity(Gravity.CENTER);
        android.widget.FrameLayout.LayoutParams transportParams = new android.widget.FrameLayout.LayoutParams(-2, -1, Gravity.CENTER);
        controlRow.addView(transport, transportParams);
        android.widget.TextView back = controlText("↶10", 17);
        transport.addView(back, new android.widget.LinearLayout.LayoutParams(dp(58), dp(54)));
        back.setOnClickListener(v -> { if (player != null) player.seekTo(Math.max(0L, player.getCurrentPosition()-10000L)); showAssistantControls(); });
        playPauseButton = controlText("Ⅱ", 29);
        transport.addView(playPauseButton, new android.widget.LinearLayout.LayoutParams(dp(68), dp(54)));
        playPauseButton.setOnClickListener(v -> { if (player != null && (!vkAudioHandoff||startPositionApplied)) { if (player.isPlaying()) player.pause(); else player.play(); } showAssistantControls(); });
        android.widget.TextView forward = controlText("10↷", 17);
        transport.addView(forward, new android.widget.LinearLayout.LayoutParams(dp(58), dp(54)));
        forward.setOnClickListener(v -> { if (player != null) player.seekTo(Math.min(player.getDuration(), player.getCurrentPosition()+10000L)); showAssistantControls(); });

        // Media3 volume control: independent from the device's system volume.
        android.widget.LinearLayout volumeControls = new android.widget.LinearLayout(this);
        volumeControls.setGravity(Gravity.CENTER_VERTICAL);
        android.widget.FrameLayout.LayoutParams volumeParams = new android.widget.FrameLayout.LayoutParams(-2, -1, Gravity.LEFT | Gravity.CENTER_VERTICAL);
        controlRow.addView(volumeControls, volumeParams);

        volumeButton = new Button(this);
        volumeButton.setText("🔊");
        volumeButton.setTextSize(18);
        volumeButton.setMinWidth(0);
        volumeButton.setMinimumWidth(0);
        volumeButton.setPadding(0, 0, 0, 0);
        volumeButton.setBackgroundColor(0x00000000);
        volumeButton.setContentDescription("Отключить или включить звук");
        volumeButton.setFocusable(true);
        volumeButton.setBackground(focusableControlBackground());
        volumeControls.addView(volumeButton, new android.widget.LinearLayout.LayoutParams(dp(48), dp(54)));

        volumeSeekBar = new android.widget.SeekBar(this);
        volumeSeekBar.setMax(100);
        volumeSeekBar.setProgress(100);
        volumeSeekBar.setProgressTintList(android.content.res.ColorStateList.valueOf(0xffffffff));
        volumeSeekBar.setThumbTintList(android.content.res.ColorStateList.valueOf(0xffffffff));
        volumeSeekBar.setProgressBackgroundTintList(android.content.res.ColorStateList.valueOf(0x99ffffff));
        volumeSeekBar.setPadding(dp(4), 0, dp(4), 0);
        volumeSeekBar.setFocusable(true);
        volumeSeekBar.setBackground(focusableControlBackground());
        volumeSeekBar.setContentDescription("Громкость Media3");
        volumeControls.addView(volumeSeekBar, new android.widget.LinearLayout.LayoutParams(dp(142), dp(44)));

        volumeButton.setOnClickListener(v -> {
            if (player == null) return;
            if (player.getVolume() > 0f) {
                volumeBeforeMute = player.getVolume();
                player.setVolume(0f);
            } else {
                player.setVolume(volumeBeforeMute > 0f ? volumeBeforeMute : 1f);
            }
            updateVolumeControls();
            showAssistantControls();
        });
        volumeSeekBar.setOnSeekBarChangeListener(new android.widget.SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(android.widget.SeekBar seekBar, int progress, boolean fromUser) {
                if (fromUser && player != null) {
                    float value = progress / 100f;
                    player.setVolume(value);
                    if (value > 0f) volumeBeforeMute = value;
                    updateVolumeButton();
                }
            }
            @Override public void onStartTrackingTouch(android.widget.SeekBar seekBar) { showAssistantControls(); }
            @Override public void onStopTrackingTouch(android.widget.SeekBar seekBar) { scheduleAssistantHide(); }
        });

        displayButton = controlText("⛶", 23);
        android.widget.FrameLayout.LayoutParams displayParams = new android.widget.FrameLayout.LayoutParams(dp(54), dp(54), Gravity.RIGHT | Gravity.CENTER_VERTICAL);
        controlRow.addView(displayButton, displayParams);
        displayButton.setOnClickListener(v -> {
            if (playerView != null) {
                zoomMode = !zoomMode;
                playerView.setResizeMode(zoomMode
                    ? AspectRatioFrameLayout.RESIZE_MODE_ZOOM : AspectRatioFrameLayout.RESIZE_MODE_FIT);
            }
            showAssistantControls();
        });

        overlay.setOnClickListener(v -> {
            if (!controlsVisible) showAssistantControls();
            else scheduleAssistantHide();
        });
        root.setOnClickListener(v -> {
            if (!controlsVisible) showAssistantControls();
            else scheduleAssistantHide();
        });

        // Episode selection is intentionally left to the source website.
        qualityButton = new Button(this);
        setContentView(root);
        showAssistantControls();
        // Start in the familiar play/pause control; OK toggles playback immediately.
        if (playPauseButton != null) playPauseButton.requestFocus();

        String audioRawUrl = (renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? null : getIntent().getStringExtra(EXTRA_AUDIO_URL);
        if(localVideo){
            MediaItem localItem=new MediaItem.Builder().setUri(localUri).build();
            // The system document picker grants access to this content URI only.
            // Use a content data source directly; do not send it through HTTP or a proxy.
            player.setMediaSource(new ProgressiveMediaSource.Factory(
                () -> new androidx.media3.datasource.ContentDataSource(this))
                .createMediaSource(localItem));
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_SOURCE local=true");
        }else if (audioRawUrl != null && (audioRawUrl.startsWith("https://") || audioRawUrl.startsWith("http://"))) {
            if (!vkValidationToken.isEmpty()) {
                ArrayList<String> videos = getIntent().getStringArrayListExtra(EXTRA_VK_VIDEO_VARIANTS);
                ArrayList<String> audios = getIntent().getStringArrayListExtra(EXTRA_VK_AUDIO_VARIANTS);
                if (videos != null) vkVideoVariants.addAll(videos);
                if (audios != null) vkAudioVariants.addAll(audios);
                vkCurrentVideo = rawUrl;
                vkCurrentAudio = audioRawUrl;
                vkTriedPairs.add(rawUrl+"\n"+audioRawUrl);
                vkDataSourceFactory = new DefaultDataSource.Factory(this,httpFactory);
            }
            String videoPlaybackUrl = createPlaybackUrl(rawUrl, headers, true);
            String audioPlaybackUrl = createPlaybackUrl(audioRawUrl, headers, true);
            MediaItem.Builder videoItemBuilder = new MediaItem.Builder().setUri(Uri.parse(videoPlaybackUrl));
            MediaItem.Builder audioItemBuilder = new MediaItem.Builder().setUri(Uri.parse(audioPlaybackUrl));
            // VK's type=0 audio is WebM/Opus, not MP4. Let Media3 sniff both
            // VK containers from the byte stream; retain explicit MP4 for OK.ru.
            if (!vkAudioHandoff) {
                videoItemBuilder.setMimeType("video/mp4");
                audioItemBuilder.setMimeType("audio/mp4");
            }
            MediaItem videoItem = videoItemBuilder.build();
            MediaItem audioItem = audioItemBuilder.build();
            ProgressiveMediaSource.Factory pf = new ProgressiveMediaSource.Factory(new DefaultDataSource.Factory(this, httpFactory));
            player.setMediaSource(new MergingMediaSource(pf.createMediaSource(videoItem), pf.createMediaSource(audioItem)));
            if (vkAudioHandoff) android.util.Log.i("RuFilmTV-DIAG", "GALLERY73_SOURCE kind=merged-progressive");
            android.util.Log.i("RuFilmTV", (vkAudioHandoff ? "VK" : "OK") +
                " dual-track handoff: separate signed video and audio tracks; mime=" +
                (vkAudioHandoff ? "sniff" : "mp4"));
        } else {
            String explicitMime = getIntent().getStringExtra(EXTRA_MIME_TYPE);
            boolean adaptiveManifest = MimeTypes.APPLICATION_M3U8.equals(explicitMime) ||
                MimeTypes.APPLICATION_MPD.equals(explicitMime);
            boolean vkManifest = adaptiveManifest && (audioHost.equals("vkvideo.ru") ||
                audioHost.endsWith(".vkvideo.ru") || audioHost.equals("vk.com") ||
                audioHost.endsWith(".vk.com") || audioHost.equals("vk.ru") || audioHost.endsWith(".vk.ru"));
            String playbackUrl = (renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);
            MediaItem.Builder item = new MediaItem.Builder().setUri(Uri.parse(playbackUrl));
            String lower = rawUrl.toLowerCase(Locale.ROOT);
            if (explicitMime != null && !explicitMime.trim().isEmpty()) item.setMimeType(explicitMime);
            else if (lower.contains(".m3u8")) item.setMimeType(MimeTypes.APPLICATION_M3U8);
            else if (lower.contains(".mpd")) item.setMimeType(MimeTypes.APPLICATION_MPD);
            if (vkAudioHandoff && MimeTypes.APPLICATION_MPD.equals(item.build().localConfiguration.mimeType) &&
                    !getSharedPreferences("rf_video_quality", MODE_PRIVATE).contains("vk_height")) {
                vkQualityPreference = VK_QUALITY_AUTO;
            }
            if("video/mp4".equalsIgnoreCase(explicitMime)&&!adaptiveManifest){
                player.setMediaSource(new ProgressiveMediaSource.Factory(
                    new DefaultDataSource.Factory(this,httpFactory)).createMediaSource(item.build()));
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_SOURCE local=false");
            }else player.setMediaItem(item.build());
            if (vkAudioHandoff) {
                String itemMime = item.build().localConfiguration.mimeType;
                android.util.Log.i("RuFilmTV-DIAG", "GALLERY73_SOURCE kind="+
                    (MimeTypes.APPLICATION_MPD.equals(itemMime) ? "dash" :
                     MimeTypes.APPLICATION_M3U8.equals(itemMime) ? "hls" : "progressive-or-auto"));
            }
        }
        requestedStartPositionMs = Math.max(0L, getIntent().getLongExtra(EXTRA_START_POSITION_MS, 0L));
        android.util.Log.i("RuFilmTV", "Native handoff requested start position: " + requestedStartPositionMs + " ms");
        player.addListener(new Player.Listener() {
            @Override public void onRenderedFirstFrame() {
                if (vkAudioHandoff) android.util.Log.i("RuFilmTV-DIAG", "GALLERY73_FIRST_FRAME rendered=true");
                if(localVideo)android.util.Log.i("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_FIRST_FRAME local=true");
                if (renPublicMp4) {
                    renFirstFrame=true;
                    reportRenConnectedIfReady();
                }
                if (vkAudioHandoff) {
                    vkFirstFrameRendered = true;
                    confirmVkPlayback();
                    android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_FIRST_VIDEO_FRAME_RENDERED");
                    scheduleVkQualityPreference();
                }
            }
            @Override public void onVideoSizeChanged(androidx.media3.common.VideoSize videoSize) {
                if (vkAudioHandoff) android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_VIDEO_SIZE="+videoSize.width+"x"+videoSize.height);
                if (vkAudioHandoff) {
                    vkActualVideoHeight = Math.max(0, videoSize.height);
                    updateVkQualityStatus();
                }
            }
            @Override public void onPlaybackStateChanged(int playbackState) {
                if (vkAudioHandoff && playbackState == Player.STATE_READY)
                    logPreparedMediaTracks(player.getCurrentTracks(), "ready");
                if (playbackState == Player.STATE_READY) scheduleVkQualityPreference();
                if (playbackState == Player.STATE_READY) maybeStartPreparedPlayback();
            }
            @Override public void onPlaybackSuppressionReasonChanged(int reason) {
                if (okAudioHandoff || vkAudioHandoff) logOkAudioOutput("suppression-changed");
            }
            @Override public void onIsPlayingChanged(boolean isPlaying) {
                if (isPlaying && renPublicMp4) reportRenConnectedIfReady();
                if (isPlaying && vkAudioHandoff) { scheduleVkAudioCheck(); confirmVkPlayback(); }
            }
            @Override public void onPlayerError(androidx.media3.common.PlaybackException error) {
                if (vkAudioHandoff) {
                    android.util.Log.w("RuFilmTV-DIAG", "GALLERY73_PLAYBACK_ERROR code="+error.errorCode);
                    if (player != null) logPreparedMediaTracks(player.getCurrentTracks(), "error");
                }
                if(localVideo)android.util.Log.e("RuFilmTV-DIAG","GALLERY_PROGRESSIVE_ERROR code="+error.errorCode);
                if (renPublicMp4) MainActivity.reportNativeRenButtonState(renSelectionToken,false);
                String detail = "Ошибка потока, код: " + error.errorCode;
                Throwable cause = error.getCause();
                while (cause != null) {
                    if (cause instanceof androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException) {
                        androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException http =
                            (androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException) cause;
                        detail += " (HTTP " + http.responseCode + ")";
                        if(vkAudioHandoff&&http.responseCode==502&&"127.0.0.1".equals(http.dataSpec.uri.getHost())){
                            android.util.Log.w("RuFilmTV-DIAG","GALLERY133_VK_LOCAL_PROXY_FAILURE status=502");
                            detail="VK: локальный прокси не получил корректные медиаданные (HTTP 502)";
                        }
                        android.util.Log.e("RuFilmTV-DIAG", "Media3 HTTP " + http.responseCode +
                            " url=" + diagnosticUrl(http.dataSpec.uri.toString()) +
                            " responseHeaders=" + safeResponseHeaders(http.headerFields));
                        break;
                    }
                    cause = cause.getCause();
                }
                if(vk136QualityProbe&&vk136BestVideo!=null&&vk136BestAudio!=null){
                    assistantHandler.post(()->restoreVk136Best("probe-error"));
                    return;
                }
                Throwable root = error;
                while (root.getCause() != null) root = root.getCause();
                android.util.Log.e("RuFilmTV-DIAG", "Media3 playback failed code=" + error.errorCode +
                    " errorClass=" + root.getClass().getName());
                if (error.errorCode == androidx.media3.common.PlaybackException.ERROR_CODE_IO_READ_POSITION_OUT_OF_RANGE &&
                        vkAudioHandoff && !vkValidationToken.isEmpty() &&
                        !vkFirstFrameRendered && !vkRangeRecoveryAttempted &&
                        !vkTrackValidationFailed && !fallbackToOriginalScheduled &&
                        player != null && !playerReleased && !isFinishing()) {
                    // At most one recovery before the first frame. Keep the original authorized
                    // media sources; never fabricate a range response or alter signed URLs here.
                    vkRangeRecoveryAttempted = true;
                    android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_IO_2008_RETRY start");
                    assistantHandler.post(() -> {
                        if (playerReleased || isFinishing() || player == null ||
                                fallbackToOriginalScheduled || vkFirstFrameRendered) return;
                        // Retry an already supplied compatible pair if present; otherwise
                        // restart the existing media source from zero, not a stale seek offset.
                        requestedStartPositionMs = 0L;
                        startPositionApplied = false;
                        if (tryVkAlternativePair("io-2008", true)) return;
                        player.stop();
                        player.setPlayWhenReady(false);
                        player.seekTo(0L);
                        vkAudioAdvancing = false;
                        vkAudioRecoveryAttempted = false;
                        resetVkStartup();
                        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_IO_2008_RETRY same-source-zero");
                        player.prepare();
                    });
                    return;
                }
                if (error.errorCode == androidx.media3.common.PlaybackException.ERROR_CODE_IO_READ_POSITION_OUT_OF_RANGE &&
                        vkAudioHandoff) {
                    android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_IO_2008_FINAL retryAttempted="+
                            vkRangeRecoveryAttempted+" firstFrame="+vkFirstFrameRendered);
                    detail = "VK: источник не предоставил необходимые данные (2008)";
                }
                if (!vkValidationToken.isEmpty() &&
                        (error.errorCode == 4003 || error.errorCode == 4001)) {
                    queueVkSourceRecovery("decoder-"+error.errorCode, false);
                    return;
                }
                if (!vkValidationToken.isEmpty()) {
                    showVkPlaybackFailure(detail);
                    return;
                }
                Toast.makeText(NativePlayerActivity.this, detail, Toast.LENGTH_LONG).show();
                // A failed native handoff must never strand the viewer on a black screen.
                // Return to MainActivity, which restores and resumes the original HTML5 player.
                if (!fallbackToOriginalScheduled) {
                    fallbackToOriginalScheduled = true;
                    new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                        if (!isFinishing()) {
                            android.util.Log.w("RuFilmTV", "Native playback failed; returning to original WebView player");
                            finish();
                        }
                    }, 2200L);
                }
            }
            @Override public void onTracksChanged(androidx.media3.common.Tracks tracks) {
                if (qualityButton != null) qualityButton.setEnabled(hasVideoTracks());
                if (vkAudioHandoff) {
                    logPreparedMediaTracks(tracks, "changed");
                    logVkQualityInventory(tracks);
                    if (supportedVkQualityOptions(tracks).isEmpty()) vkActualVideoHeight = 0;
                    scheduleVkQualityPreference();
                    updateVkQualityStatus();
                    assistantHandler.post(() -> maybeStartPreparedPlayback());
                }
                int audioTracks = 0, selectedAudioTracks = 0, supportedAudioTracks = 0;
                for (androidx.media3.common.Tracks.Group group : tracks.getGroups()) {
                    androidx.media3.common.TrackGroup mediaGroup = group.getMediaTrackGroup();
                    if (group.getType() == C.TRACK_TYPE_AUDIO) {
                        audioTracks += mediaGroup.length;
                        for (int i = 0; i < mediaGroup.length; i++) {
                            if (group.isTrackSelected(i)) selectedAudioTracks++;
                            if (group.isTrackSupported(i)) supportedAudioTracks++;
                        }
                    }
                    for (int i = 0; i < mediaGroup.length; i++) {
                        Format format = mediaGroup.getFormat(i);
                        android.util.Log.i("RuFilmTV-DIAG", "Media3 track type=" + group.getType() +
                            " supported=" + group.isTrackSupported(i) +
                            " selected=" + group.isTrackSelected(i) +
                            " mime=" + format.sampleMimeType +
                            " language=" + format.language +
                            " channels=" + format.channelCount +
                            " sampleRate=" + format.sampleRate);
                    }
                }
                if (vkAudioHandoff && !vkAudioRecoveryAttempted && supportedAudioTracks > 0 &&
                        selectedAudioTracks == 0) scheduleVkAudioCheck();
                android.util.Log.i("RuFilmTV-DIAG", "Media3 audio tracks=" + audioTracks +
                    " supported=" + supportedAudioTracks + " selected=" + selectedAudioTracks +
                    " volume=" + (player == null ? -1f : player.getVolume()));
            }
        });
        if (vkAudioHandoff) player.setPlayWhenReady(false);
        player.prepare();
        if (!renPublicMp4 && !firstChannelPublic && !rutubePublic) syncHandler.postDelayed(syncRunnable, 1200L);
        assistantHandler.post(updateTimeline);
        scheduleAssistantHide();
    }

    // Gallery 132: prepare the existing source paused; select supported video tracks before play.
    private void maybeStartPreparedPlayback(){
        if(player==null||playerReleased||isFinishing()||isDestroyed()||startPositionApplied||
                vkFailureDialogShown||vkTrackValidationFailed)return;
        // Do not advertise video qualities from a pair that lacks usable audio.
        if(player.getPlaybackState()!=Player.STATE_READY)return;
        if(vkPreflightWaiting()){
            if(vkPreflightDialog!=null)return;
            boolean audioSupported=false, videoSupported=false;
            ArrayList<QualityOption> options=new ArrayList<>();
            for(androidx.media3.common.Tracks.Group group:player.getCurrentTracks().getGroups()){
                for(int i=0;i<group.length;i++){
                    if(!group.isTrackSupported(i))continue;
                    if(group.getType()==C.TRACK_TYPE_AUDIO)audioSupported=true;
                    if(group.getType()==C.TRACK_TYPE_VIDEO){
                        videoSupported=true;
                        Format f=group.getTrackFormat(i);
                        options.add(new QualityOption(group.getMediaTrackGroup(),i,f.height));
                    }
                }
            }
            android.util.Log.i("RuFilmTV-DIAG","GALLERY133_VK_PREFLIGHT_PAIR audio="+audioSupported+
                " video="+videoSupported+" qualities="+options.size());
            rememberVk136PreparedChildren();
            if(!audioSupported||!videoSupported){
                if(vk136QualityProbe && restoreVk136Best("missing-track"))return;
                if(!vkValidationToken.isEmpty())queueVkSourceRecovery("preflight-missing-track",!audioSupported);
                else showVkPlaybackFailure("VK: не найдены совместимые дорожки видео и звука");
                return;
            }
            if(!vkValidationToken.isEmpty()&&!validateVkPreparedTracks())return;
            Collections.sort(options,(a,b)->Integer.compare(b.height,a.height));
            if(maybeCompareVk136Quality(options))return;
            if(options.size()==1){
                // Exactly one supported video choice: preserve the selected audio and start normally.
                vkPreflightChosen=true;
                vkPreflightPreviousChoice="";
                vkPreflightTrack=null;
                vkQualityPreference=VK_QUALITY_AUTO;
                android.util.Log.i("RuFilmTV-DIAG","GALLERY135_VK_SINGLE_QUALITY_AUTO height="+options.get(0).height);
            }else{
                showVkPreflightDialog(options);
                return;
            }
        }
        if(vkPreflightTrack!=null&&!vkPreflightTrackSelected())return;
        if (!vkValidationToken.isEmpty() && !validateVkPreparedTracks()) return;
        startPositionApplied = true;
        if (!vkValidationToken.isEmpty()) {
            confirmVkPlayback();
            scheduleVkStartupWatchdog();
        }
        long duration = player.getDuration();
        if (!vkValidationToken.isEmpty())
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DURATION_MS="+duration+
                " seekable="+player.isCurrentMediaItemSeekable());
        long target = requestedStartPositionMs;
        if (target > 0L && (duration == C.TIME_UNSET || duration <= 0L || target < duration)) {
            player.seekTo(target);
            android.util.Log.i("RuFilmTV", "Native player seek applied: " + target + " ms");
        }
        player.play();
        if (okAudioHandoff || vkAudioHandoff) logOkAudioOutput("ready");
        scheduleVkQualityPreference();
    }

    private boolean vkPreflightTrackSelected(){
        if(player==null||vkPreflightTrack==null)return false;
        for(androidx.media3.common.Tracks.Group g:player.getCurrentTracks().getGroups()){
            if(g.getType()==C.TRACK_TYPE_VIDEO&&g.getMediaTrackGroup().equals(vkPreflightTrack.group)&&
                    vkPreflightTrack.trackIndex<g.length)
                return g.isTrackSelected(vkPreflightTrack.trackIndex);
        }
        return false;
    }

    private void showVkPreflightDialog(ArrayList<QualityOption> options){
        if(vkPreflightDialog!=null||!vkPreflightWaiting()||player==null||playerReleased)return;
        ArrayList<String> labels=new ArrayList<>();
        labels.add("Авто");
        for(QualityOption option:options){
            Format f=option.group.getFormat(option.trackIndex);
            String dimensions=f.width>0&&f.height>0?f.width+"×"+f.height:"Разрешение не указано";
            String codec=f.codecs!=null?f.codecs:(f.sampleMimeType!=null?f.sampleMimeType:"кодек не указан");
            labels.add(dimensions+" · "+codec+(f.bitrate>0?" · "+(f.bitrate/1000)+" кбит/с":""));
        }
        player.pause();
        android.util.Log.i("RuFilmTV-DIAG","GALLERY133_VK_PREFLIGHT_MENU supported="+options.size()+" previous="+vkPreflightPreviousChoice);
        AlertDialog dialog=new AlertDialog.Builder(this)
            .setTitle(vkPreflightPreviousChoice.isEmpty() ? "VK: качество перед воспроизведением" :
                "VK: источник изменился. Выберите качество снова")
            .setItems(labels.toArray(new String[0]),(d,which)->{
                if(player==null||playerReleased||isFinishing())return;
                vkPreflightPreviousChoice="";
                vkPreflightTrack=which==0?null:options.get(which-1);
                vkQualityPreference=which==0?VK_QUALITY_AUTO:Math.max(0,vkPreflightTrack.height);
                vkPreflightChosen=true;
                androidx.media3.common.TrackSelectionParameters.Builder builder=player.getTrackSelectionParameters().buildUpon()
                    .clearOverridesOfType(C.TRACK_TYPE_VIDEO).setTrackTypeDisabled(C.TRACK_TYPE_VIDEO,false);
                if(vkPreflightTrack!=null)builder.setOverrideForType(new TrackSelectionOverride(
                    vkPreflightTrack.group,Collections.singletonList(vkPreflightTrack.trackIndex)));
                player.setTrackSelectionParameters(builder.build());
                android.util.Log.i("RuFilmTV-DIAG","GALLERY133_VK_PREFLIGHT_SELECTED option="+which+
                    " height="+vkQualityPreference);
                assistantHandler.post(()->maybeStartPreparedPlayback());
                final QualityOption expected=vkPreflightTrack;
                if(expected!=null)assistantHandler.postDelayed(()->{
                    if(playerReleased||player==null||isFinishing()||startPositionApplied||
                            vkPreflightTrack!=expected||vkPreflightTrackSelected())return;
                    android.util.Log.w("RuFilmTV-DIAG","GALLERY132_VK_PREFLIGHT_SELECTION_FAILED");
                    showVkPlaybackFailure("VK: выбранная видеодорожка не активировалась");
                },10000L);
            })
            .setNegativeButton("К сериям",(d,which)->finish())
            .setOnCancelListener(d->finish()).create();
        vkPreflightDialog=dialog;
        remoteDialogVisible=true;
        dialog.setOnDismissListener(d->{
            vkPreflightDialog=null;remoteDialogVisible=false;
            if(vkPreflightChosen&&!playerReleased&&!isFinishing())assistantHandler.post(()->maybeStartPreparedPlayback());
            if(controlsVisible)scheduleAssistantHide();
        });
        dialog.show();
    }

    // Diagnostic only: inspect Media3-provided formats without logging URLs, headers or tokens.
    private void logPreparedMediaTracks(androidx.media3.common.Tracks tracks, String stage) {
        int video = 0, videoSupported = 0, videoSelected = 0;
        int audio = 0, audioSupported = 0, audioSelected = 0;
        for (androidx.media3.common.Tracks.Group group : tracks.getGroups()) {
            int type = group.getType();
            if (type != C.TRACK_TYPE_VIDEO && type != C.TRACK_TYPE_AUDIO) continue;
            for (int i = 0; i < group.length; i++) {
                Format format = group.getTrackFormat(i);
                boolean supported = group.isTrackSupported(i), selected = group.isTrackSelected(i);
                if (type == C.TRACK_TYPE_VIDEO) {
                    video++;
                    if (supported) videoSupported++;
                    if (selected) videoSelected++;
                } else {
                    audio++;
                    if (supported) audioSupported++;
                    if (selected) audioSelected++;
                }
                android.util.Log.i("RuFilmTV-DIAG", "GALLERY73_FORMAT stage="+stage+
                    " type="+(type == C.TRACK_TYPE_VIDEO ? "video" : "audio")+
                    " mime="+format.sampleMimeType+" codecs="+format.codecs+
                    " width="+format.width+" height="+format.height+" fps="+format.frameRate+
                    " supported="+supported+" selected="+selected);
            }
        }
        String status = video == 0 ? "no-video-track" : videoSupported == 0 ? "video-unsupported" :
            videoSelected == 0 ? "video-not-selected" : audio == 0 ? "no-audio-track" :
            audioSupported == 0 ? "audio-unsupported" : audioSelected == 0 ? "audio-not-selected" : "av-selected";
        android.util.Log.i("RuFilmTV-DIAG", "GALLERY73_TRACKS stage="+stage+" status="+status+
            " video="+video+" videoSupported="+videoSupported+" videoSelected="+videoSelected+
            " audio="+audio+" audioSupported="+audioSupported+" audioSelected="+audioSelected);
    }

    private void resetVkStartup() {
        vkStartupGeneration++;
        vkPlaybackConfirmed=false;
        vkFirstFrameRendered=false;
        vkActualVideoHeight=0;
        updateVkQualityStatus();
    }

    private void confirmVkPlayback() {
        if (vkValidationToken.isEmpty() || vkPlaybackConfirmed || vkFailureDialogShown ||
                player == null || playerReleased || !player.isPlaying() ||
                !vkFirstFrameRendered || !vkAudioAdvancing) return;
        vkPlaybackConfirmed=true;
        MainActivity.reportNativeVkButtonState(vkValidationToken,true);
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PLAYBACK_CONFIRMED video=true audio=true");
    }

    private void scheduleVkStartupWatchdog() {
        final int generation=++vkStartupGeneration;
        assistantHandler.postDelayed(() -> {
            if (generation!=vkStartupGeneration || vkPlaybackConfirmed || vkFailureDialogShown ||
                    playerReleased || player==null || isFinishing() || isDestroyed()) return;
            android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_STARTUP_INCOMPLETE frame="+vkFirstFrameRendered+
                " audio="+vkAudioAdvancing+" state="+player.getPlaybackState());
            if (player.getPlayWhenReady() && (!vkFirstFrameRendered||!vkAudioAdvancing))
                showVkPlaybackFailure("VK: не подтверждено воспроизведение видео и звука.");
        }, 20000L);
    }

    private void showVkPlaybackFailure(String detail) {
        if (vkFailureDialogShown || isFinishing() || isDestroyed()) return;
        vkFailureDialogShown=true;
        if(vkPreflightDialog!=null)vkPreflightDialog.dismiss();
        vkStartupGeneration++;
        MainActivity.reportNativeVkButtonState(vkValidationToken,false);
        if (player!=null && !playerReleased) { player.pause(); player.stop(); }
        android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_FAILURE_SHOWN frame="+vkFirstFrameRendered+" audio="+vkAudioAdvancing);
        if(MainActivity.requestGalleryVkOfficialFallback(vkValidationToken)){
            finish();return;
        }
        new AlertDialog.Builder(this)
            .setTitle("Не удалось воспроизвести VK")
            .setMessage(detail+"\n\nПоток не подтвердил корректное воспроизведение. Вернитесь к выбору серии.")
            .setPositiveButton("К сериям",(d,which)->finish())
            .setOnCancelListener(d->finish()).show();
    }

    // Media3 has prepared all children of the merged source at STATE_READY.
    // Validate actual extracted track types, never the URL or declared MIME.
    private boolean validateVkPreparedTracks() {
        if (player == null || playerReleased || vkTrackValidationFailed) return false;
        boolean audio = false, video = false;
        for (androidx.media3.common.Tracks.Group group : player.getCurrentTracks().getGroups()) {
            for (int i = 0; i < group.length; i++) {
                if (!group.isTrackSupported(i) || !group.isTrackSelected(i)) continue;
                if (group.getType() == C.TRACK_TYPE_AUDIO) audio = true;
                if (group.getType() == C.TRACK_TYPE_VIDEO) video = true;
            }
        }
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PREPARED_TRACK_VALIDATION audio="+audio+" video="+video);
        if (audio && video) return true;
        queueVkSourceRecovery("invalid-tracks", !audio);
        return false;
    }

    private void queueVkSourceRecovery(String reason, boolean preferAudio) {
        if (player == null || playerReleased || vkTrackValidationFailed) return;
        vkTrackValidationFailed = true;
        player.pause();
        assistantHandler.post(() -> {
            if (playerReleased || isFinishing() || player == null) return;
            if (tryVkAlternativePair(reason, preferAudio)) return;
            boolean retry = MainActivity.requestNativeVkTrackRetry(vkValidationToken);
            if (!retry) MainActivity.reportNativeVkButtonState(vkValidationToken, false);
            android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_SOURCE_RECOVERY reason="+reason+" reload="+retry);
            if (!retry && !vkValidationToken.isEmpty()) {
                showVkPlaybackFailure("VK: не найден совместимый поток видео и звука");
                return;
            }
            Toast.makeText(this,retry ? "VK: повторное подключение" :
                "VK: не найден совместимый поток видео и звука",Toast.LENGTH_LONG).show();
            releasePlayer();
            finish();
        });
    }

    // MergingMediaPeriod prefixes each merged TrackGroup id with its child index.
    // Inspect extracted formats, not URL type parameters; unknown groups remain unknown.
    private void rememberVk136PreparedChildren(){
        if(player==null||vkCurrentVideo==null||vkCurrentAudio==null||
                player.getPlaybackState()!=Player.STATE_READY)return;
        int[] roles={0,0},heights={0,0};
        boolean[] seen={false,false};
        for(androidx.media3.common.Tracks.Group g:player.getCurrentTracks().getGroups()){
            String id=g.getMediaTrackGroup().id;
            int child=id.startsWith("0:")?0:id.startsWith("1:")?1:-1;
            if(child<0)continue;
            seen[child]=true;
            for(int i=0;i<g.length;i++){
                if(!g.isTrackSupported(i))continue;
                if(g.getType()==C.TRACK_TYPE_VIDEO){
                    roles[child]|=1;
                    heights[child]=Math.max(heights[child],g.getTrackFormat(i).height);
                }else if(g.getType()==C.TRACK_TYPE_AUDIO)roles[child]|=2;
            }
        }
        String[] urls={vkCurrentVideo,vkCurrentAudio};
        for(int i=0;i<2;i++)if(seen[i]){
            vk136Roles.put(urls[i],roles[i]);
            vk136Heights.put(urls[i],heights[i]);
        }
        android.util.Log.i("RuFilmTV-DIAG","GALLERY136_VK_CHILD_FORMATS child0="+roles[0]+
            " height0="+heights[0]+" child1="+roles[1]+" height1="+heights[1]);
    }

    private java.util.ArrayList<String> vk136Candidates(){
        java.util.LinkedHashSet<String> all=new java.util.LinkedHashSet<>();
        // Both original candidate lists can contain either track type.
        all.addAll(vkAudioVariants);
        all.addAll(vkVideoVariants);
        if(vkCurrentVideo!=null)all.add(vkCurrentVideo);
        if(vkCurrentAudio!=null)all.add(vkCurrentAudio);
        java.util.ArrayList<String> out=new java.util.ArrayList<>();
        for(String u:all)if(u!=null&&u.startsWith("https://"))out.add(u);
        return out;
    }

    private boolean vk136HasRole(String u,int role){
        Integer mask=vk136Roles.get(u);
        return mask!=null&&(mask&role)!=0;
    }

    private boolean maybeCompareVk136Quality(ArrayList<QualityOption> options){
        if(vk136InventoryFinished||vkCurrentVideo==null||vkCurrentAudio==null||
            vkDataSourceFactory==null||options.isEmpty())return false;
        int height=Math.max(0,options.get(0).height);
        if(vk136BestVideo==null||height>vk136BestHeight){
            vk136BestVideo=vkCurrentVideo;
            vk136BestAudio=vkCurrentAudio;
            vk136BestHeight=height;
        }
        // Compare at most the existing two alternative attempts, only before playback.
        if(height<700&&vkAlternativeAttempts<2){
            String knownAudio=vk136HasRole(vkCurrentAudio,2)?vkCurrentAudio:
                vk136HasRole(vkCurrentVideo,2)?vkCurrentVideo:null;
            if(knownAudio!=null){
                java.util.ArrayList<String> candidates=vk136Candidates();
                for(String v:candidates){
                    if(v.equals(knownAudio)||vkTriedPairs.contains(v+"\n"+knownAudio))continue;
                    Integer role=vk136Roles.get(v);
                    Integer knownHeight=vk136Heights.get(v);
                    if(role!=null&&((role&1)==0||knownHeight==null||knownHeight<=vk136BestHeight))continue;
                    vk136QualityProbe=true;
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY136_VK_COMPARE_QUALITY bestHeight="+vk136BestHeight);
                    return applyVk136Pair(v,knownAudio,"quality-compare",true);
                }
            }
        }
        vk136QualityProbe=false;
        if(height<vk136BestHeight)return restoreVk136Best("lower-quality");
        vk136InventoryFinished=true;
        return false;
    }

    private boolean restoreVk136Best(String reason){
        if(vk136BestVideo==null||vk136BestAudio==null||playerReleased||player==null||
            isFinishing()||isDestroyed())return false;
        vk136QualityProbe=false;
        vk136InventoryFinished=true;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY136_VK_RESTORE_BEST height="+vk136BestHeight+" reason="+reason);
        return applyVk136Pair(vk136BestVideo,vk136BestAudio,"restore-validated",false);
    }

    private boolean tryVkAlternativePair(String reason, boolean preferAudio) {
        if (vkDataSourceFactory == null || vkCurrentVideo == null || vkCurrentAudio == null ||
                vkAlternativeAttempts >= 2) return false;
        rememberVk136PreparedChildren();
        String nextVideo = null, nextAudio = null;
        // Keep a child already proven to contain the needed complementary track.
        String keep=preferAudio?
            (vk136HasRole(vkCurrentVideo,1)?vkCurrentVideo:vk136HasRole(vkCurrentAudio,1)?vkCurrentAudio:null):
            (vk136HasRole(vkCurrentAudio,2)?vkCurrentAudio:vk136HasRole(vkCurrentVideo,2)?vkCurrentVideo:null);
        if(keep!=null){
            java.util.ArrayList<String> candidates=vk136Candidates();
            int role=preferAudio?2:1;
            // Known correct role first, then an untested already-supplied candidate.
            for(int pass=0;pass<2&&nextVideo==null;pass++){
                for(String u:candidates){
                    Integer mask=vk136Roles.get(u);
                    if(u.equals(keep)||(pass==0?(mask==null||(mask&role)==0):mask!=null))continue;
                    String v=preferAudio?keep:u,a=preferAudio?u:keep;
                    if(vkTriedPairs.contains(v+"\n"+a)||vkTriedPairs.contains(a+"\n"+v))continue;
                    nextVideo=v;nextAudio=a;break;
                }
            }
        }
        // Legacy bounded fallback when the Media3 child identifiers are unavailable.
        if(nextVideo==null&&keep==null){
            for(int pass=0;pass<2&&nextVideo==null;pass++){
                boolean audioFirst=pass==0?preferAudio:!preferAudio;
                ArrayList<String> candidates=audioFirst?vkAudioVariants:vkVideoVariants;
                for(String alternative:candidates){
                    if(alternative==null||!alternative.startsWith("https://"))continue;
                    String v=audioFirst?vkCurrentVideo:alternative,a=audioFirst?alternative:vkCurrentAudio;
                    if(v.equals(a)||vkTriedPairs.contains(v+"\n"+a))continue;
                    nextVideo=v;nextAudio=a;break;
                }
            }
        }
        if(nextVideo==null)return false;
        return applyVk136Pair(nextVideo,nextAudio,reason,true);
    }

    private boolean applyVk136Pair(String nextVideo,String nextAudio,String reason,boolean countAttempt){
        if(player==null||playerReleased||vkDataSourceFactory==null||nextVideo==null||nextAudio==null)return false;
        if(countAttempt)vkAlternativeAttempts++;
        vkTriedPairs.add(nextVideo+"\n"+nextAudio);
        vkCurrentVideo = nextVideo; vkCurrentAudio = nextAudio;
        if(vkPreflightChosen){
            vkPreflightPreviousChoice=vkPreflightTrack==null?"auto":Integer.toString(vkPreflightTrack.height);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY133_VK_RESELECT_REQUIRED previous="+vkPreflightPreviousChoice);
        }
        vkPreflightTrack=null;
        vkPreflightChosen=false; // a replacement source must be validated before the new menu
        if(vkPreflightDialog!=null)vkPreflightDialog.dismiss();
        currentMediaUrl = nextVideo;
        long resumeAt = startPositionApplied ? player.getCurrentPosition() : requestedStartPositionMs;
        player.stop();
        player.setPlayWhenReady(false);
        player.setTrackSelectionParameters(player.getTrackSelectionParameters().buildUpon()
            .clearOverridesOfType(C.TRACK_TYPE_VIDEO).clearOverridesOfType(C.TRACK_TYPE_AUDIO)
            .setTrackTypeDisabled(C.TRACK_TYPE_VIDEO,false).setTrackTypeDisabled(C.TRACK_TYPE_AUDIO,false).build());
        String v = createPlaybackUrl(nextVideo,currentHeaders,true);
        String a = createPlaybackUrl(nextAudio,currentHeaders,true);
        ProgressiveMediaSource.Factory pf = new ProgressiveMediaSource.Factory(vkDataSourceFactory);
        // VK signed tracks may be WebM/AV1+Opus; sniff their actual container.
        MediaItem video = new MediaItem.Builder().setUri(Uri.parse(v)).build();
        MediaItem audio = new MediaItem.Builder().setUri(Uri.parse(a)).build();
        startPositionApplied = false;
        requestedStartPositionMs = Math.max(0L,resumeAt);
        vkAudioAdvancing = false;
        vkAudioRecoveryAttempted = false;
        resetVkStartup();
        player.setMediaSource(new MergingMediaSource(pf.createMediaSource(video),pf.createMediaSource(audio)));
        vkTrackValidationFailed = false;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_VARIANT_RETRY attempt="+vkAlternativeAttempts+" reason="+reason);
        player.prepare();
        return true;
    }

    // Restart only the audio renderer if the new VK player is progressing
    // but has not started audio output. Never reset video or increase volume.
    private void scheduleVkAudioCheck() {
        if (player == null || playerReleased || vkAudioRecoveryAttempted || vkAudioRecoveryScheduled) return;
        vkAudioRecoveryScheduled = true;
        assistantHandler.postDelayed(() -> {
            vkAudioRecoveryScheduled = false;
            if (player == null || playerReleased || !vkAudioHandoff || vkAudioRecoveryAttempted ||
                    !player.isPlaying() || vkAudioAdvancing || player.getVolume() <= 0f) return;
            boolean supported = false, selected = false;
            for (androidx.media3.common.Tracks.Group group : player.getCurrentTracks().getGroups()) {
                if (group.getType() != C.TRACK_TYPE_AUDIO) continue;
                for (int i=0; i<group.length; i++) {
                    supported |= group.isTrackSupported(i);
                    selected |= group.isTrackSelected(i);
                }
            }
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_AUDIO_CHECK supported="+supported+
                " selected="+selected+" advancing="+vkAudioAdvancing+" position="+player.getCurrentPosition()+
                " session="+player.getAudioSessionId());
            if (!supported) return;
            vkAudioRecoveryAttempted = true;
            final ExoPlayer current = player;
            if (selected) {
                current.setTrackSelectionParameters(current.getTrackSelectionParameters().buildUpon()
                    .setTrackTypeDisabled(C.TRACK_TYPE_AUDIO,true).build());
            }
            assistantHandler.postDelayed(() -> {
                if (playerReleased || player != current) return;
                current.setTrackSelectionParameters(current.getTrackSelectionParameters().buildUpon()
                    .clearOverridesOfType(C.TRACK_TYPE_AUDIO)
                    .setTrackTypeDisabled(C.TRACK_TYPE_AUDIO,false).build());
                android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_AUDIO_RENDERER_RESELECTED");
                logOkAudioOutput("audio-reselected");
            }, selected ? 300L : 0L);
        }, 7000L);
    }

    // Alloha was working in beta.30 with Media3 reading its original URL and
    // the WebView-captured Referer/Origin/Cookie headers. Keep that direct path
    // for Alloha; OK.ru and VK continue through the beta.59 authenticated proxy.
    private boolean isAllohaPlayback(String sourceUrl, Map<String, String> headers) {
        String referer = currentReferer == null ? "" : currentReferer;
        String origin = "";
        if (headers != null) {
            for (Map.Entry<String, String> entry : headers.entrySet()) {
                if (entry.getKey() == null) continue;
                if ("referer".equalsIgnoreCase(entry.getKey()) && entry.getValue() != null)
                    referer = entry.getValue();
                else if ("origin".equalsIgnoreCase(entry.getKey()) && entry.getValue() != null)
                    origin = entry.getValue();
            }
        }
        String context = (referer + " " + origin + " " + (sourceUrl == null ? "" : sourceUrl))
            .toLowerCase(Locale.ROOT);
        return context.contains("alloha") || context.contains("stravers");
    }

    private void logOkAudioOutput(String stage) {
        android.media.AudioManager am = (android.media.AudioManager)getSystemService(AUDIO_SERVICE);
        if (am == null || player == null) return;
        int stream = android.media.AudioManager.STREAM_MUSIC;
        android.util.Log.i("RuFilmTV-DIAG", "Media3 audio output stage=" + stage +
            " musicVolume=" + am.getStreamVolume(stream) + "/" + am.getStreamMaxVolume(stream) +
            " systemMuted=" + am.isStreamMute(stream) +
            " playerVolume=" + player.getVolume() +
            " suppression=" + player.getPlaybackSuppressionReason());
    }

    private static String diagnosticUrl(String value) {
        try {
            Uri u = Uri.parse(value);
            String host = u.getHost() == null ? "unknown" : u.getHost();
            // Never log signed paths, access parameters or full media URLs.
            String path = u.getPath() == null ? "" : u.getPath().toLowerCase(java.util.Locale.ROOT);
            String format = path.endsWith(".mpd") ? "DASH" : path.endsWith(".m3u8") ? "HLS" :
                path.endsWith(".mp4") ? "MP4" : "other";
            return host + " format=" + format;
        } catch (Exception ignored) { return "unparseable"; }
    }

    private static String safeResponseHeaders(Map<String, java.util.List<String>> headers) {
        if (headers == null) return "none";
        StringBuilder out = new StringBuilder();
        for (String key : new String[]{"Content-Type", "Content-Length", "Accept-Ranges", "Server"}) {
            for (Map.Entry<String, java.util.List<String>> entry : headers.entrySet()) {
                if (entry.getKey() != null && key.equalsIgnoreCase(entry.getKey())) {
                    if (out.length() > 0) out.append(",");
                    out.append(key).append("=").append(entry.getValue());
                }
            }
        }
        return out.length() == 0 ? "no-safe-headers" : out.toString();
    }

    private static String headerHost(Map<String, String> headers, String name) {
        if (headers == null) return "none";
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            if (entry.getKey() != null && name.equalsIgnoreCase(entry.getKey()) && entry.getValue() != null) {
                try { return Uri.parse(entry.getValue()).getHost(); } catch (Exception ignored) { return "invalid"; }
            }
        }
        return "none";
    }

    // Route OK.ru/VK through the beta.59 authenticated loopback bridge.
    // Alloha stays direct, exactly as in the beta.30 working implementation.
    // The authenticated bridge reconstructs signed VK type=0 audio windows and
    // OK.ru separate audio/video chunks. Alloha stays direct.
    private String createPlaybackUrl(String sourceUrl, Map<String, String> headers, boolean useSignedProxy) {
        android.util.Log.i("RuFilmTV-DIAG", "Media3 route=" + (useSignedProxy ? "SIGNED_CDN_LOCAL_PROXY" : "DIRECT_BETA30") +
            " source=" + diagnosticUrl(sourceUrl) +
            " refererHost=" + headerHost(headers, "Referer") +
            " originHost=" + headerHost(headers, "Origin"));
        if (!useSignedProxy) return sourceUrl;
        try {
            String proxyUrl = LocalStreamProxy.start(sourceUrl, headers);
            android.util.Log.i("RuFilmTV-DIAG", "Signed CDN LocalStreamProxy started for " + diagnosticUrl(sourceUrl));
            return proxyUrl;
        } catch (Exception e) {
            android.util.Log.e("RuFilmTV-DIAG", "Signed CDN LocalStreamProxy startup failed type=" + e.getClass().getName());
            return sourceUrl;
        }
    }

    private void syncEpisodeStreamAfterSelection() {
        syncHandler.postDelayed(() -> trySyncEpisodeStream(0), 700L);
    }

    private void trySyncEpisodeStream(int attempt) {
        if (player == null) return;
        try {
            org.json.JSONObject snapshot = new org.json.JSONObject(MainActivity.getCapturedMediaSnapshot());
            long capturedAt = snapshot.optLong("capturedAt", 0L);
            String updated = snapshot.optString("url", "");
            if (capturedAt <= captureBaselineForSelection || updated.isEmpty()) {
                if (attempt < 14) syncHandler.postDelayed(() -> trySyncEpisodeStream(attempt + 1), 500L);
                return;
            }
            if (updated.equals(currentMediaUrl)) return;
            HashMap<String, String> headers = new HashMap<>();
            org.json.JSONObject jsonHeaders = snapshot.optJSONObject("headers");
            if (jsonHeaders != null) {
                java.util.Iterator<String> keys = jsonHeaders.keys();
                while (keys.hasNext()) {
                    String key = keys.next();
                    headers.put(key, jsonHeaders.optString(key, ""));
                }
            }
            String referer = snapshot.optString("referer", currentReferer == null ? "" : currentReferer);
            String ua = snapshot.optString("userAgent", currentUserAgent == null ? "" : currentUserAgent);
            switchCapturedStream(updated, referer, ua, headers);
        } catch (Exception e) {
            android.util.Log.w("RuFilmTV", "Could not refresh stream after episode selection", e);
        }
    }

    private void switchCapturedStream(String url, String referer, String userAgent, HashMap<String, String> headers) {
        if (player == null || url == null || url.isEmpty()) return;
        if (referer != null && !referer.isEmpty()) headers.put("Referer", referer);
        if (userAgent != null && !userAgent.isEmpty()) headers.put("User-Agent", userAgent);
        try {
            String cookie = CookieManager.getInstance().getCookie(url);
            if (cookie != null && !cookie.isEmpty()) headers.put("Cookie", cookie);
        } catch (Exception ignored) { }
        String ua = (userAgent == null || userAgent.isEmpty())
            ? android.webkit.WebSettings.getDefaultUserAgent(this) : userAgent;
        headers.put("User-Agent", ua);
        DefaultHttpDataSource.Factory httpFactory = new DefaultHttpDataSource.Factory()
            .setUserAgent(ua)
            .setAllowCrossProtocolRedirects(true)
            .setConnectTimeoutMs(20000)
            .setReadTimeoutMs(45000)
            .setDefaultRequestProperties(headers);
        DefaultMediaSourceFactory factory = new DefaultMediaSourceFactory(new DefaultDataSource.Factory(this, httpFactory));
        String playbackUrl = createPlaybackUrl(url, headers, false);
        MediaItem.Builder item = new MediaItem.Builder().setUri(Uri.parse(playbackUrl));
        String lower = url.toLowerCase(Locale.ROOT);
        if (lower.contains(".m3u8")) item.setMimeType(MimeTypes.APPLICATION_M3U8);
        else if (lower.contains(".mpd")) item.setMimeType(MimeTypes.APPLICATION_MPD);
        player.setMediaSource(factory.createMediaSource(item.build()));
        currentMediaUrl = url;
        currentReferer = referer;
        currentUserAgent = ua;
        currentHeaders = new HashMap<>(headers);
        player.prepare();
        player.play();
    }
    private boolean hasVideoTracks() {
        if (trackSelector == null || trackSelector.getCurrentMappedTrackInfo() == null) return false;
        MappingTrackSelector.MappedTrackInfo info = trackSelector.getCurrentMappedTrackInfo();
        for (int r = 0; r < info.getRendererCount(); r++)
            if (info.getRendererType(r) == C.TRACK_TYPE_VIDEO && info.getTrackGroups(r).length > 0) return true;
        return false;
    }

    private ArrayList<QualityOption> supportedVkQualityOptions(androidx.media3.common.Tracks tracks) {
        ArrayList<QualityOption> options = new ArrayList<>();
        for (androidx.media3.common.Tracks.Group group : tracks.getGroups()) {
            if (group.getType() != C.TRACK_TYPE_VIDEO) continue;
            TrackGroup mediaGroup = group.getMediaTrackGroup();
            for (int i=0; i<mediaGroup.length; i++) {
                Format format = mediaGroup.getFormat(i);
                if (format.height > 0 && group.isTrackSupported(i))
                    options.add(new QualityOption(mediaGroup, i, format.height));
            }
        }
        Collections.sort(options, (a,b) -> {
            int height = Integer.compare(b.height,a.height);
            if (height != 0) return height;
            Format fa = a.group.getFormat(a.trackIndex), fb = b.group.getFormat(b.trackIndex);
            int width = Integer.compare(fb.width,fa.width);
            return width != 0 ? width : Integer.compare(fb.bitrate,fa.bitrate);
        });
        return options;
    }

    private int actualVkHeight() {
        if(!vkFirstFrameRendered||player==null||playerReleased)return 0;
        androidx.media3.common.VideoSize size=player.getVideoSize();
        return size.height>0 ? size.height : vkActualVideoHeight;
    }
    private void updateVkQualityStatus() {
        if (vkQualityStatus == null) return;
        int height=actualVkHeight();
        // The stored preference is not proof of the displayed resolution.
        // Always put the decoder's actual height first.
        vkQualityStatus.setText("Качество: "+(height>0?height+"p":"—")+" ▾");
    }

    private void logVkQualityInventory(androidx.media3.common.Tracks tracks) {
        StringBuilder info = new StringBuilder();
        int supported = 0;
        for (androidx.media3.common.Tracks.Group group : tracks.getGroups()) {
            if (group.getType() != C.TRACK_TYPE_VIDEO) continue;
            for (int i=0; i<group.length; i++) {
                Format format = group.getTrackFormat(i);
                if (group.isTrackSupported(i)) supported++;
                if (info.length() > 0) info.append(';');
                info.append(format.width).append('x').append(format.height)
                    .append(" bitrate=").append(format.bitrate)
                    .append(" supported=").append(group.isTrackSupported(i))
                    .append(" selected=").append(group.isTrackSelected(i));
            }
        }
        String signature = "supported="+supported+" tracks="+info;
        if (!signature.equals(vkQualityInventory)) {
            vkQualityInventory = signature;
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_QUALITY_INVENTORY "+signature);
        }
    }

    // Change video preferences only after the normal preparation and validation
    // callbacks have completed. Coalesce callbacks on the application looper.
    // This operates on the current Media3 tracks only, not on media acquisition.
    private void scheduleVkQualityPreference() {
        if (player == null || playerReleased || !vkAudioHandoff || vkQualityUpdatePosted || vkPreflightWaiting() || vkPreflightTrack!=null) return;
        final ExoPlayer currentPlayer = player;
        vkQualityUpdatePosted = true;
        assistantHandler.post(() -> {
            vkQualityUpdatePosted = false;
            if (playerReleased || player != currentPlayer || isFinishing()) return;
            String state = vkTrackValidationFailed ? "validation-failed" :
                !startPositionApplied ? "preparing" :
                currentPlayer.getPlaybackState() != Player.STATE_READY ? "not-ready" :
                !vkFirstFrameRendered ? "awaiting-first-frame" : "ready";
            if (!state.equals(vkQualityWaitState)) {
                vkQualityWaitState = state;
                android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_QUALITY_STAGE "+state);
            }
            if (!"ready".equals(state)) return;
            applyVkQualityPreference(currentPlayer.getCurrentTracks());
            updateVkQualityStatus();
        });
    }

    private void applyVkQualityPreference(androidx.media3.common.Tracks tracks) {
        if (player == null || playerReleased || !vkAudioHandoff) return;
        ArrayList<QualityOption> options = supportedVkQualityOptions(tracks);
        if (options.isEmpty()) return;
        QualityOption choice = null;
        if (vkQualityPreference == VK_QUALITY_MAX) choice = options.get(0);
        else if (vkQualityPreference > 0) {
            for (QualityOption option : options) {
                if (option.height == vkQualityPreference) { choice = option; break; }
            }
        }
        // Auto and unavailable saved resolutions use ordinary adaptive selection.
        // Never add tracks, alter sources, or access anything outside the current item.
        androidx.media3.common.TrackSelectionParameters current = player.getTrackSelectionParameters();
        androidx.media3.common.TrackSelectionParameters.Builder builder = current.buildUpon()
            .clearOverridesOfType(C.TRACK_TYPE_VIDEO)
            .setTrackTypeDisabled(C.TRACK_TYPE_VIDEO,false);
        if (choice != null && options.size() > 1) {
            builder.setOverrideForType(new TrackSelectionOverride(choice.group,
                Collections.singletonList(choice.trackIndex)));
        }
        androidx.media3.common.TrackSelectionParameters next = builder.build();
        if (!next.equals(current)) {
            player.setTrackSelectionParameters(next);
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_QUALITY_MODE preferred="+vkQualityPreference+
                " chosen="+(choice == null ? "auto" : choice.height+"p")+
                " supported="+options.size());
        }
    }

    private void showVkQualityDialog() {
        if (player == null || playerReleased) return;
        if(vkPreflightWaiting()){maybeStartPreparedPlayback();return;}
        ArrayList<QualityOption> options = supportedVkQualityOptions(player.getCurrentTracks());
        if (options.isEmpty()) {
            Toast.makeText(this,"Список качества ещё загружается",Toast.LENGTH_SHORT).show();
            return;
        }
        ArrayList<Integer> values = new ArrayList<>();
        ArrayList<String> labels = new ArrayList<>();
        values.add(VK_QUALITY_MAX);
        final int renderedHeight=actualVkHeight();
        final boolean singleTrack=options.size()==1;
        final boolean inconsistent=singleTrack&&renderedHeight>0&&options.get(0).height!=renderedHeight;
        labels.add("Максимальное ("+(inconsistent?renderedHeight+"p сейчас":options.get(0).label())+")");
        values.add(VK_QUALITY_AUTO);
        labels.add("Авто");
        HashSet<Integer> seen = new HashSet<>();
        for (QualityOption option : options) {
            if (seen.add(option.height)&&!inconsistent) { values.add(option.height); labels.add(option.label()); }
        }
        int checked = values.indexOf(vkQualityPreference);
        String actual = renderedHeight > 0 ? renderedHeight+"p" : "определяется";
        String title = "Качество видео · сейчас "+actual;
        if (inconsistent) title += "\nОдна дорожка; метаданные не совпадают с декодером";
        else if (seen.size() == 1) title += "\nИсточник Media3: одно разрешение";
        else if (vkQualityPreference == VK_QUALITY_MAX && options.get(0).height > renderedHeight && renderedHeight > 0)
            title += "\nМаксимальное доступное: "+options.get(0).label();
        if (checked < 0) {title += "\nСохранённое качество недоступно; Авто";checked=1;}
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_QUALITY_MENU actual="+renderedHeight+
            " supported="+options.size()+" singleMismatch="+inconsistent);
        AlertDialog dialog = new AlertDialog.Builder(this)
            .setTitle(title)
            .setSingleChoiceItems(labels.toArray(new String[0]), checked, (d,which) -> {
                vkPreflightTrack=null;
                vkQualityPreference = values.get(which);
                getSharedPreferences("rf_video_quality", MODE_PRIVATE).edit()
                    .putInt("vk_height",vkQualityPreference).apply();
                scheduleVkQualityPreference();
                updateVkQualityStatus();
                d.dismiss();
            }).setNegativeButton("Закрыть",null).create();
        remoteDialogVisible = true;
        dialog.setOnDismissListener(d -> {
            remoteDialogVisible = false;
            if (controlsVisible) scheduleAssistantHide();
        });
        dialog.show();
    }

    private void showQualityDialog() {
        if (vkAudioHandoff) { showVkQualityDialog(); return; }
        if (trackSelector == null || trackSelector.getCurrentMappedTrackInfo() == null) {
            Toast.makeText(this, "Список качества ещё загружается", Toast.LENGTH_SHORT).show();
            return;
        }
        ArrayList<QualityOption> options = new ArrayList<>();
        HashSet<String> seen = new HashSet<>();
        MappingTrackSelector.MappedTrackInfo info = trackSelector.getCurrentMappedTrackInfo();
        for (int r = 0; r < info.getRendererCount(); r++) {
            if (info.getRendererType(r) != C.TRACK_TYPE_VIDEO) continue;
            androidx.media3.exoplayer.source.TrackGroupArray groups = info.getTrackGroups(r);
            for (int g = 0; g < groups.length; g++) {
                TrackGroup group = groups.get(g);
                for (int i = 0; i < group.length; i++) {
                    Format f = group.getFormat(i);
                    if (f.height <= 0) continue;
                    String key = f.height + "";
                    if (seen.add(key)) options.add(new QualityOption(group, i, f.height));
                }
            }
        }
        Collections.sort(options, (a,b) -> Integer.compare(b.height, a.height));
        ArrayList<String> labels = new ArrayList<>();
        labels.add("Авто");
        for (QualityOption option : options) labels.add(option.label());
        AlertDialog qualityDialog = new AlertDialog.Builder(this)
            .setTitle("Качество видео")
            .setSingleChoiceItems(labels.toArray(new String[0]), 0, (dialog, which) -> {
                if (which == 0) {
                    trackSelector.setParameters(trackSelector.buildUponParameters()
                        .clearOverridesOfType(C.TRACK_TYPE_VIDEO)
                        .setTrackTypeDisabled(C.TRACK_TYPE_VIDEO, false).build());
                    qualityButton.setText("Качество: Авто ▾");
                } else {
                    QualityOption option = options.get(which - 1);
                    trackSelector.setParameters(trackSelector.buildUponParameters()
                        .setTrackTypeDisabled(C.TRACK_TYPE_VIDEO, false)
                        .setOverrideForType(new TrackSelectionOverride(option.group,
                            Collections.singletonList(option.trackIndex))).build());
                    qualityButton.setText("Качество: " + option.label() + " ▾");
                }
                dialog.dismiss();
            })
            .setNegativeButton("Закрыть", null)
            .create();
        remoteDialogVisible = true;
        qualityDialog.setOnDismissListener(d -> {
            remoteDialogVisible = false;
            if (controlsVisible) scheduleAssistantHide();
        });
        qualityDialog.show();
    }


    private void updateVolumeButton() {
        if (volumeButton == null || player == null) return;
        volumeButton.setText(player.getVolume() <= 0.001f ? "🔇" : (player.getVolume() < 0.5f ? "🔉" : "🔊"));
        volumeButton.setContentDescription(player.getVolume() <= 0.001f
            ? "Включить звук" : "Отключить звук");
    }

    private void updateVolumeControls() {
        if (volumeSeekBar != null && player != null) {
            int progress = Math.round(player.getVolume() * 100f);
            if (volumeSeekBar.getProgress() != progress) volumeSeekBar.setProgress(progress);
        }
        updateVolumeButton();
    }

    private android.widget.TextView controlText(String value, int size) {
        android.widget.TextView t = new android.widget.TextView(this);
        t.setText(value);
        t.setTextColor(android.graphics.Color.WHITE);
        t.setTextSize(size);
        t.setGravity(Gravity.CENTER);
        t.setFocusable(true);
        t.setClickable(true);
        t.setBackground(focusableControlBackground());
        return t;
    }

    private android.graphics.drawable.StateListDrawable focusableControlBackground() {
        android.graphics.drawable.StateListDrawable states = new android.graphics.drawable.StateListDrawable();
        android.graphics.drawable.GradientDrawable focused = new android.graphics.drawable.GradientDrawable();
        focused.setColor(0xCC6D4AFF);
        focused.setCornerRadius(dp(8));
        android.graphics.drawable.GradientDrawable normal = new android.graphics.drawable.GradientDrawable();
        normal.setColor(0x22000000);
        normal.setCornerRadius(dp(8));
        states.addState(new int[]{android.R.attr.state_focused}, focused);
        states.addState(new int[]{}, normal);
        return states;
    }
    private String formatTime(long ms) {
        long total = Math.max(0L, ms / 1000L);
        long h = total / 3600L, m = (total % 3600L) / 60L, sec = total % 60L;
        return h > 0 ? String.format(Locale.ROOT, "%d:%02d:%02d", h, m, sec)
            : String.format(Locale.ROOT, "%d:%02d", m, sec);
    }
    private void showAssistantMenu() {
        String[] items = {"Качество видео", "Скрыть панель"};
        AlertDialog menuDialog = new AlertDialog.Builder(this).setItems(items, (d, which) -> {
            if (which == 0) {
                d.dismiss();
                showQualityDialog();
            } else hideAssistantControls();
        }).create();
        remoteDialogVisible = true;
        menuDialog.setOnDismissListener(dialog -> {
            remoteDialogVisible = false;
            if (controlsVisible) scheduleAssistantHide();
        });
        menuDialog.show();
        showAssistantControls();
    }
    private void showAssistantControls() {
        if (assistantControls == null) return;
        controlsVisible = true;
        assistantControls.setVisibility(View.VISIBLE);
        if (assistantTopBar != null) assistantTopBar.setVisibility(View.VISIBLE);
        scheduleAssistantHide();
    }
    private void hideAssistantControls() {
        if (assistantControls == null) return;
        controlsVisible = false;
        assistantControls.setVisibility(View.GONE);
        if (assistantTopBar != null) assistantTopBar.setVisibility(View.GONE);
    }
    private void scheduleAssistantHide() {
        assistantHandler.removeCallbacks(hideAssistantRunnable);
        assistantHandler.postDelayed(hideAssistantRunnable, 5000L);
    }
    private final Runnable hideAssistantRunnable = () -> {
        if (player == null || playerReleased || !controlsVisible) return;
        // A stationary DPAD focus is not user activity. Keep dialogs and
        // active drag gestures usable, but otherwise hide after five seconds.
        if (remoteDialogVisible || (timelineSeek != null && timelineSeek.isPressed()) ||
                (volumeSeekBar != null && volumeSeekBar.isPressed())) {
            scheduleAssistantHide();
            return;
        }
        hideAssistantControls();
    };

    private void remoteSeekBy(long deltaMs) {
        if (player == null) return;
        long position = Math.max(0L, player.getCurrentPosition() + deltaMs);
        long duration = player.getDuration();
        if (duration > 0L && duration != C.TIME_UNSET) position = Math.min(duration, position);
        player.seekTo(position);
    }

    private void remoteChangeVolume(float delta) {
        if (player == null) return;
        float current = player.getVolume();
        if (current <= 0.001f && delta > 0f) current = volumeBeforeMute > 0f ? volumeBeforeMute : 0.05f;
        float next = Math.max(0f, Math.min(1f, current + delta));
        player.setVolume(next);
        if (next > 0f) volumeBeforeMute = next;
        updateVolumeControls();
    }

    private void remoteTogglePlayback() {
        if (player == null || (vkAudioHandoff&&!startPositionApplied)) return;
        if (player.isPlaying()) player.pause(); else player.play();
        showAssistantControls();
    }

    // TV remote: D-pad navigates the visible controls. Left/right adjust a
    // focused SeekBar (timeline or volume); otherwise they move focus.
    // Dedicated media keys remain direct playback shortcuts.
    private boolean isControlFocus(View focused) {
        if (focused == null) return false;
        return (assistantControls != null && (focused == assistantControls || isDescendantOf(focused, assistantControls))) ||
               (assistantTopBar != null && (focused == assistantTopBar || isDescendantOf(focused, assistantTopBar)));
    }

    private boolean isDescendantOf(View child, View parent) {
        android.view.ViewParent p = child.getParent();
        while (p instanceof View) {
            if (p == parent) return true;
            p = p.getParent();
        }
        return false;
    }

    private void revealControlsForRemote() {
        if (!controlsVisible) {
            showAssistantControls();
            if (playPauseButton != null) playPauseButton.requestFocus();
        } else if (!isControlFocus(getCurrentFocus())) {
            if (playPauseButton != null) playPauseButton.requestFocus();
        }
    }

    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if (event == null || player == null || remoteDialogVisible)
            return super.dispatchKeyEvent(event);
        int key = event.getKeyCode();
        if (event.getAction() == KeyEvent.ACTION_DOWN && controlsVisible) scheduleAssistantHide();
        // Remote timeline keys seek directly; touch dragging keeps its existing listener.
        if (controlsVisible && timelineSeek != null && timelineSeek.hasFocus() &&
                (key == KeyEvent.KEYCODE_DPAD_LEFT || key == KeyEvent.KEYCODE_DPAD_RIGHT)) {
            if (event.getAction() == KeyEvent.ACTION_DOWN) {
                long duration = player.getDuration();
                if (duration > 0L && duration != C.TIME_UNSET && player.isCurrentMediaItemSeekable()) {
                    remoteSeekBy(key == KeyEvent.KEYCODE_DPAD_LEFT ? -10000L : 10000L);
                    long position = player.getCurrentPosition();
                    timelineSeek.setProgress((int)Math.min(1000L, position * 1000L / duration));
                    currentTimeText.setText(formatTime(position));
                }
                showAssistantControls();
            }
            return true;
        }
        if (event.getAction() != KeyEvent.ACTION_DOWN) return super.dispatchKeyEvent(event);
        switch (key) {
            case KeyEvent.KEYCODE_MEDIA_REWIND:
                remoteSeekBy(-10000L); showAssistantControls(); return true;
            case KeyEvent.KEYCODE_MEDIA_FAST_FORWARD:
                remoteSeekBy(10000L); showAssistantControls(); return true;
            case KeyEvent.KEYCODE_MEDIA_PLAY:
                if(!vkAudioHandoff||startPositionApplied)player.play(); showAssistantControls(); return true;
            case KeyEvent.KEYCODE_MEDIA_PAUSE:
                player.pause(); showAssistantControls(); return true;
            case KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE:
                if (event.getRepeatCount() == 0) remoteTogglePlayback();
                return true;
            case KeyEvent.KEYCODE_VOLUME_UP:
                return super.dispatchKeyEvent(event);
            case KeyEvent.KEYCODE_VOLUME_DOWN:
                return super.dispatchKeyEvent(event);
            case KeyEvent.KEYCODE_MENU:
                showQualityDialog(); showAssistantControls(); return true;
            case KeyEvent.KEYCODE_DPAD_LEFT:
            case KeyEvent.KEYCODE_DPAD_RIGHT:
            case KeyEvent.KEYCODE_DPAD_UP:
            case KeyEvent.KEYCODE_DPAD_DOWN:
                revealControlsForRemote();
                // Let Android's focus engine navigate controls. SeekBars receive
                // left/right themselves and change their value in focused state.
                return super.dispatchKeyEvent(event);
            case KeyEvent.KEYCODE_DPAD_CENTER:
            case KeyEvent.KEYCODE_ENTER:
            case KeyEvent.KEYCODE_NUMPAD_ENTER:
                if (event.getRepeatCount() != 0) return true;
                if (!controlsVisible || !isControlFocus(getCurrentFocus())) {
                    revealControlsForRemote();
                    if (playPauseButton != null) playPauseButton.performClick();
                    return true;
                }
                // A focused button performs its click; a focused SeekBar is activated normally.
                return super.dispatchKeyEvent(event);
            default:
                return super.dispatchKeyEvent(event);
        }
    }

    @Override public void onUserInteraction() {
        super.onUserInteraction();
        if (assistantControls != null && player != null) showAssistantControls();
    }

    @Override public boolean dispatchGenericMotionEvent(android.view.MotionEvent event) {
        if (event != null && (event.getAction() == android.view.MotionEvent.ACTION_HOVER_ENTER ||
                event.getAction() == android.view.MotionEvent.ACTION_HOVER_MOVE ||
                event.getAction() == android.view.MotionEvent.ACTION_SCROLL)) {
            if (assistantControls != null && player != null) showAssistantControls();
        }
        return super.dispatchGenericMotionEvent(event);
    }
    private int dp(int value) { return (int)(value * getResources().getDisplayMetrics().density + 0.5f); }

    @Override protected void onStop() { super.onStop(); releasePlayer(); }
    @Override protected void onDestroy() { releasePlayer(); super.onDestroy(); }
    private void reportRenConnectedIfReady() {
        if (!renPublicMp4 || renConnectedReported || !renFirstFrame ||
                player == null || !player.isPlaying()) return;
        renConnectedReported=true;
        MainActivity.reportNativeRenButtonState(renSelectionToken,true);
    }

    private void releasePlayer() {
        if (playerReleased) return;
        playerReleased = true;
        if(vkPreflightDialog!=null){vkPreflightDialog.dismiss();vkPreflightDialog=null;}
        if (renPublicMp4 && !renConnectedReported)
            MainActivity.reportNativeRenButtonState(renSelectionToken,false);
        if (diagnosticSession != null) { diagnosticSession.close(); diagnosticSession = null; }
        syncHandler.removeCallbacksAndMessages(null);
        assistantHandler.removeCallbacksAndMessages(null);
        if (player != null) {
            long position = player.getCurrentPosition();
            if (playerView != null) playerView.setPlayer(null);
            player.release(); player = null;
            if (!renPublicMp4 && !firstChannelPublic && !rutubePublic) {
                LocalStreamProxy.invalidateSession();
                MainActivity.syncOriginalPlayback(position, false);
            }
            if (vkAudioHandoff) android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PLAYER_RELEASED_ONCE");
        }
    }
    @Override public void onBackPressed() { releasePlayer(); super.onBackPressed(); }
}
