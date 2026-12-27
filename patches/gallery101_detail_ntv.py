from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery101 anchor",a[:170],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    assert s.count(a)==1,("Gallery101 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j:]

# The existing /peredacha/ page integration stays intact. The new source
# accepts only actual official iframe URLs, including protocol-relative src.
once("    private boolean isGalleryNtvPage(String value) {",'''    private String galleryNtvEmbedUrl(String value){
        try{
            if(value==null)return "";
            String raw=value.trim();
            if(raw.startsWith("//"))raw="https:"+raw;
            java.net.URI u=new java.net.URI(raw);
            String h=u.getHost(),path=u.getRawPath();
            if(!"https".equalsIgnoreCase(u.getScheme())||h==null||
                !("ntv.ru".equalsIgnoreCase(h)||"www.ntv.ru".equalsIgnoreCase(h))||
                u.getRawUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443)||
                path==null||!path.matches("/(?:video/)?embed/[0-9]+/?"))return "";
            return u.toASCIIString();
        }catch(Exception ignored){return "";}
    }
    private boolean isGalleryNtvPage(String value) {''')
# Retain the legacy picture-link scan exactly; discover embeds independently
# afterwards so the legacy scan cannot replace a real iframe.
once('+"return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";',
     '''+
          "function ntvEmbed(raw){try{var u=new URL(raw,location.href);if(u.protocol==='https:'&&['ntv.ru','www.ntv.ru'].includes(u.hostname)&&/^[/](?:video[/])?embed[/][0-9]+[/]?$/.test(u.pathname)&&!u.username&&!u.password&&(!u.port||u.port==='443'))return u.href;}catch(e){}return '';}" +
          "var ntvVisible=[],ntvHidden=[];Array.from(root.querySelectorAll('iframe')).forEach(function(f){var vals=[f.getAttribute('src'),f.getAttribute('data-src'),f.getAttribute('data-lazy-src')],src='';for(var j=0;j<vals.length&&!src;j++)if(vals[j])src=ntvEmbed(vals[j]);if(!src)return;var r=f.getBoundingClientRect(),st=getComputedStyle(f),target=(r.width>=8&&r.height>=8&&st.display!=='none'&&st.visibility!=='hidden')?ntvVisible:ntvHidden;if(target.indexOf(src)<0)target.push(src);});a=a.filter(function(x){return !ntvEmbed(x.src);});var ntvCandidates=ntvVisible.length?ntvVisible:ntvHidden;if(ntvCandidates.length===1){a.push({index:300000+a.length,provider:'NTV iframe',src:ntvCandidates[0],host:new URL(ntvCandidates[0]).hostname,alloha:false});console.log('GALLERY_NTV101_IFRAME_CAPTURED');}" +
          "return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";''')
once('            if(isGalleryNtvPage(frameSource))provider="NTV";','''            if(isGalleryNtvPage(frameSource))provider="NTV";
            String ntvFrame=galleryNtvEmbedUrl(frameSource);
            if(!ntvFrame.isEmpty()){provider="NTV iframe";frameSource=ntvFrame;}
            else if("NTV iframe".equals(provider))continue;''')
once('        final boolean multiple=order.size()>1;\n        for(String provider:order){','''        if(order.contains("NTV")&&order.contains("NTV iframe")&&order.indexOf("NTV iframe")<order.indexOf("NTV")){
            order.remove("NTV iframe");order.add(order.indexOf("NTV")+1,"NTV iframe");
        }
        final boolean multiple=order.size()>1;
        for(String provider:order){''')
once('            Button badge=button(label,false);\n            sidebarProviderIcon(badge,provider);','''            if("NTV iframe".equals(provider))label="НТВ iframe";
            Button badge=button(label,false);
            sidebarProviderIcon(badge,"NTV iframe".equals(provider)?"NTV":provider);''')
once('        }else if("NTV".equals(provider)){\n            galleryReleaseOriginal();galleryCurrentProvider=provider;','''        }else if("NTV iframe".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;
            if(galleryEpisodePanel!=null){galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.GONE);}
            galleryOriginalHolder.setVisibility(View.VISIBLE);clearCapturedMediaForNativeSelection();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV101_DIRECT_IFRAME");
            galleryOpenOriginal(src,pageUrl);
        }else if("NTV".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;''')
once('    private boolean galleryCursorProvider(){return "RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider)||"NTV".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider);}',
     '    private boolean galleryCursorProvider(){return "RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider)||"NTV".equals(galleryCurrentProvider)||"NTV iframe".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider);}')
once('                    if("NTV".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider)){',
     '                    if("NTV".equals(galleryCurrentProvider)||"NTV iframe".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider)){')
once('        final boolean ntv=isGalleryNtvPage(source);','        final boolean ntv=isGalleryNtvPage(source);\n        final boolean ntvEmbed=!galleryNtvEmbedUrl(source).isEmpty();')
once('        final boolean direct=rutube||firstChannel||ntv;','        final boolean direct=rutube||firstChannel||ntv||ntvEmbed;')
once('firstChannel?"Первый канал":ntv?"NTV":rutube?"RUTUBE":galleryYoutubeEmbed(source)?"YouTube":"Alloha"',
     'firstChannel?"Первый канал":ntv?"NTV":ntvEmbed?"NTV iframe":rutube?"RUTUBE":galleryYoutubeEmbed(source)?"YouTube":"Alloha"')
once('                if(ntv)return !galleryNtvNavigationAllowed(u.toString());',
     '                if(ntvEmbed)return galleryNtvEmbedUrl(u.toString()).isEmpty();\n                if(ntv)return !galleryNtvNavigationAllowed(u.toString());')
for method in ("onPageCommitVisible","onPageFinished"):
    once("            @Override public void "+method+"(WebView v,String url){\n                if(galleryOriginal!=v)return;\n                if(firstChannel){",
         "            @Override public void "+method+"(WebView v,String url){\n                if(galleryOriginal!=v)return;\n                if(ntvEmbed){if(!galleryNtvEmbedUrl(url).isEmpty())galleryRevealDirectRutube(v);return;}\n                if(firstChannel){")
once('        }else if(ntv){\n            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_OFFICIAL_PAGE_IN_FRAME");',
     '''        }else if(ntvEmbed){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV101_LOAD_EMBED");
            player.loadUrl(galleryNtvEmbedUrl(source),java.util.Collections.singletonMap("Referer",pageUrl));
        }else if(ntv){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_OFFICIAL_PAGE_IN_FRAME");''')
once('firstChannel?"Первый канал: ":ntv?"НТВ: ":rutube?"RUTUBE: "', 'firstChannel?"Первый канал: ":(ntv||ntvEmbed)?"НТВ: ":rutube?"RUTUBE: "')
once('else if(galleryYoutubeEmbed(source))galleryCurrentProvider="YouTube";galleryOpenOriginal(source,pageUrl);',
     'else if(galleryYoutubeEmbed(source))galleryCurrentProvider="YouTube";else if(ntvEmbed)galleryCurrentProvider="NTV iframe";galleryOpenOriginal(source,pageUrl);')
once('        },(firstChannel||ntv)?90000L:15000L);','        },(firstChannel||ntv||ntvEmbed)?90000L:15000L);')
once('"NTV".equals(galleryCurrentProvider)?"GALLERY_NTV_FRAME_VISIBLE":"GALLERY_RUTUBE_EMBED_VISIBLE"',
     '"NTV".equals(galleryCurrentProvider)?"GALLERY_NTV_FRAME_VISIBLE":"NTV iframe".equals(galleryCurrentProvider)?"GALLERY_NTV101_EMBED_VISIBLE":"GALLERY_RUTUBE_EMBED_VISIBLE"')

# Use the full right column for a stable landscape artwork viewport, regardless
# of source aspect ratio. Wide source artwork wins over portrait fallback.
section("    private void fitDetailArtwork(ImageView poster,FrameLayout frame){","    private void applyDetailArt(",'''    private void fitDetailArtwork(ImageView poster,FrameLayout frame){
        if(!(frame.getParent() instanceof LinearLayout))return;
        LinearLayout parent=(LinearLayout)frame.getParent();
        int width=parent.getWidth()-parent.getPaddingLeft()-parent.getPaddingRight();
        if(width<=0)return;
        int height=Math.round(width*9f/16f);
        LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)frame.getLayoutParams();
        if(lp.width!=-1||lp.height!=height){
            lp.width=-1;lp.height=height;frame.setLayoutParams(lp);
        }
    }
''')
section("    private void applyDetailArt(ScrollView scroll,ImageView poster,Bitmap image,boolean provider){","    private void requestDetailWide(",'''    private void applyDetailArt(ScrollView scroll,ImageView poster,Bitmap image,boolean provider){
        if(scroll.getParent()!=nativeFilmDetailLayer||image==null||(!provider&&detailFound))return;
        if(provider)detailFound=true;
        boolean wide=image.getWidth()>image.getHeight();
        if(provider&&wide&&detailWide==null)detailWide=image;
        Bitmap display=detailWide!=null?detailWide:image;
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        poster.setImageBitmap(display);
        fitDetailArtwork(poster,(FrameLayout)poster.getParent());
        detailBackdrop(scroll,display);
    }
''')
once('        if(!galleryDynamic||path.isEmpty()||!coversEnabled())return;\n        String name=title,info=meta;',
     '        if(path.isEmpty()||!coversEnabled())return;\n        String name=title,info=meta;')
once('                sceneWides.put(path,new java.lang.ref.WeakReference<>(detailWide));\n                detailBackdrop(scroll,detailWide);',
     '                sceneWides.put(path,new java.lang.ref.WeakReference<>(detailWide));\n                applyDetailArt(scroll,poster,detailWide,true);')
once('                detailWide=bitmap;detailBackdrop(galleryDetailScroll,bitmap);',
     '                detailWide=bitmap;applyDetailArt(galleryDetailScroll,galleryDetailPoster,bitmap,true);')
# Source selector lives in a single row above the two columns; this aligns both
# top edges without a fixed spacer or dependency on a theme's visual styling.
once('        cinema.addView(sourceScroll,sourceParams);\n        cinema.addView(galleryOriginalHolder,playerParams);',
     '        page.addView(sourceScroll,sourceParams);\n        cinema.addView(galleryOriginalHolder,playerParams);')
once('        TextView detailHeading=styleLabel(mainHeading,20,false,true);',
     '        TextView detailHeading=styleLabel(mainHeading,22,false,true);')
once('            if(!episodeLabel.isEmpty()){\n                TextView episodeInfo=styleLabel(episodeLabel,13,true,false);',
     '''            episodeLabel=episodeLabel.replaceFirst("(?iu)\\\\s*(?:смотреть|смотрите)\\\\s+онлайн.*$","").trim();
            if(!episodeLabel.isEmpty()){
                TextView episodeInfo=styleLabel(episodeLabel,13,true,false);''')
once('            facts.setPadding(0, dp(12), 0, dp(8));','            facts.setPadding(0,dp(4),0,dp(2));')
section("        LinearLayout details=new LinearLayout(this);\n        details.setOrientation(LinearLayout.VERTICAL);","        LinearLayout.LayoutParams detailsParams=narrow?",'''        LinearLayout details=new LinearLayout(this);
        details.setOrientation(LinearLayout.VERTICAL);
        details.setPadding(0,0,0,0);
        details.setBackground(null);
        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(-1,Math.round(detailsWidth*9f/16f));
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        details.addView(posterFrame,artworkFit);
        info.setPadding(0,0,0,0);
        if(descriptionScroll.getParent()==info)info.removeView(descriptionScroll);
        detailHeading.setSingleLine(false);
        LinearLayout.LayoutParams infoParams=new LinearLayout.LayoutParams(-1,-2);
        infoParams.topMargin=dp(10);infoParams.bottomMargin=dp(8);
        details.addView(info,infoParams);
        LinearLayout descriptionBlock=new LinearLayout(this);
        descriptionBlock.setOrientation(LinearLayout.VERTICAL);
        descriptionBlock.setPadding(dp(12),dp(8),dp(12),dp(8));
        descriptionBlock.setBackground(shape((panel&0xffffff)|0x22000000,controlRadius()));
        TextView synopsisHeading=styleLabel("Описание",15,false,true);
        if(descriptionScroll.getVisibility()==View.VISIBLE){
            descriptionBlock.addView(synopsisHeading,new LinearLayout.LayoutParams(-1,-2));
            LinearLayout.LayoutParams synopsisParams=new LinearLayout.LayoutParams(-1,dp(140));
            synopsisParams.topMargin=dp(4);
            descriptionBlock.addView(descriptionScroll,synopsisParams);
            details.addView(descriptionBlock,new LinearLayout.LayoutParams(-1,-2));
        }
        details.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitDetailArtwork(poster,posterFrame));
''')
section("        Runnable fitSynopsis=()->{\n            if(descriptionScroll.getVisibility()!=View.VISIBLE||posterFrame.getHeight()<=0)return;","        final FrameLayout currentPlayerHolder=galleryOriginalHolder;",'''        Runnable fitSynopsis=()->{
            if(descriptionScroll.getVisibility()!=View.VISIBLE||posterFrame.getHeight()<=0)return;
            int viewport=nativeFilmDetailLayer.getHeight();
            if(viewport<=0)return;
            int fixed=page.getPaddingTop()+page.getPaddingBottom()+sourceScroll.getHeight()+sourceParams.bottomMargin
                +posterFrame.getHeight()+info.getHeight()+infoParams.topMargin+infoParams.bottomMargin
                +descriptionBlock.getPaddingTop()+descriptionBlock.getPaddingBottom()+synopsisHeading.getHeight()+dp(4);
            int height=Math.max(dp(88),viewport-fixed-dp(6));
            if(narrow)height=Math.min(height,dp(240));
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)descriptionScroll.getLayoutParams();
            if(lp.height!=height){lp.height=height;descriptionScroll.setLayoutParams(lp);}
        };
        page.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        sourceScroll.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        info.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        posterFrame.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        page.post(()->{fitDetailArtwork(poster,posterFrame);fitSynopsis.run();});
''')
once('        galleryDetailPanel=details;galleryDetailPoster=poster;galleryDetailScroll=scroll;',
     '        galleryDetailPanel=descriptionBlock;galleryDetailPoster=poster;galleryDetailScroll=scroll;')
once('        Bitmap existingArt=selectedCover!=null?selectedCover:posterMemory.get(posterUrl);',
     '        Bitmap existingArt=detailWide!=null?detailWide:selectedCover!=null?selectedCover:posterMemory.get(posterUrl);')
once('        if(detailWide==null&&(selectedCover==null||selectedCover.getHeight()>=selectedCover.getWidth()))\n            requestDetailWide(scroll,poster,detailPath,title,meta);',
     '        if(detailWide==null)\n            requestDetailWide(scroll,poster,detailPath,title,meta);')
p.write_text(s,encoding="utf-8")
