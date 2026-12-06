#!/usr/bin/env python3
"""Production launcher artwork based on approved designs 05--08; no media changes."""
from pathlib import Path
from io import BytesIO
import copy
import sys
import xml.etree.ElementTree as ET
import cairosvg
from PIL import Image

root = Path("rufilm-tv-2.9/app/src/main")
res = root / "res"
variants = {
    "05": ("#002b2e", "#001416", "#12d6cb", "#006969", "#8bfff6", "#08373a"),
    "06": ("#302d26", "#111111", "#dcb866", "#986821", "#fff0b6", "#594322"),
    "07": ("#323a44", "#10151a", "#b8c1ce", "#747d87", "#f7f9fc", "#4b5665"),
    "08": ("#4b0c20", "#19060d", "#ff2048", "#a5002b", "#ff7893", "#701027"),
}
def defs(key):
    base, dark, accent, low, hi, edge = variants[key]
    return f'''<defs>
      <linearGradient id="bg" x1="0" y1="0" x2="0.7" y2="0.9">
        <stop stop-color="{base}"/><stop offset=".56" stop-color="{dark}"/><stop offset="1" stop-color="{dark}"/>
      </linearGradient>
      <radialGradient id="corner" cx="1" cy="1" r=".69">
        <stop stop-color="{accent}" stop-opacity=".62"/><stop offset=".32" stop-color="{edge}" stop-opacity=".66"/><stop offset="1" stop-color="{dark}" stop-opacity="0"/>
      </radialGradient>
      <radialGradient id="top" cx="0" cy="0" r=".74">
        <stop stop-color="{accent}" stop-opacity=".24"/><stop offset="1" stop-color="{accent}" stop-opacity="0"/>
      </radialGradient>
      <linearGradient id="mark" x1=".12" y1="0" x2=".76" y2="1">
        <stop stop-color="{hi}"/><stop offset=".32" stop-color="{accent}"/><stop offset="1" stop-color="{low}"/>
      </linearGradient>
      <linearGradient id="silver" x1="0" y1="0" x2=".45" y2="1">
        <stop stop-color="#ffffff"/><stop offset=".38" stop-color="#e6e9ed"/><stop offset=".75" stop-color="#a8afb7"/><stop offset="1" stop-color="#c2c7cd"/>
      </linearGradient>
      <linearGradient id="wave" x1="0" y1="0" x2=".75" y2="1">
        <stop stop-color="{accent}" stop-opacity=".02"/><stop offset=".8" stop-color="{accent}" stop-opacity=".23"/><stop offset="1" stop-color="{accent}" stop-opacity=".02"/>
      </linearGradient>
      <linearGradient id="rim">
        <stop stop-color="{accent}" stop-opacity="0"/><stop offset=".52" stop-color="{accent}" stop-opacity=".48"/><stop offset=".84" stop-color="{hi}" stop-opacity=".94"/><stop offset="1" stop-color="{accent}" stop-opacity=".68"/>
      </linearGradient>
      <linearGradient id="fold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff6381"/><stop offset=".42" stop-color="#ff254a"/><stop offset="1" stop-color="#bd002d"/></linearGradient>
    </defs>'''
def mark(key):
    # Smooth paths preserve the approved symbol families (not the pixels of a contact sheet).
    if key == "05":
        return '''<path d="M24 8 Q10 0 10 19 V81 Q10 100 27 91 L84 58 Q98 50 84 42Z" fill="url(#mark)" stroke="#29c4bc" stroke-opacity=".45" stroke-width=".6"/>
          <path d="M37 31 Q35 29 35 34 V66 Q35 72 40 69 L66 54 Q73 50 66 46Z" fill="#fff"/>'''
    if key == "06":
        return '''<path d="M26 11 Q14 3 14 18 V82 Q14 97 28 89 L83 57 Q95 50 83 42Z" fill="none" stroke="url(#mark)" stroke-width="10" stroke-linejoin="round"/>
          <path d="M26 11 Q14 3 14 18 V82 Q14 97 28 89 L83 57 Q95 50 83 42Z" fill="none" stroke="#fff1c5" stroke-opacity=".33" stroke-width=".8"/>'''
    if key == "07":
        return '''<path fill="url(#silver)" fill-rule="evenodd" stroke="#edf1f6" stroke-opacity=".46" stroke-width=".5"
          d="M11 8 H52 C75 8 88 21 88 39 C88 54 79 64 68 68 L93 96 H64 L43 72 L33 77 V96 H11 Z M33 31 Q33 26 38 28 L61 38 Q67 42 61 46 L38 57 Q33 59 33 54Z"/>'''
    return '''<path d="M25 9 Q10 0 10 19 V82 Q10 100 26 91 L84 58 Q96 50 84 41Z" fill="url(#mark)"/>
      <path d="M11 19 Q11 2 26 9 L84 41 Q96 50 84 58 L66 68 L11 35Z" fill="url(#fold)"/>
      <path d="M11 35 L57 61 L11 82Z" fill="#890021" opacity=".52"/>
      <path d="M11 19 Q11 3 26 9 L84 41" fill="none" stroke="#ff9eb0" stroke-opacity=".42" stroke-width=".75"/>'''
def svg(key, banner=False):
    _,_,accent,_,_,_ = variants[key]
    if not banner:
        # Full bleed; the Android launcher applies its own adaptive mask.
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1000 1000">{defs(key)}
          <rect width="1000" height="1000" fill="url(#bg)"/><rect width="1000" height="1000" fill="url(#top)"/><rect width="1000" height="1000" fill="url(#corner)"/>
          <g transform="translate(220 220) scale(5.6)">{mark(key)}</g></svg>'''
    # Original visual motif, reflowed onto a true 16:9 full-bleed canvas.
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1600 900">{defs(key)}
      <rect width="1600" height="900" fill="url(#bg)"/><rect width="1600" height="900" fill="url(#top)"/>
      <path d="M0 620 C395 850 850 970 1600 540 V900 H0Z" fill="url(#wave)"/>
      <path d="M0 790 C460 950 1070 847 1600 613 V900 H0Z" fill="url(#wave)"/>
      <path d="M0 790 C460 950 1070 847 1600 613" fill="none" stroke="url(#rim)" stroke-width="22" opacity=".12"/>
      <path d="M0 790 C460 950 1070 847 1600 613" fill="none" stroke="url(#rim)" stroke-width="7" opacity=".32"/>
      <path d="M0 790 C460 950 1070 847 1600 613" fill="none" stroke="url(#rim)" stroke-width="2.4"/>
      <g transform="translate(44 278) scale(2.85)">{mark(key)}</g>
      <text x="350" y="440" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="195" fill="#f7f8fa">RUFILM<tspan fill="{accent}"> TV</tspan></text>
      <text x="355" y="545" font-family="DejaVu Sans,sans-serif" font-weight="bold" font-size="70" letter-spacing="1" fill="#f7f8fa">ТВОЙ ОНЛАЙН КИНОТЕАТР</text>
    </svg>'''
def render(src, w, h):
    return Image.open(BytesIO(cairosvg.svg2png(bytestring=src.encode("utf-8"),output_width=w,output_height=h))).convert("RGB")
for key in variants:
    icon=render(svg(key),1024,1024)
    banner=render(svg(key,True),1920,1080)
    for density,size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
        folder=res/f"mipmap-{density}";folder.mkdir(parents=True,exist_ok=True)
        icon.resize((size,size),Image.Resampling.LANCZOS).save(folder/f"rf_brand_{key}.png")
    folder=res/"mipmap-xxxhdpi";folder.mkdir(parents=True,exist_ok=True)
    icon.resize((432,432),Image.Resampling.LANCZOS).save(folder/f"rf_brand_{key}_fg.png")
    folder=res/"mipmap-anydpi-v26";folder.mkdir(parents=True,exist_ok=True)
    (folder/f"rf_brand_{key}.xml").write_text(f'<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android"><background android:drawable="@color/rf_brand_bg_{key}"/><foreground android:drawable="@mipmap/rf_brand_{key}_fg"/></adaptive-icon>',encoding="utf-8")
    folder=res/"drawable-xhdpi";folder.mkdir(parents=True,exist_ok=True)
    banner.resize((320,180),Image.Resampling.LANCZOS).save(folder/f"rf_banner_{key}.png")
    folder=res/"drawable-nodpi";folder.mkdir(parents=True,exist_ok=True)
    banner.resize((960,540),Image.Resampling.LANCZOS).save(folder/f"rf_preview_{key}.webp","WEBP",quality=94,method=6)
folder=res/"values";folder.mkdir(parents=True,exist_ok=True)
(folder/"rf_brand_colors.xml").write_text("<resources>"+ "".join(f'<color name="rf_brand_bg_{k}">{v[1]}</color>' for k,v in variants.items())+"</resources>",encoding="utf-8")

manifest=root/"AndroidManifest.xml"
ET.register_namespace("android","http://schemas.android.com/apk/res/android")
tree=ET.parse(manifest)
app=tree.getroot().find("application")
a="{http://schemas.android.com/apk/res/android}"
if app is None: raise SystemExit("Application missing")
launchers=[]
for comp in list(app):
    if comp.tag not in ("activity","activity-alias"): continue
    for filt in comp.findall("intent-filter"):
        actions={n.get(a+"name") for n in filt.findall("action")}
        cats={n.get(a+"name") for n in filt.findall("category")}
        if "android.intent.action.MAIN" in actions and cats.intersection({"android.intent.category.LAUNCHER","android.intent.category.LEANBACK_LAUNCHER"}):
            launchers.append((comp,filt))
if not launchers: raise SystemExit("Existing launcher not found")
targets={comp.get(a+"targetActivity") if comp.tag=="activity-alias" else comp.get(a+"name") for comp,_ in launchers}
if len(targets)!=1 or None in targets: raise SystemExit("Ambiguous launcher activity")
target=next(iter(targets))
filters=[copy.deepcopy(filt) for _,filt in launchers]
for comp,filt in launchers: comp.remove(filt)
app.set(a+"label","RUFILM TV")
for component, _ in launchers:
    component.set(a+"label","RUFILM TV")
app.set(a+"icon","@mipmap/rf_brand_05")
app.set(a+"roundIcon","@mipmap/rf_brand_05")
app.set(a+"banner","@drawable/rf_banner_05")
for key in variants:
    alias=ET.SubElement(app,"activity-alias",{
        a+"name":"tv.rufilm.app.BrandLauncher"+key,
        a+"targetActivity":target,
        a+"enabled":"true" if key=="05" else "false",
        a+"exported":"true",
        a+"label":"RUFILM TV",
        a+"icon":"@mipmap/rf_brand_"+key,
        a+"roundIcon":"@mipmap/rf_brand_"+key,
        a+"banner":"@drawable/rf_banner_"+key,
    })
    for filt in filters: alias.append(copy.deepcopy(filt))
assert len([c for c in app.findall("activity-alias") if (c.get(a+"name") or "").startswith("tv.rufilm.app.BrandLauncher")])==4
tree.write(manifest,encoding="utf-8",xml_declaration=True)

# Add only a settings entry and launcher component switcher to the existing UI.
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(old,new):
    global s
    if s.count(old)!=1: raise SystemExit("Appearance patch anchor missing: "+old[:100])
    s=s.replace(old,new,1)
once('"Обновить списки рекламы", "Во весь экран Media3"};', '"Обновить списки рекламы", "Во весь экран Media3", "Оформление приложения"};')
once('            else if (which == 6) startMedia3FromFullscreenButton();','            else if (which == 6) startMedia3FromFullscreenButton();\n            else if (which == 7) showLauncherAppearance();')
methods = r'''
    private android.content.ComponentName brandComponent(int index) {
        return new android.content.ComponentName(getPackageName(),
            "tv.rufilm.app.BrandLauncher" + (index == 0 ? "05" : index == 1 ? "06" : index == 2 ? "07" : "08"));
    }

    private int currentLauncherAppearance() {
        android.content.pm.PackageManager pm = getPackageManager();
        for (int i = 0; i < 4; i++) {
            int state = pm.getComponentEnabledSetting(brandComponent(i));
            if (state == android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED ||
                (i == 0 && state == android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DEFAULT)) return i;
        }
        return 0;
    }

    private void showLauncherAppearance() {
        final int current = currentLauncherAppearance();
        final String[] labels = {"05 — Бирюзовый", "06 — Золотой", "07 — Серебристый", "08 — Бордовый"};
        final int[] icons = {R.mipmap.rf_brand_05, R.mipmap.rf_brand_06, R.mipmap.rf_brand_07, R.mipmap.rf_brand_08};
        final int[] banners = {R.drawable.rf_preview_05, R.drawable.rf_preview_06, R.drawable.rf_preview_07, R.drawable.rf_preview_08};
        android.widget.ArrayAdapter<String> adapter = new android.widget.ArrayAdapter<String>(this, android.R.layout.simple_list_item_1, labels) {
            @Override public View getView(int position, View convertView, android.view.ViewGroup parent) {
                LinearLayout row = new LinearLayout(MainActivity.this);
                row.setOrientation(LinearLayout.HORIZONTAL);
                row.setGravity(Gravity.CENTER_VERTICAL);
                row.setPadding(dp(12), dp(7), dp(12), dp(7));
                ImageView icon = new ImageView(MainActivity.this);
                icon.setImageResource(icons[position]);
                row.addView(icon, new LinearLayout.LayoutParams(dp(40), dp(40)));
                ImageView preview = new ImageView(MainActivity.this);
                preview.setScaleType(ImageView.ScaleType.FIT_CENTER);
                preview.setImageResource(banners[position]);
                LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(dp(136), dp(77));
                bp.leftMargin = dp(12);
                row.addView(preview, bp);
                TextView label = new TextView(MainActivity.this);
                label.setText(labels[position] + (position == current ? "  ✓" : ""));
                label.setTextSize(14);
                label.setPadding(dp(12),0,0,0);
                label.setTextColor(Color.WHITE);
                row.addView(label,new LinearLayout.LayoutParams(0,-2,1));
                return row;
            }
        };
        new AlertDialog.Builder(this).setTitle("Оформление приложения")
            .setAdapter(adapter, (dialog, which) -> applyLauncherAppearance(which))
            .setNegativeButton("Отмена",null).show();
    }

    private void applyLauncherAppearance(int chosen) {
        if (chosen < 0 || chosen > 3) return;
        final android.content.pm.PackageManager pm = getPackageManager();
        final int enabled = android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_ENABLED;
        final int disabled = android.content.pm.PackageManager.COMPONENT_ENABLED_STATE_DISABLED;
        final int flags = android.content.pm.PackageManager.DONT_KILL_APP;
        final int[] previous = new int[4];
        for (int i=0;i<4;i++) previous[i]=pm.getComponentEnabledSetting(brandComponent(i));
        try {
            if (android.os.Build.VERSION.SDK_INT >= 33) {
                java.util.ArrayList<android.content.pm.PackageManager.ComponentEnabledSetting> changes = new java.util.ArrayList<>();
                for (int i=0;i<4;i++) changes.add(new android.content.pm.PackageManager.ComponentEnabledSetting(
                    brandComponent(i), i==chosen?enabled:disabled, flags));
                pm.setComponentEnabledSettings(changes);
            } else {
                // Always enable the new launcher before disabling the old one.
                pm.setComponentEnabledSetting(brandComponent(chosen), enabled, flags);
                for (int i=0;i<4;i++) if (i!=chosen) pm.setComponentEnabledSetting(brandComponent(i), disabled, flags);
            }
            getSharedPreferences("rufilm_tv_settings", MODE_PRIVATE).edit().putInt("launcher_appearance",chosen).apply();
            Toast.makeText(this, "Оформление изменено. Лаунчер может обновить значок после возврата на главный экран.", Toast.LENGTH_LONG).show();
            android.util.Log.i("RuFilmTV-DIAG","LAUNCHER_APPEARANCE selected="+(chosen+5));
        } catch (Exception e) {
            // Restore all enabled/default components before disabling anything.
            for (int i=0;i<4;i++) if (previous[i]!=disabled) {
                try { pm.setComponentEnabledSetting(brandComponent(i),previous[i],flags); } catch(Exception ignored) {}
            }
            for (int i=0;i<4;i++) if (previous[i]==disabled) {
                try { pm.setComponentEnabledSetting(brandComponent(i),previous[i],flags); } catch(Exception ignored) {}
            }
            android.util.Log.e("RuFilmTV-DIAG","LAUNCHER_APPEARANCE failed",e);
            Toast.makeText(this,"Не удалось изменить оформление",Toast.LENGTH_LONG).show();
        }
    }

'''
anchor="    private void showCatalogFilterMenu() {"
once(anchor,methods+anchor)
p.write_text(s,encoding="utf-8")
print("Four launcher appearances and native settings menu installed.")
