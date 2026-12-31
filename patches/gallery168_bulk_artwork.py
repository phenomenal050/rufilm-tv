"""Gallery168: cancellable, checkpointed bulk artwork preload for catalogue sections."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery168 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)

# Background worker has a separate cancellation epoch, not the UI scene.
once('    private boolean mazeCurrent(int scene){return scene==mazeScene&&!mazePool.isShutdown();}',
'''    private boolean mazeCurrent(int scene){
        if(scene==GALLERY168_BULK_SCENE){
            Gallery168Job job=gallery168WorkerJob.get();
            return job!=null&&job==gallery168Job&&job.running&&!job.cancelled&&!job.paused&&
                gallery168Foreground&&!galleryCatalogHidden&&!mazePool.isShutdown()&&!Thread.currentThread().isInterrupted();
        }
        return scene==mazeScene&&!mazePool.isShutdown();
    }''')
# Respect activity lifecycle without modifying any player internals.
s,n=re.subn(r'((?:protected|public)\s+void\s+onPause\s*\(\s*\)\s*\{)',r'\1\n        gallery168Foreground=false;',s)
assert n==1,("Gallery168 onPause",n)
s,n=re.subn(r'((?:protected|public)\s+void\s+onResume\s*\(\s*\)\s*\{)',r'\1\n        gallery168Foreground=true;',s)
assert n<=1,("Gallery168 onResume",n)
if n==0:
    once('    private void gallery167RefreshPage(){',
         '    @Override protected void onResume(){super.onResume();gallery168Foreground=true;}\n    private void gallery167RefreshPage(){')
once('        gallery167PrefetchPool.shutdownNow();',
'''        Gallery168Job bulk168=gallery168Job;
        if(bulk168!=null)bulk168.cancelled=true;
        gallery168Pool.shutdownNow();
        gallery167PrefetchPool.shutdownNow();''')

# Never sort or traverse twice unless eviction is actually required.
# Count cap accommodates metadata for bulk scans, byte limit still wins.
a=s.index('    private void trimArtCache(boolean clear){')
b=s.index('    private void galleryCacheDialog(){',a)
s=s[:a]+'''    private static final int GALLERY168_CACHE_FILES=16384;
    private void trimArtCache(boolean clear){
        synchronized(galleryCacheLock){
            java.io.File[] files=new java.io.File(getCacheDir(),"tvmaze-v1").listFiles();
            if(files==null)return;
            long size=0;int count=0;
            for(java.io.File f:files)if(f.isFile()&&!f.getName().endsWith(".tmp")){size+=f.length();count++;}
            long limit=clear?0:artCacheLimit();
            if(!clear&&size<=limit&&count<=GALLERY168_CACHE_FILES)return;
            java.util.Arrays.sort(files,(x,y)->Long.compare(x.lastModified(),y.lastModified()));
            for(java.io.File f:files){
                if(!clear&&size<=limit&&count<=GALLERY168_CACHE_FILES)break;
                if(!f.isFile()||f.getName().endsWith(".tmp"))continue;
                long bytes=f.length();if(f.delete()){size-=bytes;count--;}
            }
        }
    }
'''+s[b:]
once('if(++gallery167CacheWrites>=8||now-gallery167LastTrim>=4000L){',
     'if(++gallery167CacheWrites>=32||now-gallery167LastTrim>=15000L){')
# Keep successful Lampac identity/role URLs beyond negative-cache TTL.
# Other providers and existing resolved mapping keys stay untouched.
once('''        java.io.File file=mazeFile("lampac149|"+q.strictArtCacheId());
        byte[] saved=mazeRead(file,128*1024,ART_MISSING111,scene);
        if(saved!=null)return new org.json.JSONObject(new String(saved,"UTF-8"));''',
'''        java.io.File file=mazeFile("lampac149|"+q.strictArtCacheId());
        byte[] saved=mazeRead(file,128*1024,Long.MAX_VALUE,scene);
        if(saved!=null){
            try{
                org.json.JSONObject cached=new org.json.JSONObject(new String(saved,"UTF-8"));
                if((!cached.optString("identity").isEmpty()&&cached.optJSONObject("images")!=null)||
                    !artExpired111(file.lastModified()))return cached;
            }catch(Exception ignored){}
        }''')
# Use explicit release-year hints only. Do not confuse a broadcast date
# or a series' season date with the release year, and keep cache IDs intact.
once('            String hint=year;',
'''            String hint=year;
            if(hint.isEmpty()&&"movie".equals(kind))hint=gallery168MovieYear(url,meta);''')
methods=r'''
    private static String gallery168MovieYear(String url,String meta){
        String info=meta==null?"":meta;
        java.util.regex.Matcher explicit=java.util.regex.Pattern.compile(
            "(?iu)(?:год(?:\\s+(?:выпуска|производства))?\\s*[:–-]?\\s*)((?:19|20)\\d{2})(?!\\d)").matcher(info);
        if(explicit.find())return explicit.group(1);
        try{
            String path=Uri.parse(url).getPath();
            if(path==null||!path.startsWith("/films/"))return "";
            // Only a year adjacent to the site's explicit film marker.
            java.util.regex.Matcher a=java.util.regex.Pattern.compile(
                "-film-((?:19|20)\\d{2})-smotret-onlajn\\.html$",java.util.regex.Pattern.CASE_INSENSITIVE).matcher(path);
            if(a.find()&&!path.substring(0,a.start()).matches(".*-\\d{1,2}-\\d{1,2}-\\d{4}$"))return a.group(1);
            java.util.regex.Matcher b=java.util.regex.Pattern.compile(
                "-((?:19|20)\\d{2})-film-smotret-onlajn\\.html$",java.util.regex.Pattern.CASE_INSENSITIVE).matcher(path);
            if(b.find()&&!path.substring(0,b.start()).matches(".*-\\d{1,2}-\\d{1,2}$"))return b.group(1);
        }catch(Exception ignored){}
        return "";
    }

    private static final int GALLERY168_BULK_SCENE=-168;
    private static final String GALLERY168_CHECKPOINT="gallery_bulk168_checkpoint";
    private static final String[] GALLERY168_PATHS={"/films/","/serials/","/cartoon/"};
    private static final String[] GALLERY168_NAMES={"Фильмы","Сериалы","Мультфильмы"};
    private final java.util.concurrent.ExecutorService gallery168Pool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private final ThreadLocal<Gallery168Job> gallery168WorkerJob=new ThreadLocal<>();
    private volatile boolean gallery168Foreground=true;
    private volatile Gallery168Job gallery168Job;
    private static final class Gallery168Job{
        final int mask,limit;
        volatile int section=0,page=1,donePages=0,found=0,missing=0,errors=0,index=0,total=0;
        volatile boolean running=true,cancelled=false,paused=false;
        volatile String status="Подготовка",title="";
        Gallery168Job(int m,int l){mask=m;limit=l;}
    }
    private void gallery168Checkpoint(Gallery168Job j){
        try{
            org.json.JSONObject o=new org.json.JSONObject().put("mask",j.mask).put("limit",j.limit)
                .put("section",j.section).put("page",j.page).put("done",j.donePages)
                .put("found",j.found).put("missing",j.missing).put("errors",j.errors);
            prefs.edit().putString(GALLERY168_CHECKPOINT,o.toString()).apply();
        }catch(Exception ignored){}
    }
    private Gallery168Job gallery168Restore(){
        try{
            org.json.JSONObject o=new org.json.JSONObject(prefs.getString(GALLERY168_CHECKPOINT,""));
            int mask=o.optInt("mask")&7,limit=o.optInt("limit",20);
            if(mask==0||limit<1||limit>100)return null;
            Gallery168Job j=new Gallery168Job(mask,limit);
            j.section=Math.max(0,Math.min(3,o.optInt("section")));
            j.page=Math.max(1,o.optInt("page",1));j.donePages=o.optInt("done");
            j.found=o.optInt("found");j.missing=o.optInt("missing");j.errors=o.optInt("errors");
            return j.section<3?j:null;
        }catch(Exception ignored){return null;}
    }
    private void gallery168Menu(){
        Gallery168Job active=gallery168Job;
        if(active!=null&&active.running){gallery168Progress(active);return;}
        Gallery168Job saved=gallery168Restore();
        if(saved!=null){
            galleryDialog().setTitle("Предварительная загрузка постеров")
                .setItems(new String[]{"Продолжить сохранённую загрузку","Новая загрузка"},(d,i)->{
                    if(i==0)gallery168Start(saved);
                    else gallery168SelectSections();
                }).setNegativeButton("Назад",null).show();
        }else gallery168SelectSections();
    }
    private void gallery168SelectSections(){
        int mask=prefs.getInt("gallery_bulk168_mask",7);
        boolean[] checked={(mask&1)!=0,(mask&2)!=0,(mask&4)!=0};
        galleryDialog().setTitle("Какие разделы загрузить?")
            .setMultiChoiceItems(GALLERY168_NAMES,checked,(d,i,on)->checked[i]=on)
            .setPositiveButton("Далее",(d,w)->{
                int chosen=0;
                for(int i=0;i<checked.length;i++)if(checked[i])chosen|=1<<i;
                if(chosen==0){Toast.makeText(this,"Выберите хотя бы один раздел",Toast.LENGTH_SHORT).show();return;}
                gallery168SelectPages(chosen);
            }).setNegativeButton("Назад",null).show();
    }
    private void gallery168SelectPages(int mask){
        final int[] values={5,10,20,50,100};
        int current=prefs.getInt("gallery_bulk168_pages",20),selected=2;
        for(int i=0;i<values.length;i++)if(values[i]==current)selected=i;
        final int[] pick={selected};
        galleryDialog().setTitle("Страниц в каждом выбранном разделе")
            .setSingleChoiceItems(new String[]{"5 страниц","10 страниц","20 страниц","50 страниц","100 страниц"},selected,(d,i)->pick[0]=i)
            .setPositiveButton("Начать загрузку",(d,w)->{
                int count=values[pick[0]];
                prefs.edit().putInt("gallery_bulk168_mask",mask).putInt("gallery_bulk168_pages",count).apply();
                Gallery168Job j=new Gallery168Job(mask,count);
                gallery168Checkpoint(j);
                gallery168Start(j);
            }).setNegativeButton("Назад",null).show();
    }
    private void gallery168Start(Gallery168Job j){
        if(gallery168Job!=null&&gallery168Job.running){gallery168Progress(gallery168Job);return;}
        gallery168Job=j;gallery168Checkpoint(j);
        gallery168Pool.execute(()->gallery168Run(j));
        gallery168Progress(j);
    }
    private String gallery168Summary(Gallery168Job j){
        int planned=Integer.bitCount(j.mask)*j.limit;
        String section=j.section<3?GALLERY168_NAMES[j.section]:"Все разделы";
        return j.status+"\n\n"+section+" · страница "+Math.min(j.page,j.limit)+" из "+j.limit+
            "\nПройдено страниц: "+j.donePages+" / "+planned+
            "\nКарточка: "+j.index+" / "+j.total+
            "\nНайдено форматов: "+j.found+
            "\nНе найдено: "+j.missing+"    Ошибок: "+j.errors+
            "\n\n"+(j.title.isEmpty()?"":j.title+"\n")+
            "2:3 и 16:9 · кэш до "+prefs.getInt("gallery_cache_mb",256)+" МБ"+
            "\nУже найденные изображения используются из кэша.";
    }
    private void gallery168Progress(Gallery168Job j){
        AlertDialog d=galleryDialog().setTitle("Предварительная загрузка постеров")
            .setMessage(gallery168Summary(j)).setPositiveButton(j.paused?"Продолжить":"Пауза",null)
            .setNeutralButton("Остановить",null).setNegativeButton("Свернуть",null).show();
        d.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            if(!j.running){d.dismiss();return;}
            j.paused=!j.paused;
            if(!j.paused)j.status="Продолжение загрузки";
            d.getButton(AlertDialog.BUTTON_POSITIVE).setText(j.paused?"Продолжить":"Пауза");
            d.setMessage(gallery168Summary(j));
        });
        d.getButton(AlertDialog.BUTTON_NEUTRAL).setOnClickListener(v->{
            j.cancelled=true;j.paused=false;j.status="Остановка · прогресс сохранён до последней полной страницы";
            d.dismiss();
        });
        gallery168ProgressTick(d,j);
    }
    private void gallery168ProgressTick(AlertDialog dialog,Gallery168Job j){
        if(isDestroyed()||!dialog.isShowing())return;
        dialog.setMessage(gallery168Summary(j));
        dialog.getButton(AlertDialog.BUTTON_POSITIVE).setText(!j.running?"Закрыть":j.paused?"Продолжить":"Пауза");
        dialog.getButton(AlertDialog.BUTTON_NEUTRAL).setEnabled(j.running);
        if(j.running)galleryClock.postDelayed(()->gallery168ProgressTick(dialog,j),700);
    }
    private boolean gallery168Wait(Gallery168Job j)throws InterruptedException{
        while(!j.cancelled&&j==gallery168Job&&!Thread.currentThread().isInterrupted()){
            if(j.paused){if(j.status.startsWith("Поиск")||j.status.startsWith("Загрузка"))j.status="Пауза";Thread.sleep(500);continue;}
            if(!gallery168Foreground||galleryCatalogHidden){j.status="Пауза во время просмотра";Thread.sleep(600);continue;}
            java.util.concurrent.ThreadPoolExecutor fg=(java.util.concurrent.ThreadPoolExecutor)mazePool;
            if(!fg.getQueue().isEmpty()||fg.getActiveCount()>1){j.status="Ожидание загрузки открытой страницы";Thread.sleep(500);continue;}
            return true;
        }
        return false;
    }
    private boolean gallery168HasCacheRoom(){
        java.io.File[] files=new java.io.File(getCacheDir(),"tvmaze-v1").listFiles();
        if(files==null)return true;
        long bytes=0;int count=0;
        for(java.io.File f:files)if(f.isFile()&&!f.getName().endsWith(".tmp")){bytes+=f.length();count++;}
        long limit=artCacheLimit();
        return bytes<limit-Math.min(24L*1024*1024,limit/10)&&count<GALLERY168_CACHE_FILES-128;
    }
    private boolean gallery168SameHost(String url){
        try{
            Uri u=Uri.parse(url),base=Uri.parse(BASE);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&u.getHost().equalsIgnoreCase(base.getHost());
        }catch(Exception ignored){return false;}
    }
    private String gallery168Href(org.jsoup.nodes.Element link){
        String href=link.absUrl("href");
        if(!gallery168SameHost(href))return "";
        try{
            Uri u=Uri.parse(href);
            String path=u.getPath();
            if(path==null||!path.matches("(?i)^/(films|serials|cartoon)/[^/]+\\.html$"))return "";
            return u.buildUpon().clearQuery().fragment(null).build().toString();
        }catch(Exception ignored){return "";}
    }
    private org.json.JSONArray gallery168ReadPage(Gallery168Job j)throws Exception{
        String base=BASE.replaceAll("/+$",""),kind=GALLERY168_PATHS[j.section];
        String requested=base+kind+(j.page==1?"":"page/"+j.page+"/");
        String address=requested;
        org.jsoup.Connection.Response response=null;
        for(int hop=0;hop<3;hop++){
            if(!mazeCurrent(GALLERY168_BULK_SCENE))throw new java.io.InterruptedIOException();
            if(!gallery168SameHost(address))throw new java.io.IOException("Недопустимый адрес каталога");
            String ua=cachedWebViewUserAgent;
            org.jsoup.Connection conn=org.jsoup.Jsoup.connect(address).timeout(8000)
                .maxBodySize(3*1024*1024).followRedirects(false).ignoreHttpErrors(true)
                .userAgent(ua==null||ua.isEmpty()?"Mozilla/5.0 (Linux; Android 11; Android TV) AppleWebKit/537.36 Chrome/120 Safari/537.36":ua)
                .referrer(base+"/");
            try{
                String cookie=android.webkit.CookieManager.getInstance().getCookie(address);
                if(cookie!=null&&!cookie.isEmpty())conn.header("Cookie",cookie);
            }catch(Exception ignored){}
            response=conn.execute();
            int code=response.statusCode();
            if(code>=300&&code<400&&response.header("Location")!=null){
                address=new java.net.URL(new java.net.URL(address),response.header("Location")).toString();
                continue;
            }
            if((code==404||code==410)&&j.page>1)return new org.json.JSONArray();
            if(code!=200)throw new java.io.IOException("HTTP "+code);
            break;
        }
        if(response==null||response.statusCode()!=200||!gallery168SameHost(response.url().toString()))
            throw new java.io.IOException("Каталог недоступен");
        String actual=Uri.parse(response.url().toString()).getPath();
        if(actual==null||!actual.replaceAll("/+$","").equalsIgnoreCase(Uri.parse(requested).getPath().replaceAll("/+$","")))
            throw new java.io.IOException("Сайт вернул другую страницу");
        org.jsoup.nodes.Document doc=response.parse();
        org.json.JSONArray rows=new org.json.JSONArray();
        java.util.HashSet<String> seen=new java.util.HashSet<>();
        for(org.jsoup.nodes.Element link:doc.select("a[href]")){
            if(!mazeCurrent(GALLERY168_BULK_SCENE))throw new java.io.InterruptedIOException();
            String url=gallery168Href(link);
            if(url.isEmpty()||!Uri.parse(url).getPath().startsWith(kind)||seen.contains(url))continue;
            String title=link.attr("title").trim();
            if(title.isEmpty())title=link.attr("aria-label").trim();
            org.jsoup.nodes.Element image=link.selectFirst("img"),root=link,node=link;
            for(int n=0;n<6&&node!=null;n++,node=node.parent()){
                java.util.HashSet<String> links=new java.util.HashSet<>();
                for(org.jsoup.nodes.Element a:node.select("a[href]")){
                    String other=gallery168Href(a);if(!other.isEmpty())links.add(other);
                    if(links.size()>1)break;
                }
                if(links.size()>1)break;
                root=node;
                if(image==null)image=node.selectFirst("img");
                org.jsoup.nodes.Element heading=node.selectFirst("h1,h2,h3,h4,.title,.name,[class*=title],[class*=name]");
                if(title.isEmpty()&&heading!=null)title=heading.text().trim();
                if(!title.isEmpty()&&image!=null)break;
            }
            if(title.isEmpty())title=link.text().trim();
            if(title.isEmpty()&&image!=null)title=image.attr("alt").trim();
            title=title.replaceFirst("\\s+\\d{2}\\.\\d{2}\\.\\d{4}.*$","").trim();
            if(title.length()<2||title.length()>220||title.contains("http://")||title.contains("https://"))continue;
            String meta="";
            org.jsoup.nodes.Element m=root.selectFirst("[class*=meta],[class*=desc],[class*=info],[class*=category]");
            if(m!=null)meta=m.text().trim();
            if(meta.equals(title))meta="";
            String src="";
            if(image!=null){
                for(String attr:new String[]{"data-original","data-lazy-src","data-src","data-srcset","srcset","src"}){
                    String value=image.attr(attr).trim();
                    if(value.isEmpty()||value.startsWith("data:"))continue;
                    value=value.split(",")[0].trim().split("\\s+")[0];
                    try{src=new java.net.URL(response.url(),value).toString();}catch(Exception ignored){}
                    if(!src.isEmpty())break;
                }
            }
            seen.add(url);
            rows.put(new org.json.JSONObject().put("title",title).put("url",url).put("image",src)
                .put("meta",formatGalleryMeta(meta)));
            if(rows.length()>=120)break;
        }
        if(rows.length()==0)throw new java.io.IOException("Не удалось прочитать карточки каталога");
        return rows;
    }
    private void gallery168Run(Gallery168Job j){
        gallery168WorkerJob.set(j);
        try{
            android.os.Process.setThreadPriority(android.os.Process.THREAD_PRIORITY_BACKGROUND);
            while(j.section<3&&!j.cancelled){
                if((j.mask&(1<<j.section))==0||j.page>j.limit){
                    j.section++;j.page=1;gallery168Checkpoint(j);continue;
                }
                if(!gallery168Wait(j))break;
                if(!gallery168HasCacheRoom()){
                    j.paused=true;j.status="Кэш почти заполнен. Увеличьте размер в настройках кэша и продолжите.";
                    continue;
                }
                j.status="Загрузка каталога";j.title="";j.index=0;j.total=0;
                org.json.JSONArray rows;
                try{rows=gallery168ReadPage(j);}
                catch(Exception unavailable){
                    if(j.cancelled)break;
                    if(!mazeCurrent(GALLERY168_BULK_SCENE))continue;
                    j.paused=true;j.status="Не удалось загрузить страницу: "+unavailable.getMessage()+". Продолжите для повтора.";
                    continue;
                }
                if(rows.length()==0){j.section++;j.page=1;gallery168Checkpoint(j);continue;}
                j.total=rows.length();
                final int foundStart=j.found,missStart=j.missing,errorStart=j.errors;
                boolean completed=true;
                for(int i=0;i<rows.length();i++){
                    if(!gallery168Wait(j)){completed=false;break;}
                    if(i%4==0&&!gallery168HasCacheRoom()){
                        j.paused=true;j.status="Кэш почти заполнен. Увеличьте размер в настройках кэша и продолжите.";
                        i--;continue;
                    }
                    org.json.JSONObject row=rows.optJSONObject(i);if(row==null)continue;
                    j.index=i+1;j.title=row.optString("title");j.status="Поиск постеров";
                    MazeQuery q=new MazeQuery(j.title,row.optString("url"),row.optString("meta"));
                    boolean siteNeeded=false;
                    for(boolean tall:new boolean[]{true,false}){
                        CoverResult result=null;
                        while(true){
                            if(!gallery168Wait(j)){completed=false;break;}
                            try{
                                result=galleryFastCover119(q,tall,GALLERY168_BULK_SCENE);
                                if(result==null||result.bitmap==null)result=resolveCover(q,tall,GALLERY168_BULK_SCENE);
                            }catch(Exception failed){result=new CoverResult(null,COVER_ERROR);}
                            // Interrupted by foreground playback/pause: retry the role,
                            // not a bogus negative result from the interrupted request.
                            if(!mazeCurrent(GALLERY168_BULK_SCENE)){
                                if(j.cancelled){completed=false;break;}
                                continue;
                            }
                            break;
                        }
                        if(!completed)break;
                        if(result!=null&&result.bitmap!=null)j.found++;
                        else{
                            siteNeeded=true;
                            if(result!=null&&result.source==COVER_ERROR)j.errors++;
                            else j.missing++;
                        }
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY168_ROLE name="+q.name+" tall="+tall+" result="+
                            (result==null?COVER_NONE:result.source));
                    }
                    if(!completed)break;
                    if(siteNeeded&&mazeCurrent(GALLERY168_BULK_SCENE)){
                        // Existing original-image cache is a fallback for missing roles.
                        // Do not occupy the UI pool or retain bulk images in RAM.
                        try{gallery167SiteBitmap(row.optString("image"),BASE+GALLERY168_PATHS[j.section],nativeCatalogGeneration,true);}
                        catch(Exception ignored){}
                    }
                }
                if(!completed||j.cancelled){
                    // The persisted checkpoint represents completed pages only.
                    // Partial pixels stay in the disk cache and will be reused.
                    j.found=foundStart;j.missing=missStart;j.errors=errorStart;break;
                }
                j.donePages++;j.page++;gallery168Checkpoint(j);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY168_PAGE_DONE section="+j.section+" page="+(j.page-1)+" found="+j.found);
            }
            if(!j.cancelled&&j.section>=3){
                prefs.edit().remove(GALLERY168_CHECKPOINT).apply();
                j.status="Предварительная загрузка завершена";j.title="";
            }else j.status="Остановлено · продолжить можно из меню";
        }catch(InterruptedException stopped){
            Thread.currentThread().interrupt();j.status="Загрузка остановлена";
        }catch(Exception failure){
            j.status="Загрузка остановлена: "+failure.getClass().getSimpleName();
            android.util.Log.w("RuFilmTV-DIAG","GALLERY168_BULK_ERROR",failure);
        }finally{
            gallery168WorkerJob.remove();j.running=false;
            if(!isDestroyed())runOnUiThread(()->{
                if(!isDestroyed()&&gallery168Foreground)
                    Toast.makeText(this,j.status,Toast.LENGTH_LONG).show();
            });
        }
    }
'''
once('    private void gallery167RefreshPage(){',methods+'\n    private void gallery167RefreshPage(){')
once('"Обновить постеры текущей страницы","Как подбираются обложки"};',
     '"Обновить постеры текущей страницы","Предварительная загрузка постеров","Как подбираются обложки"};')
once('            else if(i==11)gallery167RefreshPage();',
     '            else if(i==11)gallery167RefreshPage();\n            else if(i==12)gallery168Menu();')
p.write_text(s,encoding="utf-8")
print("Gallery168: bulk preload, checkpoint, pause, both roles, bounded cache and movie year hint")
