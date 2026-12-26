#!/usr/bin/env python3
"""Isolated official U-TV EdgePlayer integration for Gallery 91."""
from pathlib import Path
import sys

path = Path(sys.argv[1])
s = path.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"Gallery U-TV patch anchor {label!r}: expected 1, found {count}")
    s = s.replace(old, new, 1)

# Poll the official U-TV document itself. Never extract or replace its HLS URL.
anchor = "    private void galleryOpenOriginal(String source,String pageUrl){"
method = r'''    private void galleryPollUtvPlayer(WebView player,int attempt){
        if(galleryOriginal!=player||isFinishing()||isDestroyed())return;
        final int epoch=galleryVisualEpoch;
        final String js="(function(){try{"+
            "var g=document.querySelector('#gplayer[data-edge-player]')||document.querySelector('[data-edge-player]');"+
            "if(!g)return 'WAIT_EDGE_CONTAINER';"+
            "var w=g.closest('.frame__video')||g;"+
            "var chain=[];for(var n=w;n&&n!==document.body;n=n.parentElement)chain.push(n);"+
            "function st(el,o){Object.keys(o).forEach(function(k){el.style.setProperty(k,o[k],'important');});}"+
            "var html=document.documentElement,b=document.body;"+
            "st(html,{width:'100%',height:'100%',overflow:'hidden',margin:'0',padding:'0'});"+
            "st(b,{width:'100%',height:'100%',overflow:'hidden',margin:'0',padding:'0',background:'#000'});"+
            "Array.from(b.querySelectorAll('*')).forEach(function(el){if(chain.indexOf(el)>=0||w.contains(el)||el.contains(w))return;st(el,{display:'none','pointer-events':'none'});});"+
            "chain.forEach(function(el){st(el,{visibility:'visible','max-width':'none','max-height':'none'});});"+
            "st(w,{position:'fixed',left:'0',top:'0',right:'0',bottom:'0',width:'100vw',height:'100vh',margin:'0',padding:'0',border:'0','box-sizing':'border-box',overflow:'hidden',background:'#000'});"+
            "st(g,{width:'100%',height:'100%',margin:'0',padding:'0','max-width':'none','max-height':'none'});"+
            "Array.from(w.querySelectorAll('iframe,video')).forEach(function(el){st(el,{width:'100%',height:'100%',border:'0','max-width':'none','max-height':'none'});});"+
            "var media=!!w.querySelector('iframe,video, .edge-player, [class*=player]');"+
            "var script=Array.from(document.scripts).some(function(x){return /eplayer\\.min\\.js/i.test(x.src||'');});"+
            "return media||script?'READY':'WAIT_EDGE_RUNTIME';"+
            "}catch(e){return 'UTV_JS_ERROR';}})()";
        player.evaluateJavascript(js,result->{
            if(galleryOriginal!=player||galleryVisualEpoch!=epoch)return;
            String status="NO_JS_RESULT";try{Object decoded=new org.json.JSONTokener(result==null?"null":result).nextValue();status=String.valueOf(decoded);}catch(Exception ignored){}
            galleryFrameDiagnostic=status;
            if(status.startsWith("READY")){
                galleryFrameShown=true;
                player.setAlpha(1f);player.setFocusable(true);player.setFocusableInTouchMode(true);
                if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                if(!player.isInTouchMode())player.requestFocus();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_UTV_EDGEPLAYER_READY attempt="+attempt+" page="+player.getUrl());
                return;
            }
            if(attempt<60){
                player.postDelayed(()->galleryPollUtvPlayer(player,attempt+1),500L);
                return;
            }
            android.util.Log.e("RuFilmTV-DIAG","GALLERY_UTV_EDGEPLAYER_TIMEOUT status="+status+" page="+player.getUrl());
            if(galleryPlayerStatus!=null){
                galleryPlayerStatus.setText("Ю ТВ: официальный EdgePlayer не инициализировался ("+status+")");
                galleryPlayerStatus.setVisibility(View.VISIBLE);
            }
        });
    }

'''
once(anchor, method+anchor, "insert U-TV readiness method")

once('''        final boolean ntv=isGalleryNtvPage(source);
        final boolean direct=rutube||firstChannel||ntv;''','''        final boolean ntv=isGalleryNtvPage(source);
        final boolean utv="u-tv.ru".equalsIgnoreCase(original.getHost())||
            (original.getHost()!=null&&original.getHost().toLowerCase(java.util.Locale.ROOT).endsWith(".u-tv.ru"));
        final boolean direct=rutube||firstChannel||ntv||utv;''', "provider flags")

once('''        settings.setMediaPlaybackRequiresUserGesture(!firstChannel||isGalleryOriginalTvPage(source)||galleryFirstChannelEmbed(source));''','''        settings.setMediaPlaybackRequiresUserGesture(!utv&&(!firstChannel||isGalleryOriginalTvPage(source)||galleryFirstChannelEmbed(source)));''', "autoplay setting")

once('''                android.webkit.CookieManager cm=android.webkit.CookieManager.getInstance();
                cm.setAcceptThirdPartyCookies(player,cm.acceptThirdPartyCookies(web));''','''                android.webkit.CookieManager cm=android.webkit.CookieManager.getInstance();
                cm.setAcceptCookie(true);
                cm.setAcceptThirdPartyCookies(player,utv||cm.acceptThirdPartyCookies(web));''', "third party cookies")

once('''                if(ntv)return !galleryNtvNavigationAllowed(u.toString());
                return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());''','''                if(ntv)return !galleryNtvNavigationAllowed(u.toString());
                if(utv)return !"https".equalsIgnoreCase(u.getScheme())||u.getHost()==null||
                    !(u.getHost().equalsIgnoreCase("u-tv.ru")||u.getHost().toLowerCase(java.util.Locale.ROOT).endsWith(".u-tv.ru"));
                return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());''', "U-TV navigation policy")

once('''                }else if(rutube)galleryRevealDirectRutube(v);else galleryLocateOriginalFrame(v,source,0);
            }
            @Override public void onPageFinished''','''                }else if(rutube)galleryRevealDirectRutube(v);
                else if(utv)galleryPollUtvPlayer(v,0);
                else galleryLocateOriginalFrame(v,source,0);
            }
            @Override public void onPageFinished''', "commit visible routing")

once('''                if(rutube){galleryRevealDirectRutube(v);return;}
                if(ntv){galleryFitNtvPlayer(v,0);return;}
                galleryLocateOriginalFrame(v,source,0);''','''                if(rutube){galleryRevealDirectRutube(v);return;}
                if(ntv){galleryFitNtvPlayer(v,0);return;}
                if(utv){galleryPollUtvPlayer(v,0);return;}
                galleryLocateOriginalFrame(v,source,0);''', "page finished routing")

once('''        }else if(ntv){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_OFFICIAL_PAGE_IN_FRAME");
            player.loadUrl(source);
        }else player.loadUrl(pageUrl);''','''        }else if(ntv){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_OFFICIAL_PAGE_IN_FRAME");
            player.loadUrl(source);
        }else if(utv){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_UTV_OFFICIAL_EDGEPLAYER_PAGE_IN_FRAME");
            player.loadUrl(source);
        }else player.loadUrl(pageUrl);''', "official U-TV page loading")


once('View first=gallerySourceButtons.findViewWithTag(firstChannel?"Первый канал":ntv?"NTV":rutube?"RUTUBE":"Alloha");',
     'View first=gallerySourceButtons.findViewWithTag(utv?"Ю ТВ":firstChannel?"Первый канал":ntv?"NTV":rutube?"RUTUBE":"Alloha");',
     "U-TV focus navigation")

once('''        }else if("NTV".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;''','''        }else if("Ю ТВ".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;
            if(galleryEpisodePanel!=null){galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.GONE);}
            galleryOriginalHolder.setVisibility(View.VISIBLE);clearCapturedMediaForNativeSelection();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_UTV_AUTO_FRAME");galleryOpenOriginal(src,pageUrl);
        }else if("NTV".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;''', "U-TV source selection")

# Keep native Gallery layers synchronized with the *current* WebView navigation.
# A delayed page-finish/error callback from the previous page must never reveal
# the old document over the catalog after Back or a category switch.
once('''                if (request != null && request.isForMainFrame()) {
                    firstPageReady = true;
                    view.setVisibility(View.VISIBLE);
                    syncDetailWebShield();
                    loading.setText("● НЕТ СВЯЗИ");
                }''','''                if (request != null && request.isForMainFrame()) {
                    String failedUrl=request.getUrl()==null?"":request.getUrl().toString();
                    if(!java.util.Objects.equals(failedUrl,view.getUrl()))return;
                    firstPageReady = true;
                    if(isNativeFilmsCatalogUrl(failedUrl)){
                        if(nativeFilmDetailLayer!=null)nativeFilmDetailLayer.setVisibility(View.GONE);
                        if(nativeCatalogLayer!=null){nativeCatalogLayer.setVisibility(View.VISIBLE);nativeCatalogLayer.bringToFront();}
                        view.setVisibility(View.INVISIBLE);
                    }else if(isNativeFilmDetailUrl(failedUrl)){
                        if(nativeCatalogLayer!=null)nativeCatalogLayer.setVisibility(View.GONE);
                        if(nativeFilmDetailLayer!=null){nativeFilmDetailLayer.setVisibility(View.VISIBLE);nativeFilmDetailLayer.bringToFront();}
                        view.setVisibility(View.INVISIBLE);
                    }else{
                        if(nativeCatalogLayer!=null)nativeCatalogLayer.setVisibility(View.GONE);
                        if(nativeFilmDetailLayer!=null)nativeFilmDetailLayer.setVisibility(View.GONE);
                        view.setVisibility(View.VISIBLE);
                    }
                    syncDetailWebShield();
                    loading.setText("● НЕТ СВЯЗИ");
                }''', "navigation error visibility")
once('''                view.evaluateJavascript(skin, ignored -> {
                    injectExternalPlayerHook(view);''','''                view.evaluateJavascript(skin, ignored -> {
                    if(!java.util.Objects.equals(url,view.getUrl()))return;
                    injectExternalPlayerHook(view);''', "stale page-finish callback")

path.write_text(s,encoding="utf-8")
