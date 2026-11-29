#!/usr/bin/env python3
"""Fetch pinned official mpv-android native binaries, copy JNI sources and register Activity."""
from pathlib import Path
from urllib.request import Request, urlopen
from io import BytesIO
import json, shutil, zipfile
import xml.etree.ElementTree as ET

ROOT=Path("rufilm-tv-2.9/app/src/main")
TAG="2026-09-17"
API="https://api.github.com/repos/mpv-android/mpv-android/releases/tags/"+TAG

def fetch(url):
    req=Request(url,headers={"User-Agent":"RuFilmTV-libmpv","Accept":"application/vnd.github+json"})
    with urlopen(req,timeout=120) as response:
        return response.read()

release=json.loads(fetch(API).decode("utf-8"))
assets=[a for a in release.get("assets",[]) if a.get("name","").lower().endswith(".apk")
        and "allstorage" not in a.get("name","").lower()]
if not assets:
    raise SystemExit("No APK assets in pinned mpv-android release")

jni=ROOT/"jniLibs"
for abi in ("arm64-v8a","armeabi-v7a"):
    candidates=[a for a in assets if abi in a.get("name","").lower()]
    if not candidates:
        candidates=[a for a in assets if "universal" in a.get("name","").lower()]
    if not candidates:
        raise SystemExit("No mpv-android APK for "+abi)
    asset=candidates[0]
    with zipfile.ZipFile(BytesIO(fetch(asset["browser_download_url"]))) as apk:
        prefix="lib/"+abi+"/"
        entries=[n for n in apk.namelist() if n.startswith(prefix) and n.endswith(".so")]
        if not entries:
            raise SystemExit(asset["name"]+" has no native libs for "+abi)
        dest=jni/abi
        dest.mkdir(parents=True,exist_ok=True)
        for name in entries:
            (dest/Path(name).name).write_bytes(apk.read(name))
        missing=[n for n in ("libmpv.so","libplayer.so") if not (dest/n).is_file()]
        if missing:
            raise SystemExit("Missing "+str(missing)+" for "+abi+" in "+asset["name"])
        print("Installed",len(entries),"native libraries for",abi,"from",asset["name"])

java=ROOT/"java"
mpv=java/"is"/"xyz"/"mpv"
app=java/"tv"/"rufilm"/"app"
mpv.mkdir(parents=True,exist_ok=True)
app.mkdir(parents=True,exist_ok=True)
shutil.copyfile("patches/MPVLib.java",mpv/"MPVLib.java")
shutil.copyfile("patches/LibMpvPlayerActivity.java",app/"LibMpvPlayerActivity.java")

manifest=ROOT/"AndroidManifest.xml"
ET.register_namespace("android","http://schemas.android.com/apk/res/android")
tree=ET.parse(manifest)
root=tree.getroot()
ns="{http://schemas.android.com/apk/res/android}"
application=root.find("application")
if application is None:
    raise SystemExit("AndroidManifest.xml has no application")
name="tv.rufilm.app.LibMpvPlayerActivity"
activity=next((x for x in application.findall("activity") if x.get(ns+"name")==name),None)
if activity is None:
    ET.SubElement(application,"activity",{
        ns+"name":name,
        ns+"exported":"false",
        ns+"configChanges":"orientation|screenSize|keyboardHidden",
        ns+"screenOrientation":"sensorLandscape"
    })
tree.write(manifest,encoding="utf-8",xml_declaration=True)
ET.parse(manifest)
print("Registered",name,"using mpv-android tag",TAG)
