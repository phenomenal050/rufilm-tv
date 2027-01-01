"""Gallery170: user-initiated reserve image search, exact-path local artwork import.
No automated scraping of consumer search pages or paid API calls."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery170 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

methods=r'''
    private static final int GALLERY170_PICK_ART=17041;
    private String gallery170PickUrl;
    private boolean gallery170PickTall;
    private String gallery170Path(String url){
        if(url==null||url.isEmpty())return "";
        try{
            Uri uri=Uri.parse(url);
            String host=uri.getHost();
            if(host!=null&&!host.equalsIgnoreCase("rufilmtv.tv")&&!host.equalsIgnoreCase("www.rufilmtv.tv"))return "";
            String path=uri.getPath();
            return path!=null&&path.matches("(?i)^/(films|serials|cartoon)/[^/]+\\.html$")?path:"";
        }catch(Exception invalid){return "";}
    }
    private java.io.File gallery170File(String url,boolean tall){
        String path=gallery170Path(url);
        if(path.isEmpty())return null;
        String id=java.util.UUID.nameUUIDFromBytes(path.getBytes(java.nio.charset.StandardCharsets.UTF_8)).toString();
        return new java.io.File(new java.io.File(getFilesDir(),"gallery-user-art170"),id+(tall?"-poster.jpg":"-landscape.jpg"));
    }
    private boolean gallery170HasManual(String url){
        if(manual165Id(url)!=null)return true;
        java.io.File a=gallery170File(url,true),b=gallery170File(url,false);
        return a!=null&&(a.isFile()||b.isFile());
    }
    private Bitmap gallery170LocalBitmap(String url,boolean tall){
        java.io.File file=gallery170File(url,tall);
        if(file==null||!file.isFile())return null;
        String key="local170://"+file.getName()+"|"+file.lastModified()+"|"+file.length();
        Bitmap old=posterMemory.get(key);
        if(old!=null&&!old.isRecycled())return old;
        try{
            Bitmap bitmap=BitmapFactory.decodeFile(file.getAbsolutePath());
            if(bitmap==null)return null;
            posterMemory.put(key,bitmap);
            return bitmap;
        }catch(Exception invalid){return null;}
    }
    private void gallery170Catalog(){
        org.json.JSONArray data=galleryData;
        java.util.ArrayList<org.json.JSONObject> rows=new java.util.ArrayList<>();
        java.util.ArrayList<String> titles=new java.util.ArrayList<>();
        java.util.HashSet<String> seen=new java.util.HashSet<>();
        if(data!=null)for(int i=0;i<data.length();i++){
            org.json.JSONObject row=data.optJSONObject(i);
            if(row==null)continue;
            String path=gallery170Path(row.optString("url"));
            if(path.isEmpty()||!seen.add(path))continue;
            MazeQuery q=new MazeQuery(row.optString("title"),row.optString("url"),row.optString("meta"));
            if(q.name.isEmpty())continue;
            rows.add(row);
            String year=q.kuYear.isEmpty()?q.year:q.kuYear;
            titles.add(row.optString("title")+(year.isEmpty()?"":" · "+year));
        }
        if(rows.isEmpty()){
            Toast.makeText(this,"Откройте каталог фильмов, сериалов или мультфильмов",Toast.LENGTH_LONG).show();return;
        }
        galleryDialog().setTitle("Резервный поиск · выберите карточку")
            .setItems(titles.toArray(new String[0]),(d,i)->gallery170Role(rows.get(i)))
            .setNegativeButton("Назад",(d,w)->gallery169CoverDiagnostics()).show();
    }
    private void gallery170Role(org.json.JSONObject row){
        galleryDialog().setTitle(row.optString("title"))
            .setItems(new String[]{"Вертикальный постер 2:3","Горизонтальная обложка 16:9"},
                (d,i)->gallery170Sources(row,i==0))
            .setNegativeButton("Назад",(d,w)->gallery170Catalog()).show();
    }
    private String gallery170Query(org.json.JSONObject row,boolean tall){
        MazeQuery q=new MazeQuery(row.optString("title"),row.optString("url"),row.optString("meta"));
        String year=q.kuYear.isEmpty()?q.year:q.kuYear;
        String type="series".equals(q.kind)?"сериал":"cartoon".equals(q.kind)?"мультфильм":"фильм";
        // A season year is not necessarily the premiere. Do not impose
        // it on an external search for a serial unless it is a known film year.
        return "\""+q.name.replace("\"","")+"\" "+type+("movie".equals(q.kind)&&!year.isEmpty()?" "+year:"")+
            (tall?" постер":" горизонтальный постер 16:9");
    }
    private void gallery170Sources(org.json.JSONObject row,boolean tall){
        String query=gallery170Query(row,tall);
        galleryDialog().setTitle(tall?"Резервный поиск · 2:3":"Резервный поиск · 16:9")
            .setItems(new String[]{"Кино-Театр.Ру · открыть поиск",
                "Яндекс Картинки · открыть поиск","Google Картинки · открыть поиск",
                "Выбрать свой файл изображения","Скопировать поисковый запрос"},(d,i)->{
                if(i==3){gallery170ChooseFile(row.optString("url"),tall);return;}
                if(i==4){gallery170Copy(query);gallery170Sources(row,tall);return;}
                gallery170Copy(query);
                String address=i==0?"https://www.kino-teatr.ru/?s":
                    i==1?"https://yandex.ru/images/search?text="+Uri.encode(query):
                    "https://www.google.com/search?tbm=isch&q="+Uri.encode(query);
                try{
                    startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(address)));
                    if(i==0)Toast.makeText(this,"Запрос скопирован. Вставьте его в поиск Кино-Театр.Ру.",Toast.LENGTH_LONG).show();
                }catch(android.content.ActivityNotFoundException noBrowser){
                    Toast.makeText(this,"Браузер не установлен. Запрос скопирован.",Toast.LENGTH_LONG).show();
                }
            }).setNeutralButton("О поиске",(d,w)->galleryDialog().setTitle("Резервные сайты")
                .setMessage("Поиск открывается по вашему запросу в браузере. Автоматический сбор изображений с этих сайтов не включён. "+
                    "Сохраните подходящее изображение, которое разрешено использовать, затем выберите его в приложении. "+
                    "Постер привязывается только к выбранной странице и выбранному формату.")
                .setPositiveButton("Назад",(x,k)->gallery170Sources(row,tall)).show())
            .setNegativeButton("Назад",(d,w)->gallery170Role(row)).show();
    }
    private void gallery170Copy(String text){
        android.content.ClipboardManager clipboard=(android.content.ClipboardManager)getSystemService(CLIPBOARD_SERVICE);
        if(clipboard!=null)clipboard.setPrimaryClip(android.content.ClipData.newPlainText("RuFilmTV",text));
        Toast.makeText(this,"Запрос скопирован",Toast.LENGTH_SHORT).show();
    }
    private void gallery170ChooseFile(String url,boolean tall){
        if(gallery170Path(url).isEmpty())return;
        if(manual165Id(url)!=null){
            Toast.makeText(this,"Для этой страницы уже есть встроенный ручной постер",Toast.LENGTH_LONG).show();return;
        }
        galleryDialog().setTitle("Выбрать свой постер")
            .setMessage("Выберите файл "+(tall?"2:3":"16:9")+", который разрешено использовать. "+
                "Он будет сохранён только на этом устройстве и заменит автоматический результат для выбранной страницы.")
            .setPositiveButton("Выбрать файл",(d,w)->{
                gallery170PickUrl=url;gallery170PickTall=tall;
                try{
                    Intent intent=new Intent(Intent.ACTION_OPEN_DOCUMENT);
                    intent.addCategory(Intent.CATEGORY_OPENABLE);intent.setType("image/*");
                    startActivityForResult(intent,GALLERY170_PICK_ART);
                }catch(android.content.ActivityNotFoundException unavailable){
                    gallery170PickUrl=null;
                    Toast.makeText(this,"На устройстве нет системного выбора файлов",Toast.LENGTH_LONG).show();
                }
            }).setNegativeButton("Отмена",null).show();
    }
    private void gallery170Result(int resultCode,Intent data){
        final String url=gallery170PickUrl;
        final boolean tall=gallery170PickTall;
        gallery170PickUrl=null;
        if(resultCode!=RESULT_OK||data==null||data.getData()==null||url==null)return;
        final Uri selected=data.getData();
        final java.io.File target=gallery170File(url,tall);
        if(target==null)return;
        catalogImagePool.execute(()->{
            String failure=null;
            java.io.File tmp=null;
            Bitmap bitmap=null;
            try{
                byte[] bytes;
                try(java.io.InputStream in=getContentResolver().openInputStream(selected);
                    java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){
                    if(in==null)throw new java.io.IOException("Файл недоступен");
                    byte[] buffer=new byte[16384];int n,total=0;
                    while((n=in.read(buffer))!=-1){
                        total+=n;
                        if(total>16*1024*1024)throw new java.io.IOException("Файл больше 16 МБ");
                        out.write(buffer,0,n);
                    }
                    bytes=out.toByteArray();
                }
                BitmapFactory.Options opts=new BitmapFactory.Options();opts.inJustDecodeBounds=true;
                BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                int w=opts.outWidth,h=opts.outHeight;
                float ratio=w/(float)Math.max(1,h);
                if(w<240||h<180||w>12000||h>12000||
                    (tall?(h<360||ratio<.55f||ratio>.80f):(w<480||ratio<1.5f||ratio>2.05f)))
                    throw new java.io.IOException("Размер или формат изображения не подходит");
                opts.inSampleSize=1;
                while(Math.max(w,h)/opts.inSampleSize>2048)opts.inSampleSize*=2;
                opts.inJustDecodeBounds=false;
                bitmap=BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                if(bitmap==null)throw new java.io.IOException("Не удалось прочитать изображение");
                java.io.File dir=target.getParentFile();
                if(!dir.isDirectory()&&!dir.mkdirs())throw new java.io.IOException("Нет доступа к хранилищу");
                tmp=java.io.File.createTempFile("import",".tmp",dir);
                try(java.io.FileOutputStream out=new java.io.FileOutputStream(tmp)){
                    if(!bitmap.compress(Bitmap.CompressFormat.JPEG,94,out))throw new java.io.IOException("Ошибка сохранения");
                    out.getFD().sync();
                }
                if(!tmp.renameTo(target))throw new java.io.IOException("Ошибка замены изображения");
                android.util.Log.i("RuFilmTV-DIAG","GALLERY170_LOCAL_SAVED path="+gallery170Path(url)+" tall="+tall);
            }catch(Exception ex){failure=ex.getMessage()==null?"Ошибка импорта":ex.getMessage();}
            finally{if(tmp!=null)tmp.delete();if(bitmap!=null)bitmap.recycle();}
            final String error=failure;
            runOnUiThread(()->{
                if(isFinishing()||isDestroyed())return;
                Toast.makeText(this,error==null?"Постер сохранён. Обновите текущую страницу постеров.":error,Toast.LENGTH_LONG).show();
                if(error==null&&!galleryCatalogHidden&&nativeCatalogLayer!=null&&nativeCatalogLayer.isShown()){
                    // Only selected artwork is refreshed. The rest of the
                    // catalogue and all previously saved images stay intact.
                    String path=gallery170Path(url);
                    for(java.util.Map.Entry<ImageView,Gallery167ArtTarget> entry:
                        new java.util.ArrayList<>(gallery167Targets.entrySet())){
                        ImageView layer=entry.getKey();Gallery167ArtTarget art=entry.getValue();
                        if(layer!=null&&art!=null&&layer.isAttachedToWindow()&&art.tall==tall&&path.equals(gallery170Path(art.url))){
                            galleryCoverCompleted.remove(layer);gallery167MissAt.remove(layer);
                            requestCover(layer,mazeScene,art.title,art.url,art.meta,art.tall);
                        }
                    }
                }
            });
        });
    }
'''
once('    private void gallery169CoverDiagnostics(){',methods+'\n    private void gallery169CoverDiagnostics(){')
once('''                "Карточки без постеров · "+missingPosters.size(),"Как подбираются обложки"},(d,i)->
                gallery169CoverAction(i==2?13:i))''',
'''                "Карточки без постеров · "+missingPosters.size(),"Резервный поиск и свой постер","Как подбираются обложки"},(d,i)->{
                if(i==2)gallery170Catalog();else gallery169CoverAction(i==3?13:i);
            })''')
# Built-in images remain first; user-imported files are next. The existing
# resolver, bulk preload, detail landscape and fast-cache all call this method.
once('''    private Bitmap manual165Bitmap(String url,boolean tall){
        String id=manual165Id(url);
        if(id==null)return null;''',
'''    private Bitmap manual165Bitmap(String url,boolean tall){
        String id=manual165Id(url);
        if(id==null)return gallery170LocalBitmap(url,tall);''')
a=s.index('    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){')
b=s.index('ImageView layer=',a)
s=s[:a]+s[a:b].replace('manual165Id(url)==null','!gallery170HasManual(url)')+s[b:]
# Give imported paths a separate in-memory ticket so an older in-flight
# automatic search cannot swallow the new request for this exact page.
once('''        if(manual!=null)return "manual165|"+manual+"|"+tall;''',
'''        if(manual!=null)return "manual165|"+manual+"|"+tall;
        java.io.File local170=gallery170File(q.manual165Url,tall);
        if(local170!=null&&local170.isFile())return "manual170|"+local170.getName()+"|"+local170.lastModified();''')
# Restore activity result handling without replacing any existing receiver.
m=re.search(r'(?:protected|public)\s+void\s+onActivityResult\s*\(\s*int\s+(\w+)\s*,\s*int\s+(\w+)\s*,\s*(?:android\.content\.)?Intent\s+(\w+)\s*\)\s*\{',s)
if m:
    request,result,data=m.groups()
    s=s[:m.end()]+f'\n        if({request}==GALLERY170_PICK_ART){{gallery170Result({result},{data});return;}}\n'+s[m.end():]
else:
    assert 'void onActivityResult(' not in s,"Unrecognized existing Activity result handler"
    once('    private void gallery170Result(int resultCode,Intent data){',
'''    @Override protected void onActivityResult(int requestCode,int resultCode,Intent data){
        super.onActivityResult(requestCode,resultCode,data);
        if(requestCode==GALLERY170_PICK_ART)gallery170Result(resultCode,data);
    }
    private void gallery170Result(int resultCode,Intent data){''')
p.write_text(s,encoding="utf-8")
print("Gallery170: three user-initiated search sources and persistent exact-page local artwork; no paid API")
