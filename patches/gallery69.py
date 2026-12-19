"""Gallery.69 – contain the backing WebView and size fonts by catalogue theme."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise ValueError(f"Gallery.69 anchor {s.count(a)}: {a[:140]}")
 s=s.replace(a,b,1)
once('    private void setCinemaBackdrop(Bitmap image,boolean detail,boolean force){',
     Path(__file__).with_name('gallery69.java.inc').read_text()+'\n    private void setCinemaBackdrop(Bitmap image,boolean detail,boolean force){')
# Theme refresh must not clear the cover of the visible WebView.
once('        if(nativeFilmDetailLayer!=null)nativeFilmDetailLayer.setBackgroundColor(Color.TRANSPARENT);',
     '        syncDetailWebShield();')
once('        if(!force&&cinemaSurface!=null&&cinemaBitmap==image&&cinemaDetail==detail&&cinemaStyle==galleryStyle)return;',
     '        if(!force&&cinemaSurface!=null&&cinemaBitmap==image&&cinemaDetail==detail&&cinemaStyle==galleryStyle){syncDetailWebShield();return;}')
once('        if(animate&&old!=null){\n            android.graphics.drawable.TransitionDrawable transition=',
     '        detailShieldAnimationEnd=animate?android.os.SystemClock.uptimeMillis()+sceneDuration()+50:0;\n        if(animate&&old!=null){\n            android.graphics.drawable.TransitionDrawable transition=')
once('                if(galleryShell.getBackground()==transition&&cinemaSurface==current)galleryShell.setBackground(current);',
     '                if(galleryShell.getBackground()==transition&&cinemaSurface==current){galleryShell.setBackground(current);syncDetailWebShield();}')
once('        }else galleryShell.setBackground(cinemaSurface);\n    }','        }else galleryShell.setBackground(cinemaSurface);\n        syncDetailWebShield();\n    }')
# Only presentation: leave the player selection, requests and timeouts untouched.
once('                nativeFilmDetailLayer.bringToFront();\n                web.setVisibility(View.VISIBLE);',
     '                nativeFilmDetailLayer.bringToFront();\n                web.setVisibility(View.VISIBLE);\n                syncDetailWebShield();')
# Backing WebView becomes hidden on the normal transition. Remove the shield.
a='''            web.setVisibility(View.INVISIBLE);
'''
# unique context: original site is hidden by the native player lifecycle.
i=s.index('    private void unloadNativeVkOriginal(')
j=s.index('\n    private ',i+12)
part=s[i:j]
if part.count(a)!=1:raise ValueError("native transition visibility missing")
s=s[:i]+part.replace(a,a+'        syncDetailWebShield();\n',1)+s[j:]
# Keep the shield aligned with detail navigation and stale WebView callbacks.
once('                    view.setVisibility(View.INVISIBLE);\n                    if (!shouldKeepNativeVkDetail(url))',
     '                    view.setVisibility(View.INVISIBLE);\n                    syncDetailWebShield();\n                    if (!shouldKeepNativeVkDetail(url))')
once('                    view.setVisibility(View.VISIBLE);\n                    loading.setText("● НЕТ СВЯЗИ");',
     '                    view.setVisibility(View.VISIBLE);\n                    syncDetailWebShield();\n                    loading.setText("● НЕТ СВЯЗИ");')
# Mask is also reevaluated if the viewport moves or is resized while playback starts.
once('        nativeFilmDetailLayer.setBackgroundColor(Color.TRANSPARENT);\n        nativeFilmDetailLayer.setVisibility(View.GONE);',
     '        nativeFilmDetailLayer.setBackgroundColor(Color.TRANSPARENT);\n        nativeFilmDetailLayer.setVisibility(View.GONE);\n        nativeFilmDetailLayer.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->syncDetailWebShield());')
# Every theme gets independent title scaling and a geometry cap.
once('int titleSize=Math.max(1,Math.min(Math.round(type*(grid?28:journal?27:34)),heroHeight/5));',
     'int titleSize=themeHeroTitlePixels(galleryStyle,type,heroHeight);')
once('int size=Math.max(1,Math.min(Math.round((journal?15:14)*type),height/4));',
     '''int textWidth=Math.max(1,width-2*padding-2*inset);
        if(journal)textWidth=Math.max(1,textWidth-Math.min((int)(width*.43f),Math.round((height-2*padding)*16f/9)));
        int size=themeCardTitlePixels(galleryStyle,type,textWidth,Math.max(1,height-2*padding),false);''')
once('int font=Math.max(1,Math.min(Math.round(11f*type),Math.round(caption*.61f)));',
     'int font=themeCardTitlePixels(galleryStyle,type,innerW,caption,true);')
once('sceneTitle=sceneText("",Math.min(4*u,Math.round(23*type)),Color.WHITE,true,1);',
     'sceneTitle=sceneText("",Math.min(4*u,themeHeroTitlePixels(style,type,h)),Color.WHITE,true,1);')
once('int heading=Math.min(Math.round(type*(premiere?31:duet?28:37)),room/5);',
     'int heading=themeHeroTitlePixels(style,type,room);')
once('TextView name=text(title,featured?21:13,Color.WHITE,true);',
     'TextView name=text(title,featured?17:11,Color.WHITE,true);')
once('name.setPadding(dp(featured?14:9),dp(featured?27:16),dp(8),dp(featured?13:8));',
     'name.setPadding(dp(featured?12:7),dp(featured?21:12),dp(7),dp(featured?10:6));')
# Thin the text blocks in all themes; keep existing user font-size option.
once('int subSize=Math.min(Math.round(type*14),heroHeight/10);',
     'int subSize=Math.min(Math.round(type*12),heroHeight/10);')
once('int sub=Math.min(Math.round(type*15),room/9);',
     'int sub=Math.min(Math.round(type*12.5f),room/9);')
once('TextView detailHeading=styleLabel(title,20,false,true);','TextView detailHeading=styleLabel(title,18,false,true);')
# Exit is identical to the other menu actions when not focused; retain its icon.
once('b==exitButton?softNavStates(accent,dp(7),true):states','b==exitButton?softNavStates(accent,dp(7),false):states')
once('view.setBackground(softNavStates(tint,Math.max(2,(int)(height*.23f)),action==exitButton));','view.setBackground(softNavStates(tint,Math.max(2,(int)(height*.23f)),false));')
p.write_text(s)
