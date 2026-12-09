package tv.rufilm.clean;

import java.util.Locale;
import java.util.Map;

/** Conservative hostname-based display-ad filtering. No content or access-control rewriting. */
final class DisplayAdFilter {
    private static final String[] HOSTS = {
        "googleads.g.doubleclick.net", "pagead2.googlesyndication.com",
        "tpc.googlesyndication.com", "adservice.google.com",
        "adsrvr.org", "adnxs.com", "adform.net",
        "popads.net", "popcash.net", "propellerads.com", "adsterra.com"
    };

    static boolean matches(String host) {
        if (host == null) return false;
        String h = host.toLowerCase(Locale.ROOT);
        if (h.endsWith(".")) h = h.substring(0, h.length() - 1);
        for (String domain : HOSTS)
            if (h.equals(domain) || h.endsWith("." + domain)) return true;
        return false;
    }

    static boolean isMedia(String path, Map<String,String> headers) {
        String p = path == null ? "" : path.toLowerCase(Locale.ROOT);
        if (p.matches(".*\\.(m3u8|mpd|m4s|ts|mp4|m4a|aac|webm|mp3|vtt|mov|mkv|ogg|wav|flac)$")) return true;
        if (headers != null) for (Map.Entry<String,String> entry : headers.entrySet()) {
            if (entry.getKey() == null) continue;
            if ("range".equalsIgnoreCase(entry.getKey())) return true;
            if ("accept".equalsIgnoreCase(entry.getKey()) && entry.getValue() != null) {
                String a = entry.getValue().toLowerCase(Locale.ROOT);
                if (a.contains("video/") || a.contains("audio/") || a.contains("mpegurl")
                    || a.contains("dash+xml")) return true;
            }
        }
        return false;
    }
}
