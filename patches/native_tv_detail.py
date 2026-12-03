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
     '    private String nativeAllohaApiRequestKey = "";\n    private FrameLayout nativeCatalogLayer;\n    private FrameLayout nativeFilmDetailLayer;\n    private Button nativeEpisodeActionButton;\n    private View nativeEpisodeOptionsView;\n    private String selectedNativeEpisodeLabel = "";\n',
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
'''                if (isNativeFilmsCatalogUrl(url)) {
                    if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.GONE);
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    showNativeCatalogLoading();
                } else if (isNativeFilmDetailUrl(url)) {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                    if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    showNativeFilmDetailLoading();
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
                        loadNativeFilmDetailFromPage(view);
                    } else {
                        if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                        if (nativeFilmDetailLayer != null) nativeFilmDetailLayer.setVisibility(View.GONE);
                        view.setVisibility(View.VISIBLE);
                    }''',
     'page finish routing')

anchor = '    private boolean isSameOkRuPlayerPage(String referer, String selected) {'
methods = r'''
    private org.json.JSONObject fetchNativeAllohaRecord(String query) throws Exception {
        java.net.HttpURLConnection connection = null;
        try {
            URL apiUrl = new URL("https://api.alloha.tv/?" + query);
            connection = (java.net.HttpURLConnection) apiUrl.openConnection();
            connection.setRequestMethod("GET");
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(20000);
            connection.setInstanceFollowRedirects(true);
            connection.setRequestProperty("Accept", "application/json");
            connection.setRequestProperty("User-Agent", cachedWebViewUserAgent == null || cachedWebViewUserAgent.isEmpty()
                    ? "Mozilla/5.0 (Linux; Android 11; Android TV) AppleWebKit/537.36 Chrome/158 Safari/537.36"
                    : cachedWebViewUserAgent);
            int code = connection.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_HTTP code=" + code + " queryType=" + (query.contains("&kp=") ? "kp" : (query.contains("&name=") ? "name" : "other")));
            java.io.InputStream stream = code >= 200 && code < 300 ? connection.getInputStream() : connection.getErrorStream();
            java.io.ByteArrayOutputStream output = new java.io.ByteArrayOutputStream();
            if (stream != null) {
                try (java.io.InputStream input = stream) {
                    byte[] buffer = new byte[8192]; int count;
                    while ((count = input.read(buffer)) != -1) output.write(buffer, 0, count);
                }
            }
            if (code < 200 || code >= 300) throw new IllegalStateException("HTTP " + code);
            String responseText = output.toString("UTF-8");
            org.json.JSONObject response = new org.json.JSONObject(responseText);
            android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_RESPONSE status=" + response.optString("status") +
                    " rootKeys=" + response.names() + " dataType=" + (response.opt("data") == null ? "null" : response.opt("data").getClass().getSimpleName()) +
                    " length=" + responseText.length());
            if (!"success".equalsIgnoreCase(response.optString("status")))
                throw new IllegalStateException("API status=" + response.optString("status"));
            Object raw = response.opt("data");
            org.json.JSONObject record = findNativeAllohaRecord(raw, 0);
            if (record != null) return record;
            if (response.has("seasons")) return response;
            String shape = raw instanceof org.json.JSONObject
                    ? "objectKeys=" + ((org.json.JSONObject) raw).names()
                    : (raw == null ? "data=null" : "dataType=" + raw.getClass().getSimpleName());
            throw new IllegalStateException("No series record in API response; " + shape);
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private org.json.JSONObject findNativeAllohaRecord(Object node, int depth) {
        if (node == null || depth > 6) return null;
        if (node instanceof org.json.JSONObject) {
            org.json.JSONObject object = (org.json.JSONObject) node;
            if (object.has("seasons")) return object;
            java.util.Iterator<String> keys = object.keys();
            while (keys.hasNext()) {
                Object child = object.opt(keys.next());
                org.json.JSONObject found = findNativeAllohaRecord(child, depth + 1);
                if (found != null) return found;
            }
        } else if (node instanceof org.json.JSONArray) {
            org.json.JSONArray array = (org.json.JSONArray) node;
            for (int i = 0; i < array.length(); i++) {
                org.json.JSONObject found = findNativeAllohaRecord(array.opt(i), depth + 1);
                if (found != null) return found;
            }
        }
        return null;
    }

    private void requestNativeAllohaSeasonInventory(String kpId, String title, int year, LinearLayout container) {
        if (container == null || web == null) return;
        String requestKey = (kpId == null ? "" : kpId) + "|" + (title == null ? "" : title) + "|" + year;
        if (requestKey.equals(nativeAllohaApiRequestKey)) return;
        nativeAllohaApiRequestKey = requestKey;
        new Thread(() -> {
            org.json.JSONArray inventory = new org.json.JSONArray();
            try {
                String token = "04941a9a3ca3ac16e2b4327347bbc1";
                org.json.JSONObject selected = null;
                Exception kpFailure = null;
                if (kpId != null && kpId.matches("\\d{4,}")) {
                    try { selected = fetchNativeAllohaRecord("token=" + token + "&kp=" + kpId); }
                    catch (Exception e) { kpFailure = e; }
                    if (selected == null || !selected.has("seasons")) {
                        android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_KP_LOOKUP_FAILED kp=" + kpId +
                                " title=" + title + " reason=" + (kpFailure == null ? "record-without-seasons" : kpFailure.toString()));
                        selected = null;
                    }
                } else {
                    android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_KP_ID_MISSING title=" + title + " pageYear=" + year);
                }
                Exception nameFailure = null;
                if (selected == null && title != null && !title.trim().isEmpty()) {
                    String encoded = java.net.URLEncoder.encode(title.trim(), "UTF-8");
                    try {
                        selected = fetchNativeAllohaRecord("token=" + token + "&name=" + encoded);
                        if (selected != null && !selected.has("seasons")) selected = null;
                    } catch (Exception e) {
                        nameFailure = e;
                        android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_NAME_LOOKUP_FAILED title=" + title + " reason=" + e.toString());
                    }
                }
                if (selected == null) throw new IllegalStateException("Alloha record not found; kp=" +
                        (kpFailure == null ? "not-used-or-empty" : kpFailure.toString()) + "; name=" +
                        (nameFailure == null ? "no-record-or-empty" : nameFailure.toString()));
                Object rawSeasons = selected.opt("seasons");
                if (rawSeasons == null) throw new IllegalStateException("Alloha response has no seasons");
                java.util.ArrayList<org.json.JSONObject> seasonEntries = new java.util.ArrayList<>();
                if (rawSeasons instanceof org.json.JSONObject) {
                    org.json.JSONObject seasonMap = (org.json.JSONObject) rawSeasons;
                    java.util.Iterator<String> seasonKeys = seasonMap.keys();
                    while (seasonKeys.hasNext()) {
                        String key = seasonKeys.next();
                        org.json.JSONObject entry = new org.json.JSONObject();
                        entry.put("key", key);
                        entry.put("value", seasonMap.opt(key));
                        seasonEntries.add(entry);
                    }
                } else if (rawSeasons instanceof org.json.JSONArray) {
                    org.json.JSONArray seasonsArray = (org.json.JSONArray) rawSeasons;
                    for (int i = 0; i < seasonsArray.length(); i++) {
                        org.json.JSONObject entry = seasonsArray.optJSONObject(i);
                        if (entry != null) seasonEntries.add(entry);
                    }
                } else {
                    throw new IllegalStateException("Unsupported Alloha seasons type=" + rawSeasons.getClass().getSimpleName());
                }
                java.util.TreeMap<Integer, org.json.JSONArray> sortedInventory = new java.util.TreeMap<>();
                for (org.json.JSONObject seasonEntry : seasonEntries) {
                    String seasonKey = seasonEntry.optString("key",
                            seasonEntry.optString("season", seasonEntry.optString("number", "")));
                    int seasonNumber;
                    try { seasonNumber = Integer.parseInt(seasonKey); } catch (Exception ignored) { continue; }
                    org.json.JSONObject seasonValue = seasonEntry.optJSONObject("value");
                    if (seasonValue == null) seasonValue = seasonEntry;
                    Object rawEpisodes = seasonValue.opt("episodes");
                    java.util.TreeSet<Integer> episodeSet = new java.util.TreeSet<>();
                    if (rawEpisodes instanceof org.json.JSONObject) {
                        org.json.JSONObject episodeMap = (org.json.JSONObject) rawEpisodes;
                        java.util.Iterator<String> epKeys = episodeMap.keys();
                        while (epKeys.hasNext()) {
                            try { episodeSet.add(Integer.parseInt(epKeys.next())); } catch (Exception ignored) { }
                        }
                    } else if (rawEpisodes instanceof org.json.JSONArray) {
                        org.json.JSONArray eps = (org.json.JSONArray) rawEpisodes;
                        for (int i = 0; i < eps.length(); i++) {
                            Object ep = eps.opt(i);
                            int number = -1;
                            if (ep instanceof org.json.JSONObject) {
                                org.json.JSONObject epObj = (org.json.JSONObject) ep;
                                Object keyValue = epObj.opt("key");
                                if (keyValue != null) {
                                    try { number = Integer.parseInt(String.valueOf(keyValue)); } catch (Exception ignored) { }
                                }
                                if (number < 1) number = epObj.optInt("episode", epObj.optInt("number", -1));
                            } else {
                                try { number = Integer.parseInt(String.valueOf(ep)); } catch (Exception ignored) { }
                            }
                            if (number > 0) episodeSet.add(number);
                        }
                    } else if (rawEpisodes instanceof Number) {
                        int count = ((Number) rawEpisodes).intValue();
                        for (int n = 1; n <= count; n++) episodeSet.add(n);
                    }
                    if (episodeSet.isEmpty()) continue;
                    org.json.JSONArray episodeNumbers = new org.json.JSONArray();
                    for (Integer number : episodeSet) episodeNumbers.put(number);
                    sortedInventory.put(seasonNumber, episodeNumbers);
                }
                for (java.util.Map.Entry<Integer, org.json.JSONArray> season : sortedInventory.entrySet()) {
                    org.json.JSONObject item = new org.json.JSONObject();
                    item.put("season", season.getKey());
                    item.put("episodeCount", season.getValue().length());
                    item.put("episodeNumbers", season.getValue());
                    item.put("url", "");
                    inventory.put(item);
                }
                if (inventory.length() == 0) throw new IllegalStateException("Alloha seasons contain no episode lists");
                android.util.Log.i("RuFilmTV-DIAG", "ALLOHA_API_OK kp=" + selected.optString("id_kp") +
                        " title=" + selected.optString("name") + " seasons=" + inventory.length());
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV-DIAG", "ALLOHA_API_FAILED kp=" + kpId + " title=" + title, e);
            }
            final String inventoryJson = inventory.toString();
            final boolean failed = inventory.length() == 0;
            runOnUiThread(() -> {
                if (failed) nativeAllohaApiRequestKey = "";
                if (web == null || container.getParent() == null) return;
                String updateJs = "(function(){window.__rfNativeApiSeasons=" + inventoryJson +
                        ";window.__rfNativeApiFailed=" + failed + ";window.__rfNativeApiRequested=true;return true;})()";
                web.evaluateJavascript(updateJs, result -> loadNativePlayerFrameButtons(container, 0));
            });
        }, "RuFilmTV-AllohaCatalog").start();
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
          "var a=[].slice.call(root.querySelectorAll('iframe')).map(function(f,i){var r=f.getBoundingClientRect(),st=getComputedStyle(f),u=f.getAttribute('src')||f.getAttribute('data-src')||'';if(r.width<8||r.height<8||st.display==='none'||st.visibility==='hidden')return null;var h='',q={};try{var z=new URL(u,location.href);h=z.hostname.toLowerCase();z.searchParams.forEach(function(v,k){q[k.toLowerCase()]=v;});}catch(e){}" +
          "var p=/ok\\.ru|okcdn/.test(h)?'OK.ru':(/vk\\.com|vk\\.ru|vkvideo|vkuser/.test(h)?'VK':(/ntv\\.ru/.test(h)?'NTV':(/alloha|quartz|stravers|userplay|play-revers/.test(h)?'Внешний плеер':'Плеер')));" +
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
                        requestNativeAllohaSeasonInventory(f.optString("kpId", ""),
                                f.optString("seriesTitle", ""), f.optInt("seriesYear", 0), container);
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
                            final int[] selectedSeason = {season};
                            final int[] selectedCount = {episodeCount};
                            Button seasonButton = button("СЕЗОН " + season + "  ▾", true);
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
                                if (episodeNumbers != null) {
                                    for (int ei = 0; ei < episodeNumbers.length(); ei++) {
                                        int n = episodeNumbers.optInt(ei, -1);
                                        if (n > 0) episodeIds.add(n);
                                    }
                                }
                                if (episodeIds.isEmpty()) {
                                    for (int n = 1; n <= selectedCount[0]; n++) episodeIds.add(n);
                                }
                                String[] labels = new String[episodeIds.size()];
                                for (int epIndex = 0; epIndex < episodeIds.size(); epIndex++) labels[epIndex] = "Серия " + episodeIds.get(epIndex);
                                final java.util.ArrayList<Integer> selectableEpisodeIds = episodeIds;
                                new AlertDialog.Builder(this).setTitle("Сезон " + selectedSeason[0] + " — выберите серию")
                                    .setItems(labels, (dialog, which) -> {
                                        int selectedEpisode = selectableEpisodeIds.get(which);
                                        episodeButton.setText("СЕРИЯ " + selectedEpisode + "  ▾");
                                        startNativeAllohaEpisode(index, selectedSeason[0], selectedEpisode);
                                    }).setNegativeButton("Закрыть", null).show();
                            });
                        } else {
                            android.util.Log.w("RuFilmTV-DIAG", "Alloha season inventory unavailable; pageSeason=" + season + " episodeCount=" + episodeCount);
                        }
                        continue;
                    }
                    String label = frames.length() == 1 ? "СМОТРЕТЬ" : provider + " " + (i + 1);
                    Button item = button(label, false);
                    item.setTextSize(13);
                    item.setMinWidth(dp(120));
                    LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-2, dp(46));
                    bp.setMargins(0, 0, dp(8), 0);
                    buttons.addView(item, bp);
                    item.setOnClickListener(v -> {
                        item.setEnabled(false);
                        item.setText("ПОДКЛЮЧЕНИЕ…");
                        startNativeFrameSource(index, provider);
                        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(() -> {
                            if (item.getParent() != null && !item.isEnabled()) {
                                item.setEnabled(true);
                                item.setText("ПОВТОРИТЬ");
                            }
                        }, 30000L);
                    });
                }
                horizontal.addView(buttons);
                section.addView(horizontal);
                container.addView(section);
                android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_CHOOSER frames=" + frames.length() + " data=" + payload);
            } catch (Exception e) {
                android.util.Log.w("RuFilmTV", "Native frame chooser parse failed", e);
            }
        }));
    }

    private void startNativeAllohaEpisode(int frameIndex, int season, int episode) {
        if (web == null || frameIndex < 0 || season < 1 || episode < 1) return;
        clearCapturedMediaForNativeSelection();
        setNativeSelectedProvider("AllohaTV");
        armMxPlayIntent();
        final String js = "(function(idx,season,episode){try{" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var f=root.querySelectorAll('iframe')[idx];if(!f)return 'missing';" +
          "var u=new URL(f.getAttribute('src')||f.getAttribute('data-src')||'',location.href);" +
          "if(!u.searchParams.has('token_movie')&&!/alloha|stravers|quartz/i.test(u.hostname))return 'not-alloha';" +
          "u.searchParams.set('season',String(season));u.searchParams.set('episode',String(episode));u.searchParams.set('autoplay','1');u.searchParams.set('auto_play','1');" +
          "f.src=u.toString();return 'selected:'+season+':'+episode;" +
          "}catch(e){return 'error:'+String(e);}})("+frameIndex+","+season+","+episode+")";
        web.evaluateJavascript(js, result -> {
            android.util.Log.i("RuFilmTV-DIAG", "NATIVE_ALLOHA_EPISODE season=" + season + " episode=" + episode + " result=" + result);
            if (result == null || !result.contains("selected:")) {
                mxPlayIntentUntil = 0L;
                Toast.makeText(this, "Не удалось выбрать серию AllohaTV", Toast.LENGTH_LONG).show();
            } else {
                selectedNativeEpisodeLabel = season + " сезон, " + episode + " серия";
                Toast.makeText(this, "Запускаем " + selectedNativeEpisodeLabel + "…", Toast.LENGTH_SHORT).show();
            }
        });
    }

    private void startNativeFrameSource(int frameIndex, String provider) {
        if (web == null || frameIndex < 0) return;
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
