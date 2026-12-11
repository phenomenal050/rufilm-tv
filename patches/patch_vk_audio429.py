#!/usr/bin/env python3
"""Build429: prefer VK's primary audio track and recognize signed OK CDN media URLs."""
from pathlib import Path

MAIN = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
PROXY = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/LocalStreamProxy.java")

def once(s, old, new, label):
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    return s.replace(old, new, 1)

s = MAIN.read_text(encoding="utf-8")
s = once(s,
'''            return h!=null&&h.toLowerCase(Locale.ROOT).endsWith(".vkuser.net")&&
                u.getQueryParameter("bytes")!=null&&u.getQueryParameter("sig")!=null&&u.getQueryParameter("id")!=null&&''',
'''            String host = h == null ? "" : h.toLowerCase(Locale.ROOT);
            boolean vkCdn = host.equals("vkuser.net") || host.endsWith(".vkuser.net") ||
                host.equals("vkuseraudio.net") || host.endsWith(".vkuseraudio.net") ||
                host.equals("vk-cdn.net") || host.endsWith(".vk-cdn.net") ||
                host.equals("mycdn.me") || host.endsWith(".mycdn.me");
            return (vkCdn || host.equals("okcdn.ru") || host.endsWith(".okcdn.ru"))&&
                u.getQueryParameter("bytes")!=null&&u.getQueryParameter("sig")!=null&&u.getQueryParameter("id")!=null&&''',
"MainActivity signed CDN host allowlist")
s = once(s,
'''        if (requestHost != null && requestHost.toLowerCase(Locale.ROOT).endsWith(".vkuser.net")) {''',
'''        if (requestHost != null && (requestHost.toLowerCase(Locale.ROOT).endsWith(".vkuser.net") ||
                requestHost.toLowerCase(Locale.ROOT).endsWith(".okcdn.ru"))) {''',
"request diagnostics CDN host")
s = once(s,
'''        return h.endsWith(".vkuser.net") || h.equals("vkuser.net") ||
            h.endsWith(".vk-cdn.net") || h.equals("vk-cdn.net") ||''',
'''        return h.endsWith(".vkuser.net") || h.equals("vkuser.net") ||
            h.endsWith(".okcdn.ru") || h.equals("okcdn.ru") ||
            h.endsWith(".vk-cdn.net") || h.equals("vk-cdn.net") ||''',
"selected VK media host allowlist")
s = once(s,
'''var track=['vkuser.net','vk-cdn.net','vkuseraudio.net','mycdn.me'].some(function(x){return host===x||host.endsWith('.'+x);});''',
'''var track=['vkuser.net','okcdn.ru','vk-cdn.net','vkuseraudio.net','mycdn.me'].some(function(x){return host===x||host.endsWith('.'+x);});''',
"injected VK resource host allowlist")

old = '''                }else if("3".equals(type)||"4".equals(type)){
                    capturedOkAudioUrl=url;
                    android.util.Log.i("RuFilmTV","Captured OK audio track id="+id+" type="+type);
                }'''
new = '''                }else if("3".equals(type)||"4".equals(type)){
                    String currentAudioType = capturedOkAudioUrl == null ? null : Uri.parse(capturedOkAudioUrl).getQueryParameter("type");
                    if("3".equals(type) || !"3".equals(currentAudioType)) {
                        capturedOkAudioUrl=url;
                        android.util.Log.i("RuFilmTV","Selected OK audio track id="+id+" type="+type+
                            ("3".equals(type) ? " (primary)" : " (fallback)"));
                    } else {
                        android.util.Log.i("RuFilmTV","Ignored secondary OK audio type="+type+"; primary type=3 retained");
                    }
                }'''
s = once(s, old, new, "WebView request audio preference")
old = '''                } else if("3".equals(type)||"4".equals(type)) {
                    capturedOkAudioUrl=rawUrl;
                    android.util.Log.i("RuFilmTV","Captured JS-discovered OK audio track id="+id+" type="+type);
                } else {'''
new = '''                } else if("3".equals(type)||"4".equals(type)) {
                    String currentAudioType = capturedOkAudioUrl == null ? null : Uri.parse(capturedOkAudioUrl).getQueryParameter("type");
                    if("3".equals(type) || !"3".equals(currentAudioType)) {
                        capturedOkAudioUrl=rawUrl;
                        android.util.Log.i("RuFilmTV","Selected JS-discovered OK audio track id="+id+" type="+type+
                            ("3".equals(type) ? " (primary)" : " (fallback)"));
                    } else {
                        android.util.Log.i("RuFilmTV","Ignored secondary JS audio type="+type+"; primary type=3 retained");
                    }
                } else {'''
s = once(s, old, new, "JavaScript audio preference")
MAIN.write_text(s, encoding="utf-8")

p = PROXY.read_text(encoding="utf-8")
if 'normalizedHost.endsWith(".okcdn.ru")' not in p:
    p = once(p,
'''            return host != null && host.toLowerCase(Locale.ROOT).endsWith(".vkuser.net") &&
                u.getQueryParameter("bytes") != null && u.getQueryParameter("sig") != null &&''',
'''            String normalizedHost = host == null ? "" : host.toLowerCase(Locale.ROOT);
            return (normalizedHost.endsWith(".vkuser.net") || normalizedHost.endsWith(".okcdn.ru")) &&
                u.getQueryParameter("bytes") != null && u.getQueryParameter("sig") != null &&''',
"proxy signed CDN host allowlist")
PROXY.write_text(p, encoding="utf-8")

# Fail-closed postconditions: both sides must recognize the same signed CDN family.
main_check = MAIN.read_text(encoding="utf-8")
proxy_check = PROXY.read_text(encoding="utf-8")
for marker in ["host.endsWith(\".okcdn.ru\")", "Ignored secondary OK audio type=", "Ignored secondary JS audio type=", "'okcdn.ru'"]:
    if marker not in main_check:
        raise SystemExit("Build429 MainActivity verification failed: " + marker)
if "normalizedHost.endsWith(\".okcdn.ru\")" not in proxy_check:
    raise SystemExit("Build429 LocalStreamProxy verification failed: okcdn.ru")
print("Build429: VK primary audio preference and signed okcdn.ru media capture applied.")
