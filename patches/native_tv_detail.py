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
     '    private FrameLayout nativeCatalogLayer;\n    private FrameLayout nativeFilmDetailLayer;\n',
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
    private void showNativeFilmSourceDialog() {
        if (web == null) return;
        final String js = "(function(){try{" +
          "var out=[],nodes=[].slice.call(document.querySelectorAll('a,button,[role=button],[role=tab],input[type=button],iframe'));" +
          "nodes.forEach(function(e,i){try{var tx=(e.innerText||e.textContent||e.value||e.getAttribute('aria-label')||e.getAttribute('title')||'').replace(/\\s+/g,' ').trim();" +
          "var src=e.src||e.href||'';var host='';try{host=new URL(src,location.href).hostname.toLowerCase();}catch(x){}" +
          "var probe=(tx+' '+host+' '+src).toLowerCase();" +
          "if(!/(alloha|ok\\.?ru|odnoklassniki|vk|вк|вконтакте|плеер|player|источник|source)/i.test(probe))return;" +
          "if(/телевид|телеканал|\\/tv-show|\\/tv\\b|live tv/i.test(probe))return;" +
          "if(e.tagName==='IFRAME'&&!/(alloha|ok\\.?ru|odnoklassniki|vk|vkvideo)/i.test(host))return;" +
          "var r=e.getBoundingClientRect();if(r.width<2||r.height<2)return;" +
          "var label=tx||(/alloha/i.test(probe)?'AllohaTV':(/ok\\.?ru|odnoklassniki/i.test(probe)?'OK.ru':(/vk|вк|вконтакте/i.test(probe)?'VK.ru':'Источник '+(out.length+1))));" +
          "out.push({label:label,index:i});}catch(x){}});return JSON.stringify(out);}catch(e){return '[]';}})()";
        web.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "\\"[]\\"" : raw).nextValue();
                org.json.JSONArray arr = new org.json.JSONArray(decoded instanceof String ? (String) decoded : "[]");
                java.util.ArrayList<String> labels = new java.util.ArrayList<>();
                java.util.ArrayList<Integer> indexes = new java.util.ArrayList<>();
                for (int i=0;i<arr.length();i++) {
                    org.json.JSONObject item=arr.getJSONObject(i);
                    String label=item.optString("label","").trim();
                    int index=item.optInt("index",-1);
                    if (!label.isEmpty() && index>=0) { labels.add(label); indexes.add(index); }
                }
                if (labels.size() > 1) {
                    new AlertDialog.Builder(this).setTitle("Выберите источник")
                        .setItems(labels.toArray(new String[0]),(dialog,which)->startNativeFilmSource(indexes.get(which)))
                        .setNegativeButton("Отмена",null).show();
                } else if (labels.size() == 1) {
                    startNativeFilmSource(indexes.get(0));
                } else {
                    Toast.makeText(this, "Источники фильма не найдены. Не запускаю постороннее видео.", Toast.LENGTH_LONG).show();
                    android.util.Log.w("RuFilmTV-DIAG","No recognized film provider controls; refusing generic iframe/video fallback");
                }
            } catch (Exception e) {
                android.util.Log.e("RuFilmTV","Film source list parse failed",e);
                Toast.makeText(this, "Не удалось прочитать источники фильма", Toast.LENGTH_LONG).show();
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
            return path != null && path.matches("(?i)^/films/[^/]+\\.html$");
        } catch (Exception ignored) { return false; }
    }

    private void showNativeFilmDetailLoading() {
        if (nativeFilmDetailLayer == null) return;
        nativeFilmDetailLayer.removeAllViews();
        TextView state = text("Загружаем информацию о фильме…", 17, Color.WHITE, true);
        state.setGravity(Gravity.CENTER);
        nativeFilmDetailLayer.addView(state, new FrameLayout.LayoutParams(-1, -1));
    }

    private void loadNativeFilmDetailFromPage(WebView view) {
        if (view == null || nativeFilmDetailLayer == null) return;
        final String js = "(function(){try{" +
          "function t(s){return (s||'').replace(/\\s+/g,' ').trim();}" +
          "var h=document.querySelector('h1');" +
          "var og=document.querySelector('meta[property=\\\"og:title\\\"]');" +
          "var dm=document.querySelector('meta[name=\\\"description\\\"]');" +
          "var om=document.querySelector('meta[property=\\\"og:description\\\"]');" +
          "var title=t((h&&(h.innerText||h.textContent))||(og&&og.content)||document.title);" +
          "var desc=t((dm&&dm.content)||(om&&om.content)||'');" +
          "var pm=document.querySelector('meta[property=\\\"og:image\\\"]');" +
          "var poster=pm?pm.content:'';" +
          "if(!poster){var im=document.querySelector('main img,article img,.poster img,.film-poster img');if(im)poster=im.currentSrc||im.src||'';}" +
          "var root=document.querySelector('main')||document.querySelector('article')||document.body;" +
          "var body=t(root.innerText||'');" +
          "var labels=['Год','Страна','Жанр','Режиссёр','Режиссер','В ролях','Актёры','Актеры','Продолжительность'];" +
          "var fields=[];labels.forEach(function(k){var re=new RegExp(k+'\\\\s*:?\\\\s*([^\\\\n]{2,100})','i');var m=body.match(re);if(m)fields.push(k+': '+t(m[1]));});" +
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

    private void renderNativeFilmDetail(org.json.JSONObject data) {
        if (nativeFilmDetailLayer == null) return;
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
        String posterUrl = data.optString("poster", "");
        if (posterUrl == null || posterUrl.trim().isEmpty() || "null".equals(posterUrl)) posterUrl = selectedNativeFilmPoster;
        LinearLayout hero = new LinearLayout(this);
        hero.setOrientation(LinearLayout.HORIZONTAL);
        hero.setGravity(Gravity.TOP);
        ImageView poster = new ImageView(this);
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        poster.setBackground(shape(panel, 12));
        hero.addView(poster, new LinearLayout.LayoutParams(dp(220), dp(320)));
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
        Button watch = button("СМОТРЕТЬ", true);
        watch.setFocusable(true);
        watch.setOnClickListener(v -> showNativeFilmSourceDialog());
        LinearLayout.LayoutParams wp = new LinearLayout.LayoutParams(dp(210), dp(48));
        wp.topMargin = dp(18);
        info.addView(watch, wp);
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
                    connection.setRequestProperty("Referer", BASE + "/films");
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
