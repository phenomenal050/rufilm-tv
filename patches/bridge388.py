#!/usr/bin/env python3
"""Build388: preserve the 2.8 WebView; add an isolated app-owned message bridge."""
from pathlib import Path
import xml.etree.ElementTree as ET
root=Path("rufilm-tv-2.8/app")
p=root/"src/main/java/tv/rufilm/app/MainActivity.java"
s=p.read_text(encoding="utf-8")
anchor='        root.addView(bar);'
assert s.count(anchor)==1
s=s.replace(anchor,'''        Button nativeMedia=button("M3",false);
        nativeMedia.setOnClickListener(v->startActivity(new android.content.Intent(this, BridgeControlActivity.class)));
        bar.addView(nativeMedia,new LinearLayout.LayoutParams(dp(54),dp(34)));
        root.addView(bar);''',1)
p.write_text(s,encoding="utf-8")
# Do not change original WebView settings, WebViewClient, cookies, skin or network policy.
p=root/"src/main/AndroidManifest.xml"
s=p.read_text(encoding="utf-8")
anchor="        <activity android:name=\".MainActivity\""
assert s.count(anchor)==1
s=s.replace(anchor,'''        <activity android:name=".BridgeControlActivity" android:exported="false"/>
        <activity android:name=".BridgeMediaActivity" android:exported="false"/>
        <activity android:name=".MainActivity"''',1)
ET.fromstring(s)
p.write_text(s,encoding="utf-8")
p=root/"build.gradle.kts"
s=p.read_text(encoding="utf-8")
s=s.replace('applicationId = "tv.rufilm.app"','applicationId = "tv.rufilm.bridge2legacy"').replace("versionCode = 11","versionCode = 388").replace('versionName = "2.8"','versionName = "2.8-bridge2.388"')
assert 'versionCode = 388' in s and 'tv.rufilm.bridge2legacy' in s
s += '''
dependencies {
    implementation("androidx.webkit:webkit:1.12.1")
    implementation("androidx.media3:media3-exoplayer:1.5.1")
    implementation("androidx.media3:media3-exoplayer-hls:1.5.1")
    implementation("androidx.media3:media3-exoplayer-dash:1.5.1")
    implementation("androidx.media3:media3-ui:1.5.1")
}
'''
p.write_text(s,encoding="utf-8")
print("BRIDGE388: original WebView untouched; separate local bridge and Media3 activities added")
