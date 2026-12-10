from pathlib import Path
p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/NativePlayerActivity.java")
s = p.read_text(encoding="utf-8")
old = "        if (!useOkProxy) return sourceUrl;"
new = """        // Alloha streams must use the original signed URL and captured WebView headers.
        // The authenticated loopback proxy is reserved for the OK.ru split-track path.
        if (!useOkProxy || isAllohaPlayback(sourceUrl, headers)) return sourceUrl;"""
if s.count(old) != 1:
    raise SystemExit("NativePlayerActivity direct/proxy routing anchor missing or ambiguous")
s = s.replace(old, new, 1)
p.write_text(s, encoding="utf-8")
print("Alloha HLS routed directly through Media3 with captured request headers; OK.ru proxy path retained.")
