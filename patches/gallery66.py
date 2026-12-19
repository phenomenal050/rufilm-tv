"""Final presentation-only pass. Runs after Gallery.65 generators."""
from pathlib import Path
import sys,re,shutil
path=Path(sys.argv[1])
src=path.read_text(encoding="utf-8")
def once(a,b):
    global src
    if src.count(a)!=1: raise ValueError(f"Gallery.66 anchor {src.count(a)}: {a[:100]}")
    src=src.replace(a,b,1)
def block(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i+1)
    src=src[:i]+new+src[j:]
# Replace hero-only photo with a shared full-window drawable. Keep all player hierarchies.
block('    private void showBackdrop(ImageView source){','    @Override protected void onDestroy(){',Path(__file__).with_name('gallery66.java.inc').read_text())
block('    private ImageView sceneImage(FrameLayout host){','    private void sceneShade(', '')
src=src.replace('chosenPoster,sceneFront,sceneBack','chosenPoster').replace('chosenPoster=sceneFront=sceneBack=null','chosenPoster=null')
src=src.replace('        sceneBack=sceneImage(hero);sceneFront=sceneImage(hero);\n','')
src=src.replace('||sceneFront==null','')
once('        verticalTargets.clear();sceneCovers.clear();previewPath="";','''        verticalTargets.clear();sceneCovers.clear();sceneWides.clear();wideRequests.clear();previewPath="";wideWanted="";
        if(nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown())setCinemaBackdrop(null,false,false);''')
once('            chosenPoster=null;\n            if(!galleryDynamic)return;', '''            chosenPoster=null;wideWanted="";
            if(!galleryDynamic)return;''')
once('                chosenPoster=image;previewPath=coverPath(url);\n                showBackdrop(image);','''                chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;
                showBackdrop(image);
                if(vertical)requestPreviewWide(title,url,meta);''')
once('        Bitmap prior=sceneCover(path);','''        if(bitmap.getWidth()>bitmap.getHeight()){
            sceneWides.put(path,new java.lang.ref.WeakReference<>(bitmap));
            if(path.equals(previewPath)&&chosenPoster!=null)showBackdrop(chosenPoster);
        }
        Bitmap prior=sceneCover(path);''')
once('        if(prior!=null&&prior.getHeight()>prior.getWidth()&&bitmap.getHeight()<=bitmap.getWidth())return;','''        if(prior!=null&&prior.getHeight()>prior.getWidth()&&bitmap.getHeight()<=bitmap.getWidth()){
            if(galleryDetailPoster!=null&&path.equals(galleryDetailPoster.getTag())&&galleryDetailScroll!=null){
                detailWide=bitmap;detailBackdrop(galleryDetailScroll,bitmap);
            }
            return;
        }''')
once('        if(galleryStyle==4)mazeCover(art,poster,title,target,meta,false);','''        if(galleryStyle==4){
            mazeCover(art,poster,title,target,meta,false);
            card.setOnFocusChangeListener((v,focused)->{
                v.setScaleX(focused?1.06f:1f);v.setScaleY(focused?1.06f:1f);
                v.setElevation(focused?dp(10):0);
                if(focused)previewClassic(poster,target);
            });
        }''')
# Every enclosing surface is transparent. Theme 3 retains its light palette and local hero contrast.
for a in ('galleryContent.setBackground(galleryBackground())','rootLayout.setBackground(galleryBackground())','nativeCatalogLayer.setBackground(galleryBackground())','nativeFilmDetailLayer.setBackground(galleryBackground())','root.setBackground(galleryBackground())','shell.setBackground(galleryBackground())','styleMenu.setBackgroundColor(paper)','side.setBackgroundColor(bg)','((ScrollView)classicRail).getChildAt(0).setBackgroundColor(bg)','sidebarPagination.setBackgroundColor(galleryStyle==4?Color.TRANSPARENT:bg)','showcase.setBackgroundColor(paper)','showcase.setBackgroundColor(journal?0xffeeede8:0xff0a0d12)'):
    if 'setBackgroundColor' in a:
        b=a[:a.index('setBackgroundColor')]+ 'setBackgroundColor(Color.TRANSPARENT)'
    else:
        b=a[:a.index('setBackground')]+ 'setBackgroundColor(Color.TRANSPARENT)'
    if a not in src:raise ValueError(a)
    src=src.replace(a,b)
# No separate opaque hero panels. Keep light journal legible with a local translucent gradient.
once('if(journal){hero.setBackground(shape(0xff181e24,16));hero.setClipToOutline(true);}', 'if(journal){hero.setBackground(shape(0x8c181e24,16));hero.setClipToOutline(true);}')
once('if(duet){hero.setBackground(shape(0xff361f2c,16));hero.setClipToOutline(true);}', 'if(duet){hero.setBackground(shape(0x38361f2c,16));hero.setClipToOutline(true);}')
# Lighten duplicate legacy hero gradients now that the root has a contrast wash.
src=src.replace('0xf9080a0e','0x8a080a0e').replace('0xf9080d14','0x78080d14').replace('0xaa080d14','0x40080d14')
src=src.replace('0xfb160b12','0x83160b12').replace('0xfb19152a,0xc019152a,0xe319152a','0x6019152a,0x3019152a,0x4519152a').replace('0xef081621,0x70081621,0x08081621','0x50081621,0x20081621,0x00081621')
once('        refreshDetailStyle();\n        stylePageStrip();','''        setCinemaBackdrop(cinemaBitmap,cinemaDetail,true);
        refreshDetailStyle();
        stylePageStrip();''')
once('GradientDrawable off=shape(current?accent:panel,0);','GradientDrawable off=shape(current?accent:((panel&0xffffff)|0x44000000),0);')
# Compact, translucent details panel; title and facts beside the poster, synopsis full width.
src=src.replace('galleryDetailPanel.setBackground(shape(panel,controlRadius()))','galleryDetailPanel.setBackground(shape((panel&0xffffff)|0x22000000,controlRadius()))')
once('details.setBackground(shape(panel,controlRadius()));','details.setBackground(shape((panel&0xffffff)|0x22000000,controlRadius()));')
block('        int artworkWidth=Math.max(dp(80),detailsWidth-dp(24));','        LinearLayout.LayoutParams detailsParams=', '''        LinearLayout overview=new LinearLayout(this);
        overview.setOrientation(LinearLayout.HORIZONTAL);
        overview.setGravity(Gravity.CENTER_VERTICAL);
        int artworkWidth=Math.max(dp(48),Math.round((detailsWidth-dp(24))*.38f));
        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(artworkWidth,Math.round(artworkWidth*9f/16f));
        artworkFit.gravity=Gravity.CENTER_VERTICAL;
        artworkFit.rightMargin=dp(10);
        poster.setScaleType(ImageView.ScaleType.FIT_CENTER);
        overview.addView(posterFrame,artworkFit);
        info.setPadding(0,0,0,0);
        if(descriptionScroll.getParent()==info)info.removeView(descriptionScroll);
        overview.addView(info,new LinearLayout.LayoutParams(0,-2,1));
        details.addView(overview,new LinearLayout.LayoutParams(-1,-2));
        if(descriptionScroll.getVisibility()==View.VISIBLE){
            LinearLayout.LayoutParams synopsisParams=new LinearLayout.LayoutParams(-1,dp(140));
            synopsisParams.topMargin=dp(10);
            details.addView(descriptionScroll,synopsisParams);
        }
        overview.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitDetailArtwork(poster,posterFrame));
''')
once('int available=panelView.getWidth()-panelView.getPaddingLeft()-panelView.getPaddingRight();','int available=Math.max(1,Math.round((panelView.getWidth()-panelView.getPaddingLeft()-panelView.getPaddingRight())*.38f));')
# Preserve portrait proportions and a stable centered row.
once('lp.gravity=Gravity.CENTER_HORIZONTAL;frame.setLayoutParams(lp);','lp.gravity=Gravity.CENTER_VERTICAL;frame.setLayoutParams(lp);')
once('int fixed=page.getPaddingTop()+page.getPaddingBottom()+details.getPaddingTop()+details.getPaddingBottom()+posterFrame.getHeight()+dp(8)+info.getPaddingTop()+info.getPaddingBottom();','int fixed=page.getPaddingTop()+page.getPaddingBottom()+details.getPaddingTop()+details.getPaddingBottom()+Math.max(posterFrame.getHeight(),info.getHeight())+dp(10);')
block('            for(int i=0;i<info.getChildCount();i++){','            int height=Math.max(dp(72),viewport-fixed-dp(6));','')
# When returning from a detail, a stale callback cannot overwrite the current selection.
once('        Bitmap selectedCover=sceneCover(detailPath);','''        detailWide=sceneWide(detailPath);
        if(!detailPath.equals(previewPath))setCinemaBackdrop(detailWide,true,false);
        Bitmap selectedCover=sceneCover(detailPath);''')
once('        if(selectedCover==null||selectedCover.getHeight()>=selectedCover.getWidth())','        if(detailWide==null&&(selectedCover==null||selectedCover.getHeight()>=selectedCover.getWidth()))')
once('                detailWide=result.bitmap;\n                detailBackdrop(scroll,detailWide);','''                detailWide=result.bitmap;
                sceneWides.put(path,new java.lang.ref.WeakReference<>(detailWide));
                detailBackdrop(scroll,detailWide);''')
once('        detailBackdrop(scroll,detailWide!=null?detailWide:image);','''        Bitmap wideArt=detailWide!=null?detailWide:sceneWide(String.valueOf(poster.getTag()));
        detailBackdrop(scroll,wideArt!=null?wideArt:image);''')
once('            requestDetailWide(scroll,poster,detailPath,title,meta);','''            requestDetailWide(scroll,poster,detailPath,title,meta);
        if(selectedCover==null||selectedCover.getWidth()>=selectedCover.getHeight())
            requestDetailPortrait(scroll,poster,detailPath,title,meta);''')
# Do not replace the portrait displayed beside the text with a landscape when both are available.
# Normalise data once before layout selection so every style shares identical metadata.
once('                galleryData=items;','''                for(int i=0;i<items.length();i++){
                    org.json.JSONObject item=items.optJSONObject(i);
                    if(item!=null)item.put("meta",formatGalleryMeta(item.optString("meta")));
                }
                galleryData=items;''')
once('String meta = data.optString("meta", "");','String meta = formatGalleryMeta(data.optString("meta", ""));')
once('String description = data.optString("description", "");','String description = formatGalleryMeta(data.optString("description", ""));')
# Onest in native text factories, typography, typography measurement, menus and dialogs.
src=src.replace('Typeface.create(bold?"sans-serif-medium":"sans-serif",Typeface.NORMAL)','onest(bold?600:400)')
src=src.replace('Typeface.create("sans-serif-medium",Typeface.NORMAL)','onest(600)')
src=src.replace('Typeface.create("sans-serif",Typeface.NORMAL)','onest(400)')
src=re.sub(r'Typeface\.create\([^;\n]*?,Typeface\.BOLD\)', 'onest(700)',src)
src=src.replace('android.graphics.Typeface.DEFAULT_BOLD','onest(700)')
src=src.replace('android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.NORMAL)','onest(700)')
src=src.replace('android.graphics.Typeface.create("sans-serif-condensed",android.graphics.Typeface.NORMAL)','onest(500)')
once('metrics.setTypeface(onest(700));','metrics.setTypeface(onest(500));')
once('tab.setTypeface(onest(700));','tab.setTypeface(onest(500));')
once('clock.setTextColor(ink);clock.setTypeface(onest(700));','clock.setTextColor(ink);clock.setTypeface(onest(500));')
once('TextView t=(TextView)view;\n            if(!(t instanceof','TextView t=(TextView)view;\n            t.setTypeface(onest(t instanceof Button?600:400));\n            if(!(t instanceof')
# Make existing classic menu and external update buttons use the same installed family.
once('        galleryFlat.put(b,activeTab);','        galleryFlat.put(b,activeTab);b.setTypeface(onest(500));')

once('void styleUpdateButton(Button b){b.setBackground','void styleUpdateButton(Button b){b.setTypeface(onest(600));b.setBackground')
once('info.addView(styleLabel(title,20,false,true), new LinearLayout.LayoutParams(-1, -2));','''TextView detailHeading=styleLabel(title,20,false,true);
        detailHeading.setTypeface(onest(700));
        info.addView(detailHeading,new LinearLayout.LayoutParams(-1,-2));''')
# Avoid drawing an old photo after a normal webpage becomes visible.
once('                    view.setVisibility(View.VISIBLE);\n                }\n            }\n            @Override public void onReceivedError','                    setCinemaBackdrop(null,false,false);\n                    view.setVisibility(View.VISIBLE);\n                }\n            }\n            @Override public void onReceivedError')
path.write_text(src,encoding='utf-8')
shutil.copytree(Path(__file__).with_name('fonts'),Path('rufilm-tv-2.9/app/src/main/assets/fonts'),dirs_exist_ok=True)
