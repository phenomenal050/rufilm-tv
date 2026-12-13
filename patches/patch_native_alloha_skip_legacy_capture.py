#!/usr/bin/env python3
"""Keep the legacy cross-frame media hook away from Alloha only.

Build434 removed the old document-start injector globally. The 4.3.151 VK path
still depends on the legacy hook, so this scoped guard preserves it for VK and
other providers while preventing it from touching Alloha/player CDN frames.
"""
from pathlib import Path

source = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = source.read_text(encoding="utf-8")

anchor = "var h=String(location.hostname||'').toLowerCase();"
guard = (
    anchor
    + "if(h.indexOf('alloha')>=0||h==='userplay.live'||h.endsWith('.userplay.live')"
    + "||h==='stravers.live'||h.endsWith('.stravers.live'))return;"
)
count = s.count(anchor)
if count != 1:
    raise SystemExit(f"Legacy cross-frame JS hostname anchor: expected 1, found {count}")
if "h.indexOf('alloha')>=0" not in s:
    s = s.replace(anchor, guard, 1)

if s.count("h.indexOf('alloha')>=0") != 1:
    raise SystemExit("Alloha-only legacy-hook guard verification failed")
if "vkuseraudio" not in s or "vkvideo" not in s:
    raise SystemExit("VK cross-frame hook content unexpectedly changed")

source.write_text(s, encoding="utf-8")
print("Build434 Alloha isolation: legacy cross-frame hook disabled only on Alloha/player CDN hosts; VK hook retained.")
