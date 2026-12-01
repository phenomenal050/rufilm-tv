#!/usr/bin/env python3
from pathlib import Path
import cairosvg
from PIL import Image

res = Path("rufilm-tv-2.9/app/src/main/res")
svg = Path("patches/native_tv_icon.svg")
if not svg.exists():
    raise SystemExit("Native TV icon SVG is missing")

tmp = Path("/tmp/rufilm-native-icon.png")
cairosvg.svg2png(url=str(svg), write_to=str(tmp), output_width=512, output_height=512)
art = Image.open(tmp).convert("RGBA")

# Full launcher icon, including its dark-violet background.
background = Image.new("RGBA", (512, 512), "#17131f")
background.alpha_composite(art)
for density, size in [("mdpi",48),("hdpi",72),("xhdpi",96),("xxhdpi",144),("xxxhdpi",192)]:
    for folder_name in (f"mipmap-{density}", f"mipmap-night-{density}"):
        folder = res / folder_name
        folder.mkdir(parents=True, exist_ok=True)
        background.resize((size,size), Image.Resampling.LANCZOS).save(folder / "ic_launcher.png")

# Adaptive icon foreground: keep the artwork inside the Android safe zone.
fg = Image.new("RGBA", (512,512), (0,0,0,0))
art_fit = art.resize((430,430), Image.Resampling.LANCZOS)
fg.alpha_composite(art_fit, (41,41))
for folder_name, filename in (("mipmap-xxxhdpi", "ic_launcher_foreground.png"),
                               ("mipmap-night-xxxhdpi", "ic_launcher_foreground_dark.png")):
    folder = res / folder_name
    folder.mkdir(parents=True, exist_ok=True)
    fg.resize((192,192), Image.Resampling.LANCZOS).save(folder / filename)
print("Dedicated charcoal-violet Native TV launcher icon installed.")
