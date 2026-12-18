"""Install the four native catalogue layouts without touching playback or parsing."""
from pathlib import Path
import sys
src = Path(sys.argv[1])
s = src.read_text(encoding="utf-8")

def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Gallery layout anchor: "+a[:100])
    s=s.replace(a,b,1)

once('        gallerySyncPalette();\n        LinearLayout root=', '''        readGalleryOptions();
        gallerySyncPalette();
        LinearLayout root=''')
once('        catalogBody.addView(sidebarFixedGrid,new FrameLayout.LayoutParams(-1,-1));',
'''        catalogBody.addView(sidebarFixedGrid,new FrameLayout.LayoutParams(-1,-1));
        showcase = new FrameLayout(this);
        showcase.setVisibility(View.GONE);
        catalogBody.addView(showcase,new FrameLayout.LayoutParams(-1,-1));
        showcase.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(v.isShown() && (r-l!=or-ol || b-t!=ob-ot)) queueShowcase();
        });''')
once('        setContentView(shell);updateTabs();applyTheme(false);','''        setContentView(shell);updateTabs();applyTheme(false);
        shell.post(()->android.util.Log.i("RuFilmTV-DIAG","GALLERY_DISPLAY "+galleryResolution()));''')
once('"Оформление приложения", "Диагностика"};', '"Оформление приложения", "Диагностика", "Стиль интерфейса"};')
once('else if (which == 8) showLocalDiagnostics();','''else if (which == 8) showLocalDiagnostics();
            else if (which == 9) showGalleryOptions();''')
once('    private void showNativeCatalogLoading() {','''    private void showNativeCatalogLoading() {
        forgetShowcase();
        sidebarCatalogMode(true);''')
# Retain the original render path exactly as the fifth option.
a=s.index('                nativeCatalogGrid.removeAllViews();',s.index('org.json.JSONArray pages = payload.optJSONArray("pages");'))
b=s.index('                addNativeFilmPagination(pages);',a)
legacy=s[a:b].replace('                boolean home=galleryIsHome(requestedCatalogUrl);','').replace('items.getJSONObject(i);','items.optJSONObject(i); if(item==null)continue;')
legacy="\n".join(line[8:] for line in legacy.splitlines() if line.strip() and not any(x in line for x in (
    'sidebarPagination.removeAllViews()', 'nativeCatalogGrid.removeAllViews()', 'galleryClearHero();', 'int screenDp=')))
s=s[:a]+'''                if(sidebarPagination!=null)sidebarPagination.removeAllViews();
                galleryData=items;
                galleryDataGeneration=generation;
                galleryHome=galleryIsHome(requestedCatalogUrl);
                galleryPosition=0;
                displayGalleryPage();
'''+s[b:]
a=s.index('                if (galleryCatalogScroll != null) galleryCatalogScroll.scrollTo(0,0);',a)
b=s.index('            } catch (Exception e) {',a)
s=s[:a]+'''                if(!showingNewLayout())focusClassicPage();
'''+s[b:]
once('            final String requestKey=generation+":"+imageUrl;', '''            Bitmap hit=posterMemory.get(imageUrl);
            if(hit!=null){poster.setImageBitmap(hit);return;}
            final String requestKey=generation+":"+imageUrl;''')
once('                    for(java.lang.ref.WeakReference<ImageView> ref:completedTargets){','''                    posterMemory.put(imageUrl,result);
                    for(java.lang.ref.WeakReference<ImageView> ref:completedTargets){''')
once('if(image!=null && image.getParent()!=null)image.setImageBitmap(result);','''if(image!=null && image.getParent()!=null){
                            image.setImageBitmap(result);
                            if(image==chosenPoster) showBackdrop(image);
                        }''')
once('        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));','''        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));
        Bitmap existingArt=posterMemory.get(posterUrl);
        if(existingArt!=null){poster.setImageBitmap(existingArt);detailBackdrop(scroll,existingArt);}''')
once('        if (posterUrl.startsWith("https://") || posterUrl.startsWith("http://")) {','''        if (existingArt==null && (posterUrl.startsWith("https://") || posterUrl.startsWith("http://"))) {''')
once('                    if (poster.getParent() != null) poster.setImageBitmap(result);','''                    if(scroll.getParent()==nativeFilmDetailLayer && poster.getParent()!=null){
                        poster.setImageBitmap(result);
                        posterMemory.put(detailPosterUrl,result);
                        detailBackdrop(scroll,result);
                    }''')
once('    @Override protected void onPause(){\n        galleryPauseHero();',
     '    @Override protected void onPause(){\n        galleryPauseHero();\n        if(pendingPreview!=null)pendingPreview.run();')
once('        if (returningFromNativePlayer && customView != null) hideCustomView();','''        if(showcase!=null && showcase.isShown() && chosenPoster!=null) showBackdrop(chosenPoster);
        if (returningFromNativePlayer && customView != null) hideCustomView();''')
once('    private void buildUi(){',Path(__file__).with_name('gallery_layouts.java.inc').read_text(encoding='utf-8').replace('/* ORIGINAL_GRID */',legacy)+'\n    private void buildUi(){')
once('    private void buildUi(){',Path(__file__).with_name('gallery_navigation.java.inc').read_text(encoding='utf-8')+'\n    private void buildUi(){')
once('        rootLayout=shell;', '''        rootLayout=shell;
        installGalleryMenu(shell,root,header,rail,sidebarIcons,catalogFilterButton,search);''')
once('    private void updateTabs(){','''    private void updateTabs(){
        selectGalleryTab();''')
once('    private int sidebarWidth(){','''    private int sidebarWidth(){
        if(galleryStyle!=4){
            android.util.DisplayMetrics dm=getResources().getDisplayMetrics();
            return sideMenuStyle()?compactRailWidth(menuWidth>0?menuWidth:dm.widthPixels,
                menuHeight>0?menuHeight:dm.heightPixels):0;
        }''')
for part in ('gallery_collection.java.inc','gallery_tmdb.java.inc'):
    once('    private void buildUi(){',Path(__file__).with_name(part).read_text(encoding='utf-8')+'\n    private void buildUi(){')
tmdb_drawable=Path('rufilm-tv-2.9/app/src/main/res/drawable/rf_tmdb.xml')
tmdb_drawable.parent.mkdir(parents=True,exist_ok=True)
tmdb_drawable.write_bytes(Path(__file__).with_name('rf_tmdb.xml').read_bytes())
src.write_text(s,encoding='utf-8')
