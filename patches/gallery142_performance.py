"""Gallery 142: retain the visible catalog, resume missing posters in small batches."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery142 anchor",a[:100],s.count(a))
    s=s.replace(a,b,1)
once('    private View retainedCatalogFocus;', '''    private View retainedCatalogFocus;
    private CatalogSnapshot gallery142Pinned;
    private String gallery142PinnedKey="";
    private long gallery142BackAt;
    private int gallery142ScrollX,gallery142ScrollY;
    private void gallery142ClearPin(){
        gallery142Pinned=null;gallery142PinnedKey="";
    }
    private void gallery142ResumePosters(final int generation){
        if(nativeCatalogLayer==null)return;
        final java.util.ArrayList<ImageView> images=new java.util.ArrayList<>(gallerySiteTargets.keySet());
        final int[] index={0};
        final Runnable batch=new Runnable(){
            @Override public void run(){
                if(isDestroyed()||galleryCatalogHidden||generation!=nativeCatalogGeneration||
                    !nativeCatalogLayer.isShown())return;
                int end=Math.min(images.size(),index[0]+4);
                while(index[0]<end){
                    ImageView image=images.get(index[0]++);
                    if(image==null||image.getParent()==null||!image.isAttachedToWindow()||image.getDrawable()!=null)continue;
                    String link=gallerySiteTargets.get(image);
                    Object overlay=image.getTag();
                    if(link!=null&&(!(overlay instanceof ImageView)||((ImageView)overlay).getDrawable()==null))
                        galleryLoadPoster(image,link,generation);
                }
                if(index[0]<images.size())nativeCatalogLayer.postOnAnimation(this);
            }
        };
        nativeCatalogLayer.postDelayed(batch,80);
    }''')
once('        galleryCatalogHidden=true;\n        mazeScene++;wideRequests.clear();wideWanted="";','''        gallery142ClearPin();
        CatalogSnapshot current=catalogSnapshots.get(visibleCatalogKey);
        if(current!=null&&current.items==galleryData&&galleryLoadedStyle==galleryStyle){
            gallery142Pinned=current;gallery142PinnedKey=visibleCatalogKey;
            gallery142ScrollX=galleryCatalogScroll==null?0:galleryCatalogScroll.getScrollX();
            gallery142ScrollY=galleryCatalogScroll==null?0:galleryCatalogScroll.getScrollY();
        }
        galleryCatalogHidden=true;
        mazeScene++;wideRequests.clear();wideWanted="";''')
once('        retainedCatalogFocus=null;gallerySiteTargets.clear();galleryCoverCompleted.clear();','''        gallery142ClearPin();
        retainedCatalogFocus=null;gallerySiteTargets.clear();galleryCoverCompleted.clear();''')
once('''        if(forceCatalogRefresh){forceCatalogRefresh=false;return false;}
        Integer saved=galleryCatalogPages.get(url);
        int page=saved==null?1:saved;
        CatalogSnapshot hit=catalogSnapshots.get(catalogKey(url,galleryStyle,page));''','''        if(forceCatalogRefresh){forceCatalogRefresh=false;gallery142ClearPin();return false;}
        Integer saved=galleryCatalogPages.get(url);
        int page=saved==null?1:saved;
        String key=catalogKey(url,galleryStyle,page);
        CatalogSnapshot hit=catalogSnapshots.get(key);
        if(gallery142Pinned!=null&&key.equals(gallery142PinnedKey)&&
            gallery142Pinned.items==galleryData&&galleryLoadedStyle==galleryStyle&&
            android.os.SystemClock.elapsedRealtime()-gallery142Pinned.time<=24L*60*60*1000){
            hit=gallery142Pinned;catalogSnapshots.put(key,hit);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY142_PINNED_CATALOG");
        }
        gallery142ClearPin();''')
once('        boolean reused=galleryData==hit.items&&galleryLoadedStyle==galleryStyle&&','''        final long restoreStarted=android.os.SystemClock.elapsedRealtime();
        final long backStarted=gallery142BackAt;
        gallery142BackAt=0;
        boolean reused=galleryData==hit.items&&galleryLoadedStyle==galleryStyle&&''')
once('''            for(java.util.Map.Entry<ImageView,String> entry:new java.util.ArrayList<>(gallerySiteTargets.entrySet())){
                ImageView image=entry.getKey();
                if(image!=null&&image.getParent()!=null&&image.getDrawable()==null){
                    Object overlay=image.getTag();
                    if(!(overlay instanceof ImageView)||((ImageView)overlay).getDrawable()==null)
                        galleryLoadPoster(image,entry.getValue(),generation);
                }
            }
            for(ImageView image:new java.util.ArrayList<>(galleryCoverCompleted.keySet()))
                if(image!=null)image.invalidate();''','''            gallery142ResumePosters(generation);''')
once('            if(reused&&restoreFocus&&retainedCatalogFocus!=null&&retainedCatalogFocus.isShown()','''            if(reused&&restoreFocus&&galleryCatalogScroll!=null&&galleryCatalogScroll.isShown())
                galleryCatalogScroll.scrollTo(gallery142ScrollX,gallery142ScrollY);
            if(reused&&restoreFocus&&retainedCatalogFocus!=null&&retainedCatalogFocus.isShown()''')
once('        loading.setText("● "+titleFor(url)+" "+hit.items.length());','''        loading.setText("● "+titleFor(url)+" "+hit.items.length());
        nativeCatalogLayer.postOnAnimation(()->{
            if(generation!=nativeCatalogGeneration||!nativeCatalogLayer.isShown())return;
            long now=android.os.SystemClock.elapsedRealtime();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY142_CATALOG_RETURN reused="+reused+
                " restoreMs="+(now-restoreStarted)+" backMs="+(backStarted>0?now-backStarted:-1L));
        });''')
pattern=r'(@Override\s+public\s+void\s+onBackPressed\s*\(\s*\)\s*\{)'
assert len(re.findall(pattern,s))==1,"Gallery142 back anchor"
s=re.sub(pattern,lambda m:m.group(1)+'\n        if(nativeFilmDetailLayer!=null&&nativeFilmDetailLayer.isShown())gallery142BackAt=android.os.SystemClock.elapsedRealtime();',s,count=1)
p.write_text(s,encoding="utf-8")
print("Gallery142 catalog restore installed")
