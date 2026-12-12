from pathlib import Path
p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/NativePlayerActivity.java")
s = p.read_text(encoding="utf-8")
old = "        // Alloha streams use the original HLS URL and captured WebView headers.
        // The authenticated loopback proxy remains reserved for other signed CDN paths.
        if (!useSignedProxy || isAllohaPlayback(sourceUrl, headers)) return sourceUrl;"
new = """        // Alloha streams must use the original signed URL and captured WebView headers.
        // The authenticated loopback proxy is reserved for the OK.ru split-track path.
        if (!useOkProxy || isAllohaPlayback(sourceUrl, headers)) return sourceUrl;"""
if s.count(old) != 1:
    raise SystemExit("NativePlayerActivity direct/proxy routing anchor missing or ambiguous")
s = s.replace(old, new, 1)
old_host = 'return context.contains("alloha") || context.contains("stravers");'
new_host = 'return context.contains("alloha") || context.contains("stravers") || context.contains("userplay.live");'
if s.count(old_host) != 1:
    raise SystemExit("Alloha host classifier anchor missing or ambiguous")
s = s.replace(old_host, new_host, 1)

old_origin = """            if (!headers.containsKey("Origin")) {
                try {
                    Uri page = Uri.parse(referer);
                    if (page.getScheme() != null && page.getHost() != null)
                        headers.put("Origin", page.getScheme() + "://" + page.getHost());
                } catch (Exception ignored) { }
            }"""
new_origin = """            if (!isAllohaPlayback(rawUrl, headers) && !headers.containsKey("Origin")) {
                try {
                    Uri page = Uri.parse(referer);
                    if (page.getScheme() != null && page.getHost() != null)
                        headers.put("Origin", page.getScheme() + "://" + page.getHost());
                } catch (Exception ignored) { }
            }"""
if s.count(old_origin) != 1:
    raise SystemExit("Referer-to-Origin fallback anchor missing or ambiguous")
s = s.replace(old_origin, new_origin, 1)

p.write_text(s, encoding="utf-8")
print("Alloha HLS routed directly through Media3 with captured request headers; OK.ru proxy path retained.")
