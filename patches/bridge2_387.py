#!/usr/bin/env python3
"""Bridge 2 phase 1. Replace exposed legacy media bridge with native lifecycle.
Run after the known 4.0.0 original-playback guards. No network policy changes."""
from pathlib import Path
import re
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Bridge2 expected exactly one anchor: "+a[:100])
    s=s.replace(a,b,1)

# Find Java blocks without counting braces inside literals or comments.
token=re.compile(r'//[^\n]*|/\*[\s\S]*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]')
def body(signature, replacement):
    global s
    matches=list(re.finditer(signature,s))
    if len(matches)!=1:
        raise SystemExit("Bridge2 expected one method: "+signature)
    m=matches[0]
    start=m.end()-1
    assert s[start]=="{"
    depth=0
    for t in token.finditer(s,start):
        if t.group()=="{": depth+=1
        elif t.group()=="}":
            depth-=1
            if depth==0:
                s=s[:start]+replacement+s[t.end():]
                return
    raise SystemExit("Bridge2 unclosed Java block")
once('web.addJavascriptInterface(new PlayerBridge(), "RuFilmPlayer");',
     'Bridge2Controller.attach(web);')
# Remove all public JS callable methods by removing the entire private legacy bridge class.
body(r'private\s+class\s+PlayerBridge\s*\{','{ /* Legacy JS bridge retired. */ }')
# No repeated player hook after the page skin is applied. Keep the existing
# navigation/DPAD selector registration in the WebViewClient page callback.
once('injectExternalPlayerHook(view);','/* Bridge2: no secondary player hook. */')
body(r'(?:public|protected)\s+void\s+onResume\s*\(\s*\)\s*\{',
     '{\n        super.onResume();\n        nativePlayerLaunching = false;\n        Bridge2Controller.resume(web);\n        applyAudioSyncOffset(getAudioSyncOffsetMs());\n    }')
body(r'(?:public|protected)\s+void\s+onPause\s*\(\s*\)\s*\{',
     '{\n        applyAudioSyncOffset(0);\n        Bridge2Controller.pause(web);\n        super.onPause();\n    }')
body(r'private\s+void\s+startMedia3FromFullscreenButton\s*\(\s*\)\s*\{',
     '{\n        Bridge2Controller.onNativeRequested(this);\n    }')
s=s.replace("WEB384_HTTP","BRIDGE387_HTTP").replace("WEB384_RESOURCE","BRIDGE387_RESOURCE").replace("WEB384_SSL","BRIDGE387_SSL")
assert 'addJavascriptInterface(new PlayerBridge()' not in s
assert 'installCrossFrameMediaCapture(web);' not in s
assert 'captureMediaRequest(request);' not in s
assert 'Bridge2Controller.attach(web);' in s
assert 'Bridge2Controller.resume(web);' in s
assert 'Bridge2Controller.pause(web);' in s
assert 'handler.cancel();' in s
p.write_text(s,encoding="utf-8")
print("BRIDGE387: legacy interface removed, native-only lifecycle installed.")
