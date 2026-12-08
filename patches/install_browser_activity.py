from pathlib import Path
import xml.etree.ElementTree as ET
p=Path("rufilm-tv-2.9/app/src/main/AndroidManifest.xml")
ET.register_namespace("android","http://schemas.android.com/apk/res/android")
a="{http://schemas.android.com/apk/res/android}"
tree=ET.parse(p)
app=tree.getroot().find("application")
assert app is not None
assert not any(x.get(a+"name")=="tv.rufilm.app.BrowserActivity" for x in app.findall("activity"))
ET.SubElement(app,"activity",{
    a+"name":"tv.rufilm.app.BrowserActivity",
    a+"exported":"false",
    a+"hardwareAccelerated":"true",
    a+"theme":"@android:style/Theme.Material.NoActionBar",
    a+"label":"RuFilmTV Browser",
})
tree.write(p,encoding="utf-8",xml_declaration=True)
