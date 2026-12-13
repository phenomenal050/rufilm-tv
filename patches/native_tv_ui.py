#!/usr/bin/env python3
"""Apply the first incremental native TV catalog chrome to the existing Java Activity."""
from pathlib import Path
import sys

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Required native TV patch anchor missing: " + label)
    s = s.replace(old, new, 1)

once('import android.widget.LinearLayout;', 'import android.widget.LinearLayout;\nimport android.widget.HorizontalScrollView;', 'HorizontalScrollView import')

# Selected concept 7: restrained charcoal/violet, not the old red-heavy styling.
# Earlier playback patches may already have adjusted the palette. Match the
# declaration structurally instead of requiring one historical color tuple.
import re
palette_pattern = re.compile(
    r'private final int bg = Color\.rgb\([^;]+?panel = Color\.rgb\([^;]+?'
    r'accent = Color\.rgb\([^;]+?muted = Color\.rgb\([^;]+?;',
    re.S
)
palette_match = palette_pattern.search(s)
if palette_match:
    palette = palette_match.group(0)
    palette = re.sub(r'bg = Color\.rgb\([^)]*\)', 'bg = Color.rgb(18,19,24)', palette, count=1)
    palette = re.sub(r'panel = Color\.rgb\([^)]*\)', 'panel = Color.rgb(31,32,41)', palette, count=1)
    palette = re.sub(r'accent = Color\.rgb\([^)]*\)', 'accent = Color.rgb(139,92,246)', palette, count=1)
    palette = re.sub(r'muted = Color\.rgb\([^)]*\)', 'muted = Color.rgb(166,164,180)', palette, count=1)
    s = s[:palette_match.start()] + palette + s[palette_match.end():]
else:
    # Fallback for upstream player patches that reformat the declaration.
    # Replace the known 4.0.0 palette values independently of declaration layout.
    s = s.replace('Color.rgb(17,19,22)', 'Color.rgb(18,19,24)', 1)
    s = s.replace('Color.rgb(33,36,40)', 'Color.rgb(31,32,41)', 1)
    s = s.replace('Color.rgb(215,52,69)', 'Color.rgb(139,92,246)', 1)
    s = s.replace('Color.rgb(173,176,183)', 'Color.rgb(166,164,180)', 1)
    if 'accent = Color.rgb(139,92,246)' not in s:
        raise SystemExit("Required native TV palette declaration missing")

# Make it explicit that this button manages ad-filter lists, not catalog filters.
once('filterButton=button("Фильтры",false);', 'filterButton=button("Реклама",false);',
     'ad filter button label')
once('filterButton.setText("Фильтры");', 'filterButton.setText("Реклама");',
     'ad filter completion label')

# Add a compact native filter strip between the page title row and the web catalog.
filter_block = '''        // Native catalog filter controls. Values are read from the currently loaded
        // RuFilmTV page; this layer does not invent country/genre/year options.
        HorizontalScrollView catalogFilters = new HorizontalScrollView(this);
        catalogFilters.setHorizontalScrollBarEnabled(false);
        catalogFilters.setFillViewport(false);
        LinearLayout filterStrip = new LinearLayout(this);
        filterStrip.setGravity(Gravity.CENTER_VERTICAL);
        filterStrip.setPadding(dp(16), dp(2), dp(16), dp(9));
        filterStrip.setOrientation(LinearLayout.HORIZONTAL);
        String[] filterNames = {"Все видео", "Категории", "Страна", "Жанры", "Год"};
        String[] filterKeys = {"all", "category", "country", "genre", "year"};
        for (int fi = 0; fi < filterNames.length; fi++) {
            final String key = filterKeys[fi];
            Button chip = button(filterNames[fi] + "  ⌄", false);
            chip.setTextSize(10);
            chip.setPadding(dp(12), 0, dp(12), 0);
            LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(-2, dp(38));
            cp.rightMargin = dp(7);
            chip.setOnClickListener(v -> showCatalogFilter(key));
            filterStrip.addView(chip, cp);
        }
        catalogFilters.addView(filterStrip);
        root.addView(catalogFilters, new LinearLayout.LayoutParams(-1, dp(48)));
'''
if "HorizontalScrollView catalogFilters" not in s:
    pos=s.find("        root.addView(bar);")
    if pos<0: raise SystemExit("Could not locate title bar insertion point")
    end=pos+len("        root.addView(bar);")
    s=s[:end]+"\n\n"+filter_block+s[end:]

# Native filter dialog. It reads real links and select options from the current page.
anchor = '    private void showPlayerDialog() {'
method = '''    private void showCatalogFilter(String key) {
        if (web == null) return;
        if ("all".equals(key)) {
            web.loadUrl(BASE + "/all-video");
            return;
        }
        String js = "(function(){try{var key=" + org.json.JSONObject.quote(key) + ";"
          + "var out=[],seen={};"
          + "function add(t,h){t=(t||'').replace(/\\\\s+/g,' ').trim();h=(h||'').trim();"
          + "if(!t||!h||seen[h]||h==='javascript:void(0)')return;seen[h]=1;out.push({t:t,h:h});}"
          + "document.querySelectorAll('select').forEach(function(sel){var n=((sel.name||'')+' '+(sel.id||'')+' '+(sel.getAttribute('aria-label')||'')).toLowerCase();"
          + "var ok=(key==='category'?/cat|category|type|video|do/.test(n):key==='country'?/country|nation|stran/.test(n):key==='genre'?/genre|janr/.test(n):/year|god/.test(n));"
          + "if(ok)Array.from(sel.options).forEach(function(o,i){if(o.value)add(o.text, '__select__'+key+'|'+i+'|'+o.value);});});"
          + "document.querySelectorAll('a[href]').forEach(function(a){var z=((a.innerText||a.textContent||'')+' '+a.href).toLowerCase();"
          + "var ok=(key==='category'?/category|cat=|\\\\/category|фильм|сериал|мульт|видео/.test(z):key==='country'?/country|strana|страна/.test(z):key==='genre'?/genre|janr|жанр/.test(z):/year|god=|год/.test(z));"
          + "if(ok)add(a.innerText||a.textContent,a.href);});"
          + "return JSON.stringify(out.slice(0,80));}catch(e){return '[]';}})()";
        web.evaluateJavascript(js, raw -> {
            try {
                Object decoded = new org.json.JSONTokener(raw).nextValue();
                String json = decoded instanceof String ? (String) decoded : "[]";
                org.json.JSONArray values = new org.json.JSONArray(json);
                if (values.length() == 0) {
                    Toast.makeText(this, "На этой странице значения фильтра не найдены", Toast.LENGTH_LONG).show();
                    return;
                }
                String[] labels = new String[values.length()];
                String[] urls = new String[values.length()];
                for (int i = 0; i < values.length(); i++) {
                    org.json.JSONObject item = values.getJSONObject(i);
                    labels[i] = item.optString("t", "Пункт " + (i + 1));
                    urls[i] = item.optString("h", "");
                }
                new AlertDialog.Builder(this).setTitle(catalogFilterTitle(key))
                    .setItems(labels, (dialog, which) -> {
                        String target = urls[which];
                        if (target.startsWith("__select__")) {
                            String[] parts = target.split("\\\\|", 3);
                            if (parts.length == 3) {
                                String jsValue = org.json.JSONObject.quote(parts[2]);
                                String jsApply = "(function(){var k=" + org.json.JSONObject.quote(parts[1]) +
                                    ";var sels=[].slice.call(document.querySelectorAll('select'));var sel=sels.find(function(x){" +
                                    "var n=((x.name||'')+' '+(x.id||'')+' '+(x.getAttribute('aria-label')||'')).toLowerCase();" +
                                    "return (k==='category'?/cat|category|type|video|do/.test(n):k==='country'?/country|nation|stran/.test(n):k==='genre'?/genre|janr/.test(n):/year|god/.test(n));});" +
                                    "if(!sel)return false;sel.selectedIndex=" + parts[1] + ";sel.value=" + jsValue +
                                    ";sel.dispatchEvent(new Event('change',{bubbles:true}));return true;})()";
                                web.evaluateJavascript(jsApply, null);
                            }
                        } else if (target.matches("(?i)^https?://.*")) web.loadUrl(target);
                        else if (target.startsWith("/")) web.loadUrl(BASE + target);
                        else Toast.makeText(this, "Не удалось открыть выбранный фильтр", Toast.LENGTH_SHORT).show();
                    }).setNegativeButton("Закрыть", null).show();
            } catch (Exception e) {
                Toast.makeText(this, "Не удалось прочитать фильтры этой страницы", Toast.LENGTH_LONG).show();
            }
        });
    }

    private String catalogFilterTitle(String key) {
        if ("category".equals(key)) return "Категории";
        if ("country".equals(key)) return "Страна";
        if ("genre".equals(key)) return "Жанры";
        if ("year".equals(key)) return "Год";
        return "Все видео";
    }

'''
once(anchor, method + anchor, 'catalog filter method insertion')

p.write_text(s, encoding="utf-8")
print("Native TV concept-7 chrome and live-page filter controls patched.")
