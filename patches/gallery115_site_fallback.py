from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding='utf-8')
def once(a,b):
    global s
    assert s.count(a)==1, ('Gallery115 anchor',a[:150],s.count(a))
    s=s.replace(a,b,1)
# Keep the site's already-loading ImageView visible. Do not generate art from a
# vertical poster when the requested wide role is absent.
a=s.index('    private CoverResult galleryPortraitWide110(')
b=s.index('    private final Object[] artLocks111=',a)
s=s[:a]+'''    private CoverResult galleryPortraitWide110(MazeQuery q,int scene,CoverResult miss){
        return miss;
    }
'''+s[b:]
# Only reject extremely flat, almost entirely neutral, low-palette artwork.
# Real monochrome photos usually have many tones and no dominant flat fill.
once('    private Bitmap coverBitmap(String url,boolean tall,int source,int scene)throws Exception{','''    private static boolean galleryPlaceholder115(Bitmap bitmap){
        if(bitmap==null||bitmap.isRecycled())return false;
        int[] tones=new int[32];int neutral=0,peak=0,used=0;
        final int n=24,total=n*n;
        for(int y=0;y<n;y++)for(int x=0;x<n;x++){
            int pixel=bitmap.getPixel((int)((x+.5)*bitmap.getWidth()/n),(int)((y+.5)*bitmap.getHeight()/n));
            int r=Color.red(pixel),g=Color.green(pixel),b=Color.blue(pixel);
            if(Math.max(r,Math.max(g,b))-Math.min(r,Math.min(g,b))<=14)neutral++;
            int bin=((r+g+b)/3)/8;
            if(tones[bin]++==0)used++;
            peak=Math.max(peak,tones[bin]);
        }
        return neutral>=total*0.98&&peak>=total*0.72&&used<=12;
    }
    private Bitmap coverBitmap(String url,boolean tall,int source,int scene)throws Exception{''')
once('''        if(hit!=null)return (tall?hit.getWidth()<hit.getHeight():hit.getWidth()>hit.getHeight())?hit:null;''','''        if(hit!=null)return !galleryPlaceholder115(hit)&&(tall?hit.getWidth()<hit.getHeight():hit.getWidth()>hit.getHeight())?hit:null;''')
once('''        return decodeCover(url,bytes,tall,scene,cold,file,source==COVER_KU||source==COVER_PK||source==COVER_TMDB||source==COVER_MAZE);''','''        Bitmap image=decodeCover(url,bytes,tall,scene,cold,file,source==COVER_KU||source==COVER_PK||source==COVER_TMDB||source==COVER_MAZE);
        if(galleryPlaceholder115(image)){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART115_PLACEHOLDER source="+source+" tall="+tall);
            return null;
        }
        return image;''')
once('''                    if(result.bitmap==null)continue;
                    galleryCoverCompleted.put(layer,result.source);''','''                    if(result.bitmap==null||result.source!=COVER_PACK&&galleryPlaceholder115(result.bitmap)){
                        // External miss never replaces the original site artwork.
                        layer.setImageDrawable(null);
                        if(layer.getParent() instanceof FrameLayout){
                            View original=((FrameLayout)layer.getParent()).getChildAt(0);
                            if(original instanceof ImageView&&original!=layer){
                                ImageView site=(ImageView)original;
                                String siteUrl=gallerySiteTargets.get(site);
                                if(site.getDrawable()==null&&siteUrl!=null&&!siteUrl.isEmpty())
                                    galleryLoadPoster(site,siteUrl,nativeCatalogGeneration);
                            }
                        }
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART115_SITE_FALLBACK name="+query.name+" tall="+tall);
                        continue;
                    }
                    galleryCoverCompleted.put(layer,result.source);''')
once('Если широкий фон не найден, используется вертикальный постер целиком на мягком фоне. При следующей проверке настоящие широкие изображения имеют приоритет.','Если подходящая обложка не найдена, сохраняется исходное изображение сайта. Искусственные обложки не создаются.')
p.write_text(s,encoding='utf-8')
