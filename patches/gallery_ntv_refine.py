#!/usr/bin/env python3
"""Apply NTV-only ad filtering and edge-to-edge player sizing to Gallery 89."""
from pathlib import Path
import re
import sys

if len(sys.argv) != 2:
    raise SystemExit("usage: gallery_ntv_refine.py <MainActivity.java>")

p = Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

old_guard = "if(direct||request==null||request.isForMainFrame()||!isAdFilteringEnabled())return super.shouldInterceptRequest(v,request);"
new_guard = "if((direct&&!ntv)||request==null||request.isForMainFrame()||!isAdFilteringEnabled())return super.shouldInterceptRequest(v,request);"
if old_guard not in s:
    raise SystemExit("NTV ad-filter guard anchor missing")
s = s.replace(old_guard, new_guard, 1)

old_filter = """                String requestUrl=u.toString();
                // Existing user-controlled filtering; preserve provider host and media.
                if(!java.util.Objects.equals(original.getHost(),u.getHost())&&!isRuFilmMediaRequest(requestUrl)
                        &&(isKnownAdRequest(requestUrl)||isAdRequest(requestUrl)))
                    return emptyBlockedResponse();"""
new_filter = """                String requestUrl=u.toString();
                // NTV is a direct provider page: apply the existing user-controlled
                // block lists even to same-origin ad calls, but keep its actual media.
                if(ntv&&(galleryIsNtvAdRequest(requestUrl)||
                        (!isRuFilmMediaRequest(requestUrl)&&(isKnownAdRequest(requestUrl)||isAdRequest(requestUrl))))){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_AD_BLOCK "+u.getHost()+u.getPath());
                    return emptyBlockedResponse();
                }
                // Other non-direct providers retain the original cross-origin policy.
                if(!ntv&&!java.util.Objects.equals(original.getHost(),u.getHost())&&!isRuFilmMediaRequest(requestUrl)
                        &&(isKnownAdRequest(requestUrl)||isAdRequest(requestUrl)))
                    return emptyBlockedResponse();"""
if old_filter not in s:
    raise SystemExit("NTV WebView interception anchor missing")
s = s.replace(old_filter, new_filter, 1)

helper_anchor = "    private void galleryFitNtvPlayer(WebView player,int attempt){"
helper = r"""    private boolean galleryIsNtvAdRequest(String rawUrl){
        if(rawUrl==null)return false;
        try{
            Uri u=Uri.parse(rawUrl);
            String path=u.getPath()==null?"":u.getPath().toLowerCase(java.util.Locale.ROOT);
            String[] markers={"/ads/","/ad/","/adserver/","/vast/","/vast.","/preroll/","/midroll/","/banner/"};
            for(String marker:markers)if(path.contains(marker))return true;
            String[] keys={"vast","adtag","ad_tag","adurl","ad_url","adserver","ad_server","adunit","ad_unit","preroll","midroll"};
            for(String key:keys){
                String value=u.getQueryParameter(key);
                if(value!=null&&!value.trim().isEmpty())return true;
            }
        }catch(Exception ignored){}
        return false;
    }

"""
if helper_anchor not in s:
    raise SystemExit("NTV player method anchor missing")
if "private boolean galleryIsNtvAdRequest(String rawUrl)" not in s:
    s = s.replace(helper_anchor, helper + helper_anchor, 1)

pattern = re.compile(
    r"    private void galleryFitNtvPlayer\(WebView player,int attempt\)\s*\{.*?\n    \}",
    re.S
)
replacement = r'''    private void galleryFitNtvPlayer(WebView player,int attempt){
        if(galleryOriginal!=player||galleryFrameShown||isFinishing()||isDestroyed())return;
        if(attempt>=60){
            galleryFrameDiagnostic="NTV_PLAYER_NOT_FOUND";
            if(galleryPlayerStatus!=null)galleryPlayerStatus.setText("НТВ: плеер не найден\\nНажмите для повтора.");
            return;
        }
        String js="(function(){try{"+
            "var p=document.querySelector('.ntv-player')||document.querySelector('#video-vod .video-js')||document.querySelector('#vod-player__wrapp video');"+
            "if(!p)return 'WAIT_PLAYER';"+
            "var vp=document.querySelector('meta[name=viewport]');"+
            "if(!vp){vp=document.createElement('meta');vp.name='viewport';(document.head||document.documentElement).appendChild(vp);}"+
            "vp.setAttribute('content','width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no');"+
            "function css(e,o){Object.keys(o).forEach(function(k){e.style.setProperty(k,o[k],'important');});}"+
            "css(document.documentElement,{position:'relative',width:'100%',height:'100%',minWidth:'0',minHeight:'0',margin:'0',padding:'0',overflow:'hidden',background:'#000'});"+
            "css(document.body,{position:'relative',width:'100%',height:'100%',minWidth:'0',minHeight:'0',margin:'0',padding:'0',overflow:'hidden',background:'#000'});"+
            "for(var n=p;n&&n!==document.body;n=n.parentElement){"+
                "if(n.parentElement)Array.from(n.parentElement.children).forEach(function(x){if(x!==n&&!x.contains(p))css(x,{display:'none'});});"+
            "}"+
            "css(p,{position:'fixed',inset:'0',left:'0',top:'0',right:'0',bottom:'0',width:'100%',height:'100%',minWidth:'0',minHeight:'0',maxWidth:'none',maxHeight:'none',margin:'0',padding:'0',overflow:'hidden',background:'#000',zIndex:'999999',boxSizing:'border-box'});"+
            "document.querySelectorAll('.video-js,video.vjs-tech,video,iframe').forEach(function(v){"+
                "css(v,{width:'100%',height:'100%',minWidth:'0',minHeight:'0',maxWidth:'none',maxHeight:'none',margin:'0',padding:'0',boxSizing:'border-box'});"+
                "if(v.tagName==='VIDEO')css(v,{objectFit:'contain'});"+
            "});"+
            "var b=p.getBoundingClientRect();return 'READY_'+innerWidth+'x'+innerHeight+'_'+Math.round(b.width)+'x'+Math.round(b.height);"+
            "}catch(e){return 'NTV_JS_ERROR';}})()";
        player.evaluateJavascript(js,result->{
            if(galleryOriginal!=player||galleryFrameShown)return;
            String state=result==null?"NO_RESULT":result.replace("\"","");
            if(state.startsWith("READY_")){
                galleryFrameDiagnostic="NTV_PLAYER_READY_"+state.substring(6);
                galleryRevealDirectRutube(player);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_EDGE_TO_EDGE "+state);
            }else{
                galleryFrameDiagnostic=state;
                player.postDelayed(()->galleryFitNtvPlayer(player,attempt+1),500L);
            }
        });
    }'''
s, n = pattern.subn(lambda _: replacement, s, count=1)
if n != 1:
    raise SystemExit(f"Expected one galleryFitNtvPlayer method, replaced {n}")

if "GALLERY_NTV_EDGE_TO_EDGE" not in s or "GALLERY_NTV_AD_BLOCK" not in s:
    raise SystemExit("NTV refinement verification markers missing")

p.write_text(s, encoding="utf-8")
print("Applied NTV-only ad filtering and edge-to-edge player fit")
