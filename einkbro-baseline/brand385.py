from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path,old,new):
    p=root/path
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(path,old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
edit("app/build.gradle.kts",'applicationIdSuffix = ".a"','applicationIdSuffix = ".rufilm385"')
edit("app/build.gradle.kts",'versionNameSuffix = "-a"','versionNameSuffix = "-rufilm385"')
p=root/"app/src/main/AndroidManifest.xml"
s=p.read_text(encoding="utf-8")
assert 'android:label="@string/app_name"' in s
s=s.replace('android:label="@string/app_name"','android:label="@string/rufilm_experiment_name"')
s=s.replace('android:icon="@mipmap/ic_launcher"','android:icon="@drawable/rufilm_experiment_icon"')
s=s.replace('android:roundIcon="@mipmap/ic_launcher_round"','android:roundIcon="@drawable/rufilm_experiment_icon"')
p.write_text(s,encoding="utf-8")
(root/"app/src/main/res/values/rufilm_experiment.xml").write_text('<resources><string name="rufilm_experiment_name" translatable="false">RuFilmTV 385</string></resources>\n',encoding="utf-8")
(root/"app/src/main/res/drawable/rufilm_experiment_icon.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:fillColor="#17171B" android:pathData="M0,0H108V108H0Z"/>
<path android:fillColor="#D9293E" android:pathData="M16,16H92V92H16Z"/>
<path android:fillColor="#17171B" android:pathData="M20,20H88V88H20Z"/>
<path android:fillColor="#FFFFFF" android:pathData="M33,32H53C66,32 72,39 72,50C72,58 68,63 61,65L74,80H62L49,65H43V80H33Z M43,41V56H53C59,56 62,54 62,49C62,44 59,41 53,41Z"/>
</vector>
''',encoding="utf-8")
print("Build385 launcher branding only; no browser Java/Kotlin changes")
