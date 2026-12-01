#!/usr/bin/env python3
from pathlib import Path
import cairosvg
from PIL import Image
import xml.etree.ElementTree as ET

root = Path("rufilm-tv-2.9/app/src/main")
res = root / "res"

def render(svg_name, png_name, width, height):
    cairosvg.svg2png(url=str(Path("patches") / svg_name), write_to=f"/tmp/{png_name}", output_width=width, output_height=height)
    return Image.open(f"/tmp/{png_name}").convert("RGBA")

# Legacy launcher bitmap for pre-adaptive-icon launchers.
icon = render("native_tv_icon.svg", "rufilm-native-icon.png", 512, 512)
for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    for folder_name in (f"mipmap-{density}", f"mipmap-night-{density}"):
        folder = res / folder_name
        folder.mkdir(parents=True, exist_ok=True)
        icon.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")
        icon.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher_round.png")

# Adaptive foreground carries the complete approved forest artwork, wordmark and tagline.
foreground = render("native_tv_icon_foreground.svg", "rufilm-native-icon-foreground.png", 512, 512)
fg_dir = res / "mipmap-xxxhdpi"
fg_dir.mkdir(parents=True, exist_ok=True)
foreground.resize((192,192), Image.Resampling.LANCZOS).save(fg_dir / "ic_launcher_foreground.png")
foreground.resize((192,192), Image.Resampling.LANCZOS).save(fg_dir / "ic_launcher_foreground_dark.png")

# Android 8+ launchers (including Android TV) prioritize these adaptive XML resources.\n# This branch-specific icon patch is applied before every Native build.
# over the density PNGs. Explicitly replace them so the old launcher artwork cannot win.
adaptive_xml = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/native_launcher_background"/>
    <foreground android:drawable="@mipmap/ic_launcher_foreground"/>
</adaptive-icon>
'''
for folder_name in ("mipmap-anydpi-v26", "mipmap-night-anydpi-v26"):
    adaptive_dir = res / folder_name
    adaptive_dir.mkdir(parents=True, exist_ok=True)
    for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
        (adaptive_dir / name).write_text(adaptive_xml, encoding="utf-8")

colors = res / "values"
colors.mkdir(parents=True, exist_ok=True)
color_file = colors / "native_launcher_colors.xml"
color_file.write_text('''<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="native_launcher_background">#031b20</color>
</resources>
''', encoding="utf-8")

# Wide 16:9 Android TV home-screen banner.
banner = render("native_tv_banner.svg", "rufilm-native-banner.png", 1280, 720).convert("RGB")
for folder_name in ("drawable-nodpi", "drawable-night-nodpi"):
    banner_dir = res / folder_name
    banner_dir.mkdir(parents=True, exist_ok=True)
    banner.save(banner_dir / "rufilm_tv_banner.webp", "WEBP", quality=92, method=6)

manifest = root / "AndroidManifest.xml"
ET.register_namespace("android", "http://schemas.android.com/apk/res/android")
tree = ET.parse(manifest)
app = tree.getroot().find("application")
if app is None:
    raise SystemExit("Android application element not found")
a = "{http://schemas.android.com/apk/res/android}"
app.set(a + "icon", "@mipmap/ic_launcher")
app.set(a + "roundIcon", "@mipmap/ic_launcher_round")
app.set(a + "banner", "@drawable/rufilm_tv_banner")
# TV launchers may read metadata from the launcher activity rather than the
# application defaults. Set the artwork explicitly on MAIN/LEANBACK activities.
for activity in list(app):
    if activity.tag not in ("activity", "activity-alias"):
        continue
    is_launcher = False
    for intent in activity.findall("intent-filter"):
        actions = [node.get(a + "name") for node in intent.findall("action")]
        categories = [node.get(a + "name") for node in intent.findall("category")]
        if "android.intent.action.MAIN" in actions and (
            "android.intent.category.LEANBACK_LAUNCHER" in categories or
            "android.intent.category.LAUNCHER" in categories
        ):
            is_launcher = True
    if is_launcher:
        activity.set(a + "icon", "@mipmap/ic_launcher")
        activity.set(a + "banner", "@drawable/rufilm_tv_banner")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Native forest branding installed: full icon artwork and uncropped 16:9 Android TV banner.")
