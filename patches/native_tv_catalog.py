#!/usr/bin/env python3
"""Add the first real native RuFilmTV film catalog while retaining WebView for data/player."""
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Required native catalog patch anchor missing: " + label)
    s = s.replace(old, new, 1)

# Platform widgets only; no extra library and no change to playback dependencies.
once('import android.widget.HorizontalScrollView;',
      'import android.widget.HorizontalScrollView;\nimport android.widget.ScrollView;\nimport android.widget.ImageView;\nimport android.widget.GridLayout;\nimport android.graphics.BitmapFactory;\nimport java.net.URL;\nimport java.io.InputStream;\nimport java.util.concurrent.ExecutorService;\nimport java.util.concurrent.Executors;',
      'native catalog imports')
once('    private WebView web;\n',
      '    private WebView web;\n    private FrameLayout nativeCatalogLayer;\n    private GridLayout nativeCatalogGrid;\n    private final ExecutorService catalogImagePool = Executors.newFixedThreadPool(3);\n    private int nativeCatalogGeneration = 0;\n    private String selectedNativeFilmPoster = "";\n    private String selectedNativeFilmTitle = "";\n',
      'native catalog fields')

# Replace the WebView's direct root placement with a content frame. The WebView remains
# alive underneath the native layer and is still used for provider/player pages.
once('        root.addView(web,new LinearLayout.LayoutParams(-1,0,1));', '''        FrameLayout contentFrame = new FrameLayout(this);
        contentFrame.addView(web, new FrameLayout.LayoutParams(-1, -1));
        nativeCatalogLayer = new FrameLayout(this);
        nativeCatalogLayer.setBackgroundColor(bg);
        nativeCatalogLayer.setVisibility(View.GONE);
        ScrollView nativeCatalogScroll = new ScrollView(this);
        nativeCatalogScroll.setFillViewport(false);
        nativeCatalogScroll.setClipToPadding(false);
        nativeCatalogScroll.setPadding(dp(14), dp(10), dp(14), dp(18));
        nativeCatalogGrid = new GridLayout(this);
        int screenWidthDp = (int)(getResources().getDisplayMetrics().widthPixels / getResources().getDisplayMetrics().density);
        int catalogColumns = Math.max(4, Math.min(9, screenWidthDp / 180));
        nativeCatalogGrid.setColumnCount(catalogColumns);
        nativeCatalogGrid.setAlignmentMode(GridLayout.ALIGN_BOUNDS);
        nativeCatalogGrid.setUseDefaultMargins(false);
        nativeCatalogScroll.addView(nativeCatalogGrid, new ScrollView.LayoutParams(-1, -2));
        nativeCatalogLayer.addView(nativeCatalogScroll, new FrameLayout.LayoutParams(-1, -1));
        contentFrame.addView(nativeCatalogLayer, new FrameLayout.LayoutParams(-1, -1));
        root.addView(contentFrame, new LinearLayout.LayoutParams(-1, 0, 1));''', 'native catalog content frame')

# Keep the native listing visible only for the actual /films listing. Detail pages,
# TV, trailers, homepage and playback continue through the existing WebView path.
once('''                firstPageReady = true;
                view.setVisibility(View.VISIBLE);
            }
            @Override public void onReceivedError''', '''                firstPageReady = true;
                if (isNativeFilmsCatalogUrl(url)) {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.VISIBLE);
                    view.setVisibility(View.INVISIBLE);
                    showNativeCatalogLoading();
                } else {
                    if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                    view.setVisibility(View.VISIBLE);
                }
            }
            @Override public void onReceivedError''', 'catalog page-start visibility')

# On completion, scrape the already-rendered site's real film cards and paint them as
# Android views. The hidden WebView is retained as the source of truth and player host.
once('''                    applyTheme(true);
                    applyCleanMode();
                    view.setVisibility(View.VISIBLE);
                });''', '''                    applyTheme(true);
                    applyCleanMode();
                    if (isNativeFilmsCatalogUrl(url)) {
                        loadNativeFilmsFromPage(view);
                    } else {
                        if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
                        view.setVisibility(View.VISIBLE);
                    }
                });''', 'catalog page-finish handoff')

anchor = '    private boolean isSameOkRuPlayerPage(String referer, String selected) {'
methods = r'''    private boolean isNativeFilmsCatalogUrl(String url) {
        if (url == null) return false;
        try {
            Uri u = Uri.parse(url);
            String path = u.getPath();
            return path != null && (path.equals("/films") || path.equals("/films/"));
        } catch (Exception ignored) { return false; }
    }

    private void showNativeCatalogLoading() {
        if (nativeCatalogGrid == null) return;
        nativeCatalogGrid.removeAllViews();
        TextView state = text("Загружаем каталог фильмов…", 16, Color.WHITE, true);
        GridLayout.LayoutParams lp = new GridLayout.LayoutParams();
        lp.width = -1; lp.height = dp(100); lp.columnSpec = GridLayout.spec(0, 5);
        nativeCatalogGrid.addView(state, lp);
    }

    private void loadNativeFilmsFromPage(WebView view) {
        if (view == null || nativeCatalogLayer == null) return;
        final int generation = ++nativeCatalogGeneration;
        final String js = "(function(){try{" +
          "var out=[],seen={},usedImages={};function clean(s){return String(s||'').replace(/<[^>]*>/g,' ').replace(/&nbsp;|&#160;/gi,' ').replace(/\\s+/g,' ').trim();}" +
          "function abs(s){try{return new URL(s,location.href).href;}catch(e){return '';}}" +
          "function filmUrl(s){try{var u=new URL(s,location.href);return u.origin===location.origin&&/^\\/films\\/[^/]+\\.html$/i.test(u.pathname);}catch(e){return false;}}" +
          "function imageOf(node){if(!node)return '';var x=node.matches&&node.matches('img,source')?node:node.querySelector('img,source');if(!x)return '';var v=x.getAttribute('data-original')||x.getAttribute('data-lazy-src')||x.getAttribute('data-src')||x.getAttribute('data-srcset')||x.getAttribute('srcset')||x.getAttribute('src')||x.currentSrc||'';v=v.split(',')[0].trim().split(/\\s+/)[0];return v&&!/^data:image/i.test(v)?abs(v):'';}" +
          "var links=[].slice.call(document.querySelectorAll('a[href]'));" +
          "links.forEach(function(a){try{var href=abs(a.getAttribute('href')||a.href);if(!filmUrl(href)||seen[href])return;" +
          "var card=a,img=imageOf(a),title=clean(a.getAttribute('title')||a.getAttribute('aria-label')||'');" +
          "for(var n=0;n<6&&card;n++,card=card.parentElement){var fl=[].slice.call(card.querySelectorAll('a[href]')).filter(function(x){return filmUrl(abs(x.getAttribute('href')||x.href));});if(fl.length>1)break;" +
          "if(!img)img=imageOf(card);var h=card.querySelector('h1,h2,h3,h4,.title,.name,[class*=title],[class*=name]');if(!title&&h)title=clean(h.innerText||h.textContent||'');if(img&&title)break;}" +
          "if(!title)title=clean(a.innerText||a.textContent||'');if(/^<img\\b|<img\\s|\\bsrc\\s*=|https?:\\/\\//i.test(title))title='';" +
          "if(!title){var im=a.querySelector('img');if(im)title=clean(im.getAttribute('alt')||im.getAttribute('title')||'');}" +
          "title=title.replace(/\\s+\\d{2}\\.\\d{2}\\.\\d{4}.*$/,'').trim();if(!title||title.length<2||!img||usedImages[img])return;" +
          "seen[href]=1;usedImages[img]=1;out.push({title:title,url:href,image:img,meta:''});}catch(e){}});" +
          "return JSON.stringify(out.slice(0,120));}catch(e){return '[]';}})()"; '[]';}})()";
        view.evaluateJavascript(js, raw -> {
            if (generation != nativeCatalogGeneration || nativeCatalogGrid == null) return;
            try {
                Object decoded = new org.json.JSONTokener(raw == null ? "\"[]\"" : raw).nextValue();
                org.json.JSONArray items = new org.json.JSONArray(decoded instanceof String ? (String) decoded : "[]");
                nativeCatalogGrid.removeAllViews();
                if (items.length() == 0) {
                    TextView empty = text("Не удалось получить карточки фильмов. Откройте страницу ещё раз.", 15, Color.WHITE, true);
                    GridLayout.LayoutParams ep = new GridLayout.LayoutParams();
                    ep.width = -1; ep.height = dp(110); ep.columnSpec = GridLayout.spec(0, 5);
                    nativeCatalogGrid.addView(empty, ep);
                }
                for (int i = 0; i < items.length(); i++) {
                    org.json.JSONObject item = items.getJSONObject(i);
                    addNativeFilmCard(item.optString("title"), item.optString("url"),
                        item.optString("image"), item.optString("meta"), generation);
                }
                nativeCatalogLayer.setVisibility(View.VISIBLE);
                view.setVisibility(View.INVISIBLE);
                loading.setText("● ФИЛЬМЫ " + items.length());
                if (nativeCatalogGrid.getChildCount() > 0) nativeCatalogGrid.getChildAt(0).requestFocus();
            } catch (Exception e) {
                android.util.Log.e("RuFilmTV", "Native catalog parse failed", e);
                showNativeCatalogLoading();
            }
        });
    }

    private void addNativeFilmCard(String title, String target, String imageUrl, String meta, int generation) {
        LinearLayout card = new LinearLayout(this);
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(5), dp(5), dp(5), dp(7));
        card.setBackground(shape(panel, 12));
        card.setFocusable(true);
        card.setFocusableInTouchMode(true);
        card.setClickable(true);
        card.setOnFocusChangeListener((v, focused) -> {
            v.setScaleX(focused ? 1.055f : 1f);
            v.setScaleY(focused ? 1.055f : 1f);
            v.setElevation(focused ? dp(9) : 0);
            v.setBackground(shape(focused ? accent : panel, 12));
        });
        card.setOnClickListener(v -> {
            selectedNativeFilmPoster = imageUrl == null ? "" : imageUrl;
            selectedNativeFilmTitle = title == null ? "" : title;
            if (nativeCatalogLayer != null) nativeCatalogLayer.setVisibility(View.GONE);
            if (web != null && target != null && target.startsWith(BASE)) {
                // Keep the previous catalog hidden until the selected detail page finishes loading.
                web.setVisibility(View.INVISIBLE);
                web.loadUrl(target);
            }
        });
        ImageView poster = new ImageView(this);
        poster.setBackground(shape(0xff252631, 8));
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        poster.setContentDescription(title);
        card.addView(poster, new LinearLayout.LayoutParams(-1, (int)(cardWidth * 1.48f)));
        TextView name = text(title, 12, Color.WHITE, true);
        name.setMaxLines(2);
        name.setPadding(dp(2), dp(7), dp(2), 0);
        card.addView(name, new LinearLayout.LayoutParams(-1, dp(43)));
        if (meta != null && !meta.trim().isEmpty()) {
            TextView detail = text(meta, 9, muted, false);
            detail.setMaxLines(2);
            detail.setPadding(dp(2), dp(2), dp(2), 0);
            card.addView(detail, new LinearLayout.LayoutParams(-1, dp(30)));
        }
        GridLayout.LayoutParams lp = new GridLayout.LayoutParams();
        int screenDp = (int)(getResources().getDisplayMetrics().widthPixels / getResources().getDisplayMetrics().density);
        int columns = Math.max(4, Math.min(9, screenDp / 180));
        int cardWidth = dp(Math.max(132, (screenDp - 36) / columns));
        lp.width = cardWidth; lp.height = -2;
        lp.setMargins(dp(5), dp(5), dp(5), dp(10));
        nativeCatalogGrid.addView(card, lp);
        if (imageUrl != null && (imageUrl.startsWith("https://") || imageUrl.startsWith("http://"))) {
            catalogImagePool.execute(() -> {
                android.graphics.Bitmap bitmap = null;
                java.net.HttpURLConnection connection = null;
                try {
                    connection = (java.net.HttpURLConnection) new URL(imageUrl).openConnection();
                    connection.setConnectTimeout(12000);
                    connection.setReadTimeout(18000);
                    connection.setInstanceFollowRedirects(true);
                    String ua = cachedWebViewUserAgent;
                    connection.setRequestProperty("User-Agent", ua == null || ua.isEmpty()
                            ? "Mozilla/5.0 (Linux; Android 10; Android TV) AppleWebKit/537.36 Chrome/120 Safari/537.36" : ua);
                    connection.setRequestProperty("Referer", BASE + "/films");
                    try {
                        String cookie = android.webkit.CookieManager.getInstance().getCookie(imageUrl);
                        if (cookie != null && !cookie.isEmpty()) connection.setRequestProperty("Cookie", cookie);
                    } catch (Exception ignored) { }
                    connection.connect();
                    try (InputStream in = connection.getInputStream()) {
                        bitmap = BitmapFactory.decodeStream(in);
                    }
                } catch (Exception e) {
                    android.util.Log.w("RuFilmTV", "Poster load failed: " + imageUrl, e);
                } finally {
                    if (connection != null) connection.disconnect();
                }
                final android.graphics.Bitmap result = bitmap;
                if (result != null) runOnUiThread(() -> {
                    if (generation == nativeCatalogGeneration && poster.getParent() != null) poster.setImageBitmap(result);
                });
            });
        }
    }

'''
once(anchor, methods + anchor, 'native catalog methods')

p.write_text(s, encoding="utf-8")
print("Native film catalog layer patched: Android poster grid backed by live RuFilmTV DOM; WebView retained for details and playback.")
