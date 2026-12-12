#!/usr/bin/env python3
"""Build376: match Alloha request headers by full resource URL and cover common HLS segment types.

The Build434 handoff is retained, while path-only keys are removed: a reused path with
a different signed query must never inherit an older request's Authorization headers.
"""
from pathlib import Path

base = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app")
main = base / "MainActivity.java"
player = base / "NativePlayerActivity.java"

def replace_once(source, old, new, label):
    count = source.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return source.replace(old, new, 1)

# Capture headers for every observed playlist/resource by its complete URL, including
# its signed query string. Episode-switch cleanup may insert the same path-only write
# a second time, so replace all remaining instances.
s = main.read_text(encoding="utf-8")
old_key = "allohaResourceHeaders.put(uri.getPath(), transportHeaders);"
count = s.count(old_key)
if count < 1:
    raise SystemExit("Alloha resource-header capture key anchor missing")
s = s.replace(old_key, "allohaResourceHeaders.put(uri.toString(), transportHeaders);")

old_media = 'boolean isMediaResource = p.endsWith(".m4s") || p.endsWith(".mp4");'
new_media = '''boolean isMediaResource = p.endsWith(".m4s") || p.endsWith(".mp4") ||
            p.endsWith(".m4v") || p.endsWith(".ts") || p.endsWith(".aac") ||
            p.endsWith(".mp3") || p.endsWith(".webm") || p.endsWith(".cmfv") ||
            p.endsWith(".cmfa") || p.endsWith(".key");'''
s = replace_once(s, old_media, new_media, "Alloha WebView media-resource types")
main.write_text(s, encoding="utf-8")

# Media3 now looks up the exact URL captured by WebView, not just the path. If a
# request has a different signature/query, it will use only the scoped template
# fallback rather than stale headers belonging to another request with the same path.
p = player.read_text(encoding="utf-8")
p = replace_once(
    p,
    "HashMap<String, String> exact = currentResourceHeaders.get(path);",
    "HashMap<String, String> exact = currentResourceHeaders.get(dataSpec.uri.toString());",
    "Media3 exact resource-header lookup",
)
old_player_media = '''boolean isMediaResource = path != null &&
                    (path.endsWith(".m4s") || path.endsWith(".mp4"));'''
new_player_media = '''boolean isMediaResource = path != null &&
                    (path.endsWith(".m4s") || path.endsWith(".mp4") ||
                     path.endsWith(".m4v") || path.endsWith(".ts") ||
                     path.endsWith(".aac") || path.endsWith(".mp3") ||
                     path.endsWith(".webm") || path.endsWith(".cmfv") ||
                     path.endsWith(".cmfa") || path.endsWith(".key"));'''
p = replace_once(p, old_player_media, new_player_media, "Media3 HLS resource fallback types")
player.write_text(p, encoding="utf-8")

print("Build376: Alloha headers now match the complete signed resource URL; template fallback covers TS/fMP4/AAC/WebM/init/key resources.")
