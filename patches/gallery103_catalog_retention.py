from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery103 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,new):
    global s
    assert s.count(a)==1,("Gallery103 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+new+s[j:]

# Retain the existing catalogue hierarchy during a detail-page visit.
# The epoch invalidates queued cover tasks, not the already drawn cards.
once("    private int nativeCatalogGeneration = 0;","    private volatile int nativeCatalogGeneration = 0;")
once("    private View[] shelfCards=new View[0];",'''    private volatile boolean galleryCatalogHidden;
    private View retainedCatalogFocus;
    private final java.util.WeakHashMap<ImageView,String> gallerySiteTargets=new java.util.WeakHashMap<>();
    private final java.util.WeakHashMap<ImageView,Integer> galleryCoverCompleted=new java.util.WeakHashMap<>();
    private void gallerySuspendCatalog(){
        if(galleryCatalogHidden)return;
        if(nativeCatalogLayer!=null&&nativeCatalogLayer.isShown())retainedCatalogFocus=nativeCatalogLayer.findFocus();
        galleryCatalogHidden=true;
        mazeScene++;wideRequests.clear();wideWanted="";
        closeCoverCheck();cancelPreview();galleryPauseHero();
        if(showcase!=null)showcase.removeCallbacks(redrawShowcase);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY103_CATALOG_SUSPENDED");
    }
    private void galleryResumeCatalog(){
        if(!galleryCatalogHidden)return;
        mazeScene++;galleryCatalogHidden=false;wideRequests.clear();
    }
    private View[] shelfCards=new View[0];''')
once("        pageReturnCard=null;inlinePrev=inlineNext=null;",
     "        pageReturnCard=null;inlinePrev=inlineNext=null;\n        retainedCatalogFocus=null;gallerySiteTargets.clear();galleryCoverCompleted.clear();")
once("        galleryPages=hit.pages;currentGalleryPage=page;galleryLoadedStyle=galleryStyle;",'''        boolean reused=galleryData==hit.items&&galleryLoadedStyle==galleryStyle&&
            visibleCatalogKey.equals(catalogKey(url,galleryStyle,page))&&
            (showingNewLayout()?showcase.getChildCount()>0:nativeCatalogGrid.getChildCount()>0);
        galleryResumeCatalog();
        galleryPages=hit.pages;currentGalleryPage=page;galleryLoadedStyle=galleryStyle;''')
once("        displayGalleryPage();addNativeFilmPagination(hit.pages);stylePageStrip();",'''        if(!reused){
            displayGalleryPage();addNativeFilmPagination(hit.pages);stylePageStrip();
        }else{
            if(appTitleBar!=null)appTitleBar.setVisibility(galleryHome||showingNewLayout()?View.GONE:View.VISIBLE);
            for(java.util.Map.Entry<ImageView,String> entry:new java.util.ArrayList<>(gallerySiteTargets.entrySet())){
                ImageView image=entry.getKey();
                if(image!=null&&image.getParent()!=null&&image.getDrawable()==null){
                    Object overlay=image.getTag();
                    if(!(overlay instanceof ImageView)||((ImageView)overlay).getDrawable()==null)
                        galleryLoadPoster(image,entry.getValue(),generation);
                }
            }
            for(ImageView image:new java.util.ArrayList<>(galleryCoverCompleted.keySet()))
                if(image!=null)image.invalidate();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY103_CATALOG_VIEWS_REUSED");
        }''')
once("            if(!showingNewLayout()){\n                if(restoreFocus",'''            if(reused&&restoreFocus&&retainedCatalogFocus!=null&&retainedCatalogFocus.isShown()
                    &&retainedCatalogFocus.isAttachedToWindow()){
                retainedCatalogFocus.requestFocus();
                galleryScheduleHero();
            }else if(reused&&showingNewLayout()&&restoreFocus&&galleryPosition>=0&&galleryPosition<shelfCards.length){
                View card=shelfCards[galleryPosition];
                if(card!=null)card.requestFocus();
            }else if(!showingNewLayout()){
                if(restoreFocus''')
once("                galleryReleaseOriginal();\n                galleryClearHero();",'''                galleryReleaseOriginal();
                if(isNativeFilmsCatalogUrl(url)||isNativeFilmDetailUrl(url))galleryPauseHero();
                else galleryClearHero();''')
once("                if (isNativeFilmsCatalogUrl(url)) {\n                    if (nativeFilmDetailLayer",'''                if (isNativeFilmsCatalogUrl(url)) {
                    galleryResumeCatalog();
                    if (nativeFilmDetailLayer''')
once("                } else if (isNativeFilmDetailUrl(url)) {\n                    if (nativeCatalogLayer",'''                } else if (isNativeFilmDetailUrl(url)) {
                    gallerySuspendCatalog();
                    if (nativeCatalogLayer''')
once("            rememberCatalogFocus(target);",'''            rememberCatalogFocus(target);
            if(isNativeFilmDetailUrl(target))gallerySuspendCatalog();''')
once("            galleryClearHero();\n            if(nativeCatalogLayer!=null)nativeCatalogLayer.setVisibility(View.GONE);",
     "            galleryPauseHero();\n            if(nativeCatalogLayer!=null)nativeCatalogLayer.setVisibility(View.GONE);")

# A completed cover is never searched again merely because of a detail visit.
# Only unfinished requests are allowed to resume on a visible card.
once("        int scene=mazeScene;\n        if(!mazeShow(url)","        if(!mazeShow(url)")
once("            boolean requested;\n            @Override protected void onDraw","            int requestedScene=-1;\n            @Override protected void onDraw")
once("                if(requested||!mazeCurrent(scene)||!isShown()||getDrawable()!=null)return;\n                requested=true;\n                requestCover(this,scene,title,url,meta,tall);",'''                int scene=mazeScene;
                if(galleryCatalogHidden||requestedScene==scene||!mazeCurrent(scene)||!isShown()
                    ||getDrawable()!=null||galleryCoverCompleted.containsKey(this))return;
                requestedScene=scene;
                requestCover(this,scene,title,url,meta,tall);''')
once("                if(tall)recordCover(url,result.source);\n                if(result.bitmap==null)return;",'''                ImageView completed=ref.get();
                if(completed!=null)galleryCoverCompleted.put(completed,result.source);
                if(tall)recordCover(url,result.source);
                if(result.bitmap==null)return;''')
# Do not keep probing the artwork pack for a hidden catalogue.
once("        final java.util.ArrayList<MazeQuery> queries=new java.util.ArrayList<>();",
     "        final int scanGeneration=nativeCatalogGeneration;\n        final java.util.ArrayList<MazeQuery> queries=new java.util.ArrayList<>();")
once("            for(MazeQuery q:queries)try{",'''            for(MazeQuery q:queries)try{
                if(galleryCatalogHidden||scanGeneration!=nativeCatalogGeneration)break;''')
# Restore original priority, short-circuiting as soon as a provider succeeds.
# This eliminates simultaneous image decodes and unnecessary API searches.
section("        int[] order={COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};","        // Commons has no reliable series country metadata;",'''        for(int source:new int[]{COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK}){
            if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return new CoverResult(null,COVER_NONE);
            CoverResult result=galleryRemoteCover(q,tall,scene,source);
            if(!mazeCurrent(scene))return new CoverResult(null,COVER_NONE);
            if(result.bitmap!=null)return gallerySaveResolved(resolvedKey,result,scene);
            if(result.source==COVER_ERROR)failed=true;
        }
''')
# The detail page now uses landscape artwork, so don't issue a second,
# portrait-only search while its video is playing.
once("        if(selectedCover==null||selectedCover.getWidth()>=selectedCover.getHeight())\n            requestDetailPortrait(scroll,poster,detailPath,title,meta);",
     "        // Landscape detail does not need a separate portrait request.")
# Keep base thumbnails already attached to the retained catalogue. Obsolete
# queued site downloads are skipped; any missing visible art resumes on return.
once("    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){",
     "    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){\n        if(imageUrl!=null)gallerySiteTargets.put(poster,imageUrl);")
once('''            galleryPosterWaiters.put(requestKey,targets);
            catalogImagePool.execute(() -> {
                android.graphics.Bitmap bitmap = null;''','''            galleryPosterWaiters.put(requestKey,targets);
            catalogImagePool.execute(() -> {
                if(galleryCatalogHidden||generation!=nativeCatalogGeneration){
                    runOnUiThread(()->galleryPosterWaiters.remove(requestKey));
                    return;
                }
                android.graphics.Bitmap bitmap = null;''')
once("                    if(result==null || completedTargets==null || generation!=nativeCatalogGeneration)return;",
     "                    if(result==null || completedTargets==null)return;")
once("                        if(image!=null && image.getParent()!=null){\n                            image.setImageBitmap(result);",
     "                        if(image!=null && image.getParent()!=null&&imageUrl.equals(gallerySiteTargets.get(image))){\n                            image.setImageBitmap(result);")
p.write_text(s,encoding="utf-8")
