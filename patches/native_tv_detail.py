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
        closeNativeVkIsolatedProbe();
        nativeVkIsolatedSelection = "";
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
          "var ims=[].slice.call(root.querySelectorAll('img'));function score(im){var r=im.naturalWidth&&im.naturalHeight?im.naturalWidth/im.naturalHeight:((im.width&&im.height)?im.width/im.height:0);var c=((im.className||'')+' '+(im.parentElement&&im.parentElement.className||'')).toLowerCase();return ((r>0.35&&r<0.9)?100:0)+(/poster|cover|film/i.test(c)?50:0)+(im.naturalWidth>180?10:0);}" +
          "ims.sort(function(a,b){return score(b)-score(a);});var poster='';for(var pi=0;pi<ims.length;pi++){var pr=ims[pi].naturalWidth&&ims[pi].naturalHeight?ims[pi].naturalWidth/ims[pi].naturalHeight:0;if(pr>0.35&&pr<0.9){poster=ims[pi].currentSrc||ims[pi].src||'';if(poster)break;}}" +
          "var body=t(root.innerText||'');" +
          "var fields=[];" +
          "var yr=body.match(/(?:Год(?: выпуска)?|Year)\\\\s*:?\\\\s*((?:19|20)\\\\d{2})/i);if(yr)fields.push('Год: '+yr[1]);" +
          "var country=body.match(/(?:Страна|Country)\\\\s*:?\\\\s*(.+?)(?=\\\\s+(?:Жанр|Режиссёр|Режиссер|В ролях|Актёры|Актеры|Продолжительность|Год)\\\\s*:?|$)/i);if(country)fields.push('Страна: '+t(country[1]).slice(0,80));" +
          "var genre=body.match(/(?:Жанр|Genre)\\\\s*:?\\\\s*(.+?)(?=\\\\s+(?:Режиссёр|Режиссер|В ролях|Актёры|Актеры|Продолжительность|Год|Страна)\\\\s*:?|$)/i);if(genre)fields.push('Жанр: '+t(genre[1]).slice(0,100));" +
          "return JSON.stringify({title:title,description:desc,poster:poster,meta:fields.join(' • ')});" +
          "}catch(e){return '{}';}})()";
        view.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "{}" : raw).nextValue();
                org.json.JSONObject data = new org.json.JSONObject(decoded instanceof String ? (String) decoded : "{}");
                renderNativeFilmDetail(data);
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
        if (container == null || web == null) return;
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
          "var a=[].slice.call(root.querySelectorAll('iframe')).map(function(f,i){var r=f.getBoundingClientRect(),st=getComputedStyle(f),u=f.getAttribute('src')||f.getAttribute('data-src')||'';function vk(f){if(!f)return null;var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')];for(var j=0;j<vals.length;j++){try{if(!vals[j])continue;var u=new URL(vals[j],location.href);if(u.protocol==='https:'&&/(^|\\.)(vk\\.com|vk\\.ru|vkvideo\\.ru)$/.test(u.hostname)&&u.pathname==='/video_ext.php'&&u.searchParams.get('oid')&&u.searchParams.get('id'))return u;}catch(e){}}return null;}var vku=vk(f);if(vku)u=vku.href;if(!vku&&(r.width<8||r.height<8||st.display==='none'||st.visibility==='hidden'))return null;var h='',q={};try{var z=new URL(u,location.href);h=z.hostname.toLowerCase();z.searchParams.forEach(function(v,k){q[k.toLowerCase()]=v;});}catch(e){}" +
          "var p=/ok\\.ru|okcdn/.test(h)?'OK.ru':(/vk\\.com|vk\\.ru|vkvideo|vkuser/.test(h)?'VK':(/ntv\\.ru/.test(h)?'NTV':(/(^|\\.)(vgtrk\\.com|smotrim\\.ru)$/.test(h)?'ВГТРК':(/alloha|quartz|stravers|userplay|play-revers/.test(h)?'Внешний плеер':'Плеер'))));" +
          "var alloha=!!(q.token_movie||/alloha|stravers|quartz/.test(h));var ps=slug.match(/-(\\d+)-sezon(?:-|$)/i);var pageSeason=ps?Number(ps[1]):Number((sm&&sm[1])||q.season||1);" +
          "var apiRequestNeeded=alloha&&!window.__rfNativeApiSeasons&&!window.__rfNativeApiFailed&&!window.__rfNativeApiRequested;if(apiRequestNeeded)window.__rfNativeApiRequested=true;" +
          "return {index:i,provider:p,src:u,title:f.title||'',host:h,alloha:alloha,season:pageSeason,episode:Number(q.episode||1),episodeCount:cm?Number(cm[1]):0,seasons:seasons,seasonLoading:!!window.__rfNativeSeasonInventoryPromise||(alloha&&!window.__rfNativeApiSeasons&&!window.__rfNativeApiFailed),apiRequestNeeded:apiRequestNeeded,kpId:kpId,seriesTitle:seriesTitle,seriesYear:seriesYear,hasEpisodeParam:Object.prototype.hasOwnProperty.call(q,'episode')};}).filter(Boolean);" +
          "return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";
        web.evaluateJavascript(js, raw -> runOnUiThread(() -> {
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
                    android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER empty");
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
                int vkEpisodeNumber = 0;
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
                    item.setMinWidth(dp(120));
                    LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-2, dp(46));
                    bp.setMargins(0, 0, dp(8), 0);
                    buttons.addView(item, bp);
                    if ("VK".equalsIgnoreCase(provider) && isNativeVkEmbed(frameSource)) {
                        Button test = button(label + " · ТЕСТ", false);
                        test.setTextSize(12);
                        LinearLayout.LayoutParams tp = new LinearLayout.LayoutParams(-2, dp(46));
                        tp.setMargins(0, 0, dp(8), 0);
                        buttons.addView(test, tp);
                        test.setOnClickListener(v -> showNativeVkManualTest(frameSource, label));
                    }
                    item.setOnClickListener(v -> {
                        if ("VK".equalsIgnoreCase(provider)) {
                            if (nativePlayerLaunching || web == null) return;
                            startNativeVkIsolatedProbe(index, frameSource, item, label);
                            return;
                        }
                        if ("OK.ru".equalsIgnoreCase(provider)) {
                            if (nativePlayerLaunching) return;
                            item.setEnabled(false);
                            item.setText(label + " · ПОДКЛЮЧЕНИЕ…");
                            startNativeFrameSource(index, provider);
                            item.postDelayed(() -> {
                                if (item.getParent() != null) {
                                    item.setEnabled(true);
                                    item.setText(label);
                                }
                            }, 25000L);
                            return;
                        }
                        item.setEnabled(false);
                        item.setText("ВГТРК".equals(provider) ? label + " · ПОДКЛЮЧЕНИЕ…" : "ПОДКЛЮЧЕНИЕ…");
                        startNativeFrameSource(index, provider);
                        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                            if (item.getParent() != null && !item.isEnabled()) {
                                item.setEnabled(true);
                                item.setText("ВГТРК".equals(provider) ? label + " · ПОВТОРИТЬ" : "ПОВТОРИТЬ");
                            }
                        }, 30000L);
                    });
                }
                horizontal.addView(buttons);
                section.addView(horizontal);
                for (int childIndex = container.getChildCount() - 1; childIndex >= 0; childIndex--) {
                    View existing = container.getChildAt(childIndex);
                    if ("rf-native-alloha-chooser".equals(existing.getTag())) container.removeViewAt(childIndex);
                }
                section.setTag("rf-native-alloha-chooser");
                nativeEpisodeOptionsView = section;
                container.addView(section);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER frames=" + frames.length());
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
        javax.net.ssl.HttpsURLConnection c = null;
        try {
            if (!isNativeVkPublicMediaUrl(url)) return false;
            c = (javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(10000);
            c.setReadTimeout(12000);
            c.setRequestProperty("Accept", "application/dash+xml");
            if (userAgent != null && !userAgent.isEmpty()) c.setRequestProperty("User-Agent", userAgent);
            int code = c.getResponseCode();
            String type = c.getContentType();
            String cache = c.getHeaderField("Cache-Control");
            // Only independently public manifests; private/session-bound responses
            // and responses setting authentication cookies are not accepted.
            String policy = cache == null ? "" : cache.toLowerCase(java.util.Locale.ROOT);
            if (!java.util.Arrays.asList(policy.replace(" ","").split(",")).contains("public") ||
                    policy.contains("private") || policy.contains("no-store") ||
                    c.getHeaderField("Set-Cookie") != null) return false;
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
            boolean root = false, video = false, audio = false;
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
                    if ("ContentProtection".equalsIgnoreCase(name) || "pssh".equalsIgnoreCase(name)) return false;
                    if ("AdaptationSet".equals(name)) {
                        adaptation = "";
                        String m=p.getAttributeValue(null,"mimeType"), t=p.getAttributeValue(null,"contentType");
                        if ("video".equals(t) || (m!=null && m.startsWith("video/"))) adaptation="video";
                        else if ("audio".equals(t) || (m!=null && m.startsWith("audio/"))) adaptation="audio";
                    } else if ("Representation".equals(name)) {
                        String m=p.getAttributeValue(null,"mimeType"), codecs=p.getAttributeValue(null,"codecs");
                        video |= "video".equals(adaptation) || (m!=null && m.startsWith("video/")) ||
                            (codecs!=null && (codecs.startsWith("avc") || codecs.startsWith("hvc") || codecs.startsWith("hev") || codecs.startsWith("vp9") || codecs.startsWith("av01")));
                        audio |= "audio".equals(adaptation) || (m!=null && m.startsWith("audio/")) ||
                            (codecs!=null && (codecs.startsWith("mp4a") || codecs.startsWith("opus")));
                    }
                } else if (e==org.xmlpull.v1.XmlPullParser.END_TAG && "AdaptationSet".equals(p.getName())) adaptation="";
            }
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_DASH_VALIDATION video=" + video + " audio=" + audio);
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


    // Separate, noninteractive preparation view. No request interception, cookie
    // copying, player-script extraction, access-key replay or external fallback.
    private WebView nativeVkIsolatedProbe;
    private String nativeVkIsolatedSelection = "";
    private NativeVkSource nativeVkIsolatedPublicSource;
    private boolean nativeVkIsolatedPlaybackSeen;
    private boolean nativeVkIsolatedMetadataDone;
    private final android.os.Handler nativeVkIsolatedHandler =
        new android.os.Handler(android.os.Looper.getMainLooper());

    private void closeNativeVkIsolatedProbe() {
        WebView probe = nativeVkIsolatedProbe;
        nativeVkIsolatedProbe = null;
        nativeVkIsolatedPublicSource = null;
        nativeVkIsolatedPlaybackSeen = false;
        nativeVkIsolatedMetadataDone = false;
        if (probe != null) {
            probe.stopLoading();
            probe.onPause();
            if (probe.getParent() instanceof android.view.ViewGroup)
                ((android.view.ViewGroup)probe.getParent()).removeView(probe);
            probe.destroy();
        }
    }

    private boolean nativeVkIsolatedCurrent(String token, WebView probe) {
        return probe != null && probe == nativeVkIsolatedProbe &&
            token.equals(nativeVkIsolatedSelection) && token.equals(nativeVkSelectionToken) &&
            web != null && !isFinishing() && !isDestroyed() && !nativePlayerLaunching &&
            nativeFilmDetailLayer != null && nativeFilmDetailLayer.getVisibility() == View.VISIBLE &&
            java.util.Objects.equals(nativeVkSelectionPage, web.getUrl());
    }

    private boolean sameNativeVkProbeEmbed(String requested, String actual) {
        if (!isNativeVkEmbed(actual)) return false;
        Uri a=Uri.parse(requested), b=Uri.parse(actual);
        return java.util.Objects.equals(a.getHost(), b.getHost()) &&
            java.util.Objects.equals(a.getQueryParameter("oid"), b.getQueryParameter("oid")) &&
            java.util.Objects.equals(a.getQueryParameter("id"), b.getQueryParameter("id"));
    }

    // A metadata URL must be independently public and not session-scoped.
    private boolean validateNativeVkIsolatedSource(NativeVkSource media) {
        if (media == null || !isNativeVkStandaloneSource(media.url)) return false;
        Uri u=Uri.parse(media.url);
        String p=u.getPath();
        if (p==null || u.getEncodedQuery()!=null || u.getFragment()!=null ||
                (u.getPort()!=-1 && u.getPort()!=443)) return false;
        String lower=p.toLowerCase(java.util.Locale.ROOT);
        if (lower.contains("/sig/") || lower.contains("/expires/") ||
                lower.contains("/srcip/") || lower.contains("/token/") ||
                lower.contains("/access_key/")) return false;
        if ("application/dash+xml".equals(media.mime)) return validateNativeVkDash(media.url,null);
        if (!"video/mp4".equals(media.mime)) return false;
        javax.net.ssl.HttpsURLConnection c=null;
        try {
            c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(media.url).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setRequestMethod("HEAD");
            c.setConnectTimeout(5000);
            c.setReadTimeout(5000);
            int code=c.getResponseCode();
            String type=c.getContentType(), cache=c.getHeaderField("Cache-Control");
            String policy=cache==null?"":cache.toLowerCase(java.util.Locale.ROOT);
            return code==200 && type!=null && type.toLowerCase(java.util.Locale.ROOT).startsWith("video/mp4") &&
                java.util.Arrays.asList(policy.replace(" ","").split(",")).contains("public") &&
                !policy.contains("private") && !policy.contains("no-store") && c.getHeaderField("Set-Cookie")==null;
        } catch(Exception ignored) { return false; }
        finally { if(c!=null)c.disconnect(); }
    }

    private void failNativeVkIsolated(String token, WebView probe, String reason) {
        if (!nativeVkIsolatedCurrent(token,probe)) return;
        android.util.Log.w("RuFilmTV-DIAG","VK_ISOLATED_FAILED reason="+reason+
            " browserVideo="+nativeVkIsolatedPlaybackSeen+" publicSource="+(nativeVkIsolatedPublicSource!=null));
        setNativeVkButtonState(3);
        clearCapturedMediaForNativeSelection();
        Toast.makeText(this,"VK: доступный источник не получен",Toast.LENGTH_SHORT).show();
    }

    private void maybeLaunchNativeVkIsolated(String token, WebView probe) {
        if (!nativeVkIsolatedCurrent(token,probe) || !nativeVkIsolatedPlaybackSeen ||
                nativeVkIsolatedPublicSource==null) return;
        NativeVkSource source=nativeVkIsolatedPublicSource;
        closeNativeVkIsolatedProbe();
        nativeVkHandoffStarted=true;
        nativePlayerLaunching=true;
        lastNativePlayerLaunchAt=System.currentTimeMillis();
        finishNativeVkButton();
        Intent intent=new Intent(this,NativePlayerActivity.class);
        intent.putExtra(NativePlayerActivity.EXTRA_URL,source.url);
        intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,source.mime);
        intent.putExtra(NativePlayerActivity.EXTRA_VK_SELECTION_TOKEN,token);
        intent.putExtra(NativePlayerActivity.EXTRA_START_POSITION_MS,0L);
        try {
            android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_HANDOFF format="+source.mime);
            startActivity(intent);
        } catch(Exception e) {
            nativePlayerLaunching=false;
            setNativeVkButtonState(3);
            clearCapturedMediaForNativeSelection();
            android.util.Log.w("RuFilmTV-DIAG","VK_ISOLATED_LAUNCH_FAILED "+e.getClass().getSimpleName());
        }
    }

    private void pollNativeVkIsolated(String token, WebView probe, String embed, long started) {
        if (!nativeVkIsolatedCurrent(token,probe)) {
            if (probe==nativeVkIsolatedProbe) closeNativeVkIsolatedProbe();
            return;
        }
        if (android.os.SystemClock.elapsedRealtime()-started>=25000L) {
            failNativeVkIsolated(token,probe,"timeout");
            return;
        }
        if (sameNativeVkProbeEmbed(embed,probe.getUrl())) {
            // Observe browser playback only; do not obtain network or DRM data
            // from the player. Mute the preparation view, not the native player.
            probe.evaluateJavascript("(function(){var active=false;document.querySelectorAll('video').forEach(function(v){v.muted=true;if(!v.paused&&v.readyState>=2&&v.videoWidth>0&&v.currentTime>0.3)active=true;});return active;})()", value -> {
                if (!nativeVkIsolatedCurrent(token,probe)) return;
                if ("true".equals(value) && !nativeVkIsolatedPlaybackSeen) {
                    nativeVkIsolatedPlaybackSeen=true;
                    android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_BROWSER_VIDEO ms="+
                        (android.os.SystemClock.elapsedRealtime()-started));
                }
                maybeLaunchNativeVkIsolated(token,probe);
                if (nativeVkIsolatedCurrent(token,probe) && nativeVkIsolatedPlaybackSeen &&
                        nativeVkIsolatedMetadataDone && nativeVkIsolatedPublicSource==null)
                    failNativeVkIsolated(token,probe,"no-public-source");
            });
        }
        nativeVkIsolatedHandler.postDelayed(() -> pollNativeVkIsolated(token,probe,embed,started),500L);
    }

    private void startNativeVkIsolatedProbe(int index,String embed,Button item,String label) {
        if (web==null || nativePlayerLaunching || !isNativeVkEmbed(embed) ||
                nativeFilmDetailLayer==null || nativeFilmDetailLayer.getVisibility()!=View.VISIBLE ||
                !(nativeFilmDetailLayer.getParent() instanceof FrameLayout)) {
            selectNativeVkStatusButton(item,label);
            setNativeVkButtonState(3);
            return;
        }
        String page=web.getUrl();
        if (page==null || !isNativeFilmDetailUrl(page)) return;
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("VK");
        final String token=java.util.UUID.randomUUID().toString();
        nativeVkSelectionToken=token;
        nativeVkIsolatedSelection=token;
        nativeVkSelectionPage=page;
        nativeVkSelectedEmbed=embed;
        nativeVkFrameIndex=index;
        // Keep the ordinary catalog capture path disarmed in this experiment.
        nativeVkFrameIsolated=false;
        nativeVkPendingButton=item;
        nativeVkPendingLabel=label;
        selectNativeVkStatusButton(item,label);
        final WebView probe=new WebView(this);
        nativeVkIsolatedProbe=probe;
        final long started=android.os.SystemClock.elapsedRealtime();
        android.webkit.WebSettings settings=probe.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(false);
        settings.setCacheMode(android.webkit.WebSettings.LOAD_DEFAULT);
        probe.setFocusable(false);
        probe.setFocusableInTouchMode(false);
        probe.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO_HIDE_DESCENDANTS);
        probe.setWebViewClient(new android.webkit.WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view,android.webkit.WebResourceRequest request) {
                return request.isForMainFrame() && !sameNativeVkProbeEmbed(embed,request.getUrl().toString());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,String url) {
                return !sameNativeVkProbeEmbed(embed,url);
            }
            @Override public void onPageFinished(WebView view,String url) {
                if(nativeVkIsolatedCurrent(token,probe))
                    android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_PAGE_FINISHED selected="+sameNativeVkProbeEmbed(embed,url));
            }
            @Override public void onReceivedError(WebView view,android.webkit.WebResourceRequest request,
                    android.webkit.WebResourceError error) {
                if(request.isForMainFrame()) failNativeVkIsolated(token,probe,"web-error-"+error.getErrorCode());
            }
            @Override public void onReceivedHttpError(WebView view,android.webkit.WebResourceRequest request,
                    android.webkit.WebResourceResponse response) {
                if(request.isForMainFrame()) failNativeVkIsolated(token,probe,"http-"+response.getStatusCode());
            }
        });
        probe.setWebChromeClient(new android.webkit.WebChromeClient());
        FrameLayout parent=(FrameLayout)nativeFilmDetailLayer.getParent();
        parent.addView(probe,parent.indexOfChild(nativeFilmDetailLayer),new FrameLayout.LayoutParams(-1,-1));
        nativeFilmDetailLayer.bringToFront();
        Uri auto=Uri.parse(embed);
        // Respect the provider's embed autoplay option, without synthesizing clicks.
        if(auto.getQueryParameter("autoplay")==null)
            auto=auto.buildUpon().appendQueryParameter("autoplay","1").build();
        android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_START index="+index);
        probe.loadUrl(auto.toString());
        // The metadata endpoint is the same exact embed document, fetched
        // independently without replaying browser headers or cookies.
        new Thread(() -> {
            NativeVkSource media=readNativeVkPublicMetadata(embed,null);
            final NativeVkSource approved=validateNativeVkIsolatedSource(media)?media:null;
            runOnUiThread(() -> {
                if(!nativeVkIsolatedCurrent(token,probe)) return;
                nativeVkIsolatedPublicSource=approved;
                nativeVkIsolatedMetadataDone=true;
                android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_PUBLIC_SOURCE available="+(approved!=null));
                maybeLaunchNativeVkIsolated(token,probe);
            });
        },"RuFilmTV-VKIsolatedPublic").start();
        nativeVkIsolatedHandler.postDelayed(() -> pollNativeVkIsolated(token,probe,embed,started),300L);
    }



    // Optional official VK API integration for an app-issued user authorization.
    // The credential stays in memory for this dialog only, is sent only to VK's
    // official API over HTTPS, and is never copied into a playback Intent.
    private NativeVkSource resolveNativeVkApiSource(String embed,String token) {
        javax.net.ssl.HttpsURLConnection c=null;
        try {
            if (!isNativeVkEmbed(embed) || token==null || token.isEmpty()) return null;
            Uri selected=Uri.parse(embed);
            String owner=selected.getQueryParameter("oid"), id=selected.getQueryParameter("id");
            if (owner==null || id==null || !owner.matches("-?[0-9]+") || !id.matches("[0-9]+")) return null;
            c=(javax.net.ssl.HttpsURLConnection)new java.net.URL("https://api.vk.com/method/video.get").openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestMethod("POST");
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type","application/x-www-form-urlencoded; charset=UTF-8");
            c.setRequestProperty("Accept","application/json");
            String form="v=5.199&videos="+java.net.URLEncoder.encode(owner+"_"+id,"UTF-8")+
                "&access_token="+java.net.URLEncoder.encode(token,"UTF-8");
            byte[] bytes=form.getBytes(java.nio.charset.StandardCharsets.UTF_8);
            c.setFixedLengthStreamingMode(bytes.length);
            try(java.io.OutputStream out=c.getOutputStream()) { out.write(bytes); }
            int http=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","VK_API_HTTP status="+http);
            if(http!=200) return null;
            String body;
            try(java.io.InputStream in=c.getInputStream();java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()) {
                byte[] b=new byte[8192];int n;
                while((n=in.read(b))!=-1) { if(out.size()+n>1024*1024) return null;out.write(b,0,n); }
                body=out.toString("UTF-8");
            }
            org.json.JSONObject root=new org.json.JSONObject(body);
            org.json.JSONObject error=root.optJSONObject("error");
            if(error!=null) {
                android.util.Log.i("RuFilmTV-DIAG","VK_API_REJECT code="+error.optInt("error_code",-1));
                return null;
            }
            org.json.JSONObject response=root.optJSONObject("response");
            org.json.JSONArray items=response==null?null:response.optJSONArray("items");
            if(items==null || items.length()!=1) return null;
            org.json.JSONObject video=items.optJSONObject(0);
            if(video==null || !owner.equals(video.optString("owner_id")) || !id.equals(video.optString("id")) ||
                video.optLong("duration",0)<=0 || video.optBoolean("is_private",false) ||
                video.optInt("is_private",0)!=0 || video.optBoolean("is_restricted",false) ||
                video.optInt("is_restricted",0)!=0 || video.optBoolean("is_drm",false) ||
                video.optInt("is_drm",0)!=0 || video.has("drm") || video.has("license_url") ||
                (video.has("can_play") && ("0".equals(video.optString("can_play")) ||
                "false".equalsIgnoreCase(video.optString("can_play"))))) return null;
            org.json.JSONObject files=video.optJSONObject("files");
            if(files==null) {
                android.util.Log.i("RuFilmTV-DIAG","VK_API_NO_FILES exact=true");
                return null;
            }
            // Only documented MP4 fields for the exact requested video, never
            // external players, trailer fields or arbitrary URLs from scripts.
            for(String key:new String[]{"mp4_720","mp4_480","mp4_360","mp4_1080","mp4_240","mp4_144"}) {
                String url=files.optString(key,"");
                if(!isNativeVkPublicMediaUrl(url)) continue;
                Uri u=Uri.parse(url);
                if(u.getFragment()!=null || (u.getPort()!=-1 && u.getPort()!=443)) continue;
                android.util.Log.i("RuFilmTV-DIAG","VK_API_SOURCE_READY exact=true quality="+key);
                return new NativeVkSource(url,"video/mp4");
            }
            android.util.Log.i("RuFilmTV-DIAG","VK_API_NO_SUPPORTED_MP4 exact=true");
        } catch(Exception e) {
            android.util.Log.w("RuFilmTV-DIAG","VK_API_FAILED "+e.getClass().getSimpleName());
        } finally { if(c!=null)c.disconnect(); }
        return null;
    }

    // Read only explicitly advertised public metadata from the loaded document.
    // No network interception, video internals, request headers, or blob extraction.
    private NativeVkSource resolveNativeVkLiveMetadata(String embed,String value) {
        try {
            if(value==null || value.length()>1024*1024 || !isNativeVkEmbed(embed)) return null;
            Object decoded=new org.json.JSONTokener(value).nextValue();
            if(!(decoded instanceof String)) return null;
            org.json.JSONObject snapshot=new org.json.JSONObject((String)decoded);
            Uri requested=Uri.parse(embed);
            String owner=requested.getQueryParameter("oid"),id=requested.getQueryParameter("id");
            org.json.JSONArray records=snapshot.optJSONArray("metadata");
            if(records==null) return null;
            for(int i=0;i<Math.min(16,records.length());i++) {
                try {
                    Object json=new org.json.JSONTokener(records.optString(i)).nextValue();
                    NativeVkSource source=chooseNativeVkSource(json,owner,id,null);
                    if(validateNativeVkIsolatedSource(source)) return source;
                } catch(Exception ignored) {}
            }
        } catch(Exception ignored) {}
        return null;
    }

    private android.app.Dialog nativeVkManualTestDialog;

    // Explicit diagnostic only. Normal episode selection is unchanged.
    // Do not intercept requests or transfer browser cookies, private URLs or
    // authorization headers into Media3.
    private void showNativeVkManualTest(String embed,String label) {
        if (!isNativeVkEmbed(embed) || isFinishing() || isDestroyed() ||
                nativePlayerLaunching || nativeVkManualTestDialog != null ||
                nativeVkIsolatedProbe != null || !nativeVkReloadToken.isEmpty()) {
            Toast.makeText(this,"VK: завершите текущее подключение",Toast.LENGTH_SHORT).show();
            return;
        }
        final long started=android.os.SystemClock.elapsedRealtime();
        final android.app.Dialog dialog=new android.app.Dialog(this,android.R.style.Theme_Material_NoActionBar);
        final WebView probe=new WebView(this);
        final WebView catalog=web;
        final LinearLayout panel=new LinearLayout(this);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackgroundColor(0xff181818);
        LinearLayout controls=new LinearLayout(this);
        controls.setOrientation(LinearLayout.HORIZONTAL);
        Button close=button("ЗАКРЫТЬ ТЕСТ · "+label,false);
        Button media3=button("⛶ Media3",false);
        Button api=button("VK API",false);
        final String[] apiToken={""};
        controls.addView(close,new LinearLayout.LayoutParams(0,dp(52),1));
        controls.addView(media3,new LinearLayout.LayoutParams(0,dp(52),1));
        controls.addView(api,new LinearLayout.LayoutParams(0,dp(52),1));
        panel.addView(controls,new LinearLayout.LayoutParams(-1,dp(52)));
        final android.widget.TextView status=new android.widget.TextView(this);
        status.setTextColor(Color.WHITE);
        status.setPadding(dp(12),dp(6),dp(12),dp(6));
        status.setText("Запустите видео вручную, затем нажмите Media3.");
        panel.addView(status,new LinearLayout.LayoutParams(-1,-2));
        panel.addView(probe,new LinearLayout.LayoutParams(-1,0,1));
        android.webkit.WebSettings settings=probe.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setCacheMode(android.webkit.WebSettings.LOAD_DEFAULT);
        probe.setWebViewClient(new android.webkit.WebViewClient() {
            @Override public boolean shouldOverrideUrlLoading(WebView view,android.webkit.WebResourceRequest request) {
                return request.isForMainFrame() && !sameNativeVkProbeEmbed(embed,request.getUrl().toString());
            }
            @Override public boolean shouldOverrideUrlLoading(WebView view,String url) {
                return !sameNativeVkProbeEmbed(embed,url);
            }
            @Override public void onPageFinished(WebView view,String url) {
                if(nativeVkManualTestDialog==dialog)
                    android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_PAGE_FINISHED selected="+sameNativeVkProbeEmbed(embed,url));
            }
            @Override public void onReceivedError(WebView view,android.webkit.WebResourceRequest request,
                    android.webkit.WebResourceError error) {
                if(request.isForMainFrame() && nativeVkManualTestDialog==dialog)
                    android.util.Log.w("RuFilmTV-DIAG","VK_MANUAL_TEST_WEB_ERROR code="+error.getErrorCode());
            }
            @Override public void onReceivedHttpError(WebView view,android.webkit.WebResourceRequest request,
                    android.webkit.WebResourceResponse response) {
                if(request.isForMainFrame() && nativeVkManualTestDialog==dialog)
                    android.util.Log.w("RuFilmTV-DIAG","VK_MANUAL_TEST_HTTP_ERROR code="+response.getStatusCode());
            }
        });
        probe.setWebChromeClient(new android.webkit.WebChromeClient());
        dialog.setContentView(panel);
        dialog.setOnDismissListener(ignored -> {
            if(nativeVkManualTestDialog==dialog) nativeVkManualTestDialog=null;
            apiToken[0]="";
            probe.stopLoading();
            probe.onPause();
            panel.removeView(probe);
            probe.destroy();
            if(catalog!=null && !isFinishing() && !isDestroyed()) catalog.onResume();
            android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_CLOSED");
        });
        close.setOnClickListener(v -> dialog.dismiss());
        api.setOnClickListener(v -> {
            android.widget.EditText input=new android.widget.EditText(this);
            input.setSingleLine(true);
            input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD);
            input.setHint("Ключ вашего авторизованного приложения VK");
            android.app.AlertDialog auth=new android.app.AlertDialog.Builder(this)
                .setTitle("Официальный VK API")
                .setMessage("Только ключ, выданный VK для вашего приложения с разрешением на просмотр видео. Не пароль VK. Ключ хранится только до закрытия теста.")
                .setView(input)
                .setNegativeButton("Отмена",null)
                .setNeutralButton("Очистить",(d,w)->{apiToken[0]="";api.setText("VK API");})
                .setPositiveButton("Применить",(d,w)->{
                    apiToken[0]=input.getText().toString().trim();
                    input.setText("");
                    api.setText(apiToken[0].isEmpty()?"VK API":"VK API ✓");
                }).create();
            if(auth.getWindow()!=null) auth.getWindow().addFlags(android.view.WindowManager.LayoutParams.FLAG_SECURE);
            auth.show();
        });
        media3.setOnClickListener(v -> {
            if(nativeVkManualTestDialog!=dialog || !sameNativeVkProbeEmbed(embed,probe.getUrl())) {
                status.setText("Дождитесь загрузки выбранного видео VK.");
                return;
            }
            media3.setEnabled(false);
            status.setText("Проверяем доступный источник для Media3…");
            android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_MEDIA3_CLICK ms="+
                (android.os.SystemClock.elapsedRealtime()-started));
            final String token=apiToken[0];
            probe.evaluateJavascript("(function(){var v=Array.from(document.querySelectorAll('video'));var active=v.some(function(x){return !x.paused&&!x.ended&&x.readyState>=2&&x.videoWidth>0;});var meta=Array.from(document.querySelectorAll('script[type=\"application/ld+json\"],script[type=\"application/json\"]')).slice(0,16).map(function(x){return x.textContent||'';}).filter(function(t){return t.length<=65536;});return JSON.stringify({active:active,count:v.length,metadata:meta});})()",value -> {
                if(nativeVkManualTestDialog!=dialog || isFinishing() || isDestroyed()) return;
                try {
                    Object decoded=new org.json.JSONTokener(value).nextValue();
                    org.json.JSONObject snapshot=new org.json.JSONObject(String.valueOf(decoded));
                    android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_BROWSER_VIDEO active="+snapshot.optBoolean("active")+" elements="+snapshot.optInt("count")+" metadata="+(snapshot.optJSONArray("metadata")==null?0:snapshot.optJSONArray("metadata").length()));
                } catch(Exception ignored) {}
                new Thread(() -> {
                    final NativeVkSource approved=token.isEmpty()?resolveNativeVkLiveMetadata(embed,value):resolveNativeVkApiSource(embed,token);
                    runOnUiThread(() -> {
                        if(nativeVkManualTestDialog!=dialog || isFinishing() || isDestroyed()) return;
                        android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_PUBLIC_SOURCE available="+(approved!=null));
                        if(approved==null) {
                            media3.setEnabled(true);
                            status.setText(token.isEmpty()?"VK не объявил доступный источник в текущем документе. Официальный API требует авторизации приложения.":"VK API не вернул доступный MP4 для выбранного видео.");
                            return;
                        }
                        Intent intent=new Intent(this,NativePlayerActivity.class);
                        intent.putExtra(NativePlayerActivity.EXTRA_URL,approved.url);
                        intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,approved.mime);
                        intent.putExtra(NativePlayerActivity.EXTRA_PUBLIC_VK_TEST,true);
                        intent.putExtra(NativePlayerActivity.EXTRA_VK_SELECTION_TOKEN,java.util.UUID.randomUUID().toString());
                        intent.putExtra(NativePlayerActivity.EXTRA_START_POSITION_MS,0L);
                        dialog.dismiss();
                        try {
                            android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_MEDIA3_HANDOFF format="+approved.mime);
                            startActivity(intent);
                        } catch(Exception e) {
                            android.util.Log.w("RuFilmTV-DIAG","VK_MANUAL_TEST_MEDIA3_FAILED "+e.getClass().getSimpleName());
                            Toast.makeText(this,"Не удалось открыть Media3",Toast.LENGTH_SHORT).show();
                        }
                    });
                },"RuFilmTV-VKManualPublic").start();
            });
        });
        nativeVkManualTestDialog=dialog;
        if(catalog!=null) catalog.onPause();
        dialog.show();
        if(dialog.getWindow()!=null) dialog.getWindow().setLayout(-1,-1);
        android.util.Log.i("RuFilmTV-DIAG","VK_MANUAL_TEST_OPEN");
        probe.loadUrl(embed);
    }

    private Button nativeVkPendingButton;
    private String nativeVkPendingLabel = "";
    private Button nativeVkStatusButton;
    private String nativeVkStatusLabel = "";
    private int nativeVkButtonState = 0;
    private android.content.res.ColorStateList nativeVkOriginalTint;
    private android.content.res.ColorStateList nativeVkOriginalTextColors;

    private void selectNativeVkStatusButton(Button item, String label) {
        if (nativeVkStatusButton != null && nativeVkStatusButton != item) {
            nativeVkStatusButton.setEnabled(true);
            nativeVkStatusButton.setText(nativeVkStatusLabel);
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
        item.setText(nativeVkStatusLabel + (state == 1 ? " · ПОДКЛЮЧЕНИЕ…" :
            state == 2 ? " · ПОДКЛЮЧЕНО" : " · НЕ ПОДКЛЮЧЕНО"));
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
                item.setText(label);
            }
        }
    }

    // The selected frame may advertise a standard, independently public MPD.
    // Do not copy request cookies, authorization, referer headers or signed URLs.
    private void considerNativeVkPublicManifest(String url, String referer) {
        final String selection = nativeVkSelectionToken;
        final String embed = nativeVkSelectedEmbed;
        final String page = nativeVkSelectionPage;
        if (selection.isEmpty() || nativeVkHandoffStarted || !isNativeVkEmbed(embed) ||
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
        new Thread(() -> {
            // Anonymous public validation; the original manifest is not modified.
            if (!validateNativeVkDash(url, null)) return;
            runOnUiThread(() -> {
                if (web==null || isFinishing() || isDestroyed() || nativePlayerLaunching ||
                        nativeVkHandoffStarted || !selection.equals(nativeVkSelectionToken) ||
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
        final long generation = mediaCaptureGeneration;
        final String userAgent = cachedWebViewUserAgent;
        new Thread(() -> {
            NativeVkSource media = readNativeVkPublicMetadata(embed, userAgent);
            runOnUiThread(() -> {
                if (isFinishing() || isDestroyed() || web == null || nativePlayerLaunching ||
                    !selection.equals(nativeVkSelectionToken) || generation != mediaCaptureGeneration ||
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

    // Called on the main looper by the player that owns this exact selection.
    // A single shared retry budget also covers the previous connection retries.
    public static boolean requestNativeVkTrackRetry(String selection) {
        MainActivity a = rufilmActiveInstance;
        if (a == null || a.web == null || selection == null || selection.isEmpty() ||
                selection.equals(a.nativeVkIsolatedSelection) ||
                !selection.equals(a.nativeVkSelectionToken) ||
                !a.nativePlayerLaunching || !a.nativeVkHandoffStarted ||
                a.nativeVkActiveRetry != 0 || a.nativeVkRetryAfterPlayerExit ||
                a.nativeVkFrameIndex < 0 ||
                !java.util.Objects.equals(a.nativeVkSelectionPage,a.web.getUrl())) return false;
        a.nativeVkRetryAfterPlayerExit = true;
        return true;
    }

    private void refreshNativeVkAfterPlayerExit() {
        if (web == null || nativePlayerLaunching ||
                !"VK".equalsIgnoreCase(nativeSelectedProvider) || !nativeVkHandoffStarted) return;
        final String page = web.getUrl();
        if (page == null || !isNativeFilmDetailUrl(page) ||
                !java.util.Objects.equals(nativeVkSelectionPage,page)) return;
        if (!nativeVkIsolatedSelection.isEmpty() && nativeVkIsolatedSelection.equals(nativeVkSelectionToken)) {
            clearCapturedMediaForNativeSelection();
            android.util.Log.i("RuFilmTV-DIAG","VK_ISOLATED_RETURN_NO_RELOAD");
            return;
        }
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
            " retry="+retry+" reason="+reason);
        if (retry >= 1) {
            setNativeVkButtonState(3);
            clearCapturedMediaForNativeSelection();
            Toast.makeText(this,message,Toast.LENGTH_LONG).show();
            return;
        }
        final Button item = nativeVkPendingButton;
        final String label = nativeVkPendingLabel;
        startNativeVkFrameReload(frameIndex,expectedSource,retry+1);
        if (item != null && item.getParent() != null && !nativeVkReloadToken.isEmpty()) {
            nativeVkPendingButton = item;
            nativeVkPendingLabel = label;
            item.setEnabled(false);
            setNativeVkButtonState(1);
        }
        android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_AUTO_RETRY index="+frameIndex);
    }

    private void startNativeVkFrameReload(int frameIndex, String expectedSource, int retry) {
        if (web == null || frameIndex < 0 || nativePlayerLaunching) return;
        final String page = web.getUrl();
        if (page == null || !isNativeFilmDetailUrl(page)) return;
        clearCapturedMediaForNativeSelection();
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
        web.postDelayed(() -> {
            if (!token.equals(nativeVkReloadToken)) return;
            retryNativeVkFrame(frameIndex,expectedSource,page,retry,"page-timeout",
                "VK: не удалось обновить страницу выбранной серии");
        }, 30000L);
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
        if (web == null || !token.equals(nativeVkReloadToken) ||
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
            if (!token.equals(nativeVkReloadToken) || !java.util.Objects.equals(nativeVkReloadPage,web.getUrl())) return;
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
        if (web == null || frameIndex < 0 || nativePlayerLaunching) return;
        final Button loadingButton = nativeVkPendingButton;
        final String loadingLabel = nativeVkPendingLabel;
        clearCapturedMediaForNativeSelection();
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
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_VK_AUTOPLAY_ARMED index=" + frameIndex + " freshFrame=true");
            });
            // Diagnose a slow embed without tearing it down prematurely.
            // A slow source may need the complete 45-second capture window.
            web.postDelayed(() -> {
                if (!selection.equals(nativeVkSelectionToken) ||
                    !java.util.Objects.equals(page, web.getUrl()) || nativeVkHandoffStarted) return;
                synchronized (mediaCaptureLock) {
                    android.util.Log.i("RuFilmTV-DIAG","NATIVE_VK_MEDIA_PROGRESS index="+frameIndex+
                        " retry="+retry+" video="+(capturedOkVideoUrl!=null)+
                        " audio="+(capturedOkAudioUrl!=null)+" source="+(capturedMediaUrl!=null));
                }
            }, 20000L);
            web.postDelayed(() -> {
                if (!selection.equals(nativeVkSelectionToken) ||
                    !java.util.Objects.equals(page, web.getUrl()) || nativeVkHandoffStarted) return;
                retryNativeVkFrame(frameIndex,expectedSource,page,retry,"track-timeout",
                    "VK: не получены дорожки выбранной серии");
            }, 45000L);
        });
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
        hero.addView(poster, new LinearLayout.LayoutParams(dp(220), dp(124)));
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
        Button watch = button("ВЫБРАТЬ СЕРИЮ", false);
        watch.setFocusable(true);
        watch.setEnabled(true);
        watch.setContentDescription("Перейти к выбору сезона и серии");
        nativeEpisodeActionButton = watch;
        LinearLayout.LayoutParams wp = new LinearLayout.LayoutParams(dp(210), dp(48));
        wp.topMargin = dp(18);
        info.addView(watch, wp);
        watch.setOnClickListener(v -> {
            if (!selectedNativeEpisodeLabel.isEmpty()) {
                showNativeFilmSourceDialog();
                return;
            }
            if (nativeEpisodeOptionsView != null) {
                View target = nativeEpisodeOptionsView;
                if (target instanceof android.view.ViewGroup) {
                    android.view.ViewGroup group = (android.view.ViewGroup) target;
                    for (int i = 0; i < group.getChildCount(); i++) {
                        View child = group.getChildAt(i);
                        if (child instanceof android.view.ViewGroup) {
                            android.view.ViewGroup row = (android.view.ViewGroup) child;
                            for (int j = 0; j < row.getChildCount(); j++) {
                                View option = row.getChildAt(j);
                                if (option.isFocusable()) { target = option; break; }
                            }
                        }
                        if (target != nativeEpisodeOptionsView) break;
                    }
                }
                target.requestFocus();
                android.view.ViewParent parent = nativeEpisodeOptionsView.getParent();
                while (parent != null && !(parent instanceof ScrollView)) parent = parent.getParent();
                if (parent instanceof ScrollView) {
                    ScrollView sc = (ScrollView) parent;
                    View finalTarget = target;
                    sc.post(() -> sc.smoothScrollTo(0, Math.max(0, finalTarget.getTop() - dp(80))));
                }
            } else {
                Toast.makeText(this, "Нативный список серий этого плеера пока не обнаружен", Toast.LENGTH_LONG).show();
                android.util.Log.w("RuFilmTV-DIAG", "Native episode selector unavailable; website fallback disabled");
            }
        });
        page.addView(hero, new LinearLayout.LayoutParams(-1, -2));
        if (!description.isEmpty()) {
            TextView heading = text("О ФИЛЬМЕ", 14, Color.WHITE, true);
            heading.setPadding(0, dp(24), 0, dp(8));
            page.addView(heading);
            TextView synopsis = text(description, 15, muted, false);
            synopsis.setMaxLines(8);
            page.addView(synopsis);
        }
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
        watch.requestFocus();
    }

'''
if 'private boolean isNativeFilmDetailUrl(String url)' not in s:
    if anchor not in s: raise SystemExit("Native detail method insertion anchor missing")
    s = s.replace(anchor, methods + anchor, 1)

p.write_text(s, encoding="utf-8")
print("Native film detail screen patch applied.")
