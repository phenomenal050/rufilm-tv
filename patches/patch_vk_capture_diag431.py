#!/usr/bin/env python3
"""Build431: expose the selected VK episode resource shape without logging signed URL secrets."""
from pathlib import Path
path = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s = path.read_text(encoding="utf-8")
old = '''        boolean okChunk = isOkChunkUrl(rawUrl);
        if (!(lower.contains(".m3u8") || lower.contains(".mpd") || lower.contains(".mp4") ||
                lower.contains(".m4v") || lower.contains(".webm") || okChunk)) return;
        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) return;
        String candidateHost = Uri.parse(rawUrl).getHost();
        if (isVkMediaHost(candidateHost) && !isSelectedVkMediaRequest(rawUrl)) {'''
new = '''        boolean okChunk = isOkChunkUrl(rawUrl);
        Uri candidateUri = Uri.parse(rawUrl);
        String candidateHost = candidateUri.getHost();
        String candidatePath = candidateUri.getPath();
        String candidateType = candidateUri.getQueryParameter("type");
        boolean supportedContainer = lower.contains(".m3u8") || lower.contains(".mpd") ||
                lower.contains(".mp4") || lower.contains(".m4v") || lower.contains(".webm");
        boolean selectedVkHost = isVkMediaHost(candidateHost);
        if (!(supportedContainer || okChunk)) {
            if (selectedVkHost) android.util.Log.w("RuFilmVK",
                "Selected VK candidate rejected: unsupported URL shape path=" + candidatePath +
                " type=" + candidateType +
                " bytes=" + (candidateUri.getQueryParameter("bytes") != null) +
                " sig=" + (candidateUri.getQueryParameter("sig") != null) +
                " id=" + (candidateUri.getQueryParameter("id") != null));
            return;
        }
        if (isAdRequest(rawUrl) && !isRuFilmMediaRequest(rawUrl)) {
            if (selectedVkHost) android.util.Log.w("RuFilmVK",
                "Selected VK candidate rejected by ad filter path=" + candidatePath);
            return;
        }
        if (selectedVkHost && !isSelectedVkMediaRequest(rawUrl)) {'''
if (s.count(old) != 1): raise SystemExit("Build431: captureMxMedia URL classification anchor mismatch")
s=s.replace(old,new,1)
old = '''            String ua = data.optString("userAgent", "");
            android.util.Log.i("RuFilmVK", "Media candidate from selected iframe host=" +
                Uri.parse(mediaUrl).getHost());
            captureMxMedia(mediaUrl, frameUrl, ua);'''
new = '''            String ua = data.optString("userAgent", "");
            Uri candidate = Uri.parse(mediaUrl);
            String candidatePath = candidate.getPath();
            android.util.Log.i("RuFilmVK", "Media candidate from selected iframe host=" +
                candidate.getHost() + " source=" + data.optString("source", "unknown") +
                " path=" + candidatePath +
                " type=" + candidate.getQueryParameter("type") +
                " bytes=" + (candidate.getQueryParameter("bytes") != null) +
                " sig=" + (candidate.getQueryParameter("sig") != null) +
                " id=" + (candidate.getQueryParameter("id") != null));
            captureMxMedia(mediaUrl, frameUrl, ua);'''
if (s.count(old) != 1): raise SystemExit("Build431: selected-frame candidate diagnostics anchor mismatch")
s=s.replace(old,new,1)
path.write_text(s,encoding="utf-8")
print("Build431: safe VK candidate-shape diagnostics applied.")
