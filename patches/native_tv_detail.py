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
    private boolean isNativeFilmDetailUrl(String url) {
        if (url == null) return false;
        try {
            Uri u = Uri.parse(url);
            String path = u.getPath();
            return path != null && path.startsWith("/films/") &&
                !path.equals("/films/") && !path.equals("/films");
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
        String title = data.optString("title", "Фильм");
        String description = data.optString("description", "");
        String meta = data.optString("meta", "");
        String posterUrl = data.optString("poster", "");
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
        watch.setOnClickListener(v -> {
            // Keep the native screen in front. The hidden WebView remains the provider
            // engine and is only asked to activate its real playback control.
            if (web != null) web.evaluateJavascript("(function(){try{" +
              "var nodes=[].slice.call(document.querySelectorAll('a,button,[role=button],input[type=button]'));" +
              "var e=nodes.find(function(x){var z=(x.innerText||x.textContent||x.value||'').trim();return /^(смотреть|смотреть онлайн|смотреть фильм|play|▶|►)$/i.test(z);});" +
              "if(!e)e=nodes.find(function(x){var z=(x.getAttribute('aria-label')||x.getAttribute('title')||'').trim();return /смотреть|play/i.test(z);});" +
              "if(e){e.click();return 'clicked';}return 'not-found';" +
              "}catch(e){return 'error';}})()", result -> {
                if (result == null || result.contains("not-found") || result.contains("error")) {
                    Toast.makeText(this, "Кнопка запуска источника не найдена на странице", Toast.LENGTH_LONG).show();
                }
            });
        });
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
        if (posterUrl.startsWith("https://")) {
            catalogImagePool.execute(() -> {
                android.graphics.Bitmap bitmap = null;
                try (InputStream in = new URL(posterUrl).openStream()) {
                    bitmap = BitmapFactory.decodeStream(in);
                } catch (Exception e) {
                    android.util.Log.w("RuFilmTV", "Detail poster load failed", e);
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
