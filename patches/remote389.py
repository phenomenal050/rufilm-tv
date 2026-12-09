#!/usr/bin/env python3
from pathlib import Path
root=Path("rufilm-tv-2.8/app")
p=root/"src/main/java/tv/rufilm/app/MainActivity.java"
s=p.read_text()
def once(a,b):
    global s
    assert s.count(a)==1, a
    s=s.replace(a,b,1)
once("    private WebView web;", """    private WebView web;
    private RemoteCursor389 remote389;
    private void toggleRemote389() {
        if(remote389==null) remote389=new RemoteCursor389(this);
        if(remote389.isActive()) remote389.disable();
        else remote389.enable(customView!=null?customView:web);
    }
    @Override public boolean dispatchKeyEvent(android.view.KeyEvent event) {
        if(remote389!=null && remote389.handle(event,customView!=null?customView:web)) return true;
        return super.dispatchKeyEvent(event);
    }""")
once("        nativeMedia.setOnClickListener(v->startActivity(new android.content.Intent(this, BridgeControlActivity.class)));",
"""        nativeMedia.setOnClickListener(v->PublicHandoff389.open(this,web,()->{
            Toast.makeText(this,"Прямой поддерживаемый источник не объявлен. Используйте пульт.",Toast.LENGTH_LONG).show();
            if(remote389==null || !remote389.isActive()) toggleRemote389();
        }));""")
once("        bar.addView(nativeMedia,new LinearLayout.LayoutParams(dp(54),dp(34)));",
"""        bar.addView(nativeMedia,new LinearLayout.LayoutParams(dp(54),dp(34)));
        Button remoteButton=button("Пульт",false);
        remoteButton.setOnClickListener(v->toggleRemote389());
        bar.addView(remoteButton,new LinearLayout.LayoutParams(dp(70),dp(34)));""")
once("    @Override protected void onPause(){if(web!=null)web.onPause();super.onPause();}",
"""    @Override protected void onPause(){if(remote389!=null)remote389.disable();if(web!=null)web.onPause();super.onPause();}""")
p.write_text(s)
p=root/"build.gradle.kts"
s=p.read_text().replace('applicationId = "tv.rufilm.bridge2legacy"','applicationId = "tv.rufilm.bridge2remote"').replace("versionCode = 388","versionCode = 389").replace('versionName = "2.8-bridge2.388"','versionName = "2.8-bridge2.389"')
assert 'versionCode = 389' in s
p.write_text(s)
print("Build389: added DPAD pointer and opt-in declared media handoff; original network callbacks unchanged")
