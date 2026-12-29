#!/usr/bin/env python3
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Native detail patch anchor missing: " + label)
    s = s.replace(old, new, 1)

once('    private FrameLayout nativeCatalogLayer;\n',
     '    private String nativeAllohaApiRequestKey = "";\n    private String nativeAllohaFrameUrl = "";\n    private String nativeAllohaToken = "";\n    private String nativeAllohaRefToken = "";\n    private String nativeAllohaLoadId = "";\n    private FrameLayout nativeCatalogLayer;\n    private FrameLayout nativeFilmDetailLayer;\n    private Button nativeEpisodeActionButton;\n    private View nativeEpisodeOptionsView;\n    private String selectedNativeEpisodeLabel = "";\n',
     'detail layer field')

once('''        contentFrame.addView(nativeCatalogLayer, new FrameLayout.LayoutParams(-1, -1));
        root.addView(contentFrame, new LinearLayout.LayoutParams(-1, 0, 1));''',
'''        contentFrame.addView(nativeCatalogLayer, new FrameLayout.LayoutParams(-1, -1));
        nativeFilmDetailLayer = new FrameLayout(this);
        nativeFilmDetailLayer.setBackgroundColor(bg);
        nativeFilmDetailLayer.setVisibility(View.GONE);
        contentFrame.addView(nativeFilmDetailLayer, new FrameLayout.LayoutParams(-1, -1));
        root.addView(contentFrame, new LinearLayout.LayoutParams(-1, 0, 1));''',
     'detail layer creation')

once('''                if (isNativeFilmsCatalogUrl(url)) {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    showNativeCatalogLoading();
                } else {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                    view.setVisibility(View.VISIBLE);
                }''',
'''                onNativeVkReloadPageStarted(url);
                if (isNativeFilmsCatalogUrl(url)) {
                    if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.GONE);
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    showNativeCatalogLoading();
                } else if (isNativeFilmDetailUrl(url)) {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                    if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    if (!shouldKeepNativeVkDetail(url)) showNativeFilmDetailLoading();
                    else android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DETAIL_PRESERVED_START");
                } else {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                    if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.GONE);
                    view.setVisibility(View.VISIBLE);
                }''',
     'page start routing')

once('''                    if (isNativeFilmsCatalogUrl(url)) {
                        loadNativeFilmsFromPage(view);
                    } else {
                        if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                        view.setVisibility(View.VISIBLE);
                    }''',
'''                    if (isNativeFilmsCatalogUrl(url)) {
                        loadNativeFilmsFromPage(view);
                    } else if (isNativeFilmDetailUrl(url)) {
                        if (!shouldKeepNativeVkDetail(url)) loadNativeFilmDetailFromPage(view);
                        else {
                            logNativeDetailPlayerInventory(view);
                            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DETAIL_PRESERVED_FINISH");
                        }
                        onNativeVkReloadPageFinished(view, url);
                    } else {
                        if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                        if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.GONE);
                        view.setVisibility(View.VISIBLE);
                    }''',
     'page finish routing')

anchor = '    private boolean isSameOkRuPlayerPage(String referer, String selected) {'
methods = r'''
    private org.json.JSONObject fetchNativeAllohaPlayerFileList(String iframeUrl) throws Exception {
        java.net.HttpURLConnection connection = null;
        try {
            URL playerUrl = new URL(iframeUrl);
            connection = (java.net.HttpURLConnection) playerUrl.openConnection();
            connection.setRequestMethod("GET");
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(25000);
            connection.setInstanceFollowRedirects(true);
            connection.setRequestProperty("Accept", "text/html,application/xhtml+xml");
            String userAgent = cachedWebViewUserAgent;
            if (userAgent == null || userAgent.isEmpty())
                userAgent = "Mozilla/5.0 (Linux; Android 11; Android TV) AppleWebKit/537.36 Chrome/158 Safari/537.36";
            connection.setRequestProperty("User-Agent", userAgent);
            if (cachedWebViewUrl != null && !cachedWebViewUrl.isEmpty())
                connection.setRequestProperty("Referer", cachedWebViewUrl);
            try {
                String cookie = android.webkit.CookieManager.getInstance().getCookie(iframeUrl);
                if (cookie != null && !cookie.isEmpty()) connection.setRequestProperty("Cookie", cookie);
            } catch (Exception ignored) { }
            int code = connection.getResponseCode();
            if (code < 200 || code >= 300) throw new IllegalStateException("Alloha player HTML HTTP " + code);
            java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream();
            try (java.io.InputStream input = connection.getInputStream()) {
                byte[] buffer = new byte[8192];
                int count;
                while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
            }
            String html = output.toString("UTF-8");
            java.util.regex.Matcher fileListMatcher = java.util.regex.Pattern
                    .compile("const\\s+fileList\\s*=\\s*JSON\\.parse\\('([\\s\\S]*?)'\\);")
                    .matcher(html);
            if (!fileListMatcher.find()) throw new IllegalStateException("Alloha fileList JSON was not found in player HTML");
            org.json.JSONObject fileList = new org.json.JSONObject(fileListMatcher.group(1));
            org.json.JSONObject all = fileList.optJSONObject("all");
            if (all == null || all.length() == 0) throw new IllegalStateException("Alloha fileList has no season inventory");
            org.json.JSONObject active = fileList.optJSONObject("active");
            int activeTranslationId = active == null ? -1 : active.optInt("id_translation", -1);
            java.util.TreeMap<Integer, org.json.JSONObject> sortedSeasons = new java.util.TreeMap<>();
            java.util.Iterator<String> seasonKeys = all.keys();
            while (seasonKeys.hasNext()) {
                String seasonKey = seasonKeys.next();
                int seasonNumber;
                try { seasonNumber = Integer.parseInt(seasonKey); } catch (Exception ignored) { continue; }
                org.json.JSONObject episodeMap = all.optJSONObject(seasonKey);
                if (episodeMap == null) continue;
                java.util.TreeMap<Integer, org.json.JSONObject> sortedEpisodes = new java.util.TreeMap<>();
                java.util.Iterator<String> episodeKeys = episodeMap.keys();
                while (episodeKeys.hasNext()) {
                    String episodeKey = episodeKeys.next();
                    int episodeNumber;
                    try { episodeNumber = Integer.parseInt(episodeKey); } catch (Exception ignored) { continue; }
                    org.json.JSONObject translationMap = episodeMap.optJSONObject(episodeKey);
                    if (translationMap == null || translationMap.length() == 0) continue;
                    String preferredKey = activeTranslationId > 0 ? "t" + activeTranslationId : "";
                    org.json.JSONObject selectedVariant = preferredKey.isEmpty() ? null : translationMap.optJSONObject(preferredKey);
                    String selectedTranslationKey = preferredKey;
                    if (selectedVariant == null) {
                        java.util.Iterator<String> variants = translationMap.keys();
                        while (variants.hasNext()) {
                            selectedTranslationKey = variants.next();
                            selectedVariant = translationMap.optJSONObject(selectedTranslationKey);
                            if (selectedVariant != null) break;
                        }
                    }
                    if (selectedVariant == null) continue;
                    long mediaId = selectedVariant.optLong("id", -1L);
                    if (mediaId <= 0L) continue;
                    org.json.JSONObject episode = new org.json.JSONObject();
                    episode.put("episode", episodeNumber);
                    episode.put("id", mediaId);
                    episode.put("translation", selectedVariant.optString("translation", ""));
                    episode.put("translationId", selectedVariant.optInt("id_translation", -1));
                    episode.put("translationKey", selectedTranslationKey);
                    sortedEpisodes.put(episodeNumber, episode);
                }
                if (sortedEpisodes.isEmpty()) continue;
                org.json.JSONArray episodes = new org.json.JSONArray();
                org.json.JSONArray episodeNumbers = new org.json.JSONArray();
                for (java.util.Map.Entry<Integer, org.json.JSONObject> entry : sortedEpisodes.entrySet()) {
                    episodes.put(entry.getValue());
                    episodeNumbers.put(entry.getKey());
                }
                org.json.JSONObject season = new org.json.JSONObject();
                season.put("season", seasonNumber);
                season.put("episodeCount", episodes.length());
                season.put("episodeNumbers", episodeNumbers);
                season.put("episodes", episodes);
                sortedSeasons.put(seasonNumber, season);
            }
            org.json.JSONArray inventory = new org.json.JSONArray();
            for (org.json.JSONObject season : sortedSeasons.values()) inventory.put(season);
            if (inventory.length() == 0) throw new IllegalStateException("Alloha fileList has no playable episode IDs");
            org.json.JSONObject result = new org.json.JSONObject();
            result.put("seasons", inventory);
            result.put("activeSeason", active == null ? 1 : active.optInt("seasons", 1));
            result.put("activeEpisode", active == null ? 1 : active.optInt("episode", 1));
            result.put("activeTranslationId", activeTranslationId);
            result.put("token", android.net.Uri.parse(iframeUrl).getQueryParameter("token"));
            result.put("refToken", extractNativeAllohaHtmlValue(html, "refToken"));
            result.put("loadId", extractNativeAllohaHtmlValue(html, "loadId"));
            result.put("iframeUrl", iframeUrl);
            android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_FILELIST_OK seasons=" + inventory.length() +
                    " active=" + result.optInt("activeSeason") + ":" + result.optInt("activeEpisode") +
                    " activeTranslation=" + activeTranslationId);
            android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_PLAYER_CONTEXT tokenPresent=" + !result.optString("token").isEmpty() +
                    " refPresent=" + !result.optString("refToken").isEmpty() +
                    " lidPresent=" + !result.optString("loadId").isEmpty());
            return result;
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private String extractNativeAllohaHtmlValue(String html, String key) {
        if (html == null || key == null) return "";
        java.util.regex.Matcher matcher = java.util.regex.Pattern
                .compile("\\b" + java.util.regex.Pattern.quote(key) + "\\s*[:=]\\s*([\"'])(.*?)\\1",
                        java.util.regex.Pattern.DOTALL)
                .matcher(html);
        return matcher.find() ? matcher.group(2) : "";
    }

    private String requestNativeAllohaEpisodeStream(long mediaId) throws Exception {
        if (mediaId <= 0L || nativeAllohaFrameUrl.isEmpty() || nativeAllohaToken.isEmpty())
            throw new IllegalStateException("Alloha episode request is missing player credentials");
        android.net.Uri iframe = android.net.Uri.parse(nativeAllohaFrameUrl);
        String host = iframe.getHost();
        if (host == null || !(host.equalsIgnoreCase("quartz-as.stravers.live") ||
                host.toLowerCase(java.util.Locale.ROOT).endsWith(".stravers.live")))
            throw new IllegalStateException("Unexpected Alloha player host");
        java.net.HttpURLConnection connection = null;
        try {
            URL endpoint = new URL(iframe.getScheme() + "://" + host + "/bnsi/movies/" + mediaId);
            connection = (java.net.HttpURLConnection) endpoint.openConnection();
            connection.setRequestMethod("POST");
            connection.setDoOutput(true);
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(25000);
            connection.setRequestProperty("Accept", "*/*");
            connection.setRequestProperty("X-Requested-With", "XMLHttpRequest");
            // Match the browser fetch metadata observed in the successful Alloha HAR.
            // The player endpoint may return an HTML 404 when these same-origin headers are absent.
            connection.setRequestProperty("Sec-Fetch-Dest", "empty");
            connection.setRequestProperty("Sec-Fetch-Mode", "cors");
            connection.setRequestProperty("Sec-Fetch-Site", "same-origin");
            connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8");
            String userAgent = cachedWebViewUserAgent;
            if (userAgent == null || userAgent.isEmpty())
                userAgent = "Mozilla/5.0 (Linux; Android 11; Android TV) AppleWebKit/537.36 Chrome/158 Safari/537.36";
            connection.setRequestProperty("User-Agent", userAgent);
            // HAR confirms the browser sends the full iframe URL, including its player query.
            connection.setRequestProperty("Referer", nativeAllohaFrameUrl);
            connection.setRequestProperty("Origin", iframe.getScheme() + "://" + host);
            try {
                String cookie = android.webkit.CookieManager.getInstance().getCookie(nativeAllohaFrameUrl);
                if (cookie != null && !cookie.isEmpty()) connection.setRequestProperty("Cookie", cookie);
            } catch (Exception ignored) { }
            StringBuilder form = new StringBuilder();
            form.append("token=").append(java.net.URLEncoder.encode(nativeAllohaToken, "UTF-8"));
            form.append("&av1=true&autoplay=0");
            if (!nativeAllohaRefToken.isEmpty())
                form.append("&_ref=").append(java.net.URLEncoder.encode(nativeAllohaRefToken, "UTF-8"));
            if (!nativeAllohaLoadId.isEmpty())
                form.append("&lid=").append(java.net.URLEncoder.encode(nativeAllohaLoadId, "UTF-8"));
            byte[] body = form.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);
            connection.setFixedLengthStreamingMode(body.length);
            try (java.io.OutputStream output = connection.getOutputStream()) { output.write(body); }
            int code = connection.getResponseCode();
            java.io.InputStream responseStream = code >= 200 && code < 300 ?
                    connection.getInputStream() : connection.getErrorStream();
            java.io.ByteArrayOutputStream responseBytes = new java.io.ByteArrayOutputStream();
            if (responseStream != null) {
                try (java.io.InputStream input = responseStream) {
                    byte[] buffer = new byte[8192];
                    int count;
                    while ((count = input.read(buffer)) != -1) responseBytes.write(buffer, 0, count);
                }
            }
            String responseText = responseBytes.toString("UTF-8");
            if (code < 200 || code >= 300) {
                String safeError = responseText
                        .replaceAll("(?i)(token|_ref|lid)=([^&\\s\\\"']+)", "$1=<redacted>")
                        .replaceAll("(?i)(\\\"?(?:token|_ref|lid)\\\"?\\s*:\\s*\\\")[^\\\"]*\\\"", "$1<redacted>\\\"")
                        .replaceAll("https?://[^\\s\\\"']+", "<url-redacted>")
                        .replaceAll("[\\r\\n\\t]+", " ");
                if (safeError.length() > 240) safeError = safeError.substring(0, 240);
                android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_EPISODE_HTTP_ERROR status=" + code +
                        " refPresent=" + !nativeAllohaRefToken.isEmpty() +
                        " lidPresent=" + !nativeAllohaLoadId.isEmpty() +
                        " contentType=" + connection.getContentType() +
                        " bodyLength=" + responseBytes.size() + " body=" + safeError);
                throw new IllegalStateException("Alloha episode API HTTP " + code);
            }
            org.json.JSONObject response = new org.json.JSONObject(responseText);
            org.json.JSONArray sources = response.optJSONArray("hlsSource");
            if (sources == null || sources.length() == 0)
                throw new IllegalStateException("Alloha episode response contains no HLS sources");
            org.json.JSONObject source = null;
            for (int i = 0; i < sources.length(); i++) {
                org.json.JSONObject candidate = sources.optJSONObject(i);
                if (candidate != null && candidate.optJSONObject("quality") != null) {
                    source = candidate;
                    break;
                }
            }
            if (source == null) throw new IllegalStateException("Alloha HLS quality map is empty");
            org.json.JSONObject quality = source.optJSONObject("quality");
            String streamUrl = "";
            String[] preferredQualities = {"1080", "720", "480", "360"};
            for (String qualityName : preferredQualities) {
                String candidate = quality.optString(qualityName, "");
                if (!candidate.isEmpty()) {
                    streamUrl = candidate.split("\\s+or\\s+", 2)[0].trim();
                    if (!streamUrl.isEmpty()) break;
                }
            }
            String lowerStreamUrl = streamUrl.toLowerCase(java.util.Locale.ROOT);
            if (!(streamUrl.startsWith("https://") || streamUrl.startsWith("http://")) ||
                    !(lowerStreamUrl.contains(".m3u8") || lowerStreamUrl.contains(".mpd")))
                throw new IllegalStateException("Alloha response did not contain a usable HLS/DASH URL");
            android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_EPISODE_STREAM_OK id=" + mediaId +
                    " label=" + source.optString("label") + " qualities=" + quality.length());
            return streamUrl;
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private void requestNativeAllohaSeasonInventory(String iframeUrl, LinearLayout container) {
        if (container == null || web == null || iframeUrl == null || iframeUrl.isEmpty()) return;
        String requestKey = iframeUrl;
        // The JavaScript page state is recreated on navigation. Do not keep a
        // successful iframe URL as a permanent dedupe key: the same Alloha
        // iframe can be opened again and needs a fresh inventory fetch.
        nativeAllohaApiRequestKey = requestKey;
        new Thread(() -> {
            org.json.JSONObject playerData = null;
            try {
                playerData = fetchNativeAllohaPlayerFileList(iframeUrl);
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_FILELIST_FAILED reason=" + e);
            }
            final org.json.JSONObject finalData = playerData;
            final boolean failed = finalData == null || finalData.optJSONArray("seasons") == null ||
                    finalData.optJSONArray("seasons").length() == 0;
            runOnUiThread(() -> {
                if (web == null || container.getParent() == null) return;
                if (failed) nativeAllohaApiRequestKey = "";
                if (!failed) {
                    nativeAllohaFrameUrl = finalData.optString("iframeUrl", iframeUrl);
                    nativeAllohaToken = finalData.optString("token", "");
                    nativeAllohaRefToken = finalData.optString("refToken", "");
                    nativeAllohaLoadId = finalData.optString("loadId", "");
                }
                String dataJson = failed ? "null" : finalData.toString();
                String updateJs = "(function(){var d=" + dataJson + ";" +
                        "window.__rfNativeApiSeasons=d?d.seasons:null;" +
                        "window.__rfNativeApiActiveSeason=d?d.activeSeason:0;" +
                        "window.__rfNativeApiActiveEpisode=d?d.activeEpisode:0;" +
                        "window.__rfNativeApiFailed=" + failed + ";" +
                        "window.__rfNativeApiRequested=true;return true;})()";
                web.evaluateJavascript(updateJs, result -> loadNativePlayerFrameButtons(container, 0));
            });
        }, "RuFilmTV-AllohaFileList").start();
    }

    private void showNativeFilmSourceDialog() {
        if (web == null) return;
        clearCapturedMediaForNativeSelection();
        armMxPlayIntent();
        final String js = "(function(){try{" +
          "var all=[].slice.call(document.querySelectorAll('a,button,[role=button],[role=tab],[onclick],iframe,[data-src],[data-url],[data-id]'));" +
          "var hits=[];function info(e){return [e.innerText,e.textContent,e.href,e.src,e.title,e.id,e.className,e.getAttribute('aria-label'),e.getAttribute('data-src'),e.getAttribute('data-url'),e.getAttribute('data-id'),e.getAttribute('onclick')].join(' ').toLowerCase();}" +
          "all.forEach(function(e){try{var z=info(e);if(!/alloha|alloha\\.tv|alloha\\.to|alloha\\\\.live/i.test(z))return;" +
          "var t=e.closest('a,button,[role=button],[role=tab],[onclick]')||e;var r=t.getBoundingClientRect(),st=getComputedStyle(t);" +
          "var visible=r.width>1&&r.height>1&&st.display!=='none'&&st.visibility!=='hidden';" +
          "var score=(visible?100:0)+(t.tagName==='IFRAME'?50:0)+(t.tagName==='BUTTON'||t.tagName==='A'?30:0)+(t.innerText?20:0);" +
          "hits.push({el:t,score:score,tag:t.tagName,src:t.src||t.href||'',label:(t.innerText||t.textContent||t.title||'AllohaTV').trim().slice(0,80)});}catch(x){}});" +
          "hits.sort(function(a,b){return b.score-a.score;});" +
          "if(!hits.length){var frames=[].slice.call(document.querySelectorAll('iframe'));frames.forEach(function(f){var z=(f.src||f.getAttribute('data-src')||'').toLowerCase();if(/alloha/.test(z))hits.push({el:f,score:100,tag:'IFRAME',src:z,label:'AllohaTV'});});}" +
          "if(!hits.length){var diag=all.filter(function(e){return /source|player|плеер|источник|смотреть|видео/i.test(info(e));}).slice(0,12).map(function(e){return (e.tagName+':'+(e.innerText||e.textContent||e.id||e.className||'')).slice(0,100);});" +
          "return JSON.stringify({ok:false,reason:'Alloha source element not found',diag:diag});}" +
          "var e=hits[0].el;try{e.scrollIntoView({block:'center'});}catch(x){}" +
          "if(e.tagName==='IFRAME'){try{e.focus();e.click();}catch(x){}}" +
          "else{try{e.click();}catch(x){return JSON.stringify({ok:false,reason:'Alloha click failed'});}}" +
          "return JSON.stringify({ok:true,tag:hits[0].tag,src:hits[0].src,label:hits[0].label,count:hits.length});" +
          "}catch(e){return JSON.stringify({ok:false,reason:String(e)});}})()";
        web.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                org.json.JSONObject result = new org.json.JSONObject(decoded instanceof String ? (String) decoded : "{}");
                if (result.optBoolean("ok", false)) {
                    android.util.Log.i("RuFilmTV-DIAG","Alloha source selected: "+result);
                    Toast.makeText(this,"Запускаем AllohaTV…",Toast.LENGTH_SHORT).show();
                    // Alloha's iframe starts playback after source selection. The manifest
                    // request is captured by shouldInterceptRequest and handed to Media3.
                } else {
                    // Alloha may create its iframe media asynchronously; keep capture armed.
                    android.util.Log.i("RuFilmTV-DIAG","Alloha DOM probe did not find a clickable source yet; waiting for captured media: "+result);
                    Toast.makeText(this,"Подключаем AllohaTV…",Toast.LENGTH_SHORT).show();
                }
            } catch (Exception e) {
                mxPlayIntentUntil = 0L;
                android.util.Log.e("RuFilmTV","Alloha selection result parse failed",e);
                Toast.makeText(this,"Ошибка выбора AllohaTV",Toast.LENGTH_LONG).show();
            }
        });
    }

    private void clearCapturedMediaForNativeSelection() {
        nativeVkConnectToken = "";
        nativeVkConnectDeadline = 0L;
        nativeVkExitRefreshToken = "";
        nativeVkExitRefreshPage = "";
        nativeVkExitRefreshStarted = false;
        nativeVkExitQueuedIndex = -1;
        nativeVkExitQueuedExpected = "";
        nativeVkExitQueuedRetry = 0;
        nativeVkActiveRetry = 0;
        nativeVkRetryAfterPlayerExit = false;
        nativeVkReloadToken = "";
        nativeVkReloadPage = "";
        nativeVkReloadExpected = "";
        nativeVkReloadIndex = -1;
        nativeVkReloadAttempt = 0;
        nativeVkReloadStarted = false;
        nativeVkReloadDispatched = false;
        finishNativeVkButton();
        if ("VK".equalsIgnoreCase(nativeSelectedProvider)) {
            unloadNativeVkOriginal(nativeVkSelectionToken);
            nativeVkFrameIsolated = false;
            nativeVkSelectionToken = "";
        }
        if ("OK.ru".equalsIgnoreCase(nativeSelectedProvider)) stopNativeOkOriginal();
        synchronized (mediaCaptureLock) {
            capturedMediaUrl = null;
            capturedMediaReferer = null;
            capturedMediaUserAgent = null;
            capturedMediaHeaders.clear();
            capturedOkVideoUrl = null;
            capturedOkAudioUrl = null;
            capturedOkId = null;
            capturedOkPageUrl = null;
            capturedMediaMimeType = null;
            capturedMediaAt = 0L;
            capturedMediaPriority = 0;
            capturedMediaPageUrl = cachedWebViewUrl;
            mediaCaptureGeneration++;
        }
        setNativeSelectedProvider("");
        mxPlayIntentUntil = 0L;
        mxOfferTriggered = false;
        nativePlayerLaunching = false;
        lastNativePlayerLaunchAt = 0L;
        try { LocalStreamProxy.invalidateSession(); } catch (Exception ignored) { }
        android.util.Log.i("RuFilmTV-DIAG","Cleared previous stream before selected film source; page="+cachedWebViewUrl);
    }

    private void startNativeFilmSource(int elementIndex) {
        if (web == null || elementIndex < 0) return;
        clearCapturedMediaForNativeSelection();
        armMxPlayIntent();
        final String js = "(function(idx){try{" +
          "var nodes=[].slice.call(document.querySelectorAll('a,button,[role=button],[role=tab],input[type=button],iframe'));" +
          "var e=nodes[idx];if(!e)return 'selected-source-missing';" +
          "var tx=(e.innerText||e.textContent||e.value||e.getAttribute('aria-label')||e.getAttribute('title')||'').trim();" +
          "var src=e.src||e.href||'';var probe=(tx+' '+src).toLowerCase();" +
          "if(!/(alloha|ok\\.?ru|odnoklassniki|vk|вк|вконтакте|плеер|player|источник|source)/i.test(probe))return 'selected-source-invalid';" +
          "if(/телевид|телеканал|\\/tv-show|\\/tv\\b|live tv/i.test(probe))return 'selected-source-tv-rejected';" +
          "try{e.scrollIntoView({block:'center'});}catch(x){}try{e.click();}catch(x){return 'source-click-failed';}" +
          "return 'source-clicked:'+((e.tagName||'')+':'+tx);}catch(e){return 'error';}})("+elementIndex+")";
        web.evaluateJavascript(js, result -> {
            android.util.Log.i("RuFilmTV-DIAG","Native film source selection result="+result);
            if (result == null || !result.contains("source-clicked")) {
                mxPlayIntentUntil = 0L;
                Toast.makeText(this, "Не удалось выбрать источник фильма. Постороннее видео не будет запущено.", Toast.LENGTH_LONG).show();
            }
        });
    }


    // Film detail pages remain in the original WebView until a real native
    // source/episode model is connected. Do not show the temporary poster overlay.
    private boolean isNativeFilmDetailUrl(String url) {
        if (url == null) return false;
        try {
            String path = Uri.parse(url).getPath();
            return path != null && path.matches("(?i)^/(?:films|serials|cartoon|tv-show|trailers)/[^/]+\\.html$");
        } catch (Exception ignored) { return false; }
    }

    private void showNativeFilmDetailLoading() {
        if (nativeFilmDetailLayer == null) return;
        nativeFilmDetailLayer.removeAllViews();
        TextView state = text("Загружаем информацию о фильме…", 17, Color.WHITE, true);
        state.setGravity(Gravity.CENTER);
        nativeFilmDetailLayer.addView(state, new FrameLayout.LayoutParams(-1, -1));
    }

    private void logNativeDetailPlayerInventory(WebView view) {
        if (view == null) return;
        final String js = "(function(){try{" +
          "function clean(u){try{var a=document.createElement('a');a.href=u||'';return (a.host||'')+(a.pathname||'');}catch(e){return '';}}" +
          "function txt(e){return ((e.innerText||e.textContent||'')+'').replace(/\\s+/g,' ').trim().slice(0,100);}" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var body=(root.innerText||'').replace(/\\s+/g,' ');" +
          "var m=body.match(/Серий\\s+в\\s+сезоне\\s*:?\\s*(\\d+)/i)||body.match(/Всего\\s+серий\\s*:?\\s*(\\d+)/i);" +
          "var frames=[].slice.call(root.querySelectorAll('iframe,video,object,embed')).map(function(e){var r=e.getBoundingClientRect(),st=getComputedStyle(e),u=e.src||e.data||e.getAttribute('data-src')||e.getAttribute('data-lazy-src')||'';var p=e.parentElement;return {tag:e.tagName,src:clean(u),visible:r.width>8&&r.height>8&&st.display!=='none'&&st.visibility!=='hidden',w:Math.round(r.width),h:Math.round(r.height),id:(e.id||'').slice(0,60),cls:(typeof e.className==='string'?e.className:'').slice(0,100),parent:(p?((p.id||'')+' '+(typeof p.className==='string'?p.className:'')).slice(0,120):''),title:(e.title||'').slice(0,80)};});" +
          "var controls=[].slice.call(root.querySelectorAll('select,button,[role=button],[role=tab],a,input[type=button]')).map(function(e){var z=txt(e),a=e.getAttribute('aria-label')||'',t=(z+' '+a+' '+(e.title||'')).toLowerCase();if(!/(сезон|серия|эпизод|часть|выпуск|season|episode|part)/i.test(t))return null;return {tag:e.tagName,text:z.slice(0,80),aria:a.slice(0,80),href:clean(e.href||''),cls:(typeof e.className==='string'?e.className:'').slice(0,100),options:e.tagName==='SELECT'?e.options.length:0};}).filter(Boolean).slice(0,40);" +
          "var selects=[].slice.call(root.querySelectorAll('select')).map(function(e){return {name:e.name||'',id:e.id||'',cls:(typeof e.className==='string'?e.className:'').slice(0,80),options:[].map.call(e.options||[],function(o){return {text:txt(o),value:(o.value||'').slice(0,100),selected:o.selected};}).slice(0,30)};}).slice(0,20);" +
          "return JSON.stringify({page:location.pathname,episodeCount:m?Number(m[1]):0,frames:frames,controls:controls,selects:selects,bodyHint:body.slice(0,700)});" +
          "}catch(e){return JSON.stringify({error:String(e)});}})()";
        view.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                String payload = decoded instanceof String ? (String) decoded : String.valueOf(decoded);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_DETAIL_DOM " + payload);
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV-DIAG", "NATIVE_DETAIL_DOM parse failed", e);
            }
        });
    }

    private void loadNativeFilmDetailFromPage(WebView view) {
        final long detailStart = android.os.SystemClock.elapsedRealtime();
        logNativeDetailPlayerInventory(view);
        if (view == null || nativeFilmDetailLayer == null) return;
        final String js = "(function(){try{" +
          "function t(s){return (s||'').replace(/\\s+/g,' ').trim();}" +
          "var h=document.querySelector('h1');" +
          "var og=document.querySelector('meta[property=\\\"og:title\\\"]');" +
          "var dm=document.querySelector('meta[name=\\\"description\\\"]');" +
          "var om=document.querySelector('meta[property=\\\"og:description\\\"]');" +
          "var title=t((h&&(h.innerText||h.textContent))||(og&&og.content)||document.title);" +
          "var desc=t((dm&&dm.content)||(om&&om.content)||'');" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var descSource=desc?'meta':'none',seed=desc.slice(0,120).toLowerCase();" +
          "var descSelector='[itemprop=description]:not(meta),.film-description,.movie-description,.serial-description,.fullstory-description,.full-desc,.fdescription,.fdesc,.description,.shortstory,.full-text,.fulltext,.entry-content';" +
          "var summaries=document.querySelectorAll(descSelector+',p,div');" +
          "for(var di=0;di<summaries.length;di++){var el=summaries[di],explicit=el.matches(descSelector);if(el.closest('nav,aside,footer,form,header'))continue;if(el.querySelector('iframe,video,button,form,nav,h1,h2,h3,h4'))continue;if(!explicit&&el.tagName==='DIV'&&el.querySelector('div,p,section,article,ul,ol'))continue;var d=t(el.textContent||el.innerText);if(d.length<=desc.length)continue;if(seed.length>=40){if(d.toLowerCase().indexOf(seed)!==0)continue;}else if(!explicit)continue;desc=d;descSource=explicit?'dom-description':'dom-paragraph';}" +
          "var ims=[].slice.call(root.querySelectorAll('img'));function score(im){var r=im.naturalWidth&&im.naturalHeight?im.naturalWidth/im.naturalHeight:((im.width&&im.height)?im.width/im.height:0);var c=((im.className||'')+' '+(im.parentElement&&im.parentElement.className||'')).toLowerCase();return ((r>0.35&&r<0.9)?100:0)+(/poster|cover|film/i.test(c)?50:0)+(im.naturalWidth>180?10:0);}" +
          "ims.sort(function(a,b){return score(b)-score(a);});var poster='';for(var pi=0;pi<ims.length;pi++){var pr=ims[pi].naturalWidth&&ims[pi].naturalHeight?ims[pi].naturalWidth/ims[pi].naturalHeight:0;if(pr>0.35&&pr<0.9){poster=ims[pi].currentSrc||ims[pi].src||'';if(poster)break;}}" +
          "var body=t(root.innerText||'');" +
          "var fields=[];" +
          "var yr=body.match(/(?:Год(?: выпуска)?|Year)\\\\s*:?\\\\s*((?:19|20)\\\\d{2})/i);if(yr)fields.push('Год: '+yr[1]);" +
          "var country=body.match(/(?:Страна|Country)\\\\s*:?\\\\s*(.+?)(?=\\\\s+(?:Жанр|Режиссёр|Режиссер|В ролях|Актёры|Актеры|Продолжительность|Год)\\\\s*:?|$)/i);if(country)fields.push('Страна: '+t(country[1]).slice(0,80));" +
          "var genre=body.match(/(?:Жанр|Genre)\\\\s*:?\\\\s*(.+?)(?=\\\\s+(?:Режиссёр|Режиссер|В ролях|Актёры|Актеры|Продолжительность|Год|Страна)\\\\s*:?|$)/i);if(genre)fields.push('Жанр: '+t(genre[1]).slice(0,100));" +
          "return JSON.stringify({title:title,description:desc,descriptionSource:descSource,poster:poster,meta:fields.join(' • ')});" +
          "}catch(e){return '{}';}})()";
        view.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                org.json.JSONObject data = new org.json.JSONObject(decoded instanceof String ? (String) decoded : "{}");
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_DETAIL_TIMING domMs="+
                    (android.os.SystemClock.elapsedRealtime()-detailStart));
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_DETAIL_DESCRIPTION source=" + data.optString("descriptionSource", "unknown") + " chars=" + data.optString("description", "").length());
                final long renderStart = android.os.SystemClock.elapsedRealtime();
                renderNativeFilmDetail(data);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_DETAIL_TIMING renderMs="+
                    (android.os.SystemClock.elapsedRealtime()-renderStart));
            } catch (Exception e) {
                android.util.Log.e("RuFilmTV", "Native detail parse failed", e);
                showNativeFilmDetailLoading();
            }
        });
    }

    private void loadNativePlayerFrameButtons(LinearLayout container) {
        loadNativePlayerFrameButtons(container, 0);
    }

    private void loadNativePlayerFrameButtons(LinearLayout container, int attempt) {
        if (container == null || web == null || galleryOfficialDialog!=null) return;
        final WebView scanView = web;
        final String scanPage = scanView.getUrl();
        if (scanPage == null || !isNativeFilmDetailUrl(scanPage)) return;
        final long scanStart = android.os.SystemClock.elapsedRealtime();
        if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN start attached=" + (container.getParent() != null));
        final String js = "(function(){try{" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var body=(root.innerText||'').replace(/\\s+/g,' '),cm=body.match(/Серий\\s+в\\s+сезоне\\s*:?\\s*(\\d+)/i)||body.match(/Всего\\s+серий\\s*:?\\s*(\\d+)/i),sm=body.match(/(\\d+)\\s*сезон/i);" +
          "var slug=(location.pathname.split('/').pop()||'').replace(/\\.html$/i,''),baseSlug=slug.replace(/-\\d+-sezon(?=-|$)/i,'');" +
          "var titleNode=root.querySelector('h1')||document.querySelector('h1'),seriesTitle=(titleNode?(titleNode.innerText||titleNode.textContent):document.title)||'';seriesTitle=seriesTitle.replace(/\\s+\\d+\\s*сезон.*$/i,'').replace(/\\s+смотреть онлайн.*$/i,'').trim();" +
          "var yearMatch=body.match(/(?:^|\\s)(19\\d{2}|20\\d{2})(?:\\s|$)/),seriesYear=yearMatch?Number(yearMatch[1]):0,kpId='';" +
          "var idNodes=[].slice.call(document.querySelectorAll('a[href], [data-kp], [data-kinopoisk-id], [data-id-kp], [data-kinopoisk]'));for(var ni=0;ni<idNodes.length&&!kpId;ni++){var ne=idNodes[ni],nt=[ne.href||'',ne.getAttribute('data-kp')||'',ne.getAttribute('data-kinopoisk-id')||'',ne.getAttribute('data-id-kp')||'',ne.getAttribute('data-kinopoisk')||''].join(' '),nm=nt.match(/kinopoisk\\.ru\\/(?:film|series)\\/(\\d+)/i)||nt.match(/(?:data-kp|data-kinopoisk-id|data-id-kp|data-kinopoisk)[=\\\"']+(\\d{4,})/i);if(nm)kpId=nm[1];}" +
          "if(!kpId){var scriptText=[].slice.call(document.scripts).map(function(x){return x.textContent||'';}).join(' '),km=scriptText.match(/(?:kinopoisk_id|id_kp|kp_id|kinopoiskId|kpId)[\\\"']?\\s*[:=]\\s*[\\\"']?(\\d{4,})/i);if(km)kpId=km[1];}" +
          "if(!kpId){var metas=[].slice.call(document.querySelectorAll('meta[name],meta[property]'));for(var mi=0;mi<metas.length&&!kpId;mi++){var mv=(metas[mi].getAttribute('content')||'')+' '+(metas[mi].getAttribute('name')||'')+' '+(metas[mi].getAttribute('property')||''),mm=mv.match(/kinopoisk(?:\\.ru)?\\/(?:film|series)\\/(\\d+)/i)||mv.match(/(?:kinopoisk|kp)[_-]?(?:id)?[^0-9]{0,12}(\\d{4,})/i);if(mm)kpId=mm[1];}}" +
          "if(!kpId){var ld=[].slice.call(document.querySelectorAll('script[type=\\\"application/ld+json\\\"]')).map(function(x){return x.textContent||'';}).join(' '),lm=ld.match(/kinopoisk\\.ru\\/(?:film|series)\\/(\\d+)/i)||ld.match(/(?:kinopoisk_id|id_kp|kp_id|kinopoiskId|kpId)[\\\"']?\\s*[:=]\\s*[\\\"']?(\\d{4,})/i);if(lm)kpId=lm[1];}" +
          "if(!kpId){var html=document.documentElement?document.documentElement.innerHTML:'';var hm=html.match(/kinopoisk\\.ru\\/(?:film|series)\\/(\\d+)/i)||html.match(/(?:kinopoisk_id|id_kp|kp_id|kinopoiskId|kpId)[\\\"']?\\s*[:=]\\s*[\\\"']?(\\d{4,})/i);if(hm)kpId=hm[1];}" +
          "var seasonLinks={};function addSeason(href,label){try{var u=new URL(href,location.href),path=u.pathname.toLowerCase();if(!/^\\/serials\\//.test(path))return;var sl=decodeURIComponent(path.split('/').pop().replace(/\\.html$/i,'')),base=sl.replace(/-\\d+-sezon(?=-|$)/i,'');if(base!==baseSlug)return;var m=sl.match(/-(\\d+)-sezon(?:-|$)/i),sn=m?Number(m[1]):1,txt=(label||'')+' '+sl,ec=txt.match(/(\\d+)\\s*(?:серий|серии|эпизодов|episodes)/i);seasonLinks[sn]={season:sn,url:u.href,episodeCount:ec?Number(ec[1]):0};}catch(e){}}" +
          "addSeason(location.href,document.title);[].slice.call(document.querySelectorAll('a[href]')).forEach(function(a){addSeason(a.href,(a.innerText||a.textContent||'').trim());});" +
          "var currentSeasonMatch=slug.match(/-(\\d+)-sezon(?:-|$)/i);if(currentSeasonMatch&&Number(currentSeasonMatch[1])>1)addSeason('/serials/'+baseSlug+'.html','1 сезон');" +
          "if(window.__rfNativeSeasonBase!==baseSlug){window.__rfNativeSeasonBase=baseSlug;window.__rfNativeSeasonInventory=null;window.__rfNativeSeasonInventoryPromise=null;window.__rfNativeApiBase=baseSlug;window.__rfNativeApiSeasons=null;window.__rfNativeApiRequested=false;window.__rfNativeApiFailed=false;}" +
          "var seasonList=Object.keys(seasonLinks).map(function(k){return seasonLinks[k];}).sort(function(a,b){return a.season-b.season;});" +
          "if(!window.__rfNativeSeasonInventory&&!window.__rfNativeSeasonInventoryPromise&&seasonList.length){window.__rfNativeSeasonInventoryPromise=Promise.all(seasonList.map(function(x){return fetch(x.url,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw new Error('HTTP '+r.status);return r.text();}).then(function(html){var d=new DOMParser().parseFromString(html,'text/html'),b=((d.querySelector('main')||d.querySelector('article')||d.body).innerText||'').replace(/\\s+/g,' '),m=b.match(/Серий\\s+в\\s+сезоне\\s*:?\\s*(\\d+)/i)||b.match(/Всего\\s+серий\\s*:?\\s*(\\d+)/i)||b.match(/(\\d+)\\s*(?:серий|серии)\\s+в\\s+сезоне/i);return {season:x.season,url:x.url,episodeCount:m?Number(m[1]):x.episodeCount};}).catch(function(){return x;});})).then(function(v){window.__rfNativeSeasonInventory=v;window.__rfNativeSeasonInventoryPromise=null;}).catch(function(){window.__rfNativeSeasonInventory=seasonList;window.__rfNativeSeasonInventoryPromise=null;});}" +
          "var seasons=window.__rfNativeApiSeasons||window.__rfNativeSeasonInventory||seasonList;" +
          "function vkEpisodeCaption(f){try{var n=f;for(var depth=0;n&&n!==root&&depth<5;depth++,n=n.parentNode){var p=n.previousSibling;for(var k=0;p&&k<12;k++,p=p.previousSibling){if(p.nodeType===1&&(p.tagName==='IFRAME'||p.querySelector('iframe')))return '';if(p.nodeType!==1&&p.nodeType!==3)continue;var t=(p.textContent||'').replace(/\\s+/g,' ').trim();if(!t)continue;if(t.length<=100&&/^(?:\\d{1,4}\\s*(?:серия|эпизод)|(?:серия|эпизод)\\s*\\d{1,4})(?:\\s*[:—–-]\\s*.+)?$/i.test(t))return t;return '';}}}catch(e){}return '';}" +
          "var a=[].slice.call(root.querySelectorAll('iframe')).map(function(f,i){var r=f.getBoundingClientRect(),st=getComputedStyle(f),u=f.getAttribute('src')||f.getAttribute('data-src')||'';function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}var vku=vk(f);if(vku)u=vku.href;if(!vku&&(r.width<8||r.height<8||st.display==='none'||st.visibility==='hidden'))return null;var h='',q={};try{var z=new URL(u,location.href);h=z.hostname.toLowerCase();z.searchParams.forEach(function(v,k){q[k.toLowerCase()]=v;});}catch(e){}" +
          "var p=(h==='rutube.ru'||h==='www.rutube.ru')?'RUTUBE':h==='ren.tv'?'РЕН ТВ':/ok\\.ru|okcdn/.test(h)?'OK.ru':(/vk\\.com|vk\\.ru|vkvideo|vkuser/.test(h)?'VK':(/ntv\\.ru/.test(h)?'NTV':(/(^|\\.)(vgtrk\\.com|smotrim\\.ru)$/.test(h)?'ВГТРК':(/alloha|quartz|stravers|userplay|play-revers/.test(h)?'Внешний плеер':'Плеер'))));" +
          "var alloha=!!(q.token_movie||/alloha|stravers|quartz/.test(h));var ps=slug.match(/-(\\d+)-sezon(?:-|$)/i);var pageSeason=ps?Number(ps[1]):Number((sm&&sm[1])||q.season||1);" +
          "var apiRequestNeeded=alloha&&!window.__rfNativeApiSeasons&&!window.__rfNativeApiFailed&&!window.__rfNativeApiRequested;if(apiRequestNeeded)window.__rfNativeApiRequested=true;" +
          "return {index:i,provider:p,src:u,title:f.title||'',episodeCaption:(p==='VK'||p==='OK.ru'||p==='ВГТРК')?vkEpisodeCaption(f):'',host:h,alloha:alloha,season:pageSeason,episode:Number(q.episode||1),episodeCount:cm?Number(cm[1]):0,seasons:seasons,seasonLoading:!!window.__rfNativeSeasonInventoryPromise||(alloha&&!window.__rfNativeApiSeasons&&!window.__rfNativeApiFailed),apiRequestNeeded:apiRequestNeeded,kpId:kpId,seriesTitle:seriesTitle,seriesYear:seriesYear,hasEpisodeParam:Object.prototype.hasOwnProperty.call(q,'episode')};}).filter(Boolean);" +
          "var externalSeen={};Array.from(document.querySelectorAll('a[href]')).forEach(function(link){try{var u=new URL(link.href,location.href);if(u.protocol!=='https:'||u.pathname==='/'||u.username||u.password||(u.port&&u.port!=='443')||(!link.querySelector('img')&&!/смотреть|видео/i.test(link.textContent||'')&&!/^(?:[/]shows[/]|[/]video[/]|[/]movies[/])/.test(u.pathname))||externalSeen[u.href])return;var provider=null;if(['1tv.ru','www.1tv.ru'].includes(u.hostname))provider='Первый канал';else if(['ntv.ru','www.ntv.ru'].includes(u.hostname)&&u.pathname.indexOf('/peredacha/')===0)provider='NTV';if(!provider)return;externalSeen[u.href]=true;a.push({index:100000+a.length,provider:provider,src:u.href,host:u.hostname,alloha:false});}catch(e){}});" +
          "if(/^[/]tv-show[/]/i.test(location.pathname)){var links="+galleryFirstChannelLinksScript()+";var pictures=Array.from(new Set(links.filter(function(x){try{var u=new URL(x[0]);return x[1]&&u.protocol==='https:'&&['1tv.ru','www.1tv.ru'].includes(u.hostname)&&u.pathname!=='/'&&!u.username&&!u.password&&(!u.port||u.port==='443');}catch(e){return false;}}).map(function(x){return x[0];})));if(pictures.length===1){a=a.filter(function(x){return x.provider!=='Первый канал';});a.push({index:100000+a.length,provider:'Первый канал',src:pictures[0],alloha:false});}}" +
          "if(/^[/]tv-show[/]/i.test(location.pathname)){var links="+galleryFirstChannelLinksScript()+";var ntvPictures=Array.from(new Set(links.filter(function(x){try{var u=new URL(x[0]);return x[1]&&u.protocol==='https:'&&['ntv.ru','www.ntv.ru'].includes(u.hostname)&&/^[/]peredacha[/]/i.test(u.pathname)&&!u.username&&!u.password&&(!u.port||u.port==='443');}catch(e){return false;}}).map(function(x){return x[0];})));var ntvOther=Array.from(new Set(links.filter(function(x){try{var u=new URL(x[0]);return u.protocol==='https:'&&['ntv.ru','www.ntv.ru'].includes(u.hostname)&&/^[/]peredacha[/]/i.test(u.pathname)&&!u.username&&!u.password&&(!u.port||u.port==='443');}catch(e){return false;}}).map(function(x){return x[0];})));var ntvMatches=ntvPictures.length?ntvPictures:ntvOther;console.log('GALLERY_NTV_LINK_SCAN pictures='+ntvPictures.length+' all='+ntvOther.length);if(ntvMatches.length===1){a=a.filter(function(x){return x.provider!=='NTV';});a.push({index:200000+a.length,provider:'NTV',src:ntvMatches[0],host:new URL(ntvMatches[0]).hostname,alloha:false});console.log('GALLERY_NTV_LINK_CAPTURED');}}"+"return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";
        scanView.evaluateJavascript(js, raw -> runOnUiThread(() -> {
            if (web != scanView || !java.util.Objects.equals(scanPage, scanView.getUrl()) ||
                    nativeFilmDetailLayer == null || nativeFilmDetailLayer.getVisibility() != View.VISIBLE) return;
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_TIMING attempt="+attempt+
                " jsMs="+(android.os.SystemClock.elapsedRealtime()-scanStart)+
                " resultChars="+(raw==null?0:raw.length()));
            final long chooserStart = android.os.SystemClock.elapsedRealtime();
            if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN_RESULT " + (raw == null ? "null" : raw));
            if (container.getParent() == null) {
                if (attempt < 20) {
                    container.postDelayed(() -> loadNativePlayerFrameButtons(container, attempt + 1), 150L);
                } else {
                    android.util.Log.w("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER deferred: detail container never attached");
                }
                return;
            }
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                org.json.JSONObject payload = new org.json.JSONObject(decoded instanceof String ? (String) decoded : "{}");
                org.json.JSONArray frames = payload.optJSONArray("frames");
                if (frames == null || frames.length() == 0) {
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER empty attempt=" + attempt);
                    // Late-rendered page controls may not exist on the first scan.
                    // Do not reload the document or disturb an active playback selection.
                    if (attempt < 20 && container.isAttachedToWindow() &&
                            !nativePlayerLaunching && !nativeVkConnectionOpen()) {
                        container.postDelayed(() -> {
                            if (web != scanView || !java.util.Objects.equals(scanPage, scanView.getUrl()) ||
                                    !container.isAttachedToWindow() || nativeFilmDetailLayer == null ||
                                    nativeFilmDetailLayer.getVisibility() != View.VISIBLE ||
                                    nativePlayerLaunching || nativeVkConnectionOpen()) return;
                            loadNativePlayerFrameButtons(container, attempt + 1);
                        }, 750L);
                    } else if (attempt >= 20) {
                        android.util.Log.w("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER_EMPTY_EXHAUSTED");
                        galleryShowUnresolvedTvPage(scanPage);
                    }
                    return;
                }
                boolean seasonLoading = false;
                for (int i = 0; i < frames.length(); i++) {
                    org.json.JSONObject f = frames.optJSONObject(i);
                    if (f == null || !f.optBoolean("alloha", false)) continue;
                    if (f.optBoolean("apiRequestNeeded", false)) {
                        requestNativeAllohaSeasonInventory(f.optString("src", ""), container);
                        return;
                    }
                    if (f.optBoolean("seasonLoading", false)) seasonLoading = true;
                }
                if (seasonLoading && attempt < 20) {
                    container.postDelayed(() -> loadNativePlayerFrameButtons(container, attempt + 1), 300L);
                    return;
                }
                LinearLayout section = new LinearLayout(this);
                section.setOrientation(LinearLayout.VERTICAL);
                section.setPadding(0, dp(18), 0, 0);
                TextView heading = text(frames.length() == 1 ? "ВИДЕОИСТОЧНИК" : "ВЫБЕРИТЕ ПЛЕЕР / СЕРИЮ", 14, Color.WHITE, true);
                heading.setPadding(0, 0, 0, dp(8));
                section.addView(heading);
                HorizontalScrollView horizontal = new HorizontalScrollView(this);
                horizontal.setHorizontalScrollBarEnabled(false);
                LinearLayout buttons = new LinearLayout(this);
                buttons.setOrientation(LinearLayout.HORIZONTAL);
                final int vkColumns = 9;
                final int vkCellGap = dp(6);
                // The page width includes its left/right padding. Reserve a small focus margin.
                final int detailWidth = container.getWidth() > 0 ? container.getWidth() :
                    getResources().getDisplayMetrics().widthPixels;
                final int gridAvailableWidth = Math.max(1, detailWidth -
                    container.getPaddingLeft() - container.getPaddingRight() - dp(12));
                final int vkCellWidth = Math.max(1, Math.min(dp(120),
                    (gridAvailableWidth - vkColumns * vkCellGap) / vkColumns));
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_PROVIDER_GRID_SIZE available="+gridAvailableWidth+
                    " cell="+vkCellWidth+" row="+(vkColumns*(vkCellWidth+vkCellGap)));
                HorizontalScrollView vkHorizontal = new HorizontalScrollView(this);
                vkHorizontal.setHorizontalScrollBarEnabled(false);
                LinearLayout vkRows = new LinearLayout(this);
                vkRows.setOrientation(LinearLayout.VERTICAL);
                LinearLayout vkRow = null;
                int vkEpisodeNumber = 0;
                int vkCaptionCount = 0;
                int gridEpisodeNumber = 0;
                int gridCaptionCount = 0;
                int okEpisodeNumber = 0;
                int vgtrkEpisodeNumber = 0;
                for (int i = 0; i < frames.length(); i++) {
                    org.json.JSONObject frame = frames.optJSONObject(i);
                    if (frame == null) continue;
                    final int index = frame.optInt("index", -1);
                    if (index < 0) continue;
                    String provider = frame.optString("provider", "Плеер");
                    boolean alloha = frame.optBoolean("alloha", false);
                    int season = Math.max(1, frame.optInt("season", 1));
                    int episodeCount = Math.max(0, frame.optInt("episodeCount", 0));
                    if (alloha) {
                        org.json.JSONArray seasons = frame.optJSONArray("seasons");
                        if (seasons == null || seasons.length() == 0) {
                            seasons = new org.json.JSONArray();
                            org.json.JSONObject current = new org.json.JSONObject();
                            current.put("season", season);
                            current.put("episodeCount", episodeCount);
                            current.put("url", "");
                            seasons.put(current);
                        }
                        java.util.ArrayList<org.json.JSONObject> availableSeasons = new java.util.ArrayList<>();
                        for (int si = 0; si < seasons.length(); si++) {
                            org.json.JSONObject item = seasons.optJSONObject(si);
                            if (item != null && item.optInt("season", 0) > 0 && item.optInt("episodeCount", 0) > 0)
                                availableSeasons.add(item);
                        }
                        if (availableSeasons.isEmpty() && episodeCount > 0) {
                            org.json.JSONObject current = new org.json.JSONObject();
                            current.put("season", season); current.put("episodeCount", episodeCount);
                            availableSeasons.add(current);
                        }
                        if (!availableSeasons.isEmpty()) {
                            final java.util.ArrayList<org.json.JSONObject> seasonItems = availableSeasons;
                            org.json.JSONObject initialSeason = seasonItems.get(0);
                            for (org.json.JSONObject candidate : seasonItems) {
                                if (candidate.optInt("season", -1) == season) {
                                    initialSeason = candidate;
                                    break;
                                }
                            }
                            final int[] selectedSeason = {initialSeason.optInt("season", 1)};
                            final int[] selectedCount = {initialSeason.optInt("episodeCount", 0)};
                            Button seasonButton = button("СЕЗОН " + selectedSeason[0] + "  ▾", true);
                            Button episodeButton = button("ВЫБРАТЬ СЕРИЮ  ▾", false);
                            seasonButton.setTextSize(13);
                            episodeButton.setTextSize(13);
                            seasonButton.setMinWidth(dp(140));
                            episodeButton.setMinWidth(dp(180));
                            LinearLayout.LayoutParams sp = new LinearLayout.LayoutParams(-2, dp(46));
                            sp.setMargins(0, 0, dp(8), dp(8));
                            buttons.addView(seasonButton, sp);
                            LinearLayout.LayoutParams ep = new LinearLayout.LayoutParams(-2, dp(46));
                            ep.setMargins(0, 0, dp(8), dp(8));
                            buttons.addView(episodeButton, ep);
                            seasonButton.setOnClickListener(v -> {
                                String[] labels = new String[seasonItems.size()];
                                int selected = 0;
                                for (int si = 0; si < seasonItems.size(); si++) {
                                    org.json.JSONObject item = seasonItems.get(si);
                                    int sn = item.optInt("season", 1);
                                    labels[si] = "Сезон " + sn + "  ·  " + item.optInt("episodeCount", 0) + " серий";
                                    if (sn == selectedSeason[0]) selected = si;
                                }
                                new AlertDialog.Builder(this).setTitle("Выберите сезон").setSingleChoiceItems(labels, selected, (dialog, which) -> {
                                    org.json.JSONObject item = seasonItems.get(which);
                                    selectedSeason[0] = item.optInt("season", 1);
                                    selectedCount[0] = item.optInt("episodeCount", 0);
                                    seasonButton.setText("СЕЗОН " + selectedSeason[0] + "  ▾");
                                    episodeButton.setText("ВЫБРАТЬ СЕРИЮ  ▾");
                                    episodeButton.setEnabled(selectedCount[0] > 0);
                                    dialog.dismiss();
                                }).setNegativeButton("Закрыть", null).show();
                            });
                            episodeButton.setOnClickListener(v -> {
                                if (selectedCount[0] < 1) {
                                    Toast.makeText(this, "Список серий этого сезона не найден", Toast.LENGTH_LONG).show();
                                    return;
                                }
                                org.json.JSONArray episodeNumbers = null;
                                for (org.json.JSONObject seasonItem : seasonItems) {
                                    if (seasonItem.optInt("season", -1) == selectedSeason[0]) {
                                        episodeNumbers = seasonItem.optJSONArray("episodeNumbers");
                                        break;
                                    }
                                }
                                java.util.ArrayList<Integer> episodeIds = new java.util.ArrayList<>();
                                java.util.ArrayList<Long> mediaIds = new java.util.ArrayList<>();
                                org.json.JSONArray episodeItems = null;
                                for (org.json.JSONObject seasonItem : seasonItems) {
                                    if (seasonItem.optInt("season", -1) == selectedSeason[0]) {
                                        episodeItems = seasonItem.optJSONArray("episodes");
                                        break;
                                    }
                                }
                                if (episodeItems != null) {
                                    for (int ei = 0; ei < episodeItems.length(); ei++) {
                                        org.json.JSONObject episodeItem = episodeItems.optJSONObject(ei);
                                        if (episodeItem == null) continue;
                                        int number = episodeItem.optInt("episode", -1);
                                        long mediaId = episodeItem.optLong("id", -1L);
                                        if (number > 0 && mediaId > 0L) {
                                            episodeIds.add(number);
                                            mediaIds.add(mediaId);
                                        }
                                    }
                                }
                                if (episodeIds.isEmpty()) {
                                    Toast.makeText(this, "У этого сезона нет идентификаторов серий плеера", Toast.LENGTH_LONG).show();
                                    return;
                                }
                                String[] labels = new String[episodeIds.size()];
                                for (int epIndex = 0; epIndex < episodeIds.size(); epIndex++) labels[epIndex] = "Серия " + episodeIds.get(epIndex);
                                final java.util.ArrayList<Integer> selectableEpisodeIds = episodeIds;
                                final java.util.ArrayList<Long> selectableMediaIds = mediaIds;
                                new AlertDialog.Builder(this).setTitle("Сезон " + selectedSeason[0] + " — выберите серию")
                                    .setItems(labels, (dialog, which) -> {
                                        int selectedEpisode = selectableEpisodeIds.get(which);
                                        long selectedMediaId = selectableMediaIds.get(which);
                                        episodeButton.setText("СЕРИЯ " + selectedEpisode + "  ▾");
                                        startNativeAllohaEpisode(index, selectedSeason[0], selectedEpisode, selectedMediaId);
                                    }).setNegativeButton("Закрыть", null).show();
                            });
                        } else {
                            android.util.Log.w("RuFilmTV-DIAG", "Alloha season inventory unavailable; pageSeason=" + season + " episodeCount=" + episodeCount);
                        }
                        continue;
                    }
                    final String frameSource = frame.optString("src", "");
                    String label = "VK".equalsIgnoreCase(provider) ? "VK " + (++vkEpisodeNumber) : ("OK.ru".equalsIgnoreCase(provider) ? "Ok.ru " + (i + 1) : ("ВГТРК".equals(provider) ? "ВГТРК " + (i + 1) : (frames.length() == 1 ? "СМОТРЕТЬ" : provider + " " + (i + 1))));
                    Button item = button(label, false);
                    item.setTextSize(13);
                    final boolean vkGridItem = "VK".equalsIgnoreCase(provider);
                    final boolean okGridItem = "OK.ru".equalsIgnoreCase(provider);
                    final boolean vgtrkGridItem = "ВГТРК".equals(provider);
                    if (vkGridItem || okGridItem || vgtrkGridItem) {
                        final int providerEpisodeNumber = vkGridItem ? vkEpisodeNumber :
                            (okGridItem ? ++okEpisodeNumber : ++vgtrkEpisodeNumber);
                        if (gridEpisodeNumber++ % vkColumns == 0) {
                            vkRow = new LinearLayout(this);
                            vkRow.setOrientation(LinearLayout.HORIZONTAL);
                            vkRows.addView(vkRow, new LinearLayout.LayoutParams(-2, -2));
                        }
                        LinearLayout cell = new LinearLayout(this);
                        cell.setOrientation(LinearLayout.VERTICAL);
                        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(vkCellWidth, -2);
                        cp.setMargins(0, 0, vkCellGap, dp(8));
                        vkRow.addView(cell, cp);
                        item.setMinWidth(0);
                        item.setMinimumWidth(0);
                        item.setTextSize(13);
                        item.setSingleLine(false);
                        item.setMaxLines(2);
                        item.setGravity(Gravity.CENTER);
                        item.setPadding(dp(2), dp(2), dp(2), dp(2));
                        item.setEllipsize(android.text.TextUtils.TruncateAt.END);
                        item.setText(nativeVkTwoLineLabel(label, ""));
                        cell.addView(item, new LinearLayout.LayoutParams(-1, dp(52)));
                        String episodeCaption = frame.optString("episodeCaption", "").trim();
                        if (episodeCaption.isEmpty()) episodeCaption = "Серия " + providerEpisodeNumber;
                        else {
                            gridCaptionCount++;
                            if (vkGridItem) vkCaptionCount++;
                        }
                        TextView caption = text(episodeCaption, 12, 0xffc9c9c9, false);
                        caption.setGravity(Gravity.CENTER);
                        caption.setMaxLines(2);
                        caption.setEllipsize(android.text.TextUtils.TruncateAt.END);
                        caption.setFocusable(false);
                        caption.setPadding(dp(2), dp(3), dp(2), 0);
                        cell.addView(caption, new LinearLayout.LayoutParams(-1, dp(36)));
                    } else {
                        final boolean renItem = "РЕН ТВ".equals(provider);
                        item.setMinWidth(dp(renItem ? 150 : 120));
                        if (renItem) {
                            item.setSingleLine(false);
                            item.setMaxLines(2);
                            item.setGravity(Gravity.CENTER);
                            item.setText(nativeVkTwoLineLabel(label, ""));
                        }
                        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-2, dp(renItem ? 52 : 46));
                        bp.setMargins(0, 0, dp(8), 0);
                        buttons.addView(item, bp);
                    }
                    item.setOnClickListener(v -> {
                        if ("RUTUBE".equals(provider)) {
                            galleryStartRutube(frameSource);
                            return;
                        }
                        if ("Первый канал".equals(provider)) {
                            if(isGalleryFirstChannelPage(frameSource)) {
                                clearCapturedMediaForNativeSelection();
                                galleryStartFirstChannel(frameSource);
                            }
                            return;
                        }
                        if ("РЕН ТВ".equals(provider)) {
                            showNativeRenOfficialEmbed(frameSource, item, label);
                            return;
                        }
                        if ("VK".equalsIgnoreCase(provider)) {
                            if (nativePlayerLaunching || web == null) return;
                            startNativeVkFrame(index, frameSource);
                            if (nativeVkReloadToken.isEmpty() && nativeVkExitQueuedIndex < 0 &&
                                    nativeVkSelectionToken.isEmpty()) return;
                            nativeVkPendingButton = item;
                            nativeVkPendingLabel = label;
                            selectNativeVkStatusButton(item, label);
                            return;
                        }
                        if ("OK.ru".equalsIgnoreCase(provider)) {
                            if (nativePlayerLaunching) return;
                            item.setEnabled(false);
                            item.setText(nativeVkTwoLineLabel(label, "ПОДКЛЮЧЕНИЕ…"));
                            startNativeFrameSource(index, provider);
                            item.postDelayed(() -> {
                                if (item.getParent() != null) {
                                    item.setEnabled(true);
                                    item.setText(nativeVkTwoLineLabel(label, ""));
                                }
                            }, 25000L);
                            return;
                        }
                        item.setEnabled(false);
                        item.setText(vgtrkGridItem ? nativeVkTwoLineLabel(label, "ПОДКЛЮЧЕНИЕ…") : "ПОДКЛЮЧЕНИЕ…");
                        startNativeFrameSource(index, provider);
                        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                            if (item.getParent() != null && !item.isEnabled()) {
                                item.setEnabled(true);
                                item.setText(vgtrkGridItem ? nativeVkTwoLineLabel(label, "ПОВТОРИТЬ") : "ПОВТОРИТЬ");
                            }
                        }, 30000L);
                    });
                }
                if (buttons.getChildCount() > 0) {
                    horizontal.addView(buttons);
                    section.addView(horizontal);
                }
                if (gridEpisodeNumber > 0) {
                    vkHorizontal.addView(vkRows);
                    section.addView(vkHorizontal);
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_PROVIDER_EPISODE_GRID columns="+vkColumns+
                        " episodes="+gridEpisodeNumber+" labels="+gridCaptionCount+
                        " vk="+vkEpisodeNumber+" ok="+okEpisodeNumber+" vgtrk="+vgtrkEpisodeNumber);
                    if (vkEpisodeNumber > 0)
                        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_EPISODE_GRID columns="+vkColumns+
                            " episodes="+vkEpisodeNumber+" labels="+vkCaptionCount);
                }
                for (int childIndex = container.getChildCount() - 1; childIndex >= 0; childIndex--) {
                    View existing = container.getChildAt(childIndex);
                    if ("rf-native-alloha-chooser".equals(existing.getTag())) container.removeViewAt(childIndex);
                }
                section.setTag("rf-native-alloha-chooser");
                nativeEpisodeOptionsView = section;
                container.addView(section);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER frames=" + frames.length());
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_TIMING renderMs="+
                    (android.os.SystemClock.elapsedRealtime()-chooserStart));
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV", "Native frame chooser parse failed", e);
            }
        }));
    }

    private void startNativeAllohaEpisode(int frameIndex, int season, int episode, long mediaId) {
        if (web == null || frameIndex < 0 || season < 1 || episode < 1) return;
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("AllohaTV");
        armMxPlayIntent();
        final String js = "(function(idx,season,episode){try{" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var f=root.querySelectorAll('iframe')[idx];if(!f)return 'missing';" +
          "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
          "if(!u.searchParams.has('token_movie')&&!/alloha|stravers|quartz/i.test(u.hostname))return 'not-alloha';" +
          "u.searchParams.set('season',String(season));u.searchParams.set('episode',String(episode));" +
          "f.src=u.toString();return 'selected:'+season+':'+episode;" +
          "}catch(e){return 'error:'+String(e);}})("+frameIndex+","+season+","+episode+")";
        web.evaluateJavascript(js, result -> {
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_EPISODE season=" + season + " episode=" + episode + " result=" + result);
            if (result == null || !result.contains("selected:")) {
                mxPlayIntentUntil = 0L;
                mxOfferTriggered = false;
                Toast.makeText(this, "Не удалось выбрать серию AllohaTV", Toast.LENGTH_LONG).show();
            } else {
                selectedNativeEpisodeLabel = season + " сезон, " + episode + " серия";
                Toast.makeText(this, "Запускаем " + selectedNativeEpisodeLabel + "…", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void startNativeVgtrkFrame(int frameIndex) {
        if (web == null || nativePlayerLaunching) return;
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("ВГТРК");
        nativeVgtrkSelectionPage = web.getUrl();
        final String selection = java.util.UUID.randomUUID().toString();
        nativeVgtrkSelectionToken = selection;
        final String js = "(function(idx,sel){try{" +
            "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var f=root.querySelectorAll('iframe')[idx];if(!f)return 'missing';" +
            "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
            "if(u.hostname!=='player.vgtrk.com'&&u.hostname!=='player.smotrim.ru')return 'wrong-provider';" +
            "function notify(){try{f.contentWindow.postMessage({__rfVgtrkSelection:sel},'https://player.smotrim.ru');}catch(e){}}" +
            "f.addEventListener('load',notify,{once:true});notify();[250,1000,3000].forEach(function(ms){setTimeout(notify,ms);});return 'selected';" +
            "}catch(e){return 'error';}})("+frameIndex+","+org.json.JSONObject.quote(selection)+")";
        web.evaluateJavascript(js, result -> {
            if (!selection.equals(nativeVgtrkSelectionToken)) return;
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VGTRK_SELECTED index=" + frameIndex + " result=" + result);
            if (result == null || !result.contains("selected")) {
                nativeVgtrkSelectionToken = "";
                Toast.makeText(this, "Не удалось выбрать ВГТРК", Toast.LENGTH_LONG).show();
            }
        });
        web.postDelayed(() -> {
            if (!selection.equals(nativeVgtrkSelectionToken)) return;
            nativeVgtrkSelectionToken = "";
            android.util.Log.w("RuFilmTV-DIAG", "NATIVE_VGTRK_MASTER_TIMEOUT");
            Toast.makeText(this, "ВГТРК: поток не получен. Повторите попытку.", Toast.LENGTH_LONG).show();
        }, 25000L);
    }

    private void stopNativeOkOriginal() {
        if (web == null || nativeOkDashFrameIndex < 0 || nativeOkDashSelectionToken.isEmpty() ||
                !java.util.Objects.equals(nativeOkDashSelectionPage, web.getUrl())) return;
        final String js = "(function(i,t){try{" +
            "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var f=root.querySelectorAll('iframe')[i];if(!f)return false;" +
            "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
            "if(!/(^|\\.)(ok\\.ru|odnoklassniki\\.ru)$/.test(u.hostname))return false;" +
            "f.contentWindow.postMessage({__rfOkDashStop:t},u.origin);return true;" +
            "}catch(e){return false;}})("+nativeOkDashFrameIndex+","+org.json.JSONObject.quote(nativeOkDashSelectionToken)+")";
        web.evaluateJavascript(js, null);
    }

    private void unloadNativeOkOriginal() {
        if (web == null || nativeOkDashFrameIndex < 0 || nativeOkDashSelectionToken.isEmpty() ||
                !java.util.Objects.equals(nativeOkDashSelectionPage, web.getUrl())) return;
        final String js = "(function(i){try{" +
            "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var f=root.querySelectorAll('iframe')[i];if(!f)return false;" +
            "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
            "if(!/(^|\\.)(ok\\.ru|odnoklassniki\\.ru)$/.test(u.hostname))return false;" +
            "if(!f.hasAttribute('srcdoc'))f.setAttribute('srcdoc','');return true;" +
            "}catch(e){return false;}})("+nativeOkDashFrameIndex+")";
        web.evaluateJavascript(js, result -> android.util.Log.i("RuFilmTV-DIAG", "NATIVE_OK_ORIGINAL_UNLOADED result=" + result));
    }

    private void startNativeOkDashFrame(int frameIndex) {
        if (web == null || nativePlayerLaunching) return;
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("OK.ru");
        nativeOkDashSelectionPage = web.getUrl();
        nativeOkDashSelectionGeneration = mediaCaptureGeneration;
        nativeOkDashFrameIndex = frameIndex;
        nativeOkHandoffStarted = false;
        nativeOkDashDelivered = false;
        nativeOkDashExpired = false;
        final String selection = java.util.UUID.randomUUID().toString();
        nativeOkDashSelectionToken = selection;
        final String js = "(function(idx,sel){try{" +
            "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var f=root.querySelectorAll('iframe')[idx];if(!f)return 'missing';" +
            "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
            "if(!/(^|\\.)(ok\\.ru|odnoklassniki\\.ru)$/.test(u.hostname))return 'wrong-provider';" +
            "function notify(){try{f.contentWindow.postMessage({__rfOkDashSelection:sel},u.origin);}catch(e){}}" +
            "f.addEventListener('load',function(){notify();[250,1000,3000].forEach(function(ms){setTimeout(notify,ms);});},{once:true});" +
            "u.searchParams.set('autoplay','0');u.searchParams.set('auto_play','0');f.removeAttribute('srcdoc');f.src=u.href;[500,1500,4000,8000].forEach(function(ms){setTimeout(notify,ms);});return 'selected';" +
            "}catch(e){return 'error';}})("+frameIndex+","+org.json.JSONObject.quote(selection)+")";
        web.evaluateJavascript(js, result -> {
            if (!selection.equals(nativeOkDashSelectionToken)) return;
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_OK_DASH_SELECTED index=" + frameIndex + " result=" + result);
            if (result == null || !result.contains("selected")) {
                nativeOkDashSelectionToken = "";
                Toast.makeText(this, "Не удалось выбрать OK.ru", Toast.LENGTH_LONG).show();
                return;
            }
            startOkRuExtractorOrFallback(frameIndex, selection);
        });
        web.postDelayed(() -> {
            if (!selection.equals(nativeOkDashSelectionToken) || nativeOkDashDelivered || nativeOkHandoffStarted || nativeOkDashExpired) return;
            failNativeOkMetadataSelection(selection);
        }, 75000L);
    }

    // Use only structured metadata explicitly published by the selected embed.
    // Do not reconstruct signed fragments, request private APIs or manufacture tokens.
    private static final class NativeVkSource {
        final String url, mime;
        NativeVkSource(String u, String m) { url=u; mime=m; }
    }

    private NativeVkSource findNativeVkPublicSource(Object node, String owner, String id, int depth, int[] budget, boolean dash) {
        if (node == null || depth > 24 || --budget[0] < 0) return null;
        if (node instanceof org.json.JSONObject) {
            org.json.JSONObject o = (org.json.JSONObject) node;
            if (o.optBoolean("is_private", false) || o.optInt("is_private", 0) != 0 ||
                o.optBoolean("is_restricted", false) || o.optInt("is_restricted", 0) != 0 ||
                o.optBoolean("is_drm", false) || o.optInt("is_drm", 0) != 0 ||
                o.has("drm") || o.has("license_url") || o.has("access_key") ||
                (o.has("can_play") && (!o.optBoolean("can_play", true) || "0".equals(o.optString("can_play"))))) return null;
            // Public schema.org metadata can explicitly advertise a direct source.
            // Require exact embed identity, a standard HTTPS URL without session parameters,
            // and an explicit video/manifest type. Never infer a URL from a video identifier.
            if ("VideoObject".equals(o.optString("@type")) && isNativeVkEmbed(o.optString("embedUrl"))) {
                Uri linked = Uri.parse(o.optString("embedUrl"));
                if (owner.equals(linked.getQueryParameter("oid")) && id.equals(linked.getQueryParameter("id"))) {
                    String direct = o.optString("contentUrl", "");
                    if (isNativeVkPublicMediaUrl(direct)) {
                        Uri u = Uri.parse(direct);
                        String mime = o.optString("encodingFormat", "");
                        String path = u.getPath() == null ? "" : u.getPath().toLowerCase(java.util.Locale.ROOT);
                        if (u.getEncodedQuery() == null && u.getFragment() == null &&
                            (dash ? ("application/dash+xml".equalsIgnoreCase(mime) || path.endsWith(".mpd"))
                                  : ("video/mp4".equalsIgnoreCase(mime) || path.endsWith(".mp4")))) {
                            return new NativeVkSource(direct, dash ? "application/dash+xml" : "video/mp4");
                        }
                    }
                }
            }
            if (owner.equals(o.optString("owner_id")) && id.equals(o.optString("id"))) {
                org.json.JSONObject files = o.optJSONObject("files");
                if (files != null && o.optLong("duration", 0L) > 0L) {
                    String[] keys = dash
                        ? new String[]{"dash", "dash_manifest_url", "dash_url"}
                        : new String[]{"mp4_720", "mp4_480", "mp4_360", "mp4_1080", "mp4_240", "mp4_144"};
                    for (String key : keys) {
                        String url = files.optString(key, "");
                        if (isNativeVkPublicMediaUrl(url)) return new NativeVkSource(url,
                            dash ? "application/dash+xml" : "video/mp4");
                    }
                }
            }
            java.util.Iterator<String> keys = o.keys();
            while (keys.hasNext() && budget[0] > 0) {
                String key = keys.next();
                if (java.util.Arrays.asList("ads", "ad", "advertisement", "trailer", "preroll", "recommendations").contains(key.toLowerCase(java.util.Locale.ROOT))) continue;
                NativeVkSource found = findNativeVkPublicSource(o.opt(key), owner, id, depth + 1, budget, dash);
                if (found != null) return found;
            }
        } else if (node instanceof org.json.JSONArray) {
            org.json.JSONArray array = (org.json.JSONArray) node;
            for (int i=0; i<array.length() && budget[0]>0; i++) {
                NativeVkSource found = findNativeVkPublicSource(array.opt(i), owner, id, depth + 1, budget, dash);
                if (found != null) return found;
            }
        }
        return null;
    }

    private NativeVkSource chooseNativeVkSource(Object root, String owner, String id, String userAgent) {
        NativeVkSource dash = findNativeVkPublicSource(root, owner, id, 0, new int[]{50000}, true);
        if (dash != null && validateNativeVkDash(dash.url, userAgent)) return dash;
        return findNativeVkPublicSource(root, owner, id, 0, new int[]{50000}, false);
    }

    // Validate a provider-published manifest without replaying browser credentials,
    // signed fragments from a HAR, or modifying the provider's manifest.
    private boolean validateNativeVkDash(String url, String userAgent) {
        return validateNativeVkDash(url,userAgent,false);
    }

    // Cache directives describe storage, not authorization. For a fresh,
    // explicitly observed request, verify the actual anonymous response.
    private boolean validateNativeVkDash(String url, String userAgent, boolean observedAnonymous) {
        javax.net.ssl.HttpsURLConnection c = null;
        try {
            if (!isNativeVkPublicMediaUrl(url)) return false;
            if(observedAnonymous && java.net.CookieHandler.getDefault()!=null){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY138_DASH_REJECT reason=global-cookie-handler");
                return false;
            }
            c = (javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();
            if(observedAnonymous)c.setUseCaches(false);
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(10000);
            c.setReadTimeout(12000);
            c.setRequestProperty("Accept", "application/dash+xml");
            if (userAgent != null && !userAgent.isEmpty()) c.setRequestProperty("User-Agent", userAgent);
            int code = c.getResponseCode();
            String type = c.getContentType();
            String cache = c.getHeaderField("Cache-Control");
            String mimeClass = type == null ? "missing" :
                ("application/dash+xml".equalsIgnoreCase(type.split(";", 2)[0].trim()) ? "dash" :
                (type.toLowerCase(java.util.Locale.ROOT).startsWith("text/html") ? "html" : "other"));
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_DASH_RESPONSE status="+code+
                " mime="+mimeClass+" cachePresent="+(cache!=null)+
                " setsCookie="+(c.getHeaderField("Set-Cookie")!=null));
            // Never persist or replay response cookies. An anonymous HTTP 200
            // is not an authorization failure simply because caching is private.
            String policy = cache == null ? "" : cache.toLowerCase(java.util.Locale.ROOT);
            if(observedAnonymous){
                if(code!=200||c.getHeaderField("WWW-Authenticate")!=null||
                    c.getHeaderField("Proxy-Authenticate")!=null){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY138_DASH_REJECT reason=http-or-auth status="+code);
                    return false;
                }
                android.util.Log.i("RuFilmTV-DIAG","GALLERY138_DASH_ANONYMOUS_RESPONSE status=200"+
                    " privateCache="+policy.contains("private")+
                    " setsCookie="+(c.getHeaderField("Set-Cookie")!=null));
            }else if (!java.util.Arrays.asList(policy.replace(" ","").split(",")).contains("public") ||
                    policy.contains("private") || policy.contains("no-store") ||
                    c.getHeaderField("Set-Cookie") != null) {
                android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DASH_REJECT reason=non-public-response status="+code);
                return false;
            }
            if (code != 200 || type == null ||
                    !"application/dash+xml".equalsIgnoreCase(type.split(";", 2)[0].trim())) {
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_DASH_REJECT response=" + code);
                return false;
            }
            byte[] manifest;
            try (java.io.InputStream in = c.getInputStream(); java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream()) {
                byte[] b = new byte[8192]; int n;
                while ((n=in.read(b)) != -1) {
                    if (out.size()+n > 1024*1024) return false;
                    out.write(b,0,n);
                }
                manifest = out.toByteArray();
            }
            String xml = new String(manifest, java.nio.charset.StandardCharsets.UTF_8);
            String lower = xml.toLowerCase(java.util.Locale.ROOT);
            if (lower.contains("<!doctype") || lower.contains("<!entity")) return false;
            org.xmlpull.v1.XmlPullParser p = android.util.Xml.newPullParser();
            p.setFeature(org.xmlpull.v1.XmlPullParser.FEATURE_PROCESS_DOCDECL, false);
            p.setInput(new java.io.StringReader(xml));
            boolean root = false, video = false, audio = false, segmentBase=false;
            String adaptation = "";
            int nodes=0;
            for (int e=p.getEventType(); e!=org.xmlpull.v1.XmlPullParser.END_DOCUMENT; e=p.next()) {
                if (++nodes > 30000 || p.getDepth() > 40) return false;
                if (e==org.xmlpull.v1.XmlPullParser.START_TAG) {
                    String name=p.getName();
                    if (!root) {
                        if (!"MPD".equals(name)) return false;
                        root=true;
                    }
                    if ("ContentProtection".equalsIgnoreCase(name) || "pssh".equalsIgnoreCase(name)) {
                        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DASH_REJECT reason=protected");
                        return false;
                    }
                    if("SegmentBase".equals(name))segmentBase=true;
                    if ("AdaptationSet".equals(name)) {
                        adaptation = "";
                        String m=p.getAttributeValue(null,"mimeType"), t=p.getAttributeValue(null,"contentType");
                        if ("video".equals(t) || (m!=null && m.startsWith("video/"))) adaptation="video";
                        else if ("audio".equals(t) || (m!=null && m.startsWith("audio/"))) adaptation="audio";
                    } else if ("Representation".equals(name)) {
                        String m=p.getAttributeValue(null,"mimeType"), codecs=p.getAttributeValue(null,"codecs");
                        video |= "video".equals(adaptation) || (m!=null && m.startsWith("video/"));
                        audio |= "audio".equals(adaptation) || (m!=null && m.startsWith("audio/"));
                        if (codecs!=null) for (String codec : codecs.toLowerCase(java.util.Locale.ROOT).split(",")) {
                            codec=codec.trim();
                            video |= codec.startsWith("avc") || codec.startsWith("hvc") || codec.startsWith("hev") ||
                                codec.startsWith("vp9") || codec.startsWith("vp09") || codec.startsWith("av01");
                            audio |= codec.startsWith("mp4a") || codec.startsWith("opus");
                        }
                    }
                } else if (e==org.xmlpull.v1.XmlPullParser.END_TAG && "AdaptationSet".equals(p.getName())) adaptation="";
            }
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_DASH_VALIDATION video=" + video + " audio=" + audio);
            if(observedAnonymous)android.util.Log.i("RuFilmTV-DIAG","GALLERY139_VK_DASH_STRUCTURE segmentBase="+segmentBase);
            return root && video && audio;
        } catch (Exception e) {
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_DASH_REJECT " + e.getClass().getSimpleName());
            return false;
        } finally { if(c!=null)c.disconnect(); }
    }

    private String nativeVkHtmlAttribute(String attrs, String key) {
        java.util.regex.Matcher m = java.util.regex.Pattern.compile(
            "(?:^|\\s)" + java.util.regex.Pattern.quote(key) +
            "\\s*=\\s*(?:\"([^\"]*)\"|'([^']*)'|([^\\s\"'=<>\u0060]+))",
            java.util.regex.Pattern.CASE_INSENSITIVE).matcher(attrs);
        if (!m.find()) return "";
        for (int i=1; i<=3; i++) if (m.group(i)!=null) return m.group(i);
        return "";
    }

    private NativeVkSource readNativeVkPublicAlternate(String html, String userAgent) {
        // Restrict discovery to explicit head link relations. Ignore scripts,
        // comments and templates rather than searching arbitrary URL strings.
        java.util.regex.Matcher head = java.util.regex.Pattern.compile(
            "<head\\b[^>]*>(.*?)</head\\s*>", java.util.regex.Pattern.CASE_INSENSITIVE |
            java.util.regex.Pattern.DOTALL).matcher(html);
        if (!head.find()) return null;
        String content = head.group(1).replaceAll("(?is)<!--.*?-->|<(script|style|template)\\b[^>]*>.*?</\\1\\s*>", "");
        java.util.regex.Matcher links = java.util.regex.Pattern.compile(
            "<link\\b([^>]*?)>", java.util.regex.Pattern.CASE_INSENSITIVE).matcher(content);
        int candidates=0;
        while (links.find() && candidates<16) {
            String attrs=links.group(1);
            String rel=nativeVkHtmlAttribute(attrs,"rel");
            if (!java.util.Arrays.asList(rel.toLowerCase(java.util.Locale.ROOT).split("\\s+")).contains("alternate")) continue;
            String mime=nativeVkHtmlAttribute(attrs,"type").split(";",2)[0].trim();
            if (!"application/dash+xml".equalsIgnoreCase(mime) && !"video/mp4".equalsIgnoreCase(mime)) continue;
            candidates++;
            String url=nativeVkHtmlAttribute(attrs,"href");
            if (!isNativeVkPublicMediaUrl(url)) continue;
            Uri parsed=Uri.parse(url);
            if (parsed.getEncodedQuery()!=null || parsed.getFragment()!=null) continue;
            if ("application/dash+xml".equalsIgnoreCase(mime) && validateNativeVkDash(url,userAgent)) {
                android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_ALTERNATE format=dash");
                return new NativeVkSource(url,"application/dash+xml");
            }
            // Do not launch an unvalidated MP4 discovered in an HTML link.
        }
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_ALTERNATE candidates="+candidates+" source=none");
        return null;
    }

    private NativeVkSource readNativeVkPublicMetadata(String embed, String userAgent) {
        javax.net.ssl.HttpsURLConnection c = null;
        try {
            if (!isNativeVkEmbed(embed)) return null;
            Uri selected = Uri.parse(embed);
            c = (javax.net.ssl.HttpsURLConnection)new java.net.URL(embed).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(10000);
            c.setReadTimeout(12000);
            c.setRequestProperty("Accept", "text/html,application/json");
            if (userAgent != null && !userAgent.isEmpty()) c.setRequestProperty("User-Agent", userAgent);
            int status = c.getResponseCode();
            String responseType = c.getContentType();
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_METADATA_HTTP status=" + status +
                " mime=" + (responseType == null ? "unknown" : responseType.split(";", 2)[0]));
            if (status != 200) return null;
            String body;
            try (java.io.InputStream in = c.getInputStream(); java.io.ByteArrayOutputStream out = new java.io.ByteArrayOutputStream()) {
                byte[] b = new byte[8192]; int n;
                while ((n=in.read(b)) != -1) {
                    if (out.size()+n > 4*1024*1024) return null;
                    out.write(b,0,n);
                }
                body = out.toString("UTF-8");
            }
            String owner = selected.getQueryParameter("oid"), id = selected.getQueryParameter("id");
            String type = c.getContentType();
            if (type != null && type.toLowerCase(java.util.Locale.ROOT).startsWith("application/json")) {
                Object root = new org.json.JSONTokener(body).nextValue();
                return chooseNativeVkSource(root, owner, id, userAgent);
            }
            int[] budget = new int[]{50000};
            // HTML permits quoted and unquoted attribute values and MIME parameters.
            java.util.regex.Matcher scripts = java.util.regex.Pattern.compile(
                "<script\\b([^>]*?)>(.*?)</script\\s*>",
                java.util.regex.Pattern.CASE_INSENSITIVE | java.util.regex.Pattern.DOTALL).matcher(body);
            int scriptCount = 0, parsedCount = 0, totalScripts = 0;
            while (scripts.find() && budget[0] > 0) {
                totalScripts++;
                String scriptType = nativeVkHtmlAttribute(scripts.group(1), "type").split(";", 2)[0].trim();
                if (!"application/json".equalsIgnoreCase(scriptType) &&
                    !"application/ld+json".equalsIgnoreCase(scriptType)) continue;
                scriptCount++;
                try {
                    if (--budget[0] < 0) break;
                    Object json = new org.json.JSONTokener(scripts.group(2)).nextValue();
                    parsedCount++;
                    NativeVkSource found = chooseNativeVkSource(json, owner, id, userAgent);
                    if (found != null) return found;
                } catch (org.json.JSONException ignored) {}
            }
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_METADATA_STRUCTURED scripts=" + scriptCount + " parsed=" + parsedCount + " totalScripts=" + totalScripts + " source=none");
            // Only an explicitly advertised alternative representation of the
            // selected public embed document is eligible, never a URL found
            // inside executable code, an ad, or a session-bound request.
            NativeVkSource alternate = readNativeVkPublicAlternate(body, userAgent);
            if (alternate != null) return alternate;
        } catch (Exception e) {
            android.util.Log.w("RuFilmTV-DIAG", "NATIVE_VK_METADATA_READ_FAILED " + e.getClass().getSimpleName());
        } finally { if (c != null) c.disconnect(); }
        return null;
    }

    private Button nativeVkPendingButton;
    private String nativeVkPendingLabel = "";
    private Button nativeVkStatusButton;
    private String nativeVkStatusLabel = "";
    private int nativeVkButtonState = 0;
    private android.content.res.ColorStateList nativeVkOriginalTint;
    private android.content.res.ColorStateList nativeVkOriginalTextColors;

    // Keep the title and status on separate lines within the fixed-size VK cell.
    private CharSequence nativeVkTwoLineLabel(String label, String status) {
        String second = status.isEmpty() ? " " : status;
        android.text.SpannableString value = new android.text.SpannableString(label + "\n" + second);
        value.setSpan(new android.text.style.RelativeSizeSpan(0.70f),
            label.length()+1, value.length(), android.text.Spanned.SPAN_EXCLUSIVE_EXCLUSIVE);
        return value;
    }

    private void selectNativeVkStatusButton(Button item, String label) {
        if (nativeVkStatusButton != null && nativeVkStatusButton != item) {
            nativeVkStatusButton.setEnabled(true);
            nativeVkStatusButton.setText(nativeVkTwoLineLabel(nativeVkStatusLabel, ""));
            nativeVkStatusButton.setBackgroundTintList(nativeVkOriginalTint);
            nativeVkStatusButton.setTextColor(nativeVkOriginalTextColors);
        }
        if (nativeVkStatusButton != item) {
            nativeVkOriginalTint = item.getBackgroundTintList();
            nativeVkOriginalTextColors = item.getTextColors();
        }
        nativeVkStatusButton = item;
        nativeVkStatusLabel = label;
        setNativeVkButtonState(1);
    }

    private void setNativeVkButtonState(int state) {
        Button item = nativeVkStatusButton;
        if (item == null || item.getParent() == null) return;
        nativeVkButtonState = state;
        item.setEnabled(state != 1);
        item.setText(nativeVkTwoLineLabel(nativeVkStatusLabel, state == 1 ? "ПОДКЛЮЧЕНИЕ…" :
            state == 2 ? "ПОДКЛЮЧЕНО" : "НЕ ПОДКЛЮЧЕНО"));
        item.setBackgroundTintList(android.content.res.ColorStateList.valueOf(
            state == 1 ? 0xfff4c542 : state == 2 ? 0xff218838 : 0xffb32636));
        item.setTextColor(state == 1 ? 0xff171717 : Color.WHITE);
    }

    public static void reportNativeVkButtonState(String selection, boolean success) {
        MainActivity a = rufilmActiveInstance;
        if (a == null || selection == null || selection.isEmpty()) return;
        a.runOnUiThread(() -> {
            if (selection.equals(a.nativeVkSelectionToken))
                a.setNativeVkButtonState(success ? 2 : 3);
        });
    }

    // All callers are on the UI thread and belong to the current selection.
    private void finishNativeVkButton() {
        Button item = nativeVkPendingButton;
        String label = nativeVkPendingLabel;
        nativeVkPendingButton = null;
        nativeVkPendingLabel = "";
        if (item != null && item.getParent() != null) {
            if (item != nativeVkStatusButton || nativeVkButtonState == 0) {
                item.setEnabled(true);
                item.setText(nativeVkTwoLineLabel(label, ""));
            }
        }
    }

    // The selected frame may advertise a standard, independently public MPD.
    // Do not copy request cookies, authorization, referer headers or signed URLs.
    // Gallery137: an observed DASH request is only a candidate, never proof of access.
    // Do not import a HAR URL, replay a session, copy credentials, or modify a URL.
    private boolean considerGallery137PublicDash(WebResourceRequest request){
        try{
            Uri u=request.getUrl();
            String path=u.getPath();
            boolean extension=path!=null&&path.toLowerCase(java.util.Locale.ROOT).endsWith(".mpd");
            // Candidate discovery is independent of the numeric type parameter.
            // An unchanged, fresh URL must still pass anonymous HTTP/MIME/XML checks.
            String host=u.getHost()==null?"":u.getHost().toLowerCase(java.util.Locale.ROOT);
            final boolean knownRootHost=host.matches("vkvd[0-9]+[.]okcdn[.]ru")||
                host.matches("vk[0-9]+-[0-9]+[.]vkuser[.]net")||
                host.matches("vkvsd[0-9]+[.]okcdn[.]ru");
            final boolean manifestPath=host.matches("vkvsd[0-9]+[.]okcdn[.]ru")&&
                path!=null&&path.matches("/dash/stream_[0-9]+/stream[.]manifest(?:/.*)?")&&
                u.getEncodedQuery()==null;
            final boolean rootCandidate=knownRootHost&&"/".equals(path)&&
                u.getQueryParameter("id")!=null&&!u.getQueryParameter("id").isEmpty()&&
                !gallery134IsFullMp4Shape(u.toString());
            final boolean queryDash="https".equalsIgnoreCase(u.getScheme())&&
                u.getUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                (rootCandidate||manifestPath)&&
                u.getQueryParameter("bytes")==null&&u.getQueryParameter("range")==null&&
                u.getFragment()==null;
            boolean advertised=false,credentials=false,hasRange=false;
            String ref=null;
            java.util.Map<String,String> headers=request.getRequestHeaders();
            if(headers!=null)for(java.util.Map.Entry<String,String> entry:headers.entrySet()){
                String key=entry.getKey(),value=entry.getValue();
                if(key==null)continue;
                if("Referer".equalsIgnoreCase(key))ref=value;
                if("Range".equalsIgnoreCase(key)&&value!=null&&!value.isEmpty())hasRange=true;
                if("Accept".equalsIgnoreCase(key)&&value!=null&&
                    value.toLowerCase(java.util.Locale.ROOT).contains("application/dash+xml"))advertised=true;
                if(("Cookie".equalsIgnoreCase(key)||"Authorization".equalsIgnoreCase(key)||
                    "Proxy-Authorization".equalsIgnoreCase(key))&&value!=null&&!value.isEmpty())credentials=true;
            }
            if(!extension&&!advertised&&!queryDash)return false;
            if(!"GET".equalsIgnoreCase(request.getMethod())||hasRange)return false;
            String url=u.toString();
            // Preserve the previous compatible request path. This branch is for
            // DASH candidates previously rejected before the native player opened.
            if(isNativeVkSourceCandidate(url,ref))return false;
            if(credentials||!isNativeVkPublicMediaUrl(url)||(!queryDash&&u.getEncodedQuery()!=null)||
                u.getFragment()!=null||(u.getPort()!=-1&&u.getPort()!=443)||
                (isAdRequest(url)&&!isRuFilmMediaRequest(url))){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_SKIP reason=not-eligible");
                return true;
            }
            final String token=nativeVkSelectionToken,embed=nativeVkSelectedEmbed,page=nativeVkSelectionPage;
            final long generation=mediaCaptureGeneration;
            if(!nativeVkConnectionOpen()||token.isEmpty()||nativeVkHandoffStarted||
                !nativeVkFrameIsolated||!isNativeVkEmbed(embed)||ref==null||
                !java.util.Objects.equals(page,cachedWebViewUrl)||
                System.currentTimeMillis()>mxPlayIntentUntil)return true;
            Uri selected=Uri.parse(embed),referer=Uri.parse(ref);
            String refPath=referer.getPath();
            boolean originOnly=(refPath==null||refPath.isEmpty()||"/".equals(refPath))&&
                referer.getEncodedQuery()==null&&referer.getFragment()==null;
            boolean sameEpisode=isNativeVkEmbed(ref)&&
                java.util.Objects.equals(selected.getQueryParameter("oid"),referer.getQueryParameter("oid"))&&
                java.util.Objects.equals(selected.getQueryParameter("id"),referer.getQueryParameter("id"));
            if(!"https".equalsIgnoreCase(referer.getScheme())||referer.getUserInfo()!=null||
                (referer.getPort()!=-1&&referer.getPort()!=443)||
                !java.util.Objects.equals(selected.getHost(),referer.getHost())||
                (!sameEpisode&&!originOnly)){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_SKIP reason=selection-or-referer");
                return true;
            }
            synchronized(nativeVkPublicChecks){
                if(!token.equals(nativeVkSelectionToken)||nativeVkPublicChecks.size()>=3||
                    !nativeVkPublicChecks.add(url))return true;
            }
            android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_CHECK_START extension="+extension+
                " advertised="+advertised+" originOnly="+originOnly);
            if(queryDash){
                synchronized(mediaCaptureLock){
                    if(!token.equals(nativeVkSelectionToken))return true;
                    gallery135ResetIfNeeded(token);
                    gallery135Pending++;
                    if(gallery135ProbeUntil==0L)
                        gallery135ProbeUntil=android.os.SystemClock.elapsedRealtime()+12000L;
                }
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
                    if(token.equals(nativeVkSelectionToken))maybeOfferMxPlayer(0L);
                },12100L);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY139_VK_QUERY_DASH_CANDIDATE");
                android.util.Log.i("RuFilmTV-DIAG","GALLERY140_VK_MANIFEST_CANDIDATE root="+rootCandidate+
                    " streamManifest="+manifestPath);
            }
            new Thread(()->{
                // Fresh observed URL, unchanged, with no credentials or cookie jar.
                // Validate MIME, XML, video+audio and reject protected manifests.
                boolean valid=validateNativeVkDash(url,null,true);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY138_DASH_VALIDATION_RESULT valid="+valid);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_CHECK_RESULT valid="+valid);
                if(queryDash){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY139_VK_QUERY_DASH_VALIDATED valid="+valid);
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY140_VK_MANIFEST_VALIDATED valid="+valid);
                }
                if(!valid&&!queryDash)return;
                runOnUiThread(()->{
                    if(queryDash){
                        synchronized(mediaCaptureLock){
                            if(token.equals(gallery135Selection)&&gallery135Pending>0)gallery135Pending--;
                        }
                        if(!valid){
                            if(token.equals(nativeVkSelectionToken))maybeOfferMxPlayer(0L);
                            return;
                        }
                    }
                    if(web==null||isFinishing()||isDestroyed()||nativePlayerLaunching||
                        nativeVkHandoffStarted||!nativeVkConnectionOpen()||
                        !token.equals(nativeVkSelectionToken)||generation!=mediaCaptureGeneration||
                        !nativeVkFrameIsolated||!"VK".equalsIgnoreCase(nativeSelectedProvider)||
                        !java.util.Objects.equals(page,web.getUrl())||!nativeVkMetadataUrl.isEmpty())return;
                    synchronized(mediaCaptureLock){
                        if(!queryDash&&capturedOkVideoUrl!=null&&capturedOkAudioUrl!=null)return;
                    }
                    if(queryDash){
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY139_VK_QUERY_DASH_READY");
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY140_VK_MANIFEST_READY");
                    }
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_PUBLIC_READY");
                    publishNativeVkSource(new NativeVkSource(url,"application/dash+xml"),embed,page,null);
                });
            },"RuFilmTV-Gallery137PublicDash").start();
            return true;
        }catch(Exception e){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY137_VK_DASH_SKIP reason="+e.getClass().getSimpleName());
            return false;
        }
    }

    private void considerNativeVkPublicManifest(String url, String referer) {
        final String selection = nativeVkSelectionToken;
        final String embed = nativeVkSelectedEmbed;
        final String page = nativeVkSelectionPage;
        if (!nativeVkConnectionOpen() || selection.isEmpty() || nativeVkHandoffStarted || !isNativeVkEmbed(embed) ||
                !isNativeVkEmbed(referer) || !isNativeVkPublicMediaUrl(url)) return;
        Uri u=Uri.parse(url), a=Uri.parse(embed), b=Uri.parse(referer);
        String path=u.getPath();
        if (path==null || !path.toLowerCase(java.util.Locale.ROOT).endsWith(".mpd") ||
                u.getEncodedQuery()!=null || u.getFragment()!=null ||
                !java.util.Objects.equals(a.getHost(),b.getHost()) ||
                !java.util.Objects.equals(a.getQueryParameter("oid"),b.getQueryParameter("oid")) ||
                !java.util.Objects.equals(a.getQueryParameter("id"),b.getQueryParameter("id"))) return;
        synchronized(nativeVkPublicChecks) {
            if (!selection.equals(nativeVkSelectionToken) || nativeVkPublicChecks.size()>=3 ||
                    !nativeVkPublicChecks.add(url)) return;
        }
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_DASH_CHECK_START publicCandidate=true");
        new Thread(() -> {
            // Anonymous public validation; the original manifest is not modified.
            if (!validateNativeVkDash(url, null)) return;
            runOnUiThread(() -> {
                if (web==null || isFinishing() || isDestroyed() || nativePlayerLaunching ||
                        nativeVkHandoffStarted || !nativeVkConnectionOpen() || !selection.equals(nativeVkSelectionToken) ||
                        !"VK".equalsIgnoreCase(nativeSelectedProvider) ||
                        !java.util.Objects.equals(page,web.getUrl()) || !nativeVkMetadataUrl.isEmpty()) return;
                publishNativeVkSource(new NativeVkSource(url,"application/dash+xml"),embed,page,null);
            });
        },"RuFilmTV-VKPublicManifest").start();
    }

    private void publishNativeVkSource(NativeVkSource media,String embed,String page,String userAgent) {
        synchronized(mediaCaptureLock) {
            nativeVkMetadataUrl = media.url;
            capturedMediaUrl = media.url;
            capturedMediaReferer = embed;
            capturedMediaUserAgent = userAgent;
            capturedMediaHeaders.clear();
            capturedMediaMimeType = media.mime;
            capturedMediaPageUrl = page;
            capturedMediaAt = System.currentTimeMillis();
            capturedMediaPriority = 5;
            capturedOkId = null;
            capturedOkVideoUrl = null;
            capturedOkAudioUrl = null;
        }
        finishNativeVkButton();
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_SOURCE_READY format="+media.mime);
        armMxPlayIntent();
    }

    private void resolveNativeVkSelection(String embed, String selection, String page, int frameIndex) {
        // Only consider a normal, anonymously accessible public embed.
        Uri requested=Uri.parse(embed);
        if(!isNativeVkEmbed(embed)||requested.getFragment()!=null||
    requested.getQueryParameter("oid")==null||requested.getQueryParameter("id")==null) {
    android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_DISCOVERY skipped=nonstandard-embed");
    return;
        }
        final long generation = mediaCaptureGeneration;
        final String userAgent = cachedWebViewUserAgent;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PUBLIC_DISCOVERY start");
        new Thread(() -> {
            NativeVkSource candidate = readNativeVkPublicMetadata(embed, userAgent);
            final NativeVkSource media = candidate != null &&
                "application/dash+xml".equals(candidate.mime) &&
                Uri.parse(candidate.url).getEncodedQuery()==null &&
                Uri.parse(candidate.url).getFragment()==null ? candidate : null;
            runOnUiThread(() -> {
                if (isFinishing() || isDestroyed() || web == null || nativePlayerLaunching ||
                    !nativeVkConnectionOpen() || !selection.equals(nativeVkSelectionToken) || generation != mediaCaptureGeneration ||
                    !"VK".equalsIgnoreCase(nativeSelectedProvider) || !java.util.Objects.equals(page, web.getUrl())) return;
                if (!nativeVkMetadataUrl.isEmpty() || nativeVkHandoffStarted) return;
                if (media != null && isNativeVkPublicMediaUrl(media.url)) {
                    publishNativeVkSource(media,embed,page,userAgent);
                } else {
                    // Keep the current isolated selection alive until its bounded timeout.
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_METADATA_UNAVAILABLE index=" + frameIndex);
                }
            });
        }, "RuFilmTV-VKMetadata").start();
    }

    private void unloadNativeVkOriginal(String selection) {
        if (web == null || !selection.equals(nativeVkSelectionToken) ||
                !java.util.Objects.equals(nativeVkSelectionPage, web.getUrl()) ||
                nativeVkFrameIndex < 0 || !isNativeVkEmbed(nativeVkSelectedEmbed)) return;
        String js = "(function(i,src){try{var r=document.querySelector('main')||document.querySelector('article')||document.body;var a=Array.from(r.querySelectorAll('iframe'));function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}var e=new URL(src,location.href);var stage=window.__rfNativeVkStage;var staged=stage&&stage.querySelector('iframe');if(staged&&a.indexOf(staged)<0)a.push(staged);var hits=a.filter(function(f){var u=vk(f);return !!u&&u.hostname===e.hostname&&u.searchParams.get('oid')===e.searchParams.get('oid')&&u.searchParams.get('id')===e.searchParams.get('id');});if(!hits.length)return false;hits.forEach(function(f){f.setAttribute('srcdoc','');});if(staged&&hits.indexOf(staged)>=0){if(stage.parentNode)stage.parentNode.removeChild(stage);window.__rfNativeVkStage=null;}return true;}catch(e){return false;}})("+
            nativeVkFrameIndex+","+org.json.JSONObject.quote(nativeVkSelectedEmbed)+")";
        web.evaluateJavascript(js, value -> android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_ORIGINAL_UNLOADED result="+value));
        if (nativeFilmDetailLayer != null && nativeFilmDetailLayer.getVisibility() == View.VISIBLE)
            web.setVisibility(View.INVISIBLE);
    }

    // UI-thread state for one requested full-page refresh. Nothing is captured
    // for VK until the new document's intended iframe has been identified.
    private String nativeVkReloadToken = "";
    private String nativeVkReloadPage = "";
    private String nativeVkReloadExpected = "";
    private int nativeVkReloadIndex = -1;
    private int nativeVkReloadAttempt = 0;
    private boolean nativeVkReloadStarted = false;
    private boolean nativeVkReloadDispatched = false;
    // UI-only preservation, scoped to the navigation that was triggered by VK.
    // The next ordinary navigation resets this flag, including manual refresh.
    private String nativeVkPreservedDetailPage = "";
    private boolean shouldKeepNativeVkDetail(String url) {
        return !nativeVkPreservedDetailPage.isEmpty() &&
            java.util.Objects.equals(nativeVkPreservedDetailPage,url) &&
            nativeFilmDetailLayer != null && nativeFilmDetailLayer.getChildCount() > 0 &&
            nativeFilmDetailLayer.getChildAt(0) instanceof ScrollView;
    }

    // An idle refresh on return from Media3 is independent of the next
    // episode's normal refresh. Never arm playback during the idle refresh.
    private String nativeVkExitRefreshToken = "";
    private String nativeVkExitRefreshPage = "";
    private boolean nativeVkExitRefreshStarted = false;
    private int nativeVkExitQueuedIndex = -1;
    private String nativeVkExitQueuedExpected = "";
    private int nativeVkExitQueuedRetry = 0;
    private int nativeVkActiveRetry = 0;
    private boolean nativeVkRetryAfterPlayerExit = false;

    private android.app.Dialog galleryOfficialDialog;
    private String galleryVkFallbackAfterExit="";
    private boolean isGalleryFirstChannelPage(String value) {
        try {
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost();
            return "https".equalsIgnoreCase(u.getScheme())&&
                ("1tv.ru".equalsIgnoreCase(h)||"www.1tv.ru".equalsIgnoreCase(h))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                u.getRawPath()!=null&&u.getRawPath().length()>1;
        }catch(Exception ignored){return false;}
    }
    private boolean isGalleryNtvPage(String value) {
        try {
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost();
            return "https".equalsIgnoreCase(u.getScheme())&&
                ("ntv.ru".equalsIgnoreCase(h)||"www.ntv.ru".equalsIgnoreCase(h))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                u.getRawPath()!=null&&u.getRawPath().startsWith("/peredacha/");
        }catch(Exception ignored){return false;}
    }
    private boolean galleryNtvNavigationAllowed(String value) {
        try {
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost();
            return "https".equalsIgnoreCase(u.getScheme())&&h!=null&&
                (h.equalsIgnoreCase("ntv.ru")||h.toLowerCase(java.util.Locale.ROOT).endsWith(".ntv.ru"))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443);
        }catch(Exception ignored){return false;}
    }
    private boolean galleryOfficialNavigationAllowed(String value,boolean vk) {
        try {
            java.net.URI u=new java.net.URI(value);
            if(!"https".equalsIgnoreCase(u.getScheme())||u.getRawUserInfo()!=null||
                (u.getPort()!=-1&&u.getPort()!=443)||u.getHost()==null)return false;
            String h=u.getHost().toLowerCase(java.util.Locale.ROOT);
            return vk ? ("vk.ru".equals(h)||"www.vk.ru".equals(h)||"vk.com".equals(h)||
                "www.vk.com".equals(h)||"vkvideo.ru".equals(h)||"www.vkvideo.ru".equals(h)) :
                ("1tv.ru".equals(h)||"www.1tv.ru".equals(h)||"static.1tv.ru".equals(h));
        }catch(Exception ignored){return false;}
    }
    // Official playback stays in its own WebView. No media URL extraction,
    // header copying, access changes or synthetic player clicks.

    // Gallery 44: ordinary official page navigation; only explicitly declared
    // public HTTPS video sources. No cookie/header copying or network interception.
    private String galleryFirstChannelLinksScript(){
        return "(function(){var a=Array.from(document.querySelectorAll('a,img,picture,area,[data-href],[data-url],[data-link]')),r=[];a.forEach(function(x){var picture=x.matches('img,picture,area')||!!x.querySelector('img,picture');function add(u){if(!u)return;try{r.push([new URL(u,location.href).href,picture]);}catch(e){}}['href','data-href','data-url','data-link'].forEach(function(k){add(x.getAttribute(k));});if(picture&&x.matches('a[onclick]')){var h=(x.getAttribute('onclick')||'').trim();var m=h.match(/^window[.]open[ ]*[(][ ]*/);if(m){var tail=h.slice(m[0].length),q=tail.charCodeAt(0);if(q===39||q===34){var end=tail.indexOf(tail.charAt(0),1);if(end>1){var candidate=tail.slice(1,end);if(candidate.startsWith('https://')&&candidate.indexOf(String.fromCharCode(92))===-1)add(candidate);}}}}});return r;})()";
    }
    private boolean galleryFirstChannelResolving=false;
    private void galleryStartFirstChannel(String source) {
        if(!isGalleryOriginalTvPage(source)||web==null||!java.util.Objects.equals(source,web.getUrl())){
            galleryStartFirstChannelResolved(source);return;
        }
        if(galleryFirstChannelResolving||galleryOfficialDialog!=null||isFinishing()||isDestroyed())return;
        galleryFirstChannelResolving=true;
        final WebView active=web;
        active.evaluateJavascript(galleryFirstChannelLinksScript(),value->{
            galleryFirstChannelResolving=false;
            if(web!=active||!java.util.Objects.equals(source,active.getUrl())||isFinishing()||isDestroyed()||galleryOfficialDialog!=null)return;
            java.util.LinkedHashSet<String> matches=new java.util.LinkedHashSet<>();
            try{
                org.json.JSONArray rows=new org.json.JSONArray(value);
                for(int i=0;i<rows.length();i++){
                    org.json.JSONArray row=rows.optJSONArray(i);
                    if(row!=null&&row.optBoolean(1,false)&&isGalleryFirstChannelPage(row.optString(0)))matches.add(row.optString(0));
                }
            }catch(Exception ignored){}
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_ACTIVE_PAGE_LINKS "+matches.size());
            galleryStartFirstChannelResolved(matches.size()==1?matches.iterator().next():source);
        });
    }
    private void galleryStartFirstChannelResolved(String source) {
        if(galleryStartFirstChannelInFrame(source))return;
        final boolean fromOriginal=isGalleryOriginalTvPage(source);
        if((!fromOriginal&&!isGalleryFirstChannelPage(source))||isFinishing()||isDestroyed()||
            nativePlayerLaunching||galleryOfficialDialog!=null)return;
        final android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        galleryOfficialDialog=dialog;
        final FrameLayout area=new FrameLayout(this);
        area.setBackgroundColor(Color.BLACK);
        final WebView hidden=new WebView(this);
        hidden.setFocusable(false);
        android.webkit.WebSettings ws=hidden.getSettings();
        ws.setJavaScriptEnabled(true);ws.setDomStorageEnabled(true);
        ws.setAllowFileAccess(false);ws.setAllowContentAccess(false);
        ws.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        ws.setMediaPlaybackRequiresUserGesture(fromOriginal);
        ws.setSupportMultipleWindows(false);ws.setJavaScriptCanOpenWindowsAutomatically(false);
        hidden.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,android.webkit.WebResourceRequest req){
                return req.isForMainFrame()&&!(galleryOfficialNavigationAllowed(req.getUrl().toString(),false)||(fromOriginal&&isGalleryOriginalTvPage(req.getUrl().toString())));
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v,String url){
                return !(galleryOfficialNavigationAllowed(url,false)||(fromOriginal&&isGalleryOriginalTvPage(url)));
            }
        });
        area.addView(hidden,new FrameLayout.LayoutParams(-1,-1));
        TextView cover=new TextView(this);
        cover.setBackgroundColor(Color.BLACK);cover.setTextColor(Color.WHITE);
        cover.setGravity(Gravity.CENTER);cover.setTextSize(20);
        cover.setText("Первый канал: подключение…");
        area.addView(cover,new FrameLayout.LayoutParams(-1,-1));
        final android.os.Handler ui=new android.os.Handler(android.os.Looper.getMainLooper());
        final boolean[] closed={false},iframeOpened={false},officialFound={!fromOriginal};
        final String[] officialPage={fromOriginal?null:source};
        final String[] fallbackPage={null};
        final long timeout=90000L;
        final long deadline=android.os.SystemClock.uptimeMillis()+timeout;
        final boolean[] revealed={false};
        final Runnable reveal=()->{
            if(closed[0]||revealed[0])return;
            revealed[0]=true;ui.removeCallbacksAndMessages(null);
            cover.setVisibility(View.GONE);hidden.setFocusable(true);hidden.setFocusableInTouchMode(true);hidden.requestFocus();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_KEEP_OFFICIAL_EMBED");
        };
        final Runnable fail=()->{
            if(closed[0]||revealed[0])return;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PUBLIC_SOURCE_UNAVAILABLE");
            if(iframeOpened[0]&&galleryOfficialNavigationAllowed(hidden.getUrl(),false)){
                reveal.run();return;
            }
            if(officialPage[0]!=null&&isGalleryFirstChannelPage(officialPage[0])){
                fallbackPage[0]=officialPage[0];
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_OFFICIAL_FALLBACK");
            }else if(fromOriginal){
                fallbackPage[0]=source;
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_VISIBLE_SOURCE_FALLBACK");
            }
            dialog.dismiss();
        };
        final Runnable poll=new Runnable(){
            @Override public void run(){
                if(closed[0]||revealed[0])return;
                if(isFinishing()||isDestroyed()){dialog.dismiss();return;}
                if(android.os.SystemClock.uptimeMillis()>=deadline){fail.run();return;}
                String page=hidden.getUrl();
                if(page==null){ui.postDelayed(this,500L);return;}
                if(fromOriginal&&isGalleryOriginalTvPage(page)){
                    // HAR: AJAX inserts an image anchor with href=#1 and a literal window.open URL.
                    // Read only the literal destination, never execute the handler.
                    hidden.evaluateJavascript(galleryFirstChannelLinksScript(),value->{
                        if(closed[0])return;
                        try{
                            org.json.JSONArray links=new org.json.JSONArray(value);
                            java.util.LinkedHashSet<String> pictures=new java.util.LinkedHashSet<>(),others=new java.util.LinkedHashSet<>();
                            for(int i=0;i<links.length();i++){
                                org.json.JSONArray link=links.optJSONArray(i);
                                if(link==null)continue;
                                String candidate=link.optString(0);
                                if(!isGalleryFirstChannelPage(candidate))continue;
                                if(link.optBoolean(1,false))pictures.add(candidate);
                                else others.add(candidate);
                            }
                            java.util.Set<String> matches=pictures.isEmpty()?others:pictures;
                            if(matches.size()==1){
                                officialFound[0]=true;
                                android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_ORIGINAL_LINK_FOUND");
                                cover.setText("Первый канал: подключение…");
                                officialPage[0]=matches.iterator().next();
                                ws.setMediaPlaybackRequiresUserGesture(false);
                                hidden.loadUrl(officialPage[0]);
                                ui.postDelayed(this,900L);return;
                            }
                            if(matches.size()>1)android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_AMBIGUOUS_LINKS count="+matches.size());
                            else if(matches.isEmpty())android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_LINK_SCAN candidates="+links.length());
                        }catch(Exception ignored){}
                        ui.postDelayed(this,750L);
                    });
                    return;
                }
                if(!galleryOfficialNavigationAllowed(page,false)){ui.postDelayed(this,500L);return;}
                officialFound[0]=true;
                if(isGalleryFirstChannelPage(page))officialPage[0]=page;
                hidden.evaluateJavascript("(function(){return [Array.from(document.querySelectorAll('iframe[src],iframe[data-src],iframe[data-lazy-src]')).map(function(f){try{return new URL(f.getAttribute('src')||f.getAttribute('data-src')||f.getAttribute('data-lazy-src'),location.href).href;}catch(e){return '';}}),Array.from(document.querySelectorAll('video,video source[src]')).map(function(v){return v.currentSrc||v.src||'';}),Array.from(document.querySelectorAll('video')).some(function(v){return !v.paused&&v.readyState>=2&&v.currentTime>0;})];})()",value->{
                    if(closed[0]||revealed[0])return;
                    try{
                        org.json.JSONArray data=new org.json.JSONArray(value);
                        org.json.JSONArray frames=data.getJSONArray(0),media=data.getJSONArray(1);
                        if(!iframeOpened[0]){
                            java.util.LinkedHashSet<String> embeds=new java.util.LinkedHashSet<>();
                            for(int i=0;i<frames.length();i++){
                                String candidate=frames.optString(i);
                                java.net.URI u=new java.net.URI(candidate);
                                if(galleryOfficialNavigationAllowed(candidate,false)&&
                                    "static.1tv.ru".equalsIgnoreCase(u.getHost())&&
                                    "/eump/embeds/public_vod.html".equals(u.getPath()))embeds.add(candidate);
                            }
                            if(embeds.size()==1){
                                iframeOpened[0]=true;
                                android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PUBLIC_EMBED_FOUND");
                                cover.setText("Первый канал: загрузка плеера…");
                                hidden.loadUrl(embeds.iterator().next());
                                ui.postDelayed(this,900L);return;
                            }
                        }
                        java.util.LinkedHashSet<String> sources=new java.util.LinkedHashSet<>();
                        for(int i=0;i<media.length();i++){
                            String candidate=media.optString(i);
                            if(NativePlayerActivity.isFirstChannelPublicMedia(candidate))sources.add(candidate);
                        }
                        if(sources.size()==1){
                            String candidate=sources.iterator().next();
                            dialog.dismiss();
                            Intent intent=new Intent(MainActivity.this,NativePlayerActivity.class);
                            intent.putExtra(NativePlayerActivity.EXTRA_FIRST_CHANNEL_PUBLIC,true);
                            intent.putExtra(NativePlayerActivity.EXTRA_URL,candidate);
                            intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,candidate.toLowerCase(java.util.Locale.ROOT).endsWith(".m3u8")?"application/x-mpegURL":"video/mp4");
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PUBLIC_HANDOFF");
                            startActivity(intent);return;
                        }
                        if(iframeOpened[0]&&data.optBoolean(2,false)){
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_OFFICIAL_PLAYING");
                            reveal.run();return;
                        }
                    }catch(Exception ignored){}
                    ui.postDelayed(this,750L);
                });
            }
        };
        dialog.setContentView(area);dialog.setCancelable(true);dialog.setCanceledOnTouchOutside(false);
        dialog.setOnDismissListener(d->{
            closed[0]=true;ui.removeCallbacksAndMessages(null);
            hidden.stopLoading();hidden.onPause();area.removeView(hidden);hidden.destroy();
            if(galleryOfficialDialog==dialog)galleryOfficialDialog=null;
            if(fallbackPage[0]!=null&&!isFinishing()&&!isDestroyed()){
                final String target=fallbackPage[0];
                ui.post(()->{
                    if(galleryOfficialDialog==null&&!isFinishing()&&!isDestroyed()){
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_FALLBACK_AFTER_DISMISS");
                        galleryOpenOfficialProvider(target,false);
                    }
                });
            }
        });
        dialog.show();
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setLayout(-1,-1);window.getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);}
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_HIDDEN_START");
        hidden.loadUrl(source);ui.postDelayed(poll,600L);ui.postDelayed(fail,timeout);
    }

    private boolean isGalleryOriginalTvPage(String value) {
        try {
            java.net.URI u=new java.net.URI(value);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getRawUserInfo()==null&&
                (u.getPort()==-1||u.getPort()==443)&&u.getHost()!=null&&
                ("rufilmtv.tv".equalsIgnoreCase(u.getHost())||"www.rufilmtv.tv".equalsIgnoreCase(u.getHost()))&&
                u.getPath()!=null&&u.getPath().matches("/tv-show/[^/]+[.]html");
        }catch(Exception ignored){return false;}
    }
    private int galleryRutubeRequest;
    private boolean galleryRutubeLoading;
    private String galleryRutubeOriginalOnly="";
    private String galleryRutubePage="";
    private String galleryRutubeId(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost(),path=u.getPath();
            if(!"https".equalsIgnoreCase(u.getScheme())||h==null||
                !("rutube.ru".equalsIgnoreCase(h)||"www.rutube.ru".equalsIgnoreCase(h))||
                u.getRawUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443)||
                u.getRawQuery()!=null||u.getRawFragment()!=null||path==null)return null;
            java.util.regex.Matcher m=java.util.regex.Pattern.compile("^/play/embed/([a-fA-F0-9]{32})/?$").matcher(path);
            return m.matches()?m.group(1):null;
        }catch(Exception ignored){return null;}
    }
    private boolean galleryRutubeNavigationAllowed(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            String h=u.getHost();
            return "https".equalsIgnoreCase(u.getScheme())&&h!=null&&
                ("rutube.ru".equalsIgnoreCase(h)||"www.rutube.ru".equalsIgnoreCase(h))&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443);
        }catch(Exception ignored){return false;}
    }
    private void galleryStartRutube(String source){
        final String id=galleryRutubeId(source);
        if(id==null){Toast.makeText(this,"RUTUBE: неподдерживаемая ссылка",Toast.LENGTH_SHORT).show();return;}
        if(isFinishing()||isDestroyed()||nativePlayerLaunching||galleryOfficialDialog!=null||galleryRutubeLoading||web==null)return;
        final String page=web.getUrl();
        if(source.equals(galleryRutubeOriginalOnly)&&java.util.Objects.equals(page,galleryRutubePage)){
            galleryOpenOfficialProvider(source,false);return;
        }
        galleryRutubeLoading=true;
        final int request=++galleryRutubeRequest;
        Toast.makeText(this,"RUTUBE: проверка доступного источника…",Toast.LENGTH_SHORT).show();
        new Thread(()->{
            String media="";
            java.net.HttpURLConnection connection=null;
            try{
                // Documented public metadata endpoint. Do not pass private keys,
                // cookies, tokens, referer or browser-session headers.
                connection=(java.net.HttpURLConnection)new java.net.URL("https://rutube.ru/api/play/options/"+id+"/").openConnection();
                connection.setInstanceFollowRedirects(false);
                connection.setConnectTimeout(3500);connection.setReadTimeout(3500);
                connection.setRequestProperty("Accept","application/json");
                int status=connection.getResponseCode();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_API_HTTP "+status);
                if(status==200){
                    java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
                    try(java.io.InputStream in=connection.getInputStream()){
                        byte[] buf=new byte[4096];int n;
                        while((n=in.read(buf))!=-1){
                            if(out.size()+n>524288)throw new java.io.IOException("metadata too large");
                            out.write(buf,0,n);
                        }
                    }
                    org.json.JSONObject data=new org.json.JSONObject(out.toString("UTF-8"));
                    org.json.JSONObject acl=data.optJSONObject("acl_access"),rating=data.optJSONObject("pg_rating"),
                        ads=data.optJSONObject("advert"),balancer=data.optJSONObject("video_balancer");
                    org.json.JSONArray limits=data.optJSONArray("limits");
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_API_FIELDS acl="+(acl!=null)+" rating="+(rating!=null)+" advert="+(ads!=null)+" limits="+(limits!=null)+" balancer="+(balancer!=null)+" drm="+(!data.isNull("drm_token"))+" licensed="+data.optBoolean("is_licensed",true));
                    // Native playback only for explicitly public, unrestricted,
                    // unlicensed, ad-free metadata and unsigned direct sources.
                    // Otherwise use the provider's official player unchanged.
                    if(acl!=null&&acl.optBoolean("allowed",false)&&rating!=null&&
                        rating.optInt("age",99)<=12&&rating.optInt("age",-1)>=0&&
                        data.has("is_adult")&&!data.optBoolean("is_adult",true)&&
                        data.has("is_hidden")&&!data.optBoolean("is_hidden",true)&&
                        data.has("is_licensed")&&!data.optBoolean("is_licensed",true)&&
                        data.has("is_harm_health")&&!data.optBoolean("is_harm_health",true)&&
                        data.optBoolean("has_video",false)&&data.isNull("drm_token")&&
                        data.isNull("purchase_ttl")&&limits!=null&&limits.length()==0&&
                        ads!=null&&ads.length()==0&&balancer!=null){
                        String candidate=balancer.optString("m3u8","");
                        if(NativePlayerActivity.isRutubePublicMedia(candidate))media=candidate;
                        else android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_DIRECT_SOURCE_NOT_ELIGIBLE");
                    }
                }
            }catch(Exception ignored){}finally{if(connection!=null)connection.disconnect();}
            final String result=media;
            runOnUiThread(()->{
                if(request!=galleryRutubeRequest)return;
                galleryRutubeLoading=false;
                if(isFinishing()||isDestroyed()||web==null||
                    !java.util.Objects.equals(page,web.getUrl())||nativePlayerLaunching||
                    galleryOfficialDialog!=null)return;
                if(result.isEmpty()){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_OFFICIAL_FALLBACK");
                    galleryOpenOfficialProvider(source,false);return;
                }
                galleryRutubeOriginalOnly=source;galleryRutubePage=page;
                Intent intent=new Intent(MainActivity.this,NativePlayerActivity.class);
                intent.putExtra(NativePlayerActivity.EXTRA_RUTUBE_PUBLIC,true);
                intent.putExtra(NativePlayerActivity.EXTRA_URL,result);
                intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,"application/x-mpegURL");
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_PUBLIC_HANDOFF");
                startActivity(intent);
            });
        },"GalleryRutubePublicMetadata").start();
    }

    // Official embedded player; documented postMessage API only.
    private void galleryOpenRutubeApiPlayer(String source){
        final String id=galleryRutubeId(source);
        if(id==null||isFinishing()||isDestroyed()||galleryOfficialDialog!=null)return;
        final android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        galleryOfficialDialog=dialog;
        final FrameLayout area=new FrameLayout(this);
        area.setBackgroundColor(Color.BLACK);
        final WebView view=new WebView(this);
        android.webkit.WebSettings settings=view.getSettings();
        settings.setJavaScriptEnabled(true);settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setSupportMultipleWindows(false);settings.setJavaScriptCanOpenWindowsAutomatically(false);
        view.setBackgroundColor(Color.BLACK);
        view.setFocusable(true);view.setFocusableInTouchMode(true);
        view.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView w,android.webkit.WebResourceRequest req){return req.isForMainFrame();}
        });
        area.addView(view,new FrameLayout.LayoutParams(-1,-1));
        String html="<html><head><meta name='viewport' content='width=device-width,initial-scale=1'><style>html,body{margin:0;width:100%;height:100%;background:black;overflow:hidden}iframe{border:0;width:100%;height:100%}</style></head><body><iframe id='p' allow='autoplay; fullscreen' allowfullscreen></iframe><script>"+
            "var f=document.getElementById('p'),ready=false,playing=false,ad=false;"+
            "window.addEventListener('message',function(e){if(e.origin!=='https://rutube.ru'||e.source!==f.contentWindow)return;try{var m=typeof e.data==='string'?JSON.parse(e.data):e.data;if(m.type==='player:ready')ready=true;if(m.type==='player:changeState')playing=m.data.state==='playing';if(m.type==='player:adStart')ad=true;if(m.type==='player:adEnd')ad=false;}catch(x){}});"+
            "window.rfCommand=function(c){if(!ready)return false;var t=c==='toggle'?(playing?'player:pause':'player:play'):c==='play'?'player:play':c==='pause'?'player:pause':'player:relativelySeek';if(ad&&t==='player:relativelySeek')return false;f.contentWindow.postMessage(JSON.stringify({type:t,data:t==='player:relativelySeek'?{time:c==='forward'?10:-10}:{}}),'https://rutube.ru');return true;};"+
            "f.src='https://rutube.ru/play/embed/"+id+"/';</script></body></html>";
        dialog.setOnKeyListener((di,key,event)->{
            if(key==android.view.KeyEvent.KEYCODE_BACK){if(event.getAction()==android.view.KeyEvent.ACTION_UP)dialog.dismiss();return true;}
            String cmd=key==android.view.KeyEvent.KEYCODE_DPAD_CENTER||key==android.view.KeyEvent.KEYCODE_ENTER||key==android.view.KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE?"toggle":
                key==android.view.KeyEvent.KEYCODE_DPAD_LEFT||key==android.view.KeyEvent.KEYCODE_MEDIA_REWIND?"back":
                key==android.view.KeyEvent.KEYCODE_DPAD_RIGHT||key==android.view.KeyEvent.KEYCODE_MEDIA_FAST_FORWARD?"forward":
                key==android.view.KeyEvent.KEYCODE_MEDIA_PLAY?"play":key==android.view.KeyEvent.KEYCODE_MEDIA_PAUSE?"pause":null;
            if(cmd==null)return false;
            if(event.getAction()==android.view.KeyEvent.ACTION_UP)view.evaluateJavascript("window.rfCommand&&window.rfCommand("+org.json.JSONObject.quote(cmd)+")",result->android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_REMOTE "+cmd+" result="+result));
            return true;
        });
        dialog.setContentView(area);dialog.setCancelable(true);dialog.setCanceledOnTouchOutside(false);
        dialog.setOnDismissListener(w->{view.stopLoading();view.onPause();area.removeView(view);view.destroy();if(galleryOfficialDialog==dialog)galleryOfficialDialog=null;});
        dialog.show();
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setLayout(-1,-1);window.getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);}
        view.requestFocus();
        view.loadDataWithBaseURL("https://appassets.androidplatform.net/",html,"text/html","UTF-8",null);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_OFFICIAL_API_OPEN");
    }

    private void galleryOpenOfficialProvider(String source,boolean vk) {
        final boolean original=isGalleryOriginalTvPage(source)&&!vk;
        final boolean rutube=!vk&&galleryRutubeId(source)!=null;
        if(rutube){galleryOpenRutubeApiPlayer(source);return;}
        if(isFinishing()||isDestroyed()||galleryOfficialDialog!=null||
            !(rutube||original||(galleryOfficialNavigationAllowed(source,vk)&&
                (vk?isNativeVkEmbed(source):isGalleryFirstChannelPage(source)))))return;
        final android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        galleryOfficialDialog=dialog;
        final FrameLayout area=new FrameLayout(this);
        area.setBackgroundColor(Color.BLACK);
        final WebView official=new WebView(this);
        official.setBackgroundColor(Color.BLACK);
        official.setFocusable(true);official.setFocusableInTouchMode(true);
        android.webkit.WebSettings settings=official.getSettings();
        settings.setJavaScriptEnabled(true);settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setSupportMultipleWindows(false);settings.setJavaScriptCanOpenWindowsAutomatically(false);
        official.setWebViewClient(new android.webkit.WebViewClient(){
            private boolean allowed(String target){
                return rutube?galleryRutubeNavigationAllowed(target):galleryOfficialNavigationAllowed(target,vk)||(original&&isGalleryOriginalTvPage(target));
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,android.webkit.WebResourceRequest req){
                if(!req.isForMainFrame())return false;
                boolean ok=allowed(req.getUrl().toString());
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_OFFICIAL_NAV allowed="+ok);
                return !ok;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,String target){
                return !allowed(target);
            }
        });
        area.addView(official,new FrameLayout.LayoutParams(-1,-1));
        final FrameLayout fullscreen=new FrameLayout(this);
        fullscreen.setBackgroundColor(Color.BLACK);fullscreen.setVisibility(View.GONE);
        area.addView(fullscreen,new FrameLayout.LayoutParams(-1,-1));
        final android.webkit.WebChromeClient.CustomViewCallback[] custom={null};
        final Runnable exitCustom=()->{
            fullscreen.removeAllViews();fullscreen.setVisibility(View.GONE);
            official.setVisibility(View.VISIBLE);
            if(custom[0]!=null){android.webkit.WebChromeClient.CustomViewCallback cb=custom[0];custom[0]=null;cb.onCustomViewHidden();}
            official.requestFocus();
        };
        official.setWebChromeClient(new android.webkit.WebChromeClient(){
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(custom[0]!=null){callback.onCustomViewHidden();return;}
                custom[0]=callback;official.setVisibility(View.GONE);
                fullscreen.addView(view,new FrameLayout.LayoutParams(-1,-1));
                fullscreen.setVisibility(View.VISIBLE);view.requestFocus();
            }
            @Override public void onHideCustomView(){exitCustom.run();}
        });
        // A visible remote-controlled pointer sends ordinary user-initiated touch events.
        final TextView pointer=new TextView(this);
        pointer.setText("+");pointer.setTextColor(Color.WHITE);pointer.setTextSize(30);
        pointer.setGravity(Gravity.CENTER);pointer.setBackgroundColor(0x99202020);
        pointer.setFocusable(false);pointer.setClickable(false);
        final int cursorSize=dp(36);
        area.addView(pointer,new FrameLayout.LayoutParams(cursorSize,cursorSize));
        final float[] pos={-1f,-1f};
        final android.os.Handler ui=new android.os.Handler(android.os.Looper.getMainLooper());
        final Runnable hidePointer=()->pointer.setVisibility(View.INVISIBLE);
        final Runnable showPointer=()->{
            if(area.getWidth()<=0||area.getHeight()<=0)return;
            if(pos[0]<0){pos[0]=area.getWidth()/2f;pos[1]=area.getHeight()/2f;}
            pos[0]=Math.max(cursorSize/2f,Math.min(area.getWidth()-cursorSize/2f,pos[0]));
            pos[1]=Math.max(cursorSize/2f,Math.min(area.getHeight()-cursorSize/2f,pos[1]));
            pointer.setTranslationX(pos[0]-cursorSize/2f);pointer.setTranslationY(pos[1]-cursorSize/2f);
            pointer.setVisibility(View.VISIBLE);
            ui.removeCallbacks(hidePointer);ui.postDelayed(hidePointer,4000L);
        };
        area.post(showPointer);
        dialog.setOnKeyListener((d,key,event)->{
            if(key==android.view.KeyEvent.KEYCODE_BACK){
                if(event.getAction()==android.view.KeyEvent.ACTION_UP){
                    if(custom[0]!=null)exitCustom.run();else dialog.dismiss();
                }
                return true;
            }
            boolean arrow=key==android.view.KeyEvent.KEYCODE_DPAD_LEFT||key==android.view.KeyEvent.KEYCODE_DPAD_RIGHT||
                key==android.view.KeyEvent.KEYCODE_DPAD_UP||key==android.view.KeyEvent.KEYCODE_DPAD_DOWN;
            boolean click=key==android.view.KeyEvent.KEYCODE_DPAD_CENTER||key==android.view.KeyEvent.KEYCODE_ENTER||
                key==android.view.KeyEvent.KEYCODE_NUMPAD_ENTER;
            if(!arrow&&!click)return false;
            if(arrow&&event.getAction()==android.view.KeyEvent.ACTION_DOWN){
                if(pos[0]<0)showPointer.run();
                float step=dp(event.getRepeatCount()>4?32:16);
                if(key==android.view.KeyEvent.KEYCODE_DPAD_LEFT)pos[0]-=step;
                if(key==android.view.KeyEvent.KEYCODE_DPAD_RIGHT)pos[0]+=step;
                if(key==android.view.KeyEvent.KEYCODE_DPAD_UP)pos[1]-=step;
                if(key==android.view.KeyEvent.KEYCODE_DPAD_DOWN)pos[1]+=step;
                showPointer.run();
            }else if(click&&event.getAction()==android.view.KeyEvent.ACTION_UP){
                showPointer.run();
                View target=custom[0]!=null?fullscreen:official;
                long t=android.os.SystemClock.uptimeMillis();
                android.view.MotionEvent down=android.view.MotionEvent.obtain(t,t,android.view.MotionEvent.ACTION_DOWN,pos[0],pos[1],0);
                android.view.MotionEvent up=android.view.MotionEvent.obtain(t,t+1,android.view.MotionEvent.ACTION_UP,pos[0],pos[1],0);
                down.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);up.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
                target.dispatchTouchEvent(down);target.dispatchTouchEvent(up);down.recycle();up.recycle();
            }
            return true;
        });
        dialog.setContentView(area);dialog.setCancelable(true);dialog.setCanceledOnTouchOutside(false);
        dialog.setOnDismissListener(w->{
            ui.removeCallbacksAndMessages(null);
            if(custom[0]!=null)exitCustom.run();
            official.stopLoading();official.onPause();area.removeView(official);official.destroy();
            if(galleryOfficialDialog==dialog)galleryOfficialDialog=null;
        });
        dialog.show();
        android.view.Window window=dialog.getWindow();
        if(window!=null){window.setLayout(-1,-1);window.getDecorView().setSystemUiVisibility(
            View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);}
        official.requestFocus();
        official.loadUrl(source);
        android.util.Log.i("RuFilmTV-DIAG",rutube?"GALLERY_RUTUBE_OFFICIAL_OPEN":vk?"GALLERY_VK_OFFICIAL_DIRECT_OPEN":original?"GALLERY_ORIGINAL_TV_OPEN":"GALLERY_1TV_OFFICIAL_OPEN");
    }
    private boolean galleryStartVkOfficialFallback(String source,String page) {
        if(web==null||nativePlayerLaunching||!java.util.Objects.equals(page,web.getUrl())||
            !isNativeVkEmbed(source)||!galleryOfficialNavigationAllowed(source,true)||
            galleryOfficialDialog!=null)return false;
        unloadNativeVkOriginal(nativeVkSelectionToken);
        clearCapturedMediaForNativeSelection();
        galleryOpenOfficialProvider(source,true);
        return galleryOfficialDialog!=null;
    }
    public static boolean requestGalleryVkOfficialFallback(String selection) {
        MainActivity a=rufilmActiveInstance;
        if(a==null||selection==null||selection.isEmpty()||
            !selection.equals(a.nativeVkSelectionToken)||!a.nativeVkHandoffStarted||
            !a.isNativeVkEmbed(a.nativeVkSelectedEmbed)||
            !a.galleryOfficialNavigationAllowed(a.nativeVkSelectedEmbed,true))return false;
        a.galleryVkFallbackAfterExit=selection;
        return true;
    }

    private static final long NATIVE_VK_CONNECT_LIMIT_MS = 60000L;
    private volatile long nativeVkConnectDeadline = 0L;
    private String nativeVkConnectToken = "";

    // Retain the same click budget when transitioning from page reload to the selected frame.
    private void clearNativeVkCaptureForTransition() {
        final String token=nativeVkConnectToken;
        final long deadline=nativeVkConnectDeadline;
        clearCapturedMediaForNativeSelection();
        nativeVkConnectToken=token;
        nativeVkConnectDeadline=deadline;
    }

    private boolean nativeVkConnectionOpen() {
        return nativeVkConnectDeadline>android.os.SystemClock.elapsedRealtime();
    }

    private void logNativeVkConnectionProgress(String phase,int index,long started) {
        synchronized(mediaCaptureLock) {
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_CONNECT_PROGRESS phase="+phase+
                " index="+index+" elapsedMs="+(android.os.SystemClock.elapsedRealtime()-started)+
                " video="+(capturedOkVideoUrl!=null)+" audio="+(capturedOkAudioUrl!=null)+
                " source="+(capturedMediaUrl!=null)+" split="+(capturedOkId!=null)+
                " videoVariants="+nativeVkVideoVariants.size()+" audioVariants="+nativeVkAudioVariants.size()+
                " frameReady="+nativeVkFrameIsolated+
                " publicSource="+(!nativeVkMetadataUrl.isEmpty())+
                " sourceFormat="+("application/dash+xml".equals(capturedMediaMimeType)?"DASH":
                    "application/x-mpegURL".equalsIgnoreCase(capturedMediaMimeType)?"HLS":
                    capturedMediaMimeType==null?"none":"other"));
        }
    }

    private void armNativeVkConnectionBudget(int index,String page) {
        final String token=java.util.UUID.randomUUID().toString();
        final long started=android.os.SystemClock.elapsedRealtime();
        nativeVkConnectToken=token;
        nativeVkConnectDeadline=started+NATIVE_VK_CONNECT_LIMIT_MS;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_CONNECT_START index="+index+" limitMs="+NATIVE_VK_CONNECT_LIMIT_MS);
        android.os.Handler timer=new android.os.Handler(android.os.Looper.getMainLooper());
        for(long interval:new long[]{10000L,20000L,30000L,40000L,50000L}) {
            timer.postDelayed(() -> {
                if(!token.equals(nativeVkConnectToken)||web==null||
                    !java.util.Objects.equals(page,web.getUrl())||nativeVkHandoffStarted) return;
                logNativeVkConnectionProgress("waiting",index,started);
            },interval);
        }
        // On a completely stalled connection, switch to the official player
        // rather than repeating the native request.
        timer.postDelayed(() -> {
            if(!token.equals(nativeVkConnectToken)||web==null||
                !java.util.Objects.equals(page,web.getUrl())||nativeVkHandoffStarted||
                nativePlayerLaunching||!nativeVkFrameIsolated||nativeVkSelectionToken.isEmpty())return;
            synchronized(mediaCaptureLock){
                if(capturedOkVideoUrl!=null||capturedOkAudioUrl!=null||
                    capturedMediaUrl!=null||!nativeVkMetadataUrl.isEmpty())return;
            }
            galleryStartVkOfficialFallback(nativeVkSelectedEmbed,page);
        },30000L);
        timer.postDelayed(() -> {
            if(!token.equals(nativeVkConnectToken)||web==null||
                !java.util.Objects.equals(page,web.getUrl())) return;
            synchronized(mediaCaptureLock) {
                if(nativeVkHandoffStarted||nativePlayerLaunching) return;
                nativeVkConnectDeadline=0L;
            }
            logNativeVkConnectionProgress("timeout",index,started);
            android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_CONNECT_TIMEOUT index="+index+
                " elapsedMs="+(android.os.SystemClock.elapsedRealtime()-started));
            if(nativeVkFrameIsolated&&galleryStartVkOfficialFallback(nativeVkSelectedEmbed,page))return;
            setNativeVkButtonState(3);
            clearCapturedMediaForNativeSelection();
            Toast.makeText(this,"VK: подключение не удалось за 60 секунд",Toast.LENGTH_LONG).show();
        },NATIVE_VK_CONNECT_LIMIT_MS);
    }

    // Called on the main looper by the player that owns this exact selection.
    // A single shared retry budget also covers the previous connection retries.
    public static boolean requestNativeVkTrackRetry(String selection) {
        // A new page reload after playback failure would exceed the click budget.
        return false;
    }

    private void refreshNativeVkAfterPlayerExit() {
        if (web == null || nativePlayerLaunching ||
                !"VK".equalsIgnoreCase(nativeSelectedProvider) || !nativeVkHandoffStarted) return;
        final String page = web.getUrl();
        if (page == null || !isNativeFilmDetailUrl(page) ||
                !java.util.Objects.equals(nativeVkSelectionPage,page)) return;
        final boolean officialFallback=!galleryVkFallbackAfterExit.isEmpty()&&
            galleryVkFallbackAfterExit.equals(nativeVkSelectionToken);
        galleryVkFallbackAfterExit="";
        if(officialFallback&&galleryStartVkOfficialFallback(nativeVkSelectedEmbed,page))return;
        final boolean retryTracks = nativeVkRetryAfterPlayerExit;
        final int retryIndex = nativeVkFrameIndex;
        final String retryExpected = nativeVkSelectedEmbed;
        clearCapturedMediaForNativeSelection();
        if (retryTracks && retryIndex >= 0 && retryExpected != null && !retryExpected.isEmpty()) {
            nativeVkExitQueuedIndex = retryIndex;
            nativeVkExitQueuedExpected = retryExpected;
            nativeVkExitQueuedRetry = 1;
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_TRACK_RETRY_QUEUED index="+retryIndex);
        }
        // Keep the VK capture gate closed until a real episode is selected.
        setNativeSelectedProvider("VK");
        final String token = java.util.UUID.randomUUID().toString();
        nativeVkExitRefreshToken = token;
        nativeVkExitRefreshPage = page;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_EXIT_REFRESH_REQUEST");
        web.evaluateJavascript("window.__rfVkExitOldDocument="+org.json.JSONObject.quote(token)+";true;", ignored -> {
            if (!token.equals(nativeVkExitRefreshToken) || !java.util.Objects.equals(page,web.getUrl())) return;
            web.reload();
        });
        web.postDelayed(() -> {
            if (!token.equals(nativeVkExitRefreshToken)) return;
            android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_EXIT_REFRESH_TIMEOUT");
            finishNativeVkExitRefresh(token,false);
        }, 25000L);
    }

    private void finishNativeVkExitRefresh(String token, boolean completed) {
        if (!token.equals(nativeVkExitRefreshToken) || web == null) return;
        if (!java.util.Objects.equals(nativeVkExitRefreshPage,web.getUrl())) {
            clearCapturedMediaForNativeSelection();
            return;
        }
        final int index = nativeVkExitQueuedIndex;
        final String expected = nativeVkExitQueuedExpected;
        final int retry = nativeVkExitQueuedRetry;
        final Button item = nativeVkPendingButton;
        final String label = nativeVkPendingLabel;
        nativeVkExitRefreshToken = "";
        nativeVkExitRefreshPage = "";
        nativeVkExitRefreshStarted = false;
        nativeVkExitQueuedIndex = -1;
        nativeVkExitQueuedExpected = "";
        nativeVkExitQueuedRetry = 0;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_EXIT_REFRESH_FINISHED completed="+completed+" queued="+(index>=0));
        if (index >= 0) {
            startNativeVkFrameReload(index,expected,retry);
            if (item != null && item.getParent() != null && !nativeVkReloadToken.isEmpty()) {
                nativeVkPendingButton = item;
                nativeVkPendingLabel = label;
                item.setEnabled(false);
                setNativeVkButtonState(1);
            } else finishNativeVkButton();
        }
    }

    private void startNativeVkFrame(int frameIndex, String expectedSource) {
        if (web == null || nativePlayerLaunching || frameIndex < 0) return;
        final String page=web.getUrl();
        if(page==null||!isNativeFilmDetailUrl(page)) return;
        armNativeVkConnectionBudget(frameIndex,page);
        if (!nativeVkExitRefreshToken.isEmpty() &&
                java.util.Objects.equals(nativeVkExitRefreshPage,web.getUrl())) {
            finishNativeVkButton();
            nativeVkExitQueuedIndex = frameIndex;
            nativeVkExitQueuedExpected = expectedSource == null ? "" : expectedSource;
            nativeVkExitQueuedRetry = 0;
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_SELECTION_QUEUED_AFTER_EXIT index="+frameIndex);
            return;
        }
        startNativeVkFrameReload(frameIndex, expectedSource, 0);
    }

    private void retryNativeVkFrame(int frameIndex, String expectedSource, String page,
            int retry, String reason, String message) {
        if (web == null || nativePlayerLaunching || !java.util.Objects.equals(page,web.getUrl())) return;
        android.util.Log.w("RuFilmTV-DIAG","NATIVE_VK_ATTEMPT_FAILED index="+frameIndex+
            " retry="+retry+" reason="+reason+" automaticRetry=false");
        if(galleryStartVkOfficialFallback(expectedSource,page))return;
        setNativeVkButtonState(3);
        clearCapturedMediaForNativeSelection();
        Toast.makeText(this,message,Toast.LENGTH_LONG).show();
    }

    private void startNativeVkFrameReload(int frameIndex, String expectedSource, int retry) {
        if (web == null || frameIndex < 0 || nativePlayerLaunching) return;
        final String page = web.getUrl();
        if (page == null || !isNativeFilmDetailUrl(page) || !nativeVkConnectionOpen()) return;
        clearNativeVkCaptureForTransition();
        setNativeSelectedProvider("VK");
        final String token = java.util.UUID.randomUUID().toString();
        nativeVkReloadToken = token;
        nativeVkReloadPage = page;
        nativeVkReloadExpected = expectedSource == null ? "" : expectedSource;
        nativeVkReloadIndex = frameIndex;
        nativeVkReloadAttempt = retry;
        android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_PAGE_RELOAD_REQUEST index=" + frameIndex + " retry=" + retry);
        // Mark the old document so a late onPageFinished from it cannot start playback.
        web.evaluateJavascript("window.__rfVkOldDocument="+org.json.JSONObject.quote(token)+";true;", ignored -> {
            if (!token.equals(nativeVkReloadToken) || !java.util.Objects.equals(page,web.getUrl())) return;
            web.reload();
        });
        // A single click-scoped timeout covers page loading and track preparation.
    }

    private void onNativeVkReloadPageStarted(String url) {
        nativeVkPreservedDetailPage = "";
        if (!nativeVkExitRefreshToken.isEmpty()) {
            if (!java.util.Objects.equals(nativeVkExitRefreshPage,url)) {
                clearCapturedMediaForNativeSelection();
                return;
            }
            nativeVkExitRefreshStarted = true;
            if (nativeFilmDetailLayer != null && nativeFilmDetailLayer.getChildCount() > 0 &&
                    nativeFilmDetailLayer.getChildAt(0) instanceof ScrollView)
                nativeVkPreservedDetailPage = url;
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_EXIT_REFRESH_STARTED");
            return;
        }
        if (nativeVkReloadToken.isEmpty()) return;
        if (!java.util.Objects.equals(nativeVkReloadPage,url)) {
            clearCapturedMediaForNativeSelection();
            return;
        }
        nativeVkReloadStarted = true;
        if (nativeFilmDetailLayer != null && nativeFilmDetailLayer.getChildCount() > 0 &&
                nativeFilmDetailLayer.getChildAt(0) instanceof ScrollView)
            nativeVkPreservedDetailPage = url;
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PAGE_RELOAD_STARTED");
        // Begin checking the new document before all its subresources finish.
        // The old-document marker and readyState guard remain authoritative.
        if (!nativeVkReloadDispatched && web != null) {
            nativeVkReloadDispatched = true;
            final String token = nativeVkReloadToken;
            web.postDelayed(() -> findNativeVkFrameAfterReload(token,0),200L);
        }
    }

    private void onNativeVkReloadPageFinished(WebView view, String url) {
        if (view == web && !nativeVkExitRefreshToken.isEmpty() && nativeVkExitRefreshStarted &&
                java.util.Objects.equals(nativeVkExitRefreshPage,url)) {
            final String token = nativeVkExitRefreshToken;
            // Only finish once the newly loaded document is ready. Leave all VK
            // frames idle; the next user selection will do its normal reload.
            String js = "(function(token){try{if(window.__rfVkExitOldDocument===token||document.readyState!=='complete')return false;var r=document.querySelector('main')||document.querySelector('article')||document.body;if(!r)return false;Array.from(r.querySelectorAll('iframe')).forEach(function(f){try{var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php')f.setAttribute('srcdoc','');}catch(e){}});return true;}catch(e){return false;}})("+org.json.JSONObject.quote(token)+")";
            view.evaluateJavascript(js, result -> {
                if (!token.equals(nativeVkExitRefreshToken)) return;
                if ("true".equals(result)) finishNativeVkExitRefresh(token,true);
            });
            return;
        }
        if (view != web || nativeVkReloadToken.isEmpty() || !nativeVkReloadStarted ||
                nativeVkReloadDispatched || !java.util.Objects.equals(nativeVkReloadPage,url)) return;
        nativeVkReloadDispatched = true;
        findNativeVkFrameAfterReload(nativeVkReloadToken, 0);
    }

    private void findNativeVkFrameAfterReload(String token, int attempt) {
        if (web == null || !token.equals(nativeVkReloadToken) || !nativeVkConnectionOpen() ||
                !java.util.Objects.equals(nativeVkReloadPage,web.getUrl())) return;
        final String expected = nativeVkReloadExpected;
        final int previousIndex = nativeVkReloadIndex;
        final int retry = nativeVkReloadAttempt;
        final String page = nativeVkReloadPage;
        String js = "(function(idx,expected,token){try{" +
            "if(window.__rfVkOldDocument===token||document.readyState==='loading')return -1;" +
            "var r=document.querySelector('main')||document.querySelector('article')||document.body;if(!r)return -1;" +
            "var a=Array.from(r.querySelectorAll('iframe'));" +
            "function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}" +
            "if(!expected)return vk(a[idx])?idx:-1;var e=new URL(expected,location.href);" +
            "function match(f){var u=vk(f);return !!u&&u.hostname===e.hostname&&u.searchParams.get('oid')===e.searchParams.get('oid')&&u.searchParams.get('id')===e.searchParams.get('id');}" +
            "if(match(a[idx]))return idx;var hits=[];a.forEach(function(f,i){if(match(f))hits.push(i);});return hits.length===1?hits[0]:-1;" +
            "}catch(e){return -1;}})("+previousIndex+","+org.json.JSONObject.quote(expected)+","+org.json.JSONObject.quote(token)+")";
        web.evaluateJavascript(js, result -> {
            if (!token.equals(nativeVkReloadToken) || !nativeVkConnectionOpen() || !java.util.Objects.equals(nativeVkReloadPage,web.getUrl())) return;
            int index = -1;
            try { index = Integer.parseInt(result); } catch (Exception ignored) { }
            if (index < 0) {
                if (attempt < 100) web.postDelayed(() -> findNativeVkFrameAfterReload(token,attempt+1),250L);
                else retryNativeVkFrame(previousIndex,expected,page,retry,"frame-not-found",
                    "VK: выбранная серия не найдена после обновления");
                return;
            }
            android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_PAGE_RELOAD_READY oldIndex="+previousIndex+" newIndex="+index);
            startNativeVkFrameLoaded(index,expected,retry);
        });
    }

    private void startNativeVkFrameLoaded(int frameIndex, String expectedSource, int retry) {
        if (web == null || frameIndex < 0 || nativePlayerLaunching || !nativeVkConnectionOpen()) return;
        final Button loadingButton = nativeVkPendingButton;
        final String loadingLabel = nativeVkPendingLabel;
        clearNativeVkCaptureForTransition();
        if (loadingButton != null && loadingButton.getParent() != null) {
            nativeVkPendingButton = loadingButton;
            nativeVkPendingLabel = loadingLabel;
            loadingButton.setEnabled(false);
            setNativeVkButtonState(1);
        }
        setNativeSelectedProvider("VK");
        final String selection = java.util.UUID.randomUUID().toString();
        nativeVkSelectionToken = selection;
        nativeVkActiveRetry = retry;
        final String page = web.getUrl();
        nativeVkSelectionPage = page;
        nativeVkFrameIndex = frameIndex;
        final String js = "(function(idx,expected){try{" +
            "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
            "var a=Array.from(root.querySelectorAll('iframe')),f=a[idx];if(!f)return '';" +
            "function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}" +
            "var u=vk(f);if(!u||!u.searchParams.get('oid')||!u.searchParams.get('id'))return '';" +
            "if(expected){var e=new URL(expected,location.href);if(e.hostname!==u.hostname||e.searchParams.get('oid')!==u.searchParams.get('oid')||e.searchParams.get('id')!==u.searchParams.get('id'))return '';}" +
            "a.forEach(function(el){if(vk(el))el.setAttribute('srcdoc','');});return u.href;" +
            "}catch(e){return '';}})(" + frameIndex + "," + org.json.JSONObject.quote(expectedSource) + ")";
        web.evaluateJavascript(js, value -> {
            if (!selection.equals(nativeVkSelectionToken) || !java.util.Objects.equals(page, web.getUrl())) return;
            String embed = "";
            try {
                Object parsed = new org.json.JSONTokener(value == null ? "\"\"" : value).nextValue();
                if (parsed instanceof String) embed = (String) parsed;
            } catch (Exception ignored) {}
            if (!isNativeVkEmbed(embed)) {
                retryNativeVkFrame(frameIndex,expectedSource,page,retry,"frame-invalid",
                    "Не удалось определить выбранную серию VK");
                return;
            }
            nativeVkSelectedEmbed = embed;
            nativeVkFrameIsolated = true;
            final String selectedEmbed = embed;
            String activate = "(function(i,src){try{var r=document.querySelector('main')||document.querySelector('article')||document.body;var a=Array.from(r.querySelectorAll('iframe'));function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}var e=new URL(src,location.href);function match(f){var u=vk(f);return !!u&&u.hostname===e.hostname&&u.searchParams.get('oid')===e.searchParams.get('oid')&&u.searchParams.get('id')===e.searchParams.get('id');}var f=a[i];if(!match(f)){var hits=a.filter(match);if(hits.length!==1)return false;f=hits[0];}var u=vk(f);if(window.__rufilmFrameObserver){window.__rufilmFrameObserver.disconnect();window.__rufilmFrameObserver=null;}window.__rufilmNativeActive=false;window.__rufilmOriginalSuspended=false;window.__rufilmNativePosition=-1;window.__rufilmVkTime=0;u.searchParams.set('autoplay','1');u.searchParams.set('auto_play','1');var fresh=f.cloneNode(false);fresh.removeAttribute('srcdoc');fresh.removeAttribute('data-src');fresh.removeAttribute('data-lazy-src');fresh.setAttribute('loading','eager');if(!document.body)return false;var oldStage=window.__rfNativeVkStage;if(oldStage&&oldStage.parentNode)oldStage.parentNode.removeChild(oldStage);var stage=document.createElement('div');stage.style.cssText='position:fixed!important;top:0!important;left:0!important;width:100vw!important;height:100vh!important;display:block!important;visibility:visible!important;overflow:hidden!important;z-index:2147483647!important;';fresh.style.cssText='position:absolute!important;top:0!important;left:0!important;width:100%!important;height:100%!important;display:block!important;visibility:visible!important;border:0!important;margin:0!important;max-width:none!important;max-height:none!important;';fresh.removeAttribute('hidden');fresh.setAttribute('src',u.toString());stage.appendChild(fresh);document.body.appendChild(stage);window.__rfNativeVkStage=stage;function report(){if(window.__rfNativeVkStage!==stage)return;var b=fresh.getBoundingClientRect();console.info('NATIVE_VK_STAGE_LAYOUT index='+i+' attached='+fresh.isConnected+' width='+b.width+' height='+b.height+' top='+b.top+' left='+b.left+' viewport='+innerWidth+'x'+innerHeight+' document='+document.visibilityState);}report();setTimeout(report,500);setTimeout(report,2000);return true;}catch(e){return false;}})("+
                frameIndex+","+org.json.JSONObject.quote(selectedEmbed)+")";
            // Keep the ordinary, opaque native detail UI above the selected
            // provider's frame; let the underlying WebView have a real layout.
            if (nativeFilmDetailLayer != null && nativeFilmDetailLayer.getParent() != null &&
                    nativeFilmDetailLayer.getVisibility() == View.VISIBLE) {
                nativeFilmDetailLayer.bringToFront();
                web.setVisibility(View.VISIBLE);
                android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_STAGE_WEBVIEW_VISIBLE index="+frameIndex+
                    " width="+web.getWidth()+" height="+web.getHeight());
            }
            armMxPlayIntent();
            web.evaluateJavascript(activate, result -> {
                if (!selection.equals(nativeVkSelectionToken) || !java.util.Objects.equals(page, web.getUrl())) return;
                if (!"true".equals(result)) {
                    retryNativeVkFrame(frameIndex,expectedSource,page,retry,"activation-failed",
                        "Не удалось загрузить выбранный плеер VK");
                    return;
                }
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_SELECTION index=" + frameIndex + " isolated=true loaded=true");
                resolveNativeVkSelection(selectedEmbed,selection,page,frameIndex);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_AUTOPLAY_ARMED index=" + frameIndex + " freshFrame=true");
            });
            // The click-scoped timer records progress at 10/20/30 seconds.
            // No additional per-frame timeout or automatic retry.
        });
    }

    // Official embed uses its own ordinary user-initiated playback.
    // A currently playing, public, unencrypted MP4 can be offered to Media3
    // without forwarding browser credentials or modifying the source URL.
    private boolean isRenOfficialEmbed(String value) {
        try {
            java.net.URI u = new java.net.URI(value);
            return "https".equalsIgnoreCase(u.getScheme()) &&
                "ren.tv".equalsIgnoreCase(u.getHost()) &&
                u.getRawUserInfo() == null && (u.getPort() == -1 || u.getPort() == 443) &&
                u.getRawPath() != null && u.getRawPath().matches("/(?:player/)?edition/embed/[0-9]+/?");
        } catch (Exception ignored) { return false; }
    }

    private Button nativeRenStatusButton;
    private String nativeRenStatusLabel = "";
    private String nativeRenStatusToken = "";
    private android.content.res.ColorStateList nativeRenOriginalTint, nativeRenOriginalTextColors;

    private void setNativeRenButtonState(String token, int state) {
        if (!token.equals(nativeRenStatusToken)) return;
        Button item = nativeRenStatusButton;
        if (item == null || !item.isAttachedToWindow()) return;
        item.setEnabled(state != 1);
        item.setText(nativeVkTwoLineLabel(nativeRenStatusLabel,
            state == 1 ? "ПОДКЛЮЧЕНИЕ…" : state == 2 ? "ПОДКЛЮЧЕНО" : "НЕ ПОДКЛЮЧЕНО"));
        item.setBackgroundTintList(android.content.res.ColorStateList.valueOf(
            state == 1 ? 0xfff4c542 : state == 2 ? 0xff218838 : 0xffb32636));
        item.setTextColor(state == 1 ? 0xff171717 : Color.WHITE);
    }

    public static void reportNativeRenButtonState(String token, boolean success) {
        MainActivity a = rufilmActiveInstance;
        if (a == null || token == null || token.isEmpty()) return;
        a.runOnUiThread(() -> a.setNativeRenButtonState(token, success ? 2 : 3));
    }

    private void showNativeRenOfficialEmbed(String source, Button item, String label) {
        if (web == null || nativePlayerLaunching || isFinishing() || isDestroyed() || !item.isEnabled()) return;
        if (nativeRenStatusButton != item) {
            if (nativeRenStatusButton != null && nativeRenStatusButton.isAttachedToWindow()) {
                nativeRenStatusButton.setEnabled(true);
                nativeRenStatusButton.setText(nativeVkTwoLineLabel(nativeRenStatusLabel, ""));
                nativeRenStatusButton.setBackgroundTintList(nativeRenOriginalTint);
                nativeRenStatusButton.setTextColor(nativeRenOriginalTextColors);
            }
            nativeRenOriginalTint = item.getBackgroundTintList();
            nativeRenOriginalTextColors = item.getTextColors();
        }
        nativeRenStatusButton = item;
        nativeRenStatusLabel = label;
        final String renSelection = java.util.UUID.randomUUID().toString();
        nativeRenStatusToken = renSelection;
        setNativeRenButtonState(renSelection,1);
        final boolean[] renHandoff = {false};
        RuFilmDiagnostics.playStage(this,"PLAY_FRAME_SOURCE","РЕН ТВ");
        String url;
        try { url = new java.net.URI(web.getUrl()).resolve(source).toString(); }
        catch (Exception e) { url = ""; }
        if (!isRenOfficialEmbed(url)) {
            setNativeRenButtonState(renSelection,3);
            RuFilmDiagnostics.playStage(this,"PLAY_REN_EMBED_INVALID","РЕН ТВ");
            Toast.makeText(this,"Официальный адрес плеера РЕН ТВ не подтверждён",Toast.LENGTH_LONG).show();
            return;
        }

        // Public REN embed examples use a fragment, not a query parameter.
        // Preserve any unrelated fragment settings and all existing URL data.
        int fragmentAt = url.indexOf('#');
        String existingFragment = fragmentAt < 0 ? "" : url.substring(fragmentAt+1);
        StringBuilder fragment = new StringBuilder();
        for (String part : existingFragment.split(";")) {
            if (part.isEmpty() || part.matches("(?i)autoplay=[01]")) continue;
            if (fragment.length()>0) fragment.append(';');
            fragment.append(part);
        }
        if (fragment.length()>0) fragment.append(';');
        fragment.append("autoplay=1;");
        final String autoplayUrl = (fragmentAt<0 ? url : url.substring(0,fragmentAt))+"#"+fragment.toString();

        final android.app.Dialog dialog = new android.app.Dialog(this, android.R.style.Theme_Black_NoTitleBar_Fullscreen);
        final android.view.Window connectionWindow = dialog.getWindow();
        if (connectionWindow != null) {
            connectionWindow.setBackgroundDrawable(new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
            connectionWindow.setFormat(android.graphics.PixelFormat.TRANSLUCENT);
            connectionWindow.clearFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);
            connectionWindow.setDimAmount(0f);
        }
        final LinearLayout panel = new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackgroundColor(Color.TRANSPARENT);
        final Button close = new Button(this);
        close.setText("Отмена");
        final WebView official = new WebView(this);
        final android.webkit.WebSettings settings = official.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        // The user explicitly pressed the native Watch button to start this
        // isolated, official player. Allow its ordinary playback request.
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setSupportMultipleWindows(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        official.setWebViewClient(new android.webkit.WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView v, android.webkit.WebResourceRequest request) {
                boolean blocked = request.isForMainFrame() && !isRenOfficialEmbed(request.getUrl().toString());
                if (blocked) RuFilmDiagnostics.playStage(MainActivity.this,"PLAY_REN_NAVIGATION_BLOCKED","РЕН ТВ");
                return blocked;
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v,String target) {
                return !isRenOfficialEmbed(target);
            }
            @Override public void onPageStarted(WebView v,String target,Bitmap icon) {
                RuFilmDiagnostics.pageEvent(MainActivity.this,"REN_EMBED_START",target);
            }
            @Override public void onPageFinished(WebView v,String target) {
                RuFilmDiagnostics.pageEvent(MainActivity.this,"REN_EMBED_FINISH",target);
            }
            @Override public void onReceivedSslError(WebView v,android.webkit.SslErrorHandler handler,android.net.http.SslError error) {
                RuFilmDiagnostics.sslEvent(MainActivity.this,error);
                handler.cancel();
            }
            @Override public void onReceivedError(WebView v,android.webkit.WebResourceRequest request,android.webkit.WebResourceError error) {
                RuFilmDiagnostics.webEvent(MainActivity.this,"REN_EMBED_RESOURCE_ERROR",error.getErrorCode(),request.isForMainFrame());
                super.onReceivedError(v,request,error);
            }
            @Override public void onReceivedHttpError(WebView v,android.webkit.WebResourceRequest request,android.webkit.WebResourceResponse response) {
                RuFilmDiagnostics.webEvent(MainActivity.this,"REN_EMBED_HTTP_ERROR",response.getStatusCode(),request.isForMainFrame());
                super.onReceivedHttpError(v,request,response);
            }
        });
        official.setWebChromeClient(new android.webkit.WebChromeClient(){
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage message) {
                RuFilmDiagnostics.consoleEvent(MainActivity.this,message);
                return super.onConsoleMessage(message);
            }
        });
        final FrameLayout playerArea = new FrameLayout(this);
        playerArea.addView(official,new FrameLayout.LayoutParams(-1,-1));
        // Keep the official embed attached and measured exactly as in Build355.
        // Hide its loading UI, rather than changing the playback mechanism.
        official.setAlpha(0f);
        official.setFocusable(false);
        official.setFocusableInTouchMode(false);
        official.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        final LinearLayout loading = new LinearLayout(this);
        loading.setOrientation(LinearLayout.VERTICAL);
        loading.setGravity(android.view.Gravity.CENTER);
        loading.setBackground(shape(0xef111418,16));
        loading.setPadding(dp(20),dp(16),dp(20),dp(16));
        loading.setClickable(true);
        loading.setElevation(dp(16));
        final android.widget.ProgressBar spinner = new android.widget.ProgressBar(this);
        loading.addView(spinner,new LinearLayout.LayoutParams(dp(44),dp(44)));
        final TextView status = text("Подключение РЕН ТВ…",18,Color.WHITE,true);
        status.setGravity(android.view.Gravity.CENTER);
        status.setPadding(0,dp(18),0,dp(16));
        loading.addView(status,new LinearLayout.LayoutParams(-1,-2));
        final Button showOfficial = new Button(this);
        showOfficial.setText("Открыть официальный плеер");
        showOfficial.setVisibility(View.GONE);
        loading.addView(showOfficial,new LinearLayout.LayoutParams(-2,-2));
        loading.addView(close,new LinearLayout.LayoutParams(-2,-2));
        showOfficial.setOnClickListener(v -> {
            // Show the official controls only on a deliberate user request.
            panel.setBackgroundColor(Color.BLACK);
            official.setAlpha(1f);
            loading.setVisibility(View.GONE);
            official.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_AUTO);
            official.setFocusable(true);
            official.setFocusableInTouchMode(true);
            official.requestFocus();
        });
        int loadingWidth = Math.min(dp(340),Math.max(dp(160),getResources().getDisplayMetrics().widthPixels-dp(48)));
        playerArea.addView(loading,new FrameLayout.LayoutParams(loadingWidth,-2,android.view.Gravity.CENTER));
        // Keep the current detail screen visible during normal connection.
        // Only reveal the native error/recovery panel if autoplay times out.
        loading.setVisibility(View.INVISIBLE);
        loading.bringToFront();
        panel.addView(playerArea,new LinearLayout.LayoutParams(-1,0,1f));
        dialog.setContentView(panel);
        dialog.setCancelable(true);
        dialog.setCanceledOnTouchOutside(false);
        close.setOnClickListener(v -> dialog.dismiss());
        final android.os.Handler handler = new android.os.Handler(android.os.Looper.getMainLooper());
        final Runnable sample = new Runnable() {
            private int remaining = 120;
            private boolean handedOff = false;
            private boolean fallbackShown = false;
            private final long startedAt = android.os.SystemClock.elapsedRealtime();
            @Override public void run() {
                if (!dialog.isShowing() || handedOff) return;
                if (!fallbackShown && android.os.SystemClock.elapsedRealtime()-startedAt>=30000L) {
                    fallbackShown=true;
                    setNativeRenButtonState(renSelection,3);
                    spinner.setVisibility(View.GONE);
                    status.setText("РЕН ТВ не запустился автоматически");
                    showOfficial.setVisibility(View.VISIBLE);
                    loading.setVisibility(View.VISIBLE);
                    close.requestFocus();
                    RuFilmDiagnostics.playStage(MainActivity.this,"PLAY_REN_AUTO_TIMEOUT","РЕН ТВ");
                }
                if (remaining-- <= 0) return;
                if (!isRenOfficialEmbed(official.getUrl())) {
                    handler.postDelayed(this,1000L);
                    return;
                }
                // The official embed handles the autoplay request itself.
                // Do not guess a player API or simulate clicks.
                // Observe only the top-level official HTMLMediaElement. Wait for
                // actual playback; never generate a click, skip ads, request
                // protected media or access cross-origin frame contents.
                official.evaluateJavascript("(function(){var v=document.querySelector('video');if(!v)return {state:[]};var s=[v.readyState,v.networkState,v.paused?1:0,v.error?v.error.code:0];if(location.origin!=='https://ren.tv'||v.paused||v.ended||v.error||v.readyState<2||v.mediaKeys||!(v.currentTime>0.5))return {state:s};return {state:s,url:v.currentSrc||'',position:v.currentTime};})()",
                    raw -> {
                        if (!dialog.isShowing() || handedOff || !isRenOfficialEmbed(official.getUrl())) return;
                        try {
                            org.json.JSONObject data = new org.json.JSONObject(raw == null ? "{}" : raw);
                            org.json.JSONArray state = data.optJSONArray("state");
                            if (state != null) RuFilmDiagnostics.renMediaState(MainActivity.this,state.toString());
                            String candidate = data.optString("url","");
                            if (!NativePlayerActivity.isRenPublicMp4(candidate)) {
                                android.util.Log.i("RuFilmTV-DIAG","GALLERY_REN_MP4_NOT_ACCEPTED present="+!candidate.isEmpty());
                                return;
                            }
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_REN_MP4_ACCEPTED");
                            double seconds = data.optDouble("position",0.0);
                            if (Double.isNaN(seconds) || Double.isInfinite(seconds) || seconds<0.5) return;
                            handedOff = true;
                            Intent intent = new Intent(MainActivity.this,NativePlayerActivity.class);
                            intent.putExtra(NativePlayerActivity.EXTRA_REN_PUBLIC_MP4,true);
                            intent.putExtra(NativePlayerActivity.EXTRA_REN_SELECTION_TOKEN,renSelection);
                            intent.putExtra(NativePlayerActivity.EXTRA_URL,candidate);
                            intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,"video/mp4");
                            intent.putExtra(NativePlayerActivity.EXTRA_START_POSITION_MS,(long)(seconds*1000.0));
                            RuFilmDiagnostics.playStage(MainActivity.this,"PLAY_REN_DIRECT_MP4","РЕН ТВ");
                            renHandoff[0]=true;
                            setNativeRenButtonState(renSelection,1);
                            startActivity(intent);
                            dialog.dismiss();
                        } catch (Exception e) {
                            renHandoff[0]=false;
                            setNativeRenButtonState(renSelection,3);
                            dialog.dismiss();
                            RuFilmDiagnostics.playStage(MainActivity.this,"PLAY_REN_DIRECT_FAILED","РЕН ТВ");
                        }
                    });
                handler.postDelayed(this,1000L);
            }
        };
        dialog.setOnDismissListener(v -> {
            handler.removeCallbacks(sample);
            if (!renHandoff[0]) setNativeRenButtonState(renSelection,3);
            RuFilmDiagnostics.playStage(this,"PLAY_REN_EMBED_CLOSED","РЕН ТВ");
            official.stopLoading();
            playerArea.removeView(official);
            official.destroy();
        });
        dialog.show();
        if (connectionWindow != null) {
            connectionWindow.setLayout(-1,-1);
            connectionWindow.clearFlags(android.view.WindowManager.LayoutParams.FLAG_DIM_BEHIND);
        }
        // Back cancels the transparent modal while the provider connects.
        RuFilmDiagnostics.playStage(this,"PLAY_REN_EMBED_OPEN","РЕН ТВ");
        RuFilmDiagnostics.playStage(this,"PLAY_REN_AUTO_FRAGMENT_REQUEST","РЕН ТВ");
        official.loadUrl(autoplayUrl);
        handler.postDelayed(sample,500L);
    }

    private void startNativeFrameSource(int frameIndex, String provider) {
        if (web == null || frameIndex < 0) return;
        if ("OK.ru".equalsIgnoreCase(provider)) {
            startNativeOkDashFrame(frameIndex);
            return;
        }
        if ("ВГТРК".equals(provider)) {
            startNativeVgtrkFrame(frameIndex);
            return;
        }
        if ("VK".equalsIgnoreCase(provider)) {
            startNativeVkFrame(frameIndex, "");
            return;
        }
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider(provider);
        armMxPlayIntent();
        final String js = "(function(idx){try{" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var a=root.querySelectorAll('iframe');var f=a[idx];if(!f)return 'missing';" +
          "var src=f.getAttribute('src')||f.getAttribute('data-src')||'';if(!src)return 'empty-src';" +
          "var u=new URL(src,location.href);u.searchParams.set('autoplay','1');u.searchParams.set('auto_play','1');" +
          "f.src=u.toString();" +
          "return 'reloaded:'+idx+':autoplay';}catch(e){return 'error:'+String(e);}})("+frameIndex+")";
        web.evaluateJavascript(js, result -> {
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SELECTED provider=" + provider + " index=" + frameIndex + " result=" + result);
            if (result == null || !result.contains("reloaded")) {
                mxPlayIntentUntil = 0L;
                Toast.makeText(this, "Не удалось запустить выбранный плеер", Toast.LENGTH_LONG).show();
            } else {
                Toast.makeText(this, "Подключаем " + provider + "…", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void loadNativeEpisodeButtons(LinearLayout container) {
        if (container == null || web == null) return;
        refreshEpisodeSelectors(raw -> runOnUiThread(() -> {
            if (container.getParent() == null) return;
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                org.json.JSONObject payload = decoded instanceof String
                        ? new org.json.JSONObject((String) decoded)
                        : (decoded instanceof org.json.JSONObject ? (org.json.JSONObject) decoded : new org.json.JSONObject());
                org.json.JSONArray selectors = payload.optJSONArray("selectors");
                if (selectors == null) selectors = new org.json.JSONArray();
                org.json.JSONObject seasonSelector = null, episodeSelector = null;
                for (int i = 0; i < selectors.length(); i++) {
                    org.json.JSONObject candidate = selectors.optJSONObject(i);
                    if (candidate == null) continue;
                    if ("season".equalsIgnoreCase(candidate.optString("kind")) && seasonSelector == null) seasonSelector = candidate;
                    if ("episode".equalsIgnoreCase(candidate.optString("kind")) && episodeSelector == null) episodeSelector = candidate;
                }
                if (seasonSelector == null && episodeSelector == null) {
                    int blocked = payload.optInt("blockedFrames", 0);
                    android.util.Log.i("RuFilmTV-DIAG", "No accessible season/episode selectors; blockedFrames=" + blocked);
                    return;
                }
                LinearLayout section = new LinearLayout(this);
                section.setOrientation(LinearLayout.VERTICAL);
                section.setPadding(0, dp(20), 0, 0);
                if (seasonSelector != null) {
                    TextView heading = text("СЕЗОНЫ", 14, Color.WHITE, true);
                    heading.setPadding(0, 0, 0, dp(8));
                    section.addView(heading);
                    addNativeSelectorOptions(section, seasonSelector, "season");
                }
                if (episodeSelector != null) {
                    TextView heading = text("СЕРИИ", 14, Color.WHITE, true);
                    heading.setPadding(0, dp(14), 0, dp(8));
                    section.addView(heading);
                    addNativeSelectorOptions(section, episodeSelector, "episode");
                }
                if (section.getChildCount() > 0) {
                    if (nativeEpisodeOptionsView == null || !"rf-native-alloha-chooser".equals(nativeEpisodeOptionsView.getTag()))
                        nativeEpisodeOptionsView = section;
                    container.addView(section);
                }
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV", "Could not build native season/episode controls", e);
            }
        }));
    }

    private void addNativeSelectorOptions(LinearLayout section, org.json.JSONObject selector, String kind) {
        org.json.JSONArray options = selector.optJSONArray("options");
        if (options == null || options.length() == 0) return;
        org.json.JSONArray framePath = selector.optJSONArray("framePath");
        if (framePath == null) framePath = new org.json.JSONArray();
        final String pathJson = framePath.toString();
        final int selectorIndex = selector.optInt("index", -1);
        if (selectorIndex < 0) return;
        HorizontalScrollView horizontal = new HorizontalScrollView(this);
        horizontal.setHorizontalScrollBarEnabled(false);
        LinearLayout buttons = new LinearLayout(this);
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        for (int i = 0; i < options.length(); i++) {
            org.json.JSONObject option = options.optJSONObject(i);
            if (option == null) continue;
            String value = option.optString("value", "");
            String label = option.optString("text", "").trim();
            if (value.isEmpty() || label.isEmpty()) continue;
            Button item = button(label, option.optBoolean("selected", false));
            item.setTextSize(13);
            item.setMinWidth(dp(104));
            LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-2, dp(46));
            bp.setMargins(0, 0, dp(8), 0);
            buttons.addView(item, bp);
            item.setOnClickListener(v -> {
                clearCapturedMediaForNativeSelection();
                item.setEnabled(false);
                final String js = "(function(){try{var p=" + pathJson + ",w=window;for(var i=0;i<p.length;i++)w=w.frames[p[i]];var s=w.document.querySelectorAll('select')[" +
                    selectorIndex + "];if(!s)return false;s.value=" + org.json.JSONObject.quote(value) +
                    ";s.dispatchEvent(new w.Event('input',{bubbles:true}));s.dispatchEvent(new w.Event('change',{bubbles:true}));return true;}catch(e){return false;}})()";
                web.evaluateJavascript(js, result -> {
                    item.setEnabled(true);
                    if (result == null || !result.contains("true")) {
                        Toast.makeText(this, "Не удалось выбрать " + (kind.equals("season") ? "сезон" : "серию"), Toast.LENGTH_LONG).show();
                        return;
                    }
                    if ("season".equals(kind)) {
                        Toast.makeText(this, "Сезон выбран. Обновляем список серий…", Toast.LENGTH_SHORT).show();
                        web.postDelayed(() -> {
                            if (nativeFilmDetailLayer != null) loadNativeFilmDetailFromPage(web);
                        }, 900L);
                    } else {
                        selectedNativeEpisodeLabel = label;
                        if (nativeEpisodeActionButton != null) {
                            nativeEpisodeActionButton.setText("СМОТРЕТЬ: " + label);
                            nativeEpisodeActionButton.setEnabled(true);
                            nativeEpisodeActionButton.setFocusable(true);
                        }
                        Toast.makeText(this, "Выбрана серия: " + label, Toast.LENGTH_SHORT).show();
                        web.postDelayed(() -> showNativeFilmSourceDialog(), 900L);
                    }
                });
            });
        }
        if (buttons.getChildCount() > 0) {
            horizontal.addView(buttons);
            section.addView(horizontal);
        }
    }

    private void renderNativeFilmDetail(org.json.JSONObject data) {
        if (nativeFilmDetailLayer == null) return;
        nativeEpisodeActionButton = null;
        nativeEpisodeOptionsView = null;
        selectedNativeEpisodeLabel = "";
        nativeFilmDetailLayer.removeAllViews();
        ScrollView scroll = new ScrollView(this);
        scroll.setFillViewport(true);
        LinearLayout page = new LinearLayout(this);
        page.setOrientation(LinearLayout.VERTICAL);
        page.setPadding(dp(32), dp(24), dp(32), dp(28));
        scroll.addView(page);
        String title = data.optString("title", "");
        if (title == null || title.trim().isEmpty() || "null".equals(title)) title = selectedNativeFilmTitle;
        if (title == null || title.trim().isEmpty()) title = "Фильм";
        String description = data.optString("description", "");
        String meta = data.optString("meta", "");
        // Always reuse the exact 16:9 thumbnail selected from the native catalog.
        String posterUrl = selectedNativeFilmPoster;
        if (posterUrl == null || posterUrl.trim().isEmpty()) posterUrl = data.optString("poster", "");
        LinearLayout hero = new LinearLayout(this);
        hero.setOrientation(LinearLayout.HORIZONTAL);
        hero.setGravity(Gravity.TOP);
        ImageView poster = new ImageView(this);
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        poster.setBackground(shape(panel, 12));
        hero.addView(poster, new LinearLayout.LayoutParams(dp(311), dp(175)));
        LinearLayout info = new LinearLayout(this);
        info.setOrientation(LinearLayout.VERTICAL);
        info.setPadding(dp(26), dp(8), 0, 0);
        hero.addView(info, new LinearLayout.LayoutParams(0, -2, 1));
        info.addView(text(title, 25, Color.WHITE, true), new LinearLayout.LayoutParams(-1, -2));
        if (!meta.isEmpty()) {
            TextView facts = text(meta, 13, muted, false);
            facts.setPadding(0, dp(12), 0, dp(8));
            info.addView(facts, new LinearLayout.LayoutParams(-1, -2));
        }
        if (!description.isEmpty()) {
            TextView synopsis = text(description, 15, muted, false);
            synopsis.setSingleLine(false);
            synopsis.setMaxLines(Integer.MAX_VALUE);
            synopsis.setEllipsize(null);
            synopsis.setPadding(0, dp(12), 0, 0);
            info.addView(synopsis, new LinearLayout.LayoutParams(-1, -2));
        }
        page.addView(hero, new LinearLayout.LayoutParams(-1, -2));
        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));
        // Start WebView scans only after the native detail hierarchy is attached.
        scroll.post(() -> {
            if (nativeFilmDetailLayer == null || scroll.getParent() != nativeFilmDetailLayer || page.getParent() != scroll) {
                android.util.Log.w("RuFilmTV-DIAG", "NATIVE_DETAIL_SCAN skipped: detail hierarchy not attached");
                return;
            }
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_DETAIL_SCAN start attached=true");
            loadNativeEpisodeButtons(page);
            loadNativePlayerFrameButtons(page);
        });
        if (posterUrl.startsWith("https://") || posterUrl.startsWith("http://")) {
            final String detailPosterUrl = posterUrl;
            catalogImagePool.execute(() -> {
                android.graphics.Bitmap bitmap = null;
                java.net.HttpURLConnection connection = null;
                try {
                    connection = (java.net.HttpURLConnection) new URL(detailPosterUrl).openConnection();
                    connection.setConnectTimeout(12000);
                    connection.setReadTimeout(18000);
                    connection.setInstanceFollowRedirects(true);
                    String ua = cachedWebViewUserAgent;
                    connection.setRequestProperty("User-Agent", ua == null || ua.isEmpty()
                            ? "Mozilla/5.0 (Linux; Android 10; Android TV) AppleWebKit/537.36 Chrome/120 Safari/537.36" : ua);
                    connection.setRequestProperty("Referer", cachedWebViewUrl == null || cachedWebViewUrl.isEmpty() ? BASE + "/films" : cachedWebViewUrl);
                    try {
                        String cookie = android.webkit.CookieManager.getInstance().getCookie(detailPosterUrl);
                        if (cookie != null && !cookie.isEmpty()) connection.setRequestProperty("Cookie", cookie);
                    } catch (Exception ignored) { }
                    connection.connect();
                    try (InputStream in = connection.getInputStream()) {
                        bitmap = BitmapFactory.decodeStream(in);
                    }
                } catch (Exception e) {
                    android.util.Log.w("RuFilmTV", "Detail poster load failed: " + detailPosterUrl, e);
                } finally {
                    if (connection != null) connection.disconnect();
                }
                android.graphics.Bitmap result = bitmap;
                if (result != null) runOnUiThread(() -> {
                    if (poster.getParent() != null) poster.setImageBitmap(result);
                });
            });
        }
        scroll.setFocusable(true);
        scroll.setFocusableInTouchMode(true);
        scroll.setDescendantFocusability(android.view.ViewGroup.FOCUS_AFTER_DESCENDANTS);
        scroll.requestFocus();
    }

'''
if 'private boolean isNativeFilmDetailUrl(String url)' not in s:
    if anchor not in s: raise SystemExit("Native detail method insertion anchor missing")
    s = s.replace(anchor, methods + anchor, 1)

p.write_text(s, encoding="utf-8")
print("Native film detail screen patch applied.")
