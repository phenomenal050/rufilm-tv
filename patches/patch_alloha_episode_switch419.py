#!/usr/bin/env python3
"""Build419: accept a newly selected Alloha manifest at the same priority and discard old episode headers."""
from pathlib import Path

source = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = source.read_text(encoding="utf-8")

anchor = """        boolean accepted = false;\n        synchronized (allohaCaptureLock) {"""\nreplacement = """        boolean accepted = false;\n        boolean manifestChanged = false;\n        synchronized (allohaCaptureLock) {"""\nif s.count(anchor) != 1:\n    raise SystemExit(f"Build419 scope anchor expected once, found {s.count(anchor)}")\ns = s.replace(anchor, replacement, 1)\n\nold = """            if (allohaCapturedUrl == null || candidatePriority > allohaCapturedPriority) {
                allohaCapturedUrl = raw;"""
new = """            manifestChanged = allohaCapturedUrl == null || !raw.equals(allohaCapturedUrl);
            if (allohaCapturedUrl == null || candidatePriority >= allohaCapturedPriority) {
                // A newly selected episode can expose another master playlist with the
                // same priority. Accept it, but never let a lower-priority variant replace
                // the master playlist selected for the current episode.
                if (manifestChanged && allohaCapturedUrl != null) {
                    allohaResourceHeaders.clear();
                    allohaMediaHeaderTemplate.clear();
                    allohaMediaHeaderHost = "";
                    // The current manifest request was captured before this selection block.
                    allohaResourceHeaders.put(uri.getPath(), transportHeaders);
                }
                allohaCapturedUrl = raw;"""
if s.count(old) != 1:
    raise SystemExit(f"Build419 manifest-selection anchor expected once, found {s.count(old)}")
s = s.replace(old, new, 1)

old_log = '''        android.util.Log.i("RuFilmTV-Alloha", "HLS manifest " + (accepted ? "selected" : "ignored") +
            " priority=" + candidatePriority + " host=" + h +'''
new_log = '''        android.util.Log.i("RuFilmTV-Alloha", "HLS manifest " + (accepted ? "selected" : "ignored") +
            " changed=" + (accepted && manifestChanged) +
            " priority=" + candidatePriority + " host=" + h +'''
if s.count(old_log) != 1:
    raise SystemExit(f"Build419 diagnostic anchor expected once, found {s.count(old_log)}")
s = s.replace(old_log, new_log, 1)

source.write_text(s, encoding="utf-8")
print("Build419: latest same-priority Alloha manifest replaces the previous episode; old per-resource headers and rolling template are cleared on stream change.")
