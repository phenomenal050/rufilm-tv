"""Gallery175: portable manual artwork archive, safe merge, more visible festive hat."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery175 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
a=s.index('    private void showAppMenu() {')
b=s.index('\n    private ',a+10)
part=s[a:b]
assert part.count('java.util.Arrays.copyOf(items,items.length+1)')==1
part=part.replace('java.util.Arrays.copyOf(items,items.length+1)','java.util.Arrays.copyOf(items,items.length+2)')
part=part.replace('menu174[items.length]="Резервный поиск и свой постер";','menu174[items.length]="Резервный поиск и свой постер";\n        menu174[items.length+1]="Перенос ручных постеров";')
assert part.count('if(which==menu174.length-1){gallery170Catalog();return;}')==1
part=part.replace('if(which==menu174.length-1){gallery170Catalog();return;}','if(which==menu174.length-2){gallery170Catalog();return;}\n            if(which==menu174.length-1){gallery175Menu();return;}')
s=s[:a]+part+s[b:]
methods=r'''
    private static final int GALLERY175_EXPORT=17541,GALLERY175_IMPORT=17542;
    private static final String GALLERY175_ARCHIVE="RuFilmTV-Manual-Artwork.zip";
    private static final long GALLERY175_LIMIT=256L*1024*1024;
    private static final int GALLERY175_FILE_LIMIT=16*1024*1024,GALLERY175_COUNT_LIMIT=2000;
    private boolean gallery175Busy;
    private java.io.File gallery175TransferFile(){
        java.io.File dir=getExternalFilesDir(null);
        return dir==null?null:new java.io.File(dir,GALLERY175_ARCHIVE);
    }
    private java.io.File gallery175Dir(String scope){
        return new java.io.File(getFilesDir(),"page".equals(scope)?"gallery-user-art170":"gallery-user-art174-series");
    }
    private boolean gallery175ImageName(String name){
        return name!=null&&name.matches("[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}-(poster|landscape)\\.jpg");
    }
    private void gallery175Menu(){
        if(gallery175Busy){Toast.makeText(this,"Перенос уже выполняется",Toast.LENGTH_SHORT).show();return;}
        galleryDialog().setTitle("Перенос ручных постеров").setItems(new String[]{
            "Экспорт ZIP · выбрать куда сохранить",
            "Импорт ZIP · выбрать архив",
            "Экспорт для ADB",
            "Импорт из папки ADB",
            "Путь к архиву и инструкция"
        },(d,i)->{
            if(i==0||i==1){
                try{
                    Intent intent=new Intent(i==0?Intent.ACTION_CREATE_DOCUMENT:Intent.ACTION_OPEN_DOCUMENT);
                    intent.addCategory(Intent.CATEGORY_OPENABLE);
                    intent.setType(i==0?"application/zip":"*/*");
                    if(i==0)intent.putExtra(Intent.EXTRA_TITLE,GALLERY175_ARCHIVE);
                    startActivityForResult(intent,i==0?GALLERY175_EXPORT:GALLERY175_IMPORT);
                }catch(Exception unavailable){
                    Toast.makeText(this,"Нет выбора файлов. Используйте перенос для ADB.",Toast.LENGTH_LONG).show();
                    gallery175Menu();
                }
            }else if(i==2)gallery175Run(true,null,false);
            else if(i==3)gallery175Confirm(null);
            else gallery175Help();
        }).setNegativeButton("Назад",(d,w)->showAppMenu()).show();
    }
    private void gallery175Help(){
        java.io.File f=gallery175TransferFile();
        String path=f==null?"Недоступна внешняя папка приложения":f.getAbsolutePath();
        galleryDialog().setTitle("Перенос через ADB").setMessage(
            "1. На исходном устройстве: Экспорт для ADB.\n"+
            "2. Скопируйте архив на ПК: adb pull \""+path+"\"\n"+
            "3. Подключите второе устройство: adb push RuFilmTV-Manual-Artwork.zip \""+path+"\"\n"+
            "4. На втором устройстве: Импорт из папки ADB.\n\n"+
            "В архиве только ручные изображения обоих форматов. Нет ключей API, аккаунтов и автоматического кеша.")
            .setPositiveButton("Назад",(d,w)->gallery175Menu()).show();
    }
    private void gallery175Confirm(Uri uri){
        galleryDialog().setTitle("Импорт ручных постеров")
            .setMessage("Добавить отсутствующие изображения или также заменить уже сохранённые постеры совпадающих страниц и сериалов? Остальные данные останутся без изменений.")
            .setPositiveButton("Добавить",(d,w)->gallery175Run(false,uri,false))
            .setNeutralButton("Заменить совпадения",(d,w)->gallery175Run(false,uri,true))
            .setNegativeButton("Отмена",null).show();
    }
    private void gallery175Result(int request,int result,Intent data){
        if(result!=RESULT_OK||data==null||data.getData()==null)return;
        if(request==GALLERY175_EXPORT)gallery175Run(true,data.getData(),false);
        else gallery175Confirm(data.getData());
    }
    private void gallery175Run(boolean export,Uri uri,boolean replace){
        if(gallery175Busy)return;
        final java.io.File transfer=gallery175TransferFile();
        if(uri==null&&transfer==null){Toast.makeText(this,"Папка для ADB недоступна",Toast.LENGTH_LONG).show();return;}
        gallery175Busy=true;
        Toast.makeText(this,export?"Экспорт ручных постеров…":"Проверка и импорт архива…",Toast.LENGTH_SHORT).show();
        gallery171Pool.execute(()->{
            String message;
            boolean ok=false;
            java.io.File temp=null;
            try{
                if(export){
                    // Write a complete ZIP first, then copy to SAF or
                    // atomically replace the existing ADB export.
                    temp=java.io.File.createTempFile("art175-",".zip",getCacheDir());
                    int count=gallery175Write(temp);
                    if(uri!=null){
                        try(java.io.InputStream in=new java.io.FileInputStream(temp);
                            java.io.OutputStream out=getContentResolver().openOutputStream(uri,"wt")){
                            if(out==null)throw new java.io.IOException("Не удалось открыть файл");
                            gallery175Copy(in,out,GALLERY175_LIMIT+2L*1024*1024);
                        }
                    }else{
                        java.io.File staging=java.io.File.createTempFile("export175-",".tmp",transfer.getParentFile());
                        try{
                            try(java.io.InputStream in=new java.io.FileInputStream(temp);
                                java.io.FileOutputStream out=new java.io.FileOutputStream(staging)){
                                gallery175Copy(in,out,GALLERY175_LIMIT+2L*1024*1024);out.getFD().sync();
                            }
                            if(!staging.renameTo(transfer))throw new java.io.IOException("Не удалось сохранить архив");
                        }finally{staging.delete();}
                    }
                    message="Экспортировано изображений: "+count+(uri==null?"\n"+transfer.getAbsolutePath():"");
                }else{
                    try(java.io.InputStream in=uri==null?new java.io.FileInputStream(transfer):getContentResolver().openInputStream(uri)){
                        if(in==null)throw new java.io.IOException("Архив недоступен");
                        int[] counts=gallery175Read(in,replace);
                        message="Импортировано: "+counts[0]+" · пропущено совпадений: "+counts[1];
                    }
                }
                ok=true;
            }catch(Exception ex){
                message="Ошибка переноса: "+(ex.getMessage()==null?ex.getClass().getSimpleName():ex.getMessage());
            }finally{if(temp!=null)temp.delete();}
            final String report=message;final boolean success=ok;
            runOnUiThread(()->{
                gallery175Busy=false;
                if(isDestroyed()||isFinishing())return;
                if(success&&!export)gallery175RefreshAll();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY175_TRANSFER export="+export+" success="+success);
                galleryDialog().setTitle(success?"Перенос завершён":"Перенос не завершён")
                    .setMessage(report).setPositiveButton("OK",null).show();
            });
        });
    }
    private long gallery175Copy(java.io.InputStream in,java.io.OutputStream out,long limit)throws java.io.IOException{
        byte[] buffer=new byte[16384];long total=0;int n;
        while((n=in.read(buffer))!=-1){
            if(Thread.currentThread().isInterrupted())throw new java.io.InterruptedIOException();
            total+=n;if(total>limit)throw new java.io.IOException("Превышен допустимый размер архива или картинки");
            out.write(buffer,0,n);
        }
        return total;
    }
    private int gallery175Write(java.io.File archive)throws Exception{
        int count=0;long total=0;
        try(java.util.zip.ZipOutputStream zip=new java.util.zip.ZipOutputStream(new java.io.BufferedOutputStream(new java.io.FileOutputStream(archive)))){
            zip.putNextEntry(new java.util.zip.ZipEntry("format.txt"));
            zip.write("RuFilmTV-Manual-Artwork-1\n".getBytes(java.nio.charset.StandardCharsets.UTF_8));
            zip.closeEntry();
            for(String scope:new String[]{"page","series"}){
                java.io.File[] files=gallery175Dir(scope).listFiles();if(files==null)continue;
                java.util.Arrays.sort(files,(x,y)->x.getName().compareTo(y.getName()));
                for(java.io.File f:files){
                    if(!f.isFile()||!gallery175ImageName(f.getName()))continue;
                    if(++count>GALLERY175_COUNT_LIMIT||f.length()>GALLERY175_FILE_LIMIT||total+f.length()>GALLERY175_LIMIT)
                        throw new java.io.IOException("Архив превышает лимит 256 МБ / 2000 изображений");
                    zip.putNextEntry(new java.util.zip.ZipEntry(scope+"/"+f.getName()));
                    try(java.io.InputStream in=new java.io.FileInputStream(f)){total+=gallery175Copy(in,zip,GALLERY175_FILE_LIMIT);}
                    zip.closeEntry();
                }
            }
            if(count==0)throw new java.io.IOException("Нет сохранённых ручных постеров");
        }
        return count;
    }
    private int[] gallery175Read(java.io.InputStream raw,boolean replace)throws Exception{
        // Validate the entire archive before changing any existing artwork.
        // Entry names are restricted to the two existing UUID namespaces.
        java.io.File staging=new java.io.File(getCacheDir(),"art175-"+java.util.UUID.randomUUID());
        if(!staging.mkdirs())throw new java.io.IOException("Нет временного хранилища");
        java.util.LinkedHashMap<String,java.io.File> entries=new java.util.LinkedHashMap<>();
        java.util.HashSet<String> seen=new java.util.HashSet<>();
        long total=0;boolean format=false;int imported=0,skipped=0;
        try{
            try(java.util.zip.ZipInputStream zip=new java.util.zip.ZipInputStream(new java.io.BufferedInputStream(raw))){
                java.util.zip.ZipEntry item;
                while((item=zip.getNextEntry())!=null){
                    String name=item.getName();
                    if(!seen.add(name)||item.isDirectory()||seen.size()>GALLERY175_COUNT_LIMIT+1)
                        throw new java.io.IOException("Некорректная структура ZIP");
                    if("format.txt".equals(name)){
                        java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream();
                        gallery175Copy(zip,out,128);
                        format="RuFilmTV-Manual-Artwork-1\n".equals(new String(out.toByteArray(),java.nio.charset.StandardCharsets.UTF_8));
                        if(!format)throw new java.io.IOException("Неизвестный формат архива");
                    }else{
                        String[] parts=name.split("/",-1);
                        if(parts.length!=2||!("page".equals(parts[0])||"series".equals(parts[0]))||!gallery175ImageName(parts[1]))
                            throw new java.io.IOException("Недопустимое имя файла в архиве");
                        java.io.File file=new java.io.File(staging,entries.size()+".jpg");
                        try(java.io.FileOutputStream out=new java.io.FileOutputStream(file)){
                            total+=gallery175Copy(zip,out,Math.min(GALLERY175_FILE_LIMIT,GALLERY175_LIMIT-total));
                        }
                        BitmapFactory.Options bounds=new BitmapFactory.Options();bounds.inJustDecodeBounds=true;
                        BitmapFactory.decodeFile(file.getAbsolutePath(),bounds);
                        boolean tall=parts[1].endsWith("-poster.jpg");
                        gallery171Validate(bounds.outWidth,bounds.outHeight,tall);
                        if(!"image/jpeg".equals(bounds.outMimeType))throw new java.io.IOException("Ожидалось JPEG-изображение");
                        bounds.inSampleSize=1;
                        while(Math.max(bounds.outWidth,bounds.outHeight)/bounds.inSampleSize>2048)bounds.inSampleSize*=2;
                        bounds.inJustDecodeBounds=false;
                        Bitmap checked=BitmapFactory.decodeFile(file.getAbsolutePath(),bounds);
                        if(checked==null)throw new java.io.IOException("Повреждённое изображение");
                        checked.recycle();entries.put(name,file);
                    }
                    zip.closeEntry();
                }
            }
            if(!format||entries.isEmpty())throw new java.io.IOException("В архиве нет ручных постеров RuFilmTV");
            for(java.util.Map.Entry<String,java.io.File> entry:entries.entrySet()){
                String[] parts=entry.getKey().split("/",-1);
                java.io.File dir=gallery175Dir(parts[0]);
                if(!dir.isDirectory()&&!dir.mkdirs())throw new java.io.IOException("Хранилище недоступно");
                java.io.File target=new java.io.File(dir,parts[1]);
                if(target.isFile()&&!replace){skipped++;continue;}
                java.io.File tmp=java.io.File.createTempFile("import175-",".tmp",dir);
                try{
                    try(java.io.InputStream in=new java.io.FileInputStream(entry.getValue());java.io.FileOutputStream out=new java.io.FileOutputStream(tmp)){
                        gallery175Copy(in,out,GALLERY175_FILE_LIMIT);out.getFD().sync();
                    }
                    if(!tmp.renameTo(target))throw new java.io.IOException("Не удалось записать изображение; ранее импортированные сохранены");
                    imported++;
                }finally{tmp.delete();}
            }
            return new int[]{imported,skipped};
        }finally{
            java.io.File[] files=staging.listFiles();if(files!=null)for(java.io.File f:files)f.delete();
            staging.delete();
        }
    }
    private void gallery175RefreshAll(){
        java.util.HashSet<String> seen=new java.util.HashSet<>();
        for(Gallery167ArtTarget art:new java.util.ArrayList<>(gallery173Originals.values())){
            if(art==null)continue;
            String key=gallery170Path(art.url)+"|"+art.tall;
            if(seen.add(key)&&gallery170LocalBitmap(art.url,art.tall)!=null)
                gallery174Refresh(art.url,art.tall,false,false);
        }
    }
'''
once('    private void gallery169CoverDiagnostics(){',methods+'\n    private void gallery169CoverDiagnostics(){')
m=re.search(r'(?:protected|public)\s+void\s+onActivityResult\s*\(\s*int\s+(\w+)\s*,\s*int\s+(\w+)\s*,\s*(?:android\.content\.)?Intent\s+(\w+)\s*\)\s*\{',s)
assert m,"Gallery175 result handler"
request,result,data=m.groups()
s=s[:m.end()]+f'\n        if({request}==GALLERY175_EXPORT||{request}==GALLERY175_IMPORT){{gallery175Result({request},{result},{data});return;}}\n'+s[m.end():]
# Make the existing festive hat visibly rock and bounce, without animating
# any other logo modes or changing the user's selected effect.
once('            c.rotate(-13f+3f*wave159(t),x,y);',
'''            float swing175=(float)Math.sin(2.0*Math.PI*t);
            c.translate(0,-size*.045f*(1f+(float)Math.cos(4.0*Math.PI*t)));
            c.rotate(-13f+12f*swing175,x,y);''')
once('final long duration=mode==2?3300L:mode==3?3100L:seasonal?5500L:2600L;',
     'final long duration=mode==5?2400L:mode==2?3300L:mode==3?3100L:seasonal?5500L:2600L;')
once('postInvalidateDelayed(mode==5?80L:40L);','postInvalidateDelayed(mode==5?40L:40L);')
once('||!hasWindowFocus()){\n                super.dispatchDraw(c);return;',
     '||(mode!=5&&!hasWindowFocus())){\n                super.dispatchDraw(c);return;')
p.write_text(s,encoding="utf-8")
print("Gallery175: validated manual-artwork ZIP transfer, SAF/ADB, explicit merge and animated festive hat")
