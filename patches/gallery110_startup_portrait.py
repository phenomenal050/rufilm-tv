from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery110 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

once('''        if (state != null) web.restoreState(state); else web.loadUrl(BASE + "/");''',
'''        if (state != null && web.restoreState(state)!=null) return;
        navigate(galleryStartupIndex());''')
once('''    private void showAppMenu() {
        String[] items={"Стиль интерфейса","Фильтры","Синхронизация звука","Проверить обновления",
                "Обновить списки рекламы","Диагностика","Производительность и кэш"};''',
'''    private int galleryStartupIndex(){
        String selected=prefs.getString("gallery_startup_section","/");
        for(int i=0;i<5;i++)if(paths[i].equals(selected))return i;
        return 0;
    }
    private void galleryChooseStartup(){
        String[] sections=java.util.Arrays.copyOf(labels,5);
        galleryDialog().setTitle("Стартовая страница")
            .setSingleChoiceItems(sections,galleryStartupIndex(),(d,i)->{
                prefs.edit().putString("gallery_startup_section",paths[i]).apply();
                d.dismiss();
                Toast.makeText(this,"При запуске: "+labels[i],Toast.LENGTH_SHORT).show();
            }).setNegativeButton("Отмена",null).show();
    }
    private void showAppMenu() {
        String[] items={"Стиль интерфейса","Фильтры","Синхронизация звука","Проверить обновления",
                "Обновить списки рекламы","Диагностика","Производительность и кэш",
                "Стартовая страница · "+labels[galleryStartupIndex()]};''')
once('''                case 6:galleryCacheDialog();break;''',
'''                case 6:galleryCacheDialog();break;
                case 7:galleryChooseStartup();break;''')

# Never store synthetic art as a successful wide URL. Cache the ordinary
# negative wide result with its existing TTL; resolve the portrait separately.
# A later visit can therefore discover and prefer real landscape artwork.
once('''    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){''',
'''    private CoverResult galleryPortraitWide110(MazeQuery q,int scene,CoverResult miss){
        if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return miss;
        CoverResult portrait=resolveCover(q,true,scene);
        Bitmap original=portrait.bitmap;
        if(original==null||original.isRecycled()||original.getWidth()>=original.getHeight()||!mazeCurrent(scene))return miss;
        String cacheKey=portrait.link.isEmpty()?"":"wide110|"+portrait.link;
        Bitmap wide=cacheKey.isEmpty()?null:posterMemory.get(cacheKey);
        if(wide==null){
            // A tiny filtered centre crop expanded to 16:9 provides soft
            // colour-matched sides; the central portrait remains sharp.
            final int w=960,h=540;
            Bitmap tiny=Bitmap.createBitmap(24,14,Bitmap.Config.ARGB_8888);
            android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG|android.graphics.Paint.FILTER_BITMAP_FLAG);
            float scale=Math.max(24f/original.getWidth(),14f/original.getHeight());
            float tw=original.getWidth()*scale,th=original.getHeight()*scale;
            new android.graphics.Canvas(tiny).drawBitmap(original,null,
                new android.graphics.RectF((24-tw)/2,(14-th)/2,(24+tw)/2,(14+th)/2),paint);
            wide=Bitmap.createBitmap(w,h,Bitmap.Config.RGB_565);
            android.graphics.Canvas canvas=new android.graphics.Canvas(wide);
            canvas.drawBitmap(tiny,null,new android.graphics.RectF(0,0,w,h),paint);
            canvas.drawColor(0x66000000);
            float fit=Math.min((float)w/original.getWidth(),(float)h/original.getHeight());
            float pw=original.getWidth()*fit,ph=original.getHeight()*fit;
            canvas.drawBitmap(original,null,new android.graphics.RectF((w-pw)/2,(h-ph)/2,(w+pw)/2,(h+ph)/2),paint);
            tiny.recycle();
            if(!cacheKey.isEmpty())posterMemory.put(cacheKey,wide);
        }
        if(!mazeCurrent(scene))return miss;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART110_PORTRAIT_WIDE name="+q.name+" source="+portrait.source);
        return new CoverResult(wide,portrait.source);
    }
    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){''')
once('''        if(previous!=null)return previous;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_SEARCH''',
'''        if(previous!=null)return !tall&&previous.bitmap==null?galleryPortraitWide110(q,scene,previous):previous;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART107_SEARCH''')
once('''        return gallerySaveResolved(resolvedKey,new CoverResult(null,failed?COVER_ERROR:COVER_NONE),scene);
    }
    private void mazeCover''',
'''        CoverResult miss=gallerySaveResolved(resolvedKey,new CoverResult(null,failed?COVER_ERROR:COVER_NONE),scene);
        return tall?miss:galleryPortraitWide110(q,scene,miss);
    }
    private void mazeCover''')
once('''Если ничего не подошло, остаётся обложка сайта.''',
'''Если широкий фон не найден, используется вертикальный постер целиком на мягком фоне. При следующей проверке настоящие широкие изображения имеют приоритет.''')
p.write_text(s,encoding="utf-8")
