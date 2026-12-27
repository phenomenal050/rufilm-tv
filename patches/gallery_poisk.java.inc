    // Each provider has an independent device key and a fixed HTTPS endpoint.
    private static final String KU_PREF="gallery_ku_key",KU_ALIAS="gallery.unofficial.v1";
    private static final String KU_SEARCH="https://kinopoiskapiunofficial.tech/api/v2.2/films?page=1&keyword=";
    private volatile long kuPause;
    private volatile String kuMessage="";
    private boolean kuEnabled(){return prefs.contains(KU_PREF);}
    private static String providerName(boolean ku){return ku?"Кинопоиск Unofficial":"ПоискКино";}
    private void kuSettings(){
        if(!kuEnabled()){providerInput(true);return;}
        galleryDialog().setTitle(providerName(true))
            .setItems(new String[]{"Заменить ключ","Отключить и удалить ключ"},(d,i)->{
                if(i==0){providerInput(true);return;}
                keyTicket++;
                prefs.edit().remove(KU_PREF).apply();
                keyCheckPool.execute(()->{
                    try{
                        java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
                        store.load(null);store.deleteEntry(KU_ALIAS);
                    }catch(Exception ignored){}
                });
                kuPause=0;kuMessage="";
                resetCoverTotals();saveGalleryOptions();
            }).setNegativeButton("Назад",null).show();
    }
    private static final String PK_ALIAS="gallery.poiskkino.v1",PK_PREF="gallery_poisk_key";
    private static final String PK_SEARCH="https://api.poiskkino.dev/v1.5/movie/search?page=1&limit=10&query=";
    private final java.util.concurrent.ExecutorService keyCheckPool=java.util.concurrent.Executors.newSingleThreadExecutor();
    private int keyTicket;
    private volatile long pkPause;
    private volatile String pkMessage="";
    private boolean pkEnabled(){return prefs.contains(PK_PREF);}
    private boolean pkWide(){return prefs.getBoolean("gallery_pk_wide",false);}
    private javax.crypto.SecretKey pkSecret(boolean create,boolean ku) throws Exception {
        String alias=ku?KU_ALIAS:PK_ALIAS;
        java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
        store.load(null);
        if(store.containsAlias(alias))return (javax.crypto.SecretKey)store.getKey(alias,null);
        if(!create)throw new java.security.KeyStoreException();
        javax.crypto.KeyGenerator gen=javax.crypto.KeyGenerator.getInstance("AES","AndroidKeyStore");
        gen.init(new android.security.keystore.KeyGenParameterSpec.Builder(alias,
                android.security.keystore.KeyProperties.PURPOSE_ENCRYPT|android.security.keystore.KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes("GCM").setEncryptionPaddings("NoPadding").build());
        return gen.generateKey();
    }
    private String pkSeal(String value,boolean ku) throws Exception {
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.ENCRYPT_MODE,pkSecret(true,ku));
        return android.util.Base64.encodeToString(c.getIV(),2)+"."+
            android.util.Base64.encodeToString(c.doFinal(value.getBytes("UTF-8")),2);
    }
    private String pkRead(boolean ku) throws Exception {
        String[] parts=prefs.getString(ku?KU_PREF:PK_PREF,"").split("\\.");
        javax.crypto.Cipher c=javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
        c.init(javax.crypto.Cipher.DECRYPT_MODE,pkSecret(false,ku),
            new javax.crypto.spec.GCMParameterSpec(128,android.util.Base64.decode(parts[0],2)));
        return new String(c.doFinal(android.util.Base64.decode(parts[1],2)),"UTF-8");
    }
    private void poiskSettings(){
        if(!pkEnabled()){providerInput(false);return;}
        galleryDialog().setTitle("ПоискКино")
            .setItems(new String[]{"Искать также широкие фоны · "+(pkWide()?"вкл":"выкл"),
                "Заменить ключ","Отключить и удалить ключ"},(d,i)->{
                if(i==1){providerInput(false);return;}
                if(i==0)prefs.edit().putBoolean("gallery_pk_wide",!pkWide()).apply();
                else{
                    keyTicket++;
                    prefs.edit().remove(PK_PREF).remove("gallery_pk_wide").apply();
                    keyCheckPool.execute(()->{
                        try{
                            java.security.KeyStore store=java.security.KeyStore.getInstance("AndroidKeyStore");
                            store.load(null);store.deleteEntry(PK_ALIAS);
                        }catch(Exception ignored){}
                    });
                    pkPause=0;pkMessage="";
                }
                resetCoverTotals();saveGalleryOptions();
            }).setNegativeButton("Назад",null).show();
    }
    private void providerInput(boolean ku){
        String provider=providerName(ku);
        EditText input=new EditText(this);
        input.setSingleLine(true);input.setSaveEnabled(false);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_PASSWORD|
                android.text.InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        input.setHint("Ключ API · "+provider);
        input.setHintTextColor(muted);input.setTextColor(galleryInk);
        input.setBackground(styleSurface(true,false,controlRadius()));
        input.setPadding(dp(14),dp(12),dp(14),dp(12));
        if(android.os.Build.VERSION.SDK_INT>=26)input.setImportantForAutofill(View.IMPORTANT_FOR_AUTOFILL_NO);
        AlertDialog d=galleryDialog().setTitle("Подключить "+provider)
            .setMessage("Ключ выдаётся на "+(ku?"kinopoiskapiunofficial.tech":"poiskkino.dev")+
                " и хранится на устройстве в зашифрованном виде. Сервис получит названия для поиска постеров. Проверка использует один запрос.")
            .setView(input).setNegativeButton("Отмена",null).setPositiveButton("Проверить",null).show();
        if(d.getWindow()!=null)d.getWindow().addFlags(WindowManager.LayoutParams.FLAG_SECURE);
        d.setOnDismissListener(x->{keyTicket++;input.setText("");});
        Button check=d.getButton(AlertDialog.BUTTON_POSITIVE);
        check.setOnClickListener(v->{
            String key=input.getText().toString().trim();
            if(!key.matches("[!-~]{8,512}")){input.setError("Проверьте формат ключа");return;}
            check.setEnabled(false);check.setText("Проверка…");
            int ticket=++keyTicket;
            keyCheckPool.execute(()->{
                String error="Нет ответа · "+provider,sealed=null;
                try{
                    pkSearch("Кухня",key,-1,ku);
                    error="Не удалось сохранить ключ в защищённом хранилище";
                    sealed=pkSeal(key,ku);
                }catch(PkFailure failed){error=failed.getMessage();}
                catch(Exception ignored){}
                final String result=sealed,message=error;
                runOnUiThread(()->{
                    if(isDestroyed()||ticket!=keyTicket||!d.isShowing())return;
                    if(result==null){check.setEnabled(true);check.setText("Повторить");input.setError(message);return;}
                    prefs.edit().putString(ku?KU_PREF:PK_PREF,result).apply();
                    if(ku){kuPause=0;kuMessage="";}else{pkPause=0;pkMessage="";}
                    d.dismiss();resetCoverTotals();saveGalleryOptions();
                    Toast.makeText(this,provider+" подключён",Toast.LENGTH_SHORT).show();
                });
            });
        });
    }
    private static final class PkFailure extends java.io.IOException {
        final int code;
        PkFailure(int status,boolean ku){
            super(providerName(ku)+(status==401?" · ключ отклонён":status==403?" · проверьте доступ и суточный лимит":
                status==429?" · пауза из-за частых запросов":" · ошибка "+status));
            code=status;
        }
    }
    private org.json.JSONArray pkSearch(String name,String key,int scene,boolean ku) throws Exception{
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL((ku?KU_SEARCH:PK_SEARCH)+Uri.encode(name)).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);
            c.setConnectTimeout(4000);c.setReadTimeout(5500);
            c.setRequestProperty("Accept","application/json");
            c.setRequestProperty("X-API-KEY",key);
            if(scene!=-1&&(!mazeCurrent(scene)||!(ku?kuEnabled():pkEnabled())))throw new java.io.InterruptedIOException();
            int status=c.getResponseCode();
            if(status!=200)throw new PkFailure(status,ku);
            try(java.io.InputStream in=c.getInputStream()){
                return new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8")).getJSONArray(ku?"items":"docs");
            }
        }finally{c.disconnect();}
    }
    private static String pkImage(String value){
        if(value==null||value.length()>2048)return "";
        try{
            java.net.URI uri=new java.net.URI(value);
            String host=uri.getHost();
            if(!"https".equals(uri.getScheme())||host==null||uri.getUserInfo()!=null||uri.getPort()!=-1||
                uri.getFragment()!=null||uri.getPath().length()<2)return "";
            if((host.equals("kinopoiskapiunofficial.tech")&&uri.getPath().startsWith("/images/"))||host.equals("avatars.mds.yandex.net")||host.equals("avatars.mds.yandex.ru")||host.equals("st.kp.yandex.net")||
                host.endsWith(".svc.cdn.yandex.net")||host.equals("image.openmoviedb.com")||host.equals("image.openmoviedb.net")||
                host.equals("poiskkino.dev")||host.endsWith(".poiskkino.dev")||host.equals("image.kinopoisk.ru"))return value;
        }catch(Exception ignored){}
        return "";
    }
    private static int pkScore(MazeQuery q,org.json.JSONObject doc){
        if(doc.optInt("id")<1||doc.optBoolean("adult",false))return -1;
        int type=doc.optInt("typeNumber");
        String kind=doc.optString("type");
        boolean show=type==6||"tv-show".equals(kind);
        boolean cartoon=type==3||type==4||type==5||"cartoon".equals(kind)||"animated-series".equals(kind)||"anime".equals(kind);
        boolean series=show||type==2||"tv-series".equals(kind)||doc.optBoolean("isSeries",false);
        if(q.kind.equals("movie")&&series||q.kind.equals("cartoon")&&!cartoon||
            (q.kind.equals("series")||q.kind.equals("show"))&&!series)return -1;
        if(!q.year.isEmpty()&&!q.year.equals(String.valueOf(doc.optInt("year"))))return -1;
        int score=q.normalized.equals(mazeNormalize(doc.optString("name")))?6:0;
        if(score==0){
            for(String field:new String[]{"enName","alternativeName"})
                if(!doc.isNull(field)&&q.normalized.equals(mazeNormalize(doc.optString(field))))score=4;
            org.json.JSONArray aliases=doc.optJSONArray("names");
            if(aliases!=null)for(int i=0;i<aliases.length();i++){
                org.json.JSONObject row=aliases.optJSONObject(i);
                if(row!=null&&q.normalized.equals(mazeNormalize(row.optString("name"))))score=4;
            }
            if(score==0)return -1;
        }
        if(q.kind.equals("show")&&show||q.kind.equals("series")&&!show)score+=4;
        if(q.kind.equals("show")){
            org.json.JSONArray countries=doc.optJSONArray("countries");
            if(countries!=null)for(int i=0;i<countries.length();i++){
                org.json.JSONObject row=countries.optJSONObject(i);
                if(row!=null&&"Россия".equals(row.optString("name"))){score+=2;break;}
            }
        }
        return score;
    }
    private static org.json.JSONObject pkSelect(MazeQuery q,org.json.JSONArray docs){
        org.json.JSONObject found=null;int best=-1;boolean tie=false;
        for(int i=0;i<docs.length();i++){
            org.json.JSONObject d=docs.optJSONObject(i);if(d==null)continue;
            int score=pkScore(q,d);
            if(score<0)continue;
            if(score>best){found=d;best=score;tie=false;}
            else if(score==best&&found.optInt("id")!=d.optInt("id"))tie=true;
        }
        return tie?null:found;
    }
    private static org.json.JSONArray normalizeKu(org.json.JSONArray items)throws Exception{
        org.json.JSONArray out=new org.json.JSONArray();
        for(int i=0;i<items.length();i++){
            org.json.JSONObject row=items.optJSONObject(i);if(row==null)continue;
            String kind=row.optString("type");
            int type="TV_SHOW".equals(kind)?6:"TV_SERIES".equals(kind)||"MINI_SERIES".equals(kind)?2:"FILM".equals(kind)?1:0;
            if(type==0)continue;
            org.json.JSONArray genres=row.optJSONArray("genres");
            if(genres!=null)for(int j=0;j<genres.length();j++){
                org.json.JSONObject g=genres.optJSONObject(j);if(g==null)continue;
                String genre=mazeNormalize(g.optString("genre"));
                if(genre.equals("мультфильм")||genre.equals("аниме"))type=type==2?5:3;
                if(genre.equals("для взрослых"))type=-1;
            }
            if(type<0)continue;
            org.json.JSONArray countries=new org.json.JSONArray(),from=row.optJSONArray("countries");
            if(from!=null)for(int j=0;j<from.length();j++){
                org.json.JSONObject c=from.optJSONObject(j);
                if(c!=null)countries.put(new org.json.JSONObject().put("name",c.optString("country")));
            }
            out.put(new org.json.JSONObject().put("id",row.optInt("kinopoiskId")).put("typeNumber",type)
                .put("isSeries",type==5).put("name",row.optString("nameRu")).put("year",row.optInt("year"))
                .put("enName",row.optString("nameEn")).put("alternativeName",row.optString("nameOriginal"))
                .put("countries",countries).put("poster",new org.json.JSONObject().put("url",row.optString("posterUrl"))
                     .put("previewUrl",row.optString("posterUrlPreview")))
                .put("backdrop",new org.json.JSONObject().put("url",row.optString("coverUrl"))));
        }
        return out;
    }
    private org.json.JSONObject pkLookup(MazeQuery q,boolean tall,int scene,boolean ku) throws Exception{
        if(ku)return kuLookup(q,tall,scene);
        java.io.File file=mazeFile("poisk1|"+q.cacheId());
        byte[] saved=mazeRead(file,12288,14L*86400000,scene);
        if(saved!=null)try{return new org.json.JSONObject(new String(saved,"UTF-8"));}catch(Exception ignored){}
        if(!tall&&(ku||!pkWide()))return null;
        if(!mazeCurrent(scene)||!(ku?kuEnabled():pkEnabled())||android.os.SystemClock.elapsedRealtime()<(ku?kuPause:pkPause))
            throw new java.io.InterruptedIOException();
        String key;
        try{key=pkRead(ku);}catch(Exception unavailable){
            if(ku)kuMessage="Кинопоиск Unofficial · введите ключ заново";else pkMessage="ПоискКино · введите ключ заново";throw unavailable;
        }
        org.json.JSONArray docs;
        try{
            docs=pkSearch(q.name,key,scene,ku);
            if(ku)docs=normalizeKu(docs);
            if(mazeCurrent(scene)){if(ku)kuMessage="";else pkMessage="";}
        }catch(PkFailure failure){
            if(mazeCurrent(scene)){
                if(ku)kuMessage=failure.getMessage();else pkMessage=failure.getMessage();
                long pause=failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000;
                if(ku)kuPause=android.os.SystemClock.elapsedRealtime()+pause;else pkPause=android.os.SystemClock.elapsedRealtime()+pause;
            }
            throw failure;
        }
        org.json.JSONObject match=pkSelect(q,docs);
        org.json.JSONObject info=new org.json.JSONObject();
        if(match!=null){
            info.put("id",match.optInt("id"));
            for(String field:new String[]{"poster","backdrop"}){
                org.json.JSONObject image=match.optJSONObject(field);
                if(image==null)continue;
                info.put(field,pkImage(image.optString("url")));
                info.put(field+"Small",pkImage(image.optString("previewUrl")));
            }
        }
        if(mazeCurrent(scene))mazeSave(file,info.toString().getBytes("UTF-8"));
        return info;
    }

    // Keep the existing encrypted key; invalidate only obsolete KU lookup results.
    private org.json.JSONObject kuJson(String suffix,String key,int scene)throws Exception{
        javax.net.ssl.HttpsURLConnection c=(javax.net.ssl.HttpsURLConnection)new java.net.URL("https://kinopoiskapiunofficial.tech/api/v2.2/films/"+suffix).openConnection();
        try{
            c.setInstanceFollowRedirects(false);c.setUseCaches(false);
            c.setConnectTimeout(4000);c.setReadTimeout(5500);
            c.setRequestProperty("Accept","application/json");c.setRequestProperty("X-API-KEY",key);
            if(!mazeCurrent(scene)||!kuEnabled())throw new java.io.InterruptedIOException();
            int status=c.getResponseCode();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_API "+suffix+" status="+status);
            if(status!=200)throw new PkFailure(status,true);
            try(java.io.InputStream in=c.getInputStream()){
                return new org.json.JSONObject(new String(mazeBytes(in,1048576,scene),"UTF-8"));
            }
        }finally{c.disconnect();}
    }
    private org.json.JSONObject kuLookup(MazeQuery q,boolean tall,int scene)throws Exception{
        java.io.File file=mazeFile("ku97|"+q.cacheId());
        byte[] saved=mazeRead(file,32768,14L*86400000,scene);
        org.json.JSONObject info=null;
        if(saved!=null)try{
            info=new org.json.JSONObject(new String(saved,"UTF-8"));
            if(info.optInt("id")<1&&System.currentTimeMillis()-file.lastModified()>6L*3600000)info=null;
            if(info!=null&&(info.optInt("id")<1||tall||info.optBoolean("wideChecked"))){
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_CACHE id="+info.optInt("id")+" tall="+tall);
                return info;
            }
        }catch(Exception ignored){info=null;}
        if(!mazeCurrent(scene)||!kuEnabled()||android.os.SystemClock.elapsedRealtime()<kuPause)throw new java.io.InterruptedIOException();
        String key;
        try{key=pkRead(true);}catch(Exception unavailable){kuMessage="Кинопоиск Unofficial · введите ключ заново";throw unavailable;}
        try{
            if(info==null){
                org.json.JSONArray docs=normalizeKu(pkSearch(q.name,key,scene,true));
                org.json.JSONObject match=pkSelect(q,docs);
                info=new org.json.JSONObject();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_SEARCH name="+q.name+" kind="+q.kind+" results="+docs.length()+" matched="+(match!=null));
                if(match!=null){
                    info.put("id",match.optInt("id"));
                    for(String field:new String[]{"poster","backdrop"}){
                        org.json.JSONObject image=match.optJSONObject(field);
                        if(image==null)continue;
                        String url=pkImage(image.optString("url")),small=pkImage(image.optString("previewUrl"));
                        info.put(field,url).put(field+"Small",small);
                        if(url.isEmpty()&&!image.optString("url").isEmpty())android.util.Log.w("RuFilmTV-DIAG","GALLERY_KU_REJECT_URL field="+field);
                    }
                }
                if(mazeCurrent(scene))mazeSave(file,info.toString().getBytes("UTF-8"));
            }
            int id=info.optInt("id");
            if(id>0&&!tall&&!info.optBoolean("wideChecked")){
                // Search responses may omit coverUrl. Resolve the matched ID before
                // requesting the image gallery; do not use an unrelated film.
                if(info.optString("backdrop").isEmpty()){
                    org.json.JSONObject detail=kuJson(String.valueOf(id),key,scene);
                    info.put("backdrop",pkImage(detail.optString("coverUrl")));
                }
                // Try a small bounded set of actual landscape candidates.
                org.json.JSONArray images=kuJson(id+"/images?type=COVER&page=1",key,scene).optJSONArray("items");
                int count=0;
                if(images!=null)for(int i=0;i<images.length()&&count<3;i++){
                    org.json.JSONObject image=images.optJSONObject(i);
                    if(image==null)continue;
                    String link=pkImage(image.optString("imageUrl"));
                    if(link.isEmpty()||link.equals(info.optString("backdrop")))continue;
                    info.put("wide"+count++,link);
                }
                if(count==0&&info.optString("backdrop").isEmpty()){
                    images=kuJson(id+"/images?type=WALLPAPER&page=1",key,scene).optJSONArray("items");
                    if(images!=null)for(int i=0;i<images.length()&&count<3;i++){
                        org.json.JSONObject image=images.optJSONObject(i);
                        if(image==null)continue;
                        String link=pkImage(image.optString("imageUrl"));
                        if(!link.isEmpty())info.put("wide"+count++,link);
                    }
                }
                info.put("wideChecked",true);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_KU_WIDE id="+id+" cover="+!info.optString("backdrop").isEmpty()+" alternatives="+count);
                if(mazeCurrent(scene))mazeSave(file,info.toString().getBytes("UTF-8"));
            }
            kuMessage="";
            return info;
        }catch(PkFailure failure){
            kuMessage=failure.getMessage();
            long pause=failure.code==401?3600000:failure.code==403?900000:failure.code==429?60000:15000;
            kuPause=android.os.SystemClock.elapsedRealtime()+pause;
            android.util.Log.w("RuFilmTV-DIAG","GALLERY_KU_HTTP status="+failure.code);
            if(info!=null&&info.optInt("id")>0)return info;
            throw failure;
        }catch(Exception failure){
            android.util.Log.w("RuFilmTV-DIAG","GALLERY_KU_LOOKUP_ERROR "+failure.getClass().getSimpleName());
            if(info!=null&&info.optInt("id")>0)return info;
            throw failure;
        }
    }
