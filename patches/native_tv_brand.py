#!/usr/bin/env python3
from pathlib import Path
import cairosvg
from PIL import Image
import xml.etree.ElementTree as ET

root = Path("rufilm-tv-2.9/app/src/main")
# Brand assets are rendered from the approved violet cinema banner and matching play mark.
res = root / "res"
def render(svg_name, png_name, size):
    cairosvg.svg2png(url=str(Path("patches") / svg_name), write_to=f"/tmp/{png_name}", output_width=size, output_height=size if size == 512 else 720)
    return Image.open(f"/tmp/{png_name}").convert("RGBA")

# Square launcher mark and wide 16:9 Android TV banner share the approved violet cinema identity.
icon = render("native_tv_icon.svg", "rufilm-native-icon.png", 512)
for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    for folder_name in (f"mipmap-{density}", f"mipmap-night-{density}"):
        folder = res / folder_name
        folder.mkdir(parents=True, exist_ok=True)
        icon.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")
# Android adaptive icon foreground uses the same mark; existing adaptive XML supplies the dark background.
fg = icon.resize((192,192), Image.Resampling.LANCZOS)
(res / "mipmap-xxxhdpi").mkdir(parents=True, exist_ok=True)
fg.save(res / "mipmap-xxxhdpi" / "ic_launcher_foreground.png")

banner_path = Path("/tmp/rufilm-native-banner.png")
cairosvg.svg2png(url="patches/native_tv_banner.svg", write_to=str(banner_path), output_width=1280, output_height=720)
banner = Image.open(banner_path).convert("RGB")
banner_dir = res / "drawable-nodpi"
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
app.set(a + "roundIcon", "@mipmap/ic_launcher")
app.set(a + "banner", "@drawable/rufilm_tv_banner")
tree.write(manifest, encoding="utf-8", xml_declaration=True)
print("Native launcher icon and 16:9 Android TV banner installed.")
