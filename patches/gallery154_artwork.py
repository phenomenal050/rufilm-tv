from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
 global s
 assert s.count(a)==1,("Gallery154 anchor",a[:120],s.count(a))
 s=s.replace(a,b,1)
# Keep the established provider-order cache namespace and existing image files.
# Positive cached image bytes should not expire on a fixed timer.
for days in (30,90):
 s=s.replace("mazeRead(file,limit,"+str(days)+"L*86400000,scene)","mazeRead(file,limit,Long.MAX_VALUE,scene)")
# Both cache-only and full lookup share the exact same memo key.
a=s.index("    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){")
b=s.index("    private CoverResult resolveCoverOnce111",a)
part=s[a:b]
k=part.index("String key=")
line=part[k:part.index(";",k)+1]
expr=line[len("String key="):-1]
a=s.index("    private CoverResult galleryFastCover119(")
b=s.index("    private static final class ArtWaiter111",a)
part=s[a:b]
k=part.index("String memoKey=")
end=part.index(";",k)+1
part=part[:k]+"String memoKey="+expr.replace("q,tall","query,tall")+ ";"+part[end:]
s=s[:a]+part+s[b:]
# Read positive resolved images before going online; keep negative TTLs.
# Preserve all original matching restrictions and provider selection.
once('        if(saved!=null&&saved.bitmap!=null)return saved;\n        return null;\n    }\n    private static final class ArtWaiter111', '''        if(saved!=null&&saved.bitmap!=null)return saved;
        return null;
    }
    private static final class ArtWaiter111''')
# Monochrome backgrounds must not show a sharp enlarged portrait.
once('        if(mono150()&&image==null)return new android.graphics.drawable.ColorDrawable(Color.BLACK);','''        if(mono150()&&image==null)return new android.graphics.drawable.ColorDrawable(Color.BLACK);
        if(mono150()&&image!=null&&image.getWidth()<image.getHeight()*1.3f){
            Bitmap tiny=Bitmap.createBitmap(32,18,Bitmap.Config.RGB_565);
            android.graphics.Canvas canvas=new android.graphics.Canvas(tiny);
            android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.FILTER_BITMAP_FLAG);
            float scale=Math.max(32f/image.getWidth(),18f/image.getHeight());
            float iw=image.getWidth()*scale,ih=image.getHeight()*scale;
            canvas.drawBitmap(image,null,new android.graphics.RectF((32-iw)/2,(18-ih)/2,(32+iw)/2,(18+ih)/2),paint);
            canvas.drawColor(0x55000000);
            return cinemaSurface(tiny,detail);
        }''')
# Avoid retaining a completed miss for the entire scene after a rapid focus change.
# Search only the settled selection, using the disk cache before network work.
once('            CoverResult result=resolveCover(query,false,scene);\n            runOnUiThread(()->{','''            CoverResult cached154=galleryFastCover119(query,false,scene);
            final CoverResult result=cached154!=null?cached154:resolveCover(query,false,scene);
            runOnUiThread(()->{''')
# Do not clear the persistent artwork cache when rebuilding a catalog.
# Already resolved poster images are cached by normalized title and orientation.
p.write_text(s,encoding="utf-8")
