"""Gallery176: opt-in private GitHub manual artwork sync, encrypted credential, bounded safe merge."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery176 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
# A compact entry in the existing transfer menu, without adding another
# item to the main More menu.
once('''            "Путь к архиву и инструкция"
        },(d,i)->{''','''            "Путь к архиву и инструкция",
            "Синхронизация через GitHub"
        },(d,i)->{''')
once('''            else gallery175Help();''','''            else if(i==4)gallery175Help();
            else gallery176Menu();''')
methods=r'''
    private static final String GALLERY176_REPO="https://api.github.com/repos/phenomenal050/rufilm-tv-artwork";
    private static final String GALLERY176_KEY="gallery176_sync_key",GALLERY176_ALIAS="gallery.artwork.sync.v1",
        GALLERY176_ENABLED="gallery176_sync_enabled",GALLERY176_STATE="gallery176_sync_state",
        GALLERY176_LAST="gallery176_sync_last",GALLERY176_SKIP="gallery176_sync_local_removed";
    private final android.os.Handler gallery176Handler=new android.os.Handler(android.os.Looper.getMainLooper());
    private final java.util.concurrent.ExecutorService gallery176Pool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private final Object gallery176StateLock=new Object();
    private boolean gallery176Busy;
    private volatile int gallery176Epoch;
    private volatile boolean gallery176Enabled;
    private final Runnable gallery176Tick=()->gallery176Start(false,0);
    private boolean gallery176Configured(){return prefs!=null&&prefs.contains(GALLERY176_KEY);}
    private boolean gallery176Auto(){return gallery176Configured()&&prefs.getBoolean(GALLERY176_ENABLED,false);}
    private void gallery176Schedule(long delay){
        gallery176Handler.removeCallbacks(gallery176Tick);
        if(gallery176Auto()&&gallery168Foreground&&!isFinishing()&&!isDestroyed())
            gallery176Handler.postDelayed(gallery176Tick,delay);
    }
    private void gallery176Resume(){gallery176Enabled=gallery176Auto();gallery176Schedule(1000L);}
    private void gallery176Changed(){
        // A later change during a running sync gets picked up by the
        // next pass. No foreground network calls.
        gallery176Schedule(800L);
    }
    private void gallery176Menu(){
        if(!gallery176Configured()){
            galleryDialog().setTitle("Синхронизация постеров")
                .setMessage("Приватный репозиторий phenomenal050/rufilm-tv-artwork. Подключите fine-grained GitHub token с Contents: Read and write только для этого репозитория. Передаются только ваши ручные изображения, не пароли, ключи или автоматический кеш.")
                .setPositiveButton("Подключить",(d,w)->gallery176Input()).setNegativeButton("Назад",(d,w)->gallery175Menu()).show();return;
        }
        galleryDialog().setTitle("GitHub · ручные постеры")
            .setItems(new String[]{
                gallery176Busy?"Синхронизация выполняется…":"Синхронизировать сейчас",
                gallery176Auto()?"Автоматическая синхронизация: ВКЛ":"Автоматическая синхронизация: ВЫКЛ",
                "Последний результат",
                "Конфликты: предпочесть локальные",
                "Конфликты: предпочесть облачные",
                "Проверить / заменить токен",
                "Отключить и удалить токен"
            },(d,i)->{
                if(i==0)gallery176Start(true,0);
                else if(i==1){
                    boolean enabled=!gallery176Auto();
                    prefs.edit().putBoolean(GALLERY176_ENABLED,enabled).apply();
                    gallery176Enabled=enabled;gallery176Epoch++;
                    if(enabled)gallery176Schedule(0);else gallery176Handler.removeCallbacks(gallery176Tick);
                    gallery176Menu();
                }else if(i==2){
                    galleryDialog().setTitle("Последняя синхронизация")
                        .setMessage(prefs.getString(GALLERY176_LAST,"Синхронизация ещё не выполнялась"))
                        .setPositiveButton("Назад",(x,k)->gallery176Menu()).show();
                }else if(i==3||i==4){
                    final int policy=i==3?1:2;
                    galleryDialog().setTitle("Разрешить конфликты?")
                        .setMessage(policy==1?"При несовпадении двух независимо изменённых постеров оставить локальный и обновить GitHub.":"При несовпадении двух независимо изменённых постеров принять версию из GitHub. Остальные изображения не затрагиваются.")
                        .setPositiveButton("Подтвердить",(x,k)->gallery176Start(true,policy))
                        .setNegativeButton("Отмена",null).show();
                }else if(i==5)gallery176Input();
                else galleryDialog().setTitle("Отключить GitHub?")
                    .setMessage("Ключ будет удалён с этого устройства. Локальные и облачные изображения останутся.")
                    .setPositiveButton("Отключить",(x,k)->{
                        gallery176Epoch++;gallery176Enabled=false;gallery176Handler.removeCallbacks(gallery176Tick);
                        prefs.edit().remove(GALLERY176_KEY).putBoolean(GALLERY176_ENABLED,false).apply();
                        gallery176Pool.execute(()->{try{
                            java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");
                            ks.load(null);ks.deleteEntry(GALLERY176_ALIAS);
                        }catch(Exception ignored){}});
                    }).setNegativeButton("Отмена",null).show();
            }).setNegativeButton("Назад",(d,w)->gallery175Menu()).show();
    }
    private javax.crypto.SecretKey gallery176Secret(boolean create)throws Exception{
        java.security.KeyStore ks=java.security.KeyStore.getInstance("AndroidKeyStore");ks.load(null);
        if(ks.containsAlias(GALLERY176_ALIAS))return (javax.crypto.SecretKey)ks.getKey(GALLERY176_ALIAS,null);
        if(!create)throw new java.security.KeyStoreException();
        javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");
        gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(GALLERY176_ALIAS,
            android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes("GCM").setEncryptionPaddings("NoPadding").build());
        return gen.generateKey();
    }
    private String gallery176Seal(String token)throws Exception{
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.ENCRYPT_MODE,gallery176Secret(true));
        return android.util.Base64.encodeToString(c.getIV(),2)+"."+
            android.util.Base64.encodeToString(c.doFinal(token.getBytes(java.nio.charset.StandardCharsets.UTF_8)),2);
    }
    private String gallery176Token()throws Exception{
        String[] parts=prefs.getString(GALLERY176_KEY,"").split("\\.");
        if(parts.length!=2)throw new java.security.KeyStoreException();
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.DECRYPT_MODE,gallery176Secret(false),
            new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(parts[0],2)));
        return new String(c.doFinal(android.util.Base64.decode(parts[1],2)),java.nio.charset.StandardCharsets.UTF_8);
    }
    private void gallery176Input(){
        if(gallery176Busy){Toast.makeText(this,"Дождитесь завершения синхронизации",Toast.LENGTH_SHORT).show();return;}
        EditText input=new EditText(this);input.setSingleLine(true);input.setSaveEnabled(false);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD|android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setHint("Fine-grained GitHub token");
        if(android.os.Build.VERSION.SDK_INT>=26)input.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        AlertDialog d=galleryDialog().setTitle("Подключить GitHub")
            .setMessage("Токен хранится только в зашифрованном виде на этом устройстве. Проверяется доступ к приватному репозиторию; запись проверяется при первой отправке постера.")
            .setView(input).setPositiveButton("Подключить",null).setNegativeButton("Отмена",null).show();
        if(d.getWindow()!=null)d.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        d.setOnDismissListener(x->input.setText(""));
        Button connect=d.getButton(AlertDialog.BUTTON_POSITIVE);
        connect.setOnClickListener(v->{
            String token=input.getText().toString().trim();
            if(!token.matches("github_pat_[A-Za-z0-9_]{20,400}")){
                input.setError("Нужен fine-grained token (github_pat_…)");return;
            }
            connect.setEnabled(false);connect.setText("Проверка…");
            final int epoch=++gallery176Epoch;
            gallery176Handler.removeCallbacks(gallery176Tick);
            gallery176Pool.execute(()->{
                String sealed=null,error="Ошибка доступа или защищённого хранилища";
                try{gallery176Remote(token);sealed=gallery176Seal(token);}
                catch(Gallery176Http ex){error=ex.getMessage();}
                catch(Exception ignored){}
                final String encrypted=sealed,message=error;
                runOnUiThread(()->{
                    if(isDestroyed()||epoch!=gallery176Epoch||!d.isShowing())return;
                    if(encrypted==null){connect.setEnabled(true);connect.setText("Повторить");input.setError(message);return;}
                    prefs.edit().putString(GALLERY176_KEY,encrypted).putBoolean(GALLERY176_ENABLED,true).apply();
                    gallery176Enabled=true;d.dismiss();
                    gallery176Start(true,0);
                });
            });
        });
    }
    private static final class Gallery176Http extends java.io.IOException{
        final int code;final long retry;
        Gallery176Http(int code,long retry){
            super(code==401?"GitHub: токен недействителен или истёк":code==403?"GitHub: нет разрешения Contents или достигнут лимит":code==404?"GitHub: репозиторий или файл недоступен":code==409||code==422?"GitHub: файл изменился на другом устройстве":"GitHub HTTP "+code);
            this.code=code;this.retry=retry;
        }
    }
    private byte[] gallery176Request(String token,String method,String path,org.json.JSONObject body,boolean raw,int limit)throws Exception{
        // No arbitrary URLs or redirects: credentials only reach this API.
        if(!path.matches("/(?:git/trees/main\\?recursive=1|git/blobs/[0-9a-f]{40}|contents/artwork/(?:page|series)/[0-9a-f-]+-(?:poster|landscape)\\.jpg)"))
            throw new java.io.IOException("Неверный путь GitHub");
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(GALLERY176_REPO+path).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(7000);c.setReadTimeout(12000);
            c.setRequestMethod(method);c.setRequestProperty("Authorization","Bearer "+token);
            c.setRequestProperty("Accept",raw?"application/vnd.github.raw+json":"application/vnd.github+json");
            c.setRequestProperty("X-GitHub-Api-Version","2022-11-28");
            c.setRequestProperty("User-Agent","RuFilmTV-Gallery-Artwork");
            if(body!=null){
                byte[] bytes=body.toString().getBytes(java.nio.charset.StandardCharsets.UTF_8);
                c.setDoOutput(true);c.setRequestProperty("Content-Type","application/json");
                c.setFixedLengthStreamingMode(bytes.length);
                try(java.io.OutputStream out=c.getOutputStream()){out.write(bytes);}
            }
            int code=c.getResponseCode();
            if(code!=200&&code!=201){
                long retry=0;
                try{retry=Long.parseLong(c.getHeaderField("Retry-After"))*1000;}catch(Exception ignored){}
                if((code==403||code==429)&&"0".equals(c.getHeaderField("X-RateLimit-Remaining")))try{
                    retry=Math.max(retry,Long.parseLong(c.getHeaderField("X-RateLimit-Reset"))*1000-System.currentTimeMillis());
                }catch(Exception ignored){}
                throw new Gallery176Http(code,retry);
            }
            if(c.getContentLength()>limit)throw new java.io.IOException("Файл GitHub слишком велик");
            try(java.io.InputStream in=c.getInputStream();java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){
                gallery175Copy(in,out,limit);return out.toByteArray();
            }
        }finally{c.disconnect();}
    }
    private org.json.JSONObject gallery176Json(String token,String method,String path,org.json.JSONObject body,int limit)throws Exception{
        return new org.json.JSONObject(new String(gallery176Request(token,method,path,body,false,limit),java.nio.charset.StandardCharsets.UTF_8));
    }
    private boolean gallery176Name(String name){
        if(name==null)return false;
        String[] parts=name.split("/",-1);
        return parts.length==2&&("page".equals(parts[0])||"series".equals(parts[0]))&&gallery175ImageName(parts[1]);
    }
    private java.io.File gallery176File(String key){
        if(!gallery176Name(key))throw new IllegalArgumentException();
        String[] parts=key.split("/",-1);
        return new java.io.File(gallery175Dir(parts[0]),parts[1]);
    }
    private java.util.TreeMap<String,String> gallery176Remote(String token)throws Exception{
        org.json.JSONObject response=gallery176Json(token,"GET","/git/trees/main?recursive=1",null,4*1024*1024);
        org.json.JSONArray tree=response.optJSONArray("tree");
        if(tree==null||response.optBoolean("truncated"))throw new java.io.IOException("Список GitHub неполный");
        java.util.TreeMap<String,String> result=new java.util.TreeMap<>();long total=0;
        for(int i=0;i<tree.length();i++){
            org.json.JSONObject row=tree.optJSONObject(i);if(row==null)continue;
            String path=row.optString("path"),sha=row.optString("sha");
            if(!path.startsWith("artwork/")||!"blob".equals(row.optString("type"))||!"100644".equals(row.optString("mode")))continue;
            String key=path.substring(8);
            if(!gallery176Name(key))continue;
            long size=row.optLong("size",-1);
            if(!sha.matches("[0-9a-f]{40}")||size<1||size>GALLERY175_FILE_LIMIT)
                throw new java.io.IOException("Некорректный облачный файл");
            total+=size;
            if(result.size()>=GALLERY175_COUNT_LIMIT||total>GALLERY175_LIMIT)throw new java.io.IOException("Облачный архив превышает лимит");
            result.put(key,sha);
        }
        return result;
    }
    private byte[] gallery176Read(java.io.File f)throws Exception{
        try(java.io.InputStream in=new java.io.FileInputStream(f);java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){
            gallery175Copy(in,out,GALLERY175_FILE_LIMIT);return out.toByteArray();
        }
    }
    private String gallery176Hash(byte[] bytes)throws Exception{
        java.security.MessageDigest d=java.security.MessageDigest.getInstance("SHA-1");
        d.update(("blob "+bytes.length+"\0").getBytes(java.nio.charset.StandardCharsets.UTF_8));
        byte[] hash=d.digest(bytes);StringBuilder hex=new StringBuilder(40);
        for(byte value:hash)hex.append(Character.forDigit((value>>4)&15,16)).append(Character.forDigit(value&15,16));
        return hex.toString();
    }
    private String gallery176HashFile(java.io.File f)throws Exception{return f.isFile()?gallery176Hash(gallery176Read(f)):"";}
    private org.json.JSONObject gallery176State(String key){
        try{return new org.json.JSONObject(prefs.getString(key,"{}"));}catch(Exception ignored){return new org.json.JSONObject();}
    }
    private void gallery176MarkRemoved(java.io.File file){
        if(file==null)return;
        String scope=file.getParentFile().getName().equals("gallery-user-art170")?"page":"series";
        String key=scope+"/"+file.getName();
        if(!gallery176Name(key))return;
        synchronized(gallery176StateLock){
            org.json.JSONObject skip=gallery176State(GALLERY176_SKIP);
            try{skip.put(key,true);prefs.edit().putString(GALLERY176_SKIP,skip.toString()).apply();}catch(Exception ignored){}
        }
    }
    private void gallery176ForgetSkip(String key){
        synchronized(gallery176StateLock){
            org.json.JSONObject skip=gallery176State(GALLERY176_SKIP);
            if(skip.has(key)){skip.remove(key);prefs.edit().putString(GALLERY176_SKIP,skip.toString()).apply();}
        }
    }
    private void gallery176Remember(String key,String hash){
        synchronized(gallery176StateLock){
            org.json.JSONObject state=gallery176State(GALLERY176_STATE);
            try{state.put(key,hash);prefs.edit().putString(GALLERY176_STATE,state.toString()).apply();}catch(Exception ignored){}
        }
    }
    private boolean gallery176Current(int epoch){return epoch==gallery176Epoch&&!Thread.currentThread().isInterrupted()&&!isDestroyed();}
    private void gallery176Upload(String token,String key,byte[] bytes,String remote)throws Exception{
        org.json.JSONObject body=new org.json.JSONObject();
        body.put("message","RuFilmTV: update manual artwork");body.put("branch","main");
        body.put("content",android.util.Base64.encodeToString(bytes,android.util.Base64.NO_WRAP));
        if(!remote.isEmpty())body.put("sha",remote);
        org.json.JSONObject response=gallery176Json(token,"PUT","/contents/artwork/"+key,body,512*1024);
        org.json.JSONObject content=response.optJSONObject("content");
        if(content==null||!gallery176Hash(bytes).equals(content.optString("sha")))throw new java.io.IOException("GitHub не подтвердил контрольную сумму");
    }
    private boolean gallery176Download(String token,String key,String remote,String expected,int epoch)throws Exception{
        byte[] data=gallery176Request(token,"GET","/git/blobs/"+remote,null,true,GALLERY175_FILE_LIMIT);
        if(!remote.equals(gallery176Hash(data)))throw new java.io.IOException("Контрольная сумма не совпала");
        BitmapFactory.Options opts=new BitmapFactory.Options();opts.inJustDecodeBounds=true;
        BitmapFactory.decodeByteArray(data,0,data.length,opts);
        gallery171Validate(opts.outWidth,opts.outHeight,key.endsWith("-poster.jpg"));
        if(!"image/jpeg".equals(opts.outMimeType))throw new java.io.IOException("Ожидался JPEG");
        opts.inSampleSize=1;
        while(Math.max(opts.outWidth,opts.outHeight)/opts.inSampleSize>2048)opts.inSampleSize*=2;
        opts.inJustDecodeBounds=false;
        Bitmap checked=BitmapFactory.decodeByteArray(data,0,data.length,opts);
        if(checked==null)throw new java.io.IOException("Повреждённый постер");
        checked.recycle();
        java.io.File f=gallery176File(key),dir=f.getParentFile();
        if(!dir.isDirectory()&&!dir.mkdirs())throw new java.io.IOException("Хранилище недоступно");
        java.io.File tmp=java.io.File.createTempFile("cloud176-",".tmp",dir);
        try{
            try(java.io.FileOutputStream out=new java.io.FileOutputStream(tmp)){out.write(data);out.getFD().sync();}
            // A newly saved local image during the network request wins.
            if(!gallery176Current(epoch)||!expected.equals(gallery176HashFile(f)))return false;
            synchronized(gallery176StateLock){
                if(gallery176State(GALLERY176_SKIP).optBoolean(key)&&!f.isFile())return false;
                if(!tmp.renameTo(f))throw new java.io.IOException("Ошибка сохранения облачного изображения");
            }
            return true;
        }finally{tmp.delete();}
    }
    private void gallery176Start(boolean interactive,int policy){
        if(!gallery176Configured()){if(interactive)gallery176Input();return;}
        if(gallery176Busy){if(interactive)Toast.makeText(this,"Синхронизация уже выполняется",Toast.LENGTH_SHORT).show();return;}
        if(!interactive&&(!gallery176Auto()||!gallery168Foreground))return;
        gallery176Busy=true;gallery176Handler.removeCallbacks(gallery176Tick);
        final int epoch=gallery176Epoch;
        if(interactive)Toast.makeText(this,"Синхронизация ручных постеров…",Toast.LENGTH_SHORT).show();
        gallery176Pool.execute(()->{
            int up=0,down=0,conflicts=0,done=0;boolean more=false;
            String error=null;long next=120000L;
            try{
                String token=gallery176Token();
                java.util.TreeMap<String,String> remote=gallery176Remote(token);
                java.util.TreeSet<String> keys=new java.util.TreeSet<>(remote.keySet());
                for(String scope:new String[]{"page","series"}){
                    java.io.File[] files=gallery175Dir(scope).listFiles();if(files==null)continue;
                    for(java.io.File f:files)if(f.isFile()&&gallery175ImageName(f.getName()))keys.add(scope+"/"+f.getName());
                }
                if(keys.size()>GALLERY175_COUNT_LIMIT)throw new java.io.IOException("Слишком много ручных постеров");
                org.json.JSONObject state=gallery176State(GALLERY176_STATE);
                for(String key:keys){
                    if(!gallery176Current(epoch))break;
                    java.io.File file=gallery176File(key);
                    String local=gallery176HashFile(file),cloud=remote.containsKey(key)?remote.get(key):"";
                    String base=state.optString(key,"");
                    if(!local.isEmpty())gallery176ForgetSkip(key);
                    if(local.isEmpty()&&gallery176State(GALLERY176_SKIP).optBoolean(key))continue;
                    if(local.equals(cloud)){if(!local.isEmpty()&&!local.equals(base))gallery176Remember(key,local);continue;}
                    boolean send=cloud.isEmpty(),receive=local.isEmpty();
                    if(!send&&!receive){
                        if(local.equals(base))receive=true;
                        else if(cloud.equals(base))send=true;
                        else if(policy==1)send=true;
                        else if(policy==2)receive=true;
                        else{conflicts++;continue;}
                    }
                    if(done>=20){more=true;continue;}
                    done++;
                    if(send){
                        byte[] data=gallery176Read(file);String hash=gallery176Hash(data);
                        if(!local.equals(hash)||!gallery176Current(epoch))continue;
                        try{
                            gallery176Upload(token,key,data,cloud);gallery176Remember(key,hash);up++;
                            // Space out GitHub content-generating requests.
                            Thread.sleep(1200L);
                        }catch(Gallery176Http ex){
                            if(ex.code==409||ex.code==422){conflicts++;continue;}throw ex;
                        }
                    }else if(receive){
                        if(gallery176Download(token,key,cloud,local,epoch)){gallery176Remember(key,cloud);down++;}
                        else conflicts++;
                    }
                }
                if(more)next=10000L;
            }catch(Gallery176Http ex){error=ex.getMessage();next=Math.max(300000L,Math.min(3600000L,ex.retry));}
            catch(Exception ex){error="Сеть, защищённое хранилище или файл недоступны";next=300000L;}
            final int uploaded=up,downloaded=down,conflictCount=conflicts;
            final String failure=error;
            final boolean remaining=more;
            final long delay=next;
            runOnUiThread(()->{
                gallery176Busy=false;
                if(isDestroyed()||isFinishing())return;
                if(downloaded>0)gallery175RefreshAll();
                if(epoch!=gallery176Epoch){gallery176Schedule(1000L);return;}
                String report=new java.text.SimpleDateFormat("dd.MM.yyyy HH:mm",java.util.Locale.ROOT).format(new java.util.Date())+
                    "\nОтправлено: "+uploaded+" · получено: "+downloaded+" · конфликтов: "+conflictCount+
                    (remaining?"\nОстались изменения, будет следующий проход.":"")+
                    (failure==null?"":"\n"+failure);
                prefs.edit().putString(GALLERY176_LAST,report).apply();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY176_SYNC up="+uploaded+" down="+downloaded+" conflicts="+conflictCount+" success="+(failure==null));
                if(interactive)galleryDialog().setTitle(failure==null?"Синхронизация завершена":"Синхронизация не завершена")
                    .setMessage(report).setPositiveButton("OK",null).show();
                gallery176Schedule(delay);
            });
        });
    }
'''
once('    private void gallery169CoverDiagnostics(){',methods+'\n    private void gallery169CoverDiagnostics(){')
# Hook the existing local save paths and import. Never run a network
# operation from onDraw or alter the existing automatic artwork providers.
once('''                                    gallery174Refresh(url,tall,false,whole);''',
'''                                    gallery174Refresh(url,tall,false,whole);gallery176Changed();''')
once('''                if(error==null)gallery171Refresh(url,tall,false);''',
'''                if(error==null){gallery171Refresh(url,tall,false);gallery176Changed();}''')
once('''                if(success&&!export)gallery175RefreshAll();''',
'''                if(success&&!export){gallery175RefreshAll();gallery176Changed();}''')
# Deletion in this release remains local: suppress automatic re-download
# of a deliberately removed image on this device. Never delete cloud files.
once('''                    if(f!=null&&f.delete())gallery174Refresh(url,tall,true,whole);''',
'''                    if(f!=null&&f.delete()){gallery176MarkRemoved(f);gallery174Refresh(url,tall,true,whole);}''')
once('''                if(exact!=null&&exact.isFile()&&!exact.delete())
                    android.util.Log.w("RuFilmTV-DIAG","GALLERY174_EXACT_OVERRIDE_RETAINED");''',
'''                if(exact!=null&&exact.isFile()){
                    if(exact.delete())gallery176MarkRemoved(exact);
                    else android.util.Log.w("RuFilmTV-DIAG","GALLERY174_EXACT_OVERRIDE_RETAINED");
                }''')
# Pause periodic work when activity is not visible; pending network request
# may finish safely. Resume automatically when returning to the application.
m=re.search(r'(?:protected|public)\s+void\s+onResume\s*\(\s*\)\s*\{',s)
assert m,"Gallery176 resume"
# Existing onResume sets foreground true, schedule after the method has run.
s=s[:m.end()]+'\n        gallery176Handler.post(()->gallery176Resume());'+s[m.end():]
m=re.search(r'(?:protected|public)\s+void\s+onPause\s*\(\s*\)\s*\{',s)
assert m,"Gallery176 pause"
s=s[:m.end()]+'\n        gallery176Handler.removeCallbacks(gallery176Tick);'+s[m.end():]
once('        gallery171Pool.shutdownNow();',
'''        gallery176Epoch++;gallery176Handler.removeCallbacks(gallery176Tick);gallery176Pool.shutdownNow();
        gallery171Pool.shutdownNow();''')
p.write_text(s,encoding="utf-8")
print("Gallery176: encrypted token, private repository, two-way non-destructive manual artwork sync")
