from pathlib import Path
import xml.etree.ElementTree as ET
root=Path("rufilm-tv-2.9/app/src/main")
p=root/"java/tv/rufilm/app/MainActivity.java"
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous menu anchor: "+a)
    s=s.replace(a,b,1)
once('"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы"};', '"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы", "Тест Media3"};')
once('else if (which == 5) updateFilterLists();', 'else if (which == 5) updateFilterLists();\n            else if (which == 6) startActivity(new Intent(MainActivity.this, NativePlayerTest403.class));')
p.write_text(s,encoding="utf-8")
a="{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android",a[1:-1])
manifest=root/"AndroidManifest.xml"
tree=ET.parse(manifest)
app=tree.getroot().find("application")
ET.SubElement(app,"activity",{a+"name":".NativePlayerTest403",a+"exported":"false",a+"screenOrientation":"sensorLandscape",a+"configChanges":"keyboard|keyboardHidden|orientation|screenSize"})
tree.write(manifest,encoding="utf-8",xml_declaration=True)
