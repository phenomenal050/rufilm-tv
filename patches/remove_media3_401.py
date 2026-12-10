"""Remove Media3 from the exact final Java source used in the stable 4.0.0 artifact.
The line map was checked against run 46725545577, artifact 15527952591.
Fail closed if source differs. Preserve the existing design, updater and normal browser player.
"""
from pathlib import Path
import hashlib
import xml.etree.ElementTree as ET
root=Path("rufilm-tv-2.9/app/src/main")
p=root/"java/tv/rufilm/app/MainActivity.java"
digest=hashlib.sha256(p.read_bytes()).hexdigest()
if digest!="decd309849c053ef4e1646dfdf8966ff660a0a7cf0ea5e599da10b51568a668e":
    raise SystemExit("Stable source hash differs from published artifact: "+digest)
l=p.read_text(encoding="utf-8").splitlines(keepends=True)
ranges=[(6,9),(72,72),(74,157),(172,174),(218,236),(312,328),(345,399),(416,837),(943,943),(947,947),(995,997),(1052,1053),(1097,1097),(1120,1120),(1155,1155),(1164,1164),(1188,1367),(1529,1666),(1681,1681),(1684,1684),(1770,1824),(1951,1994)]
s="".join(v for i,v in enumerate(l,1) if not any(a<=i<=b for a,b in ranges))
s=s.replace("filterButton, playerButton, moreButton","filterButton, moreButton")
s=s.replace("v->startMedia3FromFullscreenButton()","v->enterVideoFullscreenMode()")
s=s.replace('if (state != null) web.restoreState(state); else web.loadUrl(BASE + "/");','if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");')
s=s.replace("    @Override public void onBackPressed()",'''    @Override protected void onPause(){applyAudioSyncOffset(0);if(web!=null)web.onPause();super.onPause();}
    @Override protected void onResume(){super.onResume();if(web!=null)web.onResume();applyAudioSyncOffset(getAudioSyncOffsetMs());}
    @Override public void onBackPressed()''')
s=s.replace("                MainActivity.this.installPremiumTopNavigation();",'''                MainActivity.this.installPremiumTopNavigation();
                view.evaluateJavascript("(function(){var s=document.getElementById('rufilm-tv-dpad-select-style');if(!s){s=document.createElement('style');s.id='rufilm-tv-dpad-select-style';s.textContent='select:focus{outline:3px solid #00dce8!important;outline-offset:2px!important;}select{min-height:40px;}';(document.head||document.documentElement).appendChild(s);}})()",null);''')
s=s.replace("web.evaluateJavascript(js, null);\n            web.requestFocus();",'''web.evaluateJavascript(js, result -> {
                if (videoFullscreenMode && !"true".equals(result)) {
                    exitVideoFullscreenMode();
                    Toast.makeText(this,"Откройте полный экран в оригинальном плеере",Toast.LENGTH_SHORT).show();
                }
            });
            web.requestFocus();''')
for x in ["Media3","NativePlayerActivity","LocalStreamProxy","PlayerBridge","RuFilmPlayer","captureMediaRequest","captureMxMedia","armMxPlayIntent","nativePlayerLaunching","syncOriginalPlayback","capturedMedia","OkRuExtractor","installCrossFrameMediaCapture","playerMode","playerButton","installEpisodeSelectorSupport","refreshEpisodeSelectors","refreshFullscreenSelectors","installVkFrameSupport","installVkFirstTapSupport","WebViewCompat","WebViewFeature","__rfNative"]:
    if x in s: raise SystemExit("Remaining native integration: "+x)
p.write_text(s,encoding="utf-8")
for name in ["NativePlayerActivity.java","LocalStreamProxy.java","OkRuExtractor.java"]:
    (p.parent/name).unlink(missing_ok=True)
# No loopback exception now that there is no media proxy.
a="{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android",a[1:-1])
manifest=root/"AndroidManifest.xml"
tree=ET.parse(manifest)
app=tree.getroot().find("application")
for child in list(app):
    if child.tag=="activity" and child.get(a+"name","").endswith("NativePlayerActivity"):
        app.remove(child)
app.set(a+"usesCleartextTraffic","false")
app.attrib.pop(a+"networkSecurityConfig",None)
tree.write(manifest,encoding="utf-8",xml_declaration=True)
(root/"res/xml/rufilm_network_security_config.xml").unlink(missing_ok=True)
print("Stable UI retained; native media classes, capture hooks, proxy and manifest activity removed.")
