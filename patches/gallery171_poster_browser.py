"""Gallery171: dedicated user-driven artwork browser, TV pointer, preview and local save."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery171 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
a=s.index('    private void gallery170Sources(org.json.JSONObject row,boolean tall){')
b=s.index('    private void gallery170Copy(String text){',a)
s=s[:a]+r'''
    private static final String[] GALLERY171_SOURCES={"Кино-Театр.Ру","Яндекс Картинки","Google Картинки","Кинориум"};
    private volatile boolean gallery171BrowserOpen;
    private Gallery171Browser gallery171Browser;
    private final java.util.concurrent.ExecutorService gallery171Pool=java.util.concurrent.Executors.newSingleThreadExecutor();

    private void gallery170Sources(org.json.JSONObject row,boolean tall){
        String query=gallery170Query(row,tall);
        galleryDialog().setTitle(tall?"Резервный поиск · 2:3":"Резервный поиск · 16:9")
            .setItems(new String[]{"Кино-Театр.Ру","Яндекс Картинки","Google Картинки","Кинориум",
                "Выбрать свой файл изображения","Удалить свой постер","Скопировать поисковый запрос"},(d,i)->{
                if(i<4){gallery171Open(row,tall,i);return;}
                if(i==4){gallery170ChooseFile(row.optString("url"),tall);return;}
                if(i==5){gallery171Remove(row,tall);return;}
                gallery170Copy(query);gallery170Sources(row,tall);
            }).setNegativeButton("Назад",(d,w)->gallery170Role(row)).show();
    }
    private void gallery171Open(org.json.JSONObject row,boolean tall,int source){
        String url=row.optString("url");
        if(gallery170Path(url).isEmpty())return;
        if(manual165Id(url)!=null){
            Toast.makeText(this,"Для этой карточки уже есть встроенный ручной постер",Toast.LENGTH_LONG).show();return;
        }
        if(gallery171Browser!=null)gallery171Browser.dialog.dismiss();
        Gallery171Browser browser=new Gallery171Browser(row,tall,source);
        gallery171Browser=browser;
        gallery171BrowserOpen=true;
        browser.open();
    }
    private boolean gallery171Https(String address){
        try{
            Uri u=Uri.parse(address);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&
                !u.getHost().isEmpty()&&u.getUserInfo()==null&&(u.getPort()==-1||u.getPort()==443);
        }catch(Exception invalid){return false;}
    }
    private String gallery171Address(int source,String query){
        if(source==1)return "https://yandex.ru/images/search?text="+Uri.encode(query);
        if(source==2)return "https://www.google.com/search?tbm=isch&q="+Uri.encode(query);
        // Search-form parameters are not a public API. Use the actual
        // site's search page; the ready-made query is copied for pasting.
        return source==0?"https://www.kino-teatr.ru/?s":"https://ru.kinorium.com/";
    }
    private final class Gallery171Browser{
        final org.json.JSONObject row;
        final String url;
        final boolean tall;
        int source;
        String query;
        android.app.Dialog dialog;
        WebView view;
        FrameLayout host;
        View cursor;
        Button choose,sourceButton,searchButton;
        TextView info;
        float x=-1,y=-1;
        boolean selecting,busy,closed;
        Gallery171Browser(org.json.JSONObject r,boolean t,int p){
            row=r;url=r.optString("url");tall=t;source=p;query=gallery170Query(r,t);
        }
        Button button(String text,Runnable action){
            Button b=new Button(MainActivity.this);
            b.setText(text);b.setAllCaps(false);b.setTextSize(14);b.setSingleLine(true);
            b.setPadding(dp(4),0,dp(4),0);b.setMinWidth(0);b.setMinimumWidth(0);
            b.setFocusable(true);b.setFocusableInTouchMode(true);b.setId(View.generateViewId());
            b.setOnClickListener(v->action.run());return b;
        }
        void open(){
            dialog=new android.app.Dialog(MainActivity.this,android.R.style.Theme_Material_NoActionBar_Fullscreen){
                @Override public boolean dispatchKeyEvent(KeyEvent e){
                    if(pointerKey(e))return true;
                    return super.dispatchKeyEvent(e);
                }
                @Override public void onBackPressed(){
                    if(selecting){setSelecting(false);return;}
                    if(view!=null&&view.canGoBack()){view.goBack();return;}
                    dismiss();
                }
            };
            LinearLayout root=new LinearLayout(MainActivity.this);
            root.setOrientation(LinearLayout.VERTICAL);root.setBackgroundColor(0xff151515);
            info=new TextView(MainActivity.this);
            info.setTextColor(Color.WHITE);info.setTextSize(14);info.setSingleLine(true);
            info.setEllipsize(android.text.TextUtils.TruncateAt.END);
            info.setPadding(dp(12),dp(4),dp(12),dp(4));
            root.addView(info,new LinearLayout.LayoutParams(-1,-2));
            LinearLayout tools=new LinearLayout(MainActivity.this);tools.setOrientation(LinearLayout.HORIZONTAL);
            Button back=button("Назад",()->{if(view.canGoBack())view.goBack();else dialog.dismiss();});
            sourceButton=button(GALLERY171_SOURCES[source],()->sourceMenu());
            searchButton=button("Запрос",()->editQuery());
            choose=button("Выбрать",()->{setSelecting(!selecting);view.requestFocus();});
            Button close=button("Закрыть",()->dialog.dismiss());
            Button[] buttons={back,sourceButton,searchButton,choose,close};
            for(int i=0;i<buttons.length;i++){
                Button b=buttons[i];
                tools.addView(b,new LinearLayout.LayoutParams(0,dp(47),i==1?1.5f:1f));
                if(i>0){buttons[i-1].setNextFocusRightId(b.getId());b.setNextFocusLeftId(buttons[i-1].getId());}
            }
            root.addView(tools,new LinearLayout.LayoutParams(-1,-2));
            host=new FrameLayout(MainActivity.this);
            view=new WebView(MainActivity.this);
            view.setId(View.generateViewId());view.setFocusable(true);view.setFocusableInTouchMode(true);
            view.setBackgroundColor(Color.WHITE);
            android.webkit.WebSettings ws=view.getSettings();
            ws.setJavaScriptEnabled(true);ws.setDomStorageEnabled(true);
            ws.setAllowFileAccess(false);ws.setAllowContentAccess(false);
            ws.setAllowFileAccessFromFileURLs(false);ws.setAllowUniversalAccessFromFileURLs(false);
            ws.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
            ws.setSupportMultipleWindows(false);ws.setJavaScriptCanOpenWindowsAutomatically(false);
            ws.setBuiltInZoomControls(true);ws.setDisplayZoomControls(false);
            ws.setUseWideViewPort(true);ws.setLoadWithOverviewMode(true);
            if(android.os.Build.VERSION.SDK_INT>=26)ws.setSafeBrowsingEnabled(true);
            view.setWebViewClient(new android.webkit.WebViewClient(){
                @Override public boolean shouldOverrideUrlLoading(WebView v,String address){return !gallery171Https(address);}
                @Override public boolean shouldOverrideUrlLoading(WebView v,android.webkit.WebResourceRequest r){
                    return !gallery171Https(r.getUrl().toString());
                }
                @Override public void onPageStarted(WebView v,String address,Bitmap icon){
                    setSelecting(false);updateInfo("Загрузка…");
                }
                @Override public void onPageFinished(WebView v,String address){updateInfo("");}
                @Override public void onReceivedSslError(WebView v,android.webkit.SslErrorHandler h,android.net.http.SslError e){
                    h.cancel();updateInfo("Ошибка сертификата");
                }
            });
            view.setWebChromeClient(new android.webkit.WebChromeClient());
            view.setDownloadListener((address,ua,disposition,mime,length)->
                Toast.makeText(MainActivity.this,"Откройте изображение и нажмите «Выбрать»",Toast.LENGTH_SHORT).show());
            for(Button b:buttons)b.setNextFocusDownId(view.getId());
            view.setNextFocusUpId(choose.getId());
            host.addView(view,new FrameLayout.LayoutParams(-1,-1));
            cursor=new View(MainActivity.this){
                final android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                @Override protected void onDraw(android.graphics.Canvas c){
                    if(x<0||y<0)return;
                    float r=dp(12);
                    p.setColor(0xff000000);p.setStrokeWidth(dp(4));
                    c.drawLine(x-r,y,x+r,y,p);c.drawLine(x,y-r,x,y+r,p);
                    p.setColor(selecting?0xff58df83:Color.WHITE);p.setStrokeWidth(dp(2));
                    c.drawLine(x-r,y,x+r,y,p);c.drawLine(x,y-r,x,y+r,p);
                }
            };
            cursor.setFocusable(false);cursor.setClickable(false);cursor.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            host.addView(cursor,new FrameLayout.LayoutParams(-1,-1));
            root.addView(host,new LinearLayout.LayoutParams(-1,0,1));
            view.setOnTouchListener((v,e)->{
                if(e.getActionMasked()==android.view.MotionEvent.ACTION_DOWN||
                    e.getActionMasked()==android.view.MotionEvent.ACTION_MOVE||
                    e.getActionMasked()==android.view.MotionEvent.ACTION_UP){
                    x=e.getX();y=e.getY();cursor.invalidate();
                }
                if(selecting){
                    if(e.getActionMasked()==android.view.MotionEvent.ACTION_UP)pickAt(x,y);
                    return true;
                }
                return false;
            });
            view.setOnLongClickListener(v->{
                WebView.HitTestResult hit=view.getHitTestResult();
                if(hit!=null&&(hit.getType()==WebView.HitTestResult.IMAGE_TYPE||
                    hit.getType()==WebView.HitTestResult.SRC_IMAGE_ANCHOR_TYPE)){
                    // The point-selected DOM image gives a better full-size
                    // candidate than a linked web-page URL from hit testing.
                    if(x>=0&&y>=0)pickAt(x,y);
                    else if(hit.getExtra()!=null)fetch(hit.getExtra());
                    return true;
                }
                return false;
            });
            dialog.setContentView(root);
            dialog.setOnDismissListener(d->{
                closed=true;
                if(gallery171Browser==this){gallery171Browser=null;gallery171BrowserOpen=false;}
                if(view!=null){view.stopLoading();host.removeView(view);view.destroy();view=null;}
            });
            dialog.show();
            if(dialog.getWindow()!=null)dialog.getWindow().setLayout(-1,-1);
            view.requestFocus();
            view.post(()->{if(!closed&&view!=null){x=view.getWidth()/2f;y=view.getHeight()/2f;cursor.invalidate();}});
            loadSource();
        }
        void updateInfo(String state){
            if(closed||info==null)return;
            info.setText(row.optString("title")+" · "+(tall?"2:3":"16:9")+" · "+
                (selecting?"Наведите + и нажмите OK или кликните по изображению":
                state.isEmpty()?"Стрелки: курсор · вверх у края: меню · OK: открыть":state));
        }
        void setSelecting(boolean enabled){
            selecting=enabled;
            if(choose!=null)choose.setText(enabled?"Отмена выбора":"Выбрать");
            if(cursor!=null)cursor.invalidate();updateInfo("");
        }
        void loadSource(){
            if(closed||view==null)return;
            setSelecting(false);sourceButton.setText(GALLERY171_SOURCES[source]);
            if(source==0||source==3){
                gallery170Copy(query);
                Toast.makeText(MainActivity.this,"Запрос скопирован. Вставьте в поиск сайта или измените его.",Toast.LENGTH_LONG).show();
            }
            view.loadUrl(gallery171Address(source,query));view.requestFocus();
        }
        void sourceMenu(){
            if(busy)return;
            galleryDialog().setTitle("Источник изображений").setItems(GALLERY171_SOURCES,(d,i)->{
                source=i;loadSource();
            }).setNegativeButton("Отмена",null).show();
        }
        void editQuery(){
            if(busy)return;
            android.widget.EditText edit=new android.widget.EditText(MainActivity.this);
            edit.setSingleLine(false);edit.setMaxLines(3);edit.setText(query);edit.setSelection(edit.length());
            galleryDialog().setTitle("Поисковый запрос").setView(edit)
                .setPositiveButton("Поиск",(d,w)->{
                    String value=edit.getText().toString().trim();
                    if(!value.isEmpty()&&value.length()<=500){query=value;loadSource();}
                }).setNegativeButton("Отмена",null).show();
            edit.requestFocus();
        }
        boolean pointerKey(KeyEvent e){
            if(closed||view==null||!view.hasFocus())return false;
            int key=e.getKeyCode();
            boolean dir=key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT||
                key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_DPAD_DOWN;
            boolean ok=key==KeyEvent.KEYCODE_DPAD_CENTER||key==KeyEvent.KEYCODE_ENTER;
            if(!dir&&!ok)return false;
            // Keep native editing/captcha controls usable with the keyboard.
            WebView.HitTestResult hit=view.getHitTestResult();
            if(!selecting&&hit!=null&&hit.getType()==WebView.HitTestResult.EDIT_TEXT_TYPE)return false;
            if(e.getAction()!=KeyEvent.ACTION_DOWN)return true;
            float w=view.getWidth(),h=view.getHeight(),step=dp(e.getRepeatCount()>3?48:24),edge=dp(14);
            if(w<=0||h<=0)return true;
            if(x<0||y<0){x=w/2;y=h/2;}
            if(ok){
                if(e.getRepeatCount()>0)return true;
                if(selecting)pickAt(x,y);
                else{
                    long now=android.os.SystemClock.uptimeMillis();
                    android.view.MotionEvent down=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_DOWN,x,y,0);
                    android.view.MotionEvent up=android.view.MotionEvent.obtain(now,now+30,android.view.MotionEvent.ACTION_UP,x,y,0);
                    view.dispatchTouchEvent(down);view.dispatchTouchEvent(up);down.recycle();up.recycle();
                }
                return true;
            }
            if(key==KeyEvent.KEYCODE_DPAD_UP){
                if(y<=edge+1){
                    if(view.getScrollY()>0)view.scrollBy(0,-dp(150));
                    else choose.requestFocus();
                }else y=Math.max(edge,y-step);
            }else if(key==KeyEvent.KEYCODE_DPAD_DOWN){
                if(y>=h-edge-1)view.scrollBy(0,dp(150));else y=Math.min(h-edge,y+step);
            }else if(key==KeyEvent.KEYCODE_DPAD_LEFT)x=Math.max(edge,x-step);
            else x=Math.min(w-edge,x+step);
            cursor.invalidate();return true;
        }
        void pickAt(float px,float py){
            if(busy||closed||view==null||view.getWidth()==0||view.getHeight()==0)return;
            float fx=Math.max(0f,Math.min(1f,px/view.getWidth())),fy=Math.max(0f,Math.min(1f,py/view.getHeight()));
            // Only the specific user-selected element is inspected. No
            // enumeration, result-page scraping or challenge automation.
            String js="(function(){try{var e=document.elementFromPoint("+fx+"*window.innerWidth,"+fy+"*window.innerHeight);"+
                "if(!e)return '';var i=e.tagName==='IMG'?e:(e.closest('picture')?e.closest('picture').querySelector('img'):null);"+
                "if(!i){var p=e.closest('a');if(p)i=p.querySelector('img');}if(!i)return '';"+
                "var a=i.closest('a');if(a&&/^https:\\/\\//i.test(a.href)&&/\\.(jpe?g|png|webp|avif)(\\?|#|$)/i.test(a.href))return a.href;"+
                "return i.currentSrc||i.src||'';}catch(e){return '';}})()";
            view.evaluateJavascript(js,raw->{
                if(closed)return;
                try{
                    Object value=new org.json.JSONTokener(raw==null?"null":raw).nextValue();
                    if(value instanceof String&&!((String)value).isEmpty()){fetch((String)value);return;}
                }catch(Exception ignored){}
                Toast.makeText(MainActivity.this,"Выберите непосредственно картинку, а не ссылку или текст",Toast.LENGTH_LONG).show();
            });
        }
        void fetch(String address){
            if(busy||closed||view==null)return;
            if(address==null||(!gallery171Https(address)&&!address.startsWith("data:image/"))){
                Toast.makeText(MainActivity.this,"Этот адрес изображения не поддерживается",Toast.LENGTH_LONG).show();return;
            }
            busy=true;setSelecting(false);updateInfo("Загрузка выбранного изображения…");
            final String page=view.getUrl(),ua=view.getSettings().getUserAgentString();
            gallery171Pool.execute(()->{
                Bitmap bitmap=null;String error=null;int width=0,height=0;
                try{
                    byte[] bytes=gallery171Download(address,page,ua);
                    BitmapFactory.Options opts=new BitmapFactory.Options();opts.inJustDecodeBounds=true;
                    BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                    width=opts.outWidth;height=opts.outHeight;
                    gallery171Validate(width,height,tall);
                    opts.inSampleSize=1;
                    while(Math.max(width,height)/opts.inSampleSize>2048)opts.inSampleSize*=2;
                    opts.inJustDecodeBounds=false;
                    bitmap=BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                    if(bitmap==null)throw new java.io.IOException("Невозможно прочитать изображение");
                }catch(Exception ex){error=ex.getMessage()==null?"Изображение недоступно":ex.getMessage();}
                final Bitmap pixels=bitmap;final String failure=error;final int w=width,h=height;
                runOnUiThread(()->{
                    if(closed||isDestroyed()){if(pixels!=null)pixels.recycle();return;}
                    if(failure!=null||pixels==null){
                        busy=false;updateInfo("");
                        Toast.makeText(MainActivity.this,failure==null?"Не удалось загрузить":failure,Toast.LENGTH_LONG).show();return;
                    }
                    preview(pixels,w,h);
                });
            });
        }
        void preview(Bitmap pixels,int w,int h){
            LinearLayout layout=new LinearLayout(MainActivity.this);layout.setOrientation(LinearLayout.VERTICAL);
            layout.setPadding(dp(16),dp(4),dp(16),dp(4));
            ImageView image=new ImageView(MainActivity.this);image.setScaleType(ImageView.ScaleType.FIT_CENTER);
            image.setImageBitmap(pixels);
            int height=Math.min(dp(tall?245:200),getResources().getDisplayMetrics().heightPixels/3);
            layout.addView(image,new LinearLayout.LayoutParams(-1,height));
            TextView details=new TextView(MainActivity.this);
            details.setText(w+" × "+h+" · "+(tall?"2:3":"16:9")+"\nСохраните изображение, если оно подходит и разрешено к использованию.");
            layout.addView(details,new LinearLayout.LayoutParams(-1,-2));
            final boolean[] saving={false};
            AlertDialog preview=galleryDialog().setTitle(row.optString("title")).setView(layout)
                .setPositiveButton("Установить",(d,k)->{
                    saving[0]=true;
                    gallery171Pool.execute(()->{
                        String error=null;
                        try{gallery171Save(url,tall,pixels);}
                        catch(Exception failed){error=failed.getMessage()==null?"Ошибка сохранения":failed.getMessage();}
                        final String failure=error;
                        runOnUiThread(()->{
                            busy=false;
                            if(failure==null){
                                gallery171Refresh(url,tall,false);
                                Toast.makeText(MainActivity.this,"Постер сохранён",Toast.LENGTH_SHORT).show();
                                if(!closed)dialog.dismiss();
                            }else if(!closed){updateInfo("");Toast.makeText(MainActivity.this,failure,Toast.LENGTH_LONG).show();}
                        });
                    });
                }).setNegativeButton("Другой постер",null).show();
            preview.setOnDismissListener(d->{
                image.setImageDrawable(null);
                if(!saving[0]){busy=false;updateInfo("");}
                // Do not recycle a bitmap still referenced by an active
                // render or save operation. GC owns its remaining lifetime.
            });
            preview.getButton(AlertDialog.BUTTON_POSITIVE).requestFocus();
        }
    }
    private void gallery171Validate(int w,int h,boolean tall)throws java.io.IOException{
        float ratio=w/(float)Math.max(1,h);
        if(w<240||h<180||w>12000||h>12000||
            (tall?(h<360||ratio<.55f||ratio>.80f):(w<480||ratio<1.50f||ratio>2.05f)))
            throw new java.io.IOException("Изображение "+w+" × "+h+" не подходит для "+(tall?"2:3":"16:9")+". Откройте полноразмерный вариант.");
    }
    private byte[] gallery171Download(String address,String page,String ua)throws Exception{
        final int limit=16*1024*1024;
        if(address.startsWith("data:image/")){
            int comma=address.indexOf(',');
            if(comma<0||comma>100||!address.substring(0,comma).endsWith(";base64")||address.length()>2*1024*1024)
                throw new java.io.IOException("Откройте полноразмерное изображение");
            return android.util.Base64.decode(address.substring(comma+1),android.util.Base64.DEFAULT);
        }
        String next=address;
        for(int hop=0;hop<4;hop++){
            if(!gallery171Https(next))throw new java.io.IOException("Неподдерживаемый адрес");
            java.net.URL url=new java.net.URL(next);
            for(java.net.InetAddress ip:java.net.InetAddress.getAllByName(url.getHost()))
                if(ip.isAnyLocalAddress()||ip.isLoopbackAddress()||ip.isLinkLocalAddress()||ip.isSiteLocalAddress()||ip.isMulticastAddress()||
                    ip.getHostAddress().toLowerCase(java.util.Locale.ROOT).matches("^(fc|fd).*"))
                    throw new java.io.IOException("Локальные сетевые адреса не поддерживаются");
            java.net.HttpURLConnection c=(java.net.HttpURLConnection)url.openConnection();
            try{
                c.setInstanceFollowRedirects(false);c.setConnectTimeout(4500);c.setReadTimeout(6500);
                c.setRequestProperty("Accept","image/*");
                if(ua!=null&&!ua.isEmpty())c.setRequestProperty("User-Agent",ua);
                // Never forward cross-site cookies or an unrelated page URL.
                if(page!=null&&gallery171Https(page)&&url.getHost().equalsIgnoreCase(Uri.parse(page).getHost())){
                    c.setRequestProperty("Referer",page);
                    String cookie=android.webkit.CookieManager.getInstance().getCookie(next);
                    if(cookie!=null&&!cookie.isEmpty())c.setRequestProperty("Cookie",cookie);
                }
                int status=c.getResponseCode();
                if(status>=300&&status<400){
                    String location=c.getHeaderField("Location");
                    if(location==null)break;
                    next=new java.net.URL(url,location).toString();continue;
                }
                if(status!=200)throw new java.io.IOException("Источник вернул HTTP "+status+". Выберите другое изображение.");
                if(c.getContentLength()>limit)throw new java.io.IOException("Файл больше 16 МБ");
                String mime=c.getContentType();
                if(mime!=null&&(mime.startsWith("text/")||mime.contains("json")))
                    throw new java.io.IOException("Сайт не вернул изображение. Откройте оригинал.");
                try(java.io.InputStream in=c.getInputStream();java.io.ByteArrayOutputStream out=new java.io.ByteArrayOutputStream()){
                    byte[] buffer=new byte[16384];int n,total=0;
                    while((n=in.read(buffer))!=-1){
                        total+=n;if(total>limit)throw new java.io.IOException("Файл больше 16 МБ");
                        out.write(buffer,0,n);
                    }
                    return out.toByteArray();
                }
            }finally{c.disconnect();}
        }
        throw new java.io.IOException("Слишком много перенаправлений");
    }
    private void gallery171Save(String url,boolean tall,Bitmap pixels)throws Exception{
        java.io.File target=gallery170File(url,tall);
        if(target==null||manual165Id(url)!=null)throw new java.io.IOException("Ручной встроенный постер защищён");
        java.io.File dir=target.getParentFile();
        if(!dir.isDirectory()&&!dir.mkdirs())throw new java.io.IOException("Хранилище недоступно");
        java.io.File tmp=java.io.File.createTempFile("browser",".tmp",dir);
        try{
            try(java.io.FileOutputStream out=new java.io.FileOutputStream(tmp)){
                if(!pixels.compress(Bitmap.CompressFormat.JPEG,94,out))throw new java.io.IOException("Ошибка сохранения");
                out.getFD().sync();
            }
            if(!tmp.renameTo(target))throw new java.io.IOException("Ошибка записи постера");
            android.util.Log.i("RuFilmTV-DIAG","GALLERY171_BROWSER_SAVED path="+gallery170Path(url)+" tall="+tall);
        }finally{tmp.delete();}
    }
    private void gallery171Refresh(String url,boolean tall,boolean removed){
        if(isDestroyed()||galleryCatalogHidden)return;
        String path=gallery170Path(url);
        for(java.util.Map.Entry<ImageView,Gallery167ArtTarget> entry:new java.util.ArrayList<>(gallery167Targets.entrySet())){
            ImageView layer=entry.getKey();Gallery167ArtTarget art=entry.getValue();
            if(layer!=null&&art!=null&&layer.isAttachedToWindow()&&art.tall==tall&&path.equals(gallery170Path(art.url))){
                if(removed)layer.setImageDrawable(null);
                galleryCoverCompleted.remove(layer);gallery167MissAt.remove(layer);
                requestCover(layer,mazeScene,art.title,art.url,art.meta,art.tall);
            }
        }
    }
    private void gallery171Remove(org.json.JSONObject row,boolean tall){
        String url=row.optString("url");
        java.io.File f=gallery170File(url,tall);
        if(f==null||!f.isFile()){
            Toast.makeText(this,"Свой постер для этого формата не установлен",Toast.LENGTH_SHORT).show();return;
        }
        galleryDialog().setTitle("Удалить свой постер?")
            .setMessage("Автоматические изображения и встроенные ручные постеры останутся в приложении.")
            .setPositiveButton("Удалить",(d,k)->{
                if(f.delete()){gallery171Refresh(url,tall,true);Toast.makeText(this,"Свой постер удалён",Toast.LENGTH_SHORT).show();}
                else Toast.makeText(this,"Не удалось удалить файл",Toast.LENGTH_SHORT).show();
            }).setNegativeButton("Отмена",null).show();
    }
''' + s[b:]
# Keep automatic artwork requests independent, but let the background
# bulk scanner yield to the foreground poster browser.
once('gallery168Foreground&&!galleryCatalogHidden&&!mazePool.isShutdown()', 
     'gallery168Foreground&&!galleryCatalogHidden&&!gallery171BrowserOpen&&!mazePool.isShutdown()')
once('if(!gallery168Foreground||galleryCatalogHidden){j.status="Пауза во время просмотра";',
     'if(!gallery168Foreground||galleryCatalogHidden||gallery171BrowserOpen){j.status="Пауза во время просмотра";')
once('        gallery168Pool.shutdownNow();',
'''        if(gallery171Browser!=null&&gallery171Browser.dialog!=null)gallery171Browser.dialog.dismiss();
        gallery171Pool.shutdownNow();
        gallery168Pool.shutdownNow();''')
# An automatic request begun before the manual save must not overwrite it.
a=s.index('    private void galleryDeliver119(')
b=s.index('    private static final String PACK_URL',a)
part=s[a:b]
anchor='                    if(layer==null||!layer.isAttachedToWindow())continue;'
assert part.count(anchor)==1,("Gallery171 delivery",part.count(anchor))
part=part.replace(anchor,anchor+'''
                    java.io.File imported171=gallery170File(target.url,tall);
                    if(imported171!=null&&imported171.isFile()){
                        String expected171=scene+"|manual170|"+imported171.getName()+"|"+imported171.lastModified();
                        if(!ticket.equals(expected171))continue;
                    }else if(ticket.startsWith(scene+"|manual170|"))continue;''')
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
print("Gallery171: isolated artwork WebView, TV pointer, user-picked preview and persistent artwork")
