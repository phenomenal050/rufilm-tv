"""Gallery173: accept small manual artwork, explicit TV toolbar focus and visible image chooser."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery173 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
# Manual selection should distinguish aspect ratio from quality. Accept
# 200x300 (and other valid small images), warn instead of rejecting.
a=s.index('    private void gallery171Validate(')
b=s.index('    private byte[] gallery171Download(',a)
s=s[:a]+'''    private void gallery171Validate(int w,int h,boolean tall)throws java.io.IOException{
        float ratio=w/(float)Math.max(1,h);
        if(w<1||h<1||w>12000||h>12000)
            throw new java.io.IOException("Не удалось прочитать размеры изображения");
        if(tall?(ratio<.55f||ratio>.80f):(ratio<1.50f||ratio>2.05f))
            throw new java.io.IOException("Изображение "+w+" × "+h+" имеет другие пропорции. Требуется "+(tall?"2:3":"16:9"));
    }
''' + s[b:]
# Apply the same validation to the old local file chooser.
once('''                if(w<240||h<180||w>12000||h>12000||
                    (tall?(h<360||ratio<.55f||ratio>.80f):(w<480||ratio<1.5f||ratio>2.05f)))
                    throw new java.io.IOException("Размер или формат изображения не подходит");''',
'''                gallery171Validate(w,h,tall);''')
once('''            details.setText(w+" × "+h+" · "+(tall?"2:3":"16:9")+"\\nСохраните изображение, если оно подходит и разрешено к использованию.");''',
'''            details.setText(w+" × "+h+" · "+(tall?"2:3":"16:9")+
                ((tall?(w<240||h<360):(w<480||h<270))?" · низкое разрешение":"")+
                "\\nСохраните изображение, если оно подходит и разрешено к использованию.");''')
# Always provide an escape from the browser focus even when scrolled.
once('''                    if(selecting){setSelecting(false);return;}
                    if(view!=null&&view.canGoBack()){view.goBack();return;}
                    dismiss();''',
'''                    if(view!=null&&view.hasFocus()){gallery173Toolbar();return;}
                    if(selecting){setSelecting(false);return;}
                    if(view!=null&&view.canGoBack()){view.goBack();return;}
                    dismiss();''')
once('''                if(y<=edge+1){
                    if(view.getScrollY()>0)view.scrollBy(0,-dp(150));
                    else choose.requestFocus();
                }else y=Math.max(edge,y-step);''',
'''                if(y<=edge+1){gallery173Toolbar();}
                else y=Math.max(edge,y-step);''')
once('''            if(!dir&&!ok)return false;''',
'''            if(key==KeyEvent.KEYCODE_MENU){
                if(e.getAction()==KeyEvent.ACTION_DOWN)gallery173Toolbar();
                return true;
            }
            if(key==KeyEvent.KEYCODE_PAGE_UP||key==KeyEvent.KEYCODE_CHANNEL_UP||
                    key==KeyEvent.KEYCODE_PAGE_DOWN||key==KeyEvent.KEYCODE_CHANNEL_DOWN){
                if(e.getAction()==KeyEvent.ACTION_DOWN)view.scrollBy(0,
                    (key==KeyEvent.KEYCODE_PAGE_UP||key==KeyEvent.KEYCODE_CHANNEL_UP?-1:1)*dp(240));
                return true;
            }
            if(!dir&&!ok)return false;
            if(key==KeyEvent.KEYCODE_DPAD_UP&&y>=0&&y<=dp(15)){
                if(e.getAction()==KeyEvent.ACTION_DOWN)gallery173Toolbar();
                return true;
            }''')
once('''        boolean pointerKey(KeyEvent e){''',
'''        void gallery173Toolbar(){
            if(closed||view==null)return;
            setSelecting(false);
            view.clearFocus();
            choose.requestFocus();
            cursor.invalidate();
            updateInfo("Меню: ← → · вниз: браузер");
        }
        boolean pointerKey(KeyEvent e){''')
once('''                    if(x<0||y<0||hardwareMouse172)return;''',
'''                    if(x<0||y<0||hardwareMouse172||view==null||!view.hasFocus())return;''')
once('''            view.setOnHoverListener((v,e)->{''',
'''            view.setOnFocusChangeListener((v,focused)->{
                if(focused){
                    x=Math.max(dp(14),Math.min(view.getWidth()-dp(14),x<0?view.getWidth()/2f:x));
                    y=Math.max(dp(32),Math.min(view.getHeight()-dp(14),y<0?view.getHeight()/2f:y));
                }
                cursor.invalidate();
            });
            view.setOnHoverListener((v,e)->{''')
once('''            Button close=button("Закрыть",()->dialog.dismiss());
            Button[] buttons={back,sourceButton,searchButton,choose,close};''',
'''            Button images=button("На экране",()->gallery173Visible());
            Button close=button("Закрыть",()->dialog.dismiss());
            Button[] buttons={back,sourceButton,searchButton,choose,images,close};''')
once('Стрелки: курсор · вверх у края: меню · OK: открыть',
     'Стрелки: курсор · BACK или вверх у края: меню · OK: открыть')
# Explicit user-driven visible-screen chooser. No page crawling or
# background downloads; present only a bounded list from the current viewport.
once('''        void pickAt(float px,float py){''',
r'''        void gallery173Visible(){
            if(closed||busy||view==null)return;
            setSelecting(false);
            final int doc=document172;
            String js="(function(){try{var arr=[],seen={},vv=window.visualViewport,W=vv?vv.width:innerWidth,H=vv?vv.height:innerHeight;"+
                "function add(u,w,h,a){if(!u||seen[u]||u.length>2000000||arr.length>=24)return;"+
                "try{u=new URL(u,location.href).href}catch(e){return}"+
                "if(!/^https:\\/\\//i.test(u)&&!/^data:image\\//i.test(u))return;"+
                "seen[u]=1;arr.push({url:u,w:w,h:h,a:a});}"+
                "function vis(r){return r.width>=45&&r.height>=45&&r.right>0&&r.bottom>0&&r.left<W&&r.top<H}"+
                "var imgs=document.images;for(var i=0;i<Math.min(imgs.length,400);i++){var im=imgs[i],r=im.getBoundingClientRect();"+
                "if(!vis(r))continue;var st=getComputedStyle(im);if(st.display==='none'||st.visibility==='hidden'||st.opacity==='0')continue;"+
                "var w=im.naturalWidth||Math.round(r.width),h=im.naturalHeight||Math.round(r.height),a=r.width*r.height;"+
                "var link=im.closest('a[href]');if(link&&/\\.(jpe?g|png|webp|avif)(\\?|#|$)/i.test(link.href))add(link.href,w,h,a+1);"+
                "add(im.currentSrc||im.src,w,h,a);}"+
                "var points=[[.5,.5],[.25,.25],[.75,.25],[.25,.75],[.75,.75],[.5,.25],[.5,.75]];"+
                "for(var j=0;j<points.length;j++){var es=document.elementsFromPoint?document.elementsFromPoint(points[j][0]*W,points[j][1]*H):[];"+
                "for(var k=0;k<Math.min(es.length,8);k++){var e=es[k],r=e.getBoundingClientRect();if(!vis(r)||e===document.body||e===document.documentElement)continue;"+
                "var bg=getComputedStyle(e).backgroundImage,m=bg&&bg.match(/url\\((?:\"|')?(.*?)(?:\"|')?\\)/i);"+
                "if(m)add(m[1],Math.round(r.width),Math.round(r.height),r.width*r.height);}}"+
                "arr.sort(function(a,b){return b.a-a.a});return JSON.stringify(arr.slice(0,12));}catch(e){return '[]'}})()";
            view.evaluateJavascript(js,raw->{
                if(closed||busy||doc!=document172)return;
                java.util.ArrayList<String> urls=new java.util.ArrayList<>(),names=new java.util.ArrayList<>();
                try{
                    Object val=new org.json.JSONTokener(raw==null?"null":raw).nextValue();
                    if(val instanceof String){
                        org.json.JSONArray rows=new org.json.JSONArray((String)val);
                        for(int i=0;i<rows.length();i++){
                            org.json.JSONObject item=rows.optJSONObject(i);if(item==null)continue;
                            String address=item.optString("url");if(address.isEmpty()||urls.contains(address))continue;
                            urls.add(address);int w=item.optInt("w"),h=item.optInt("h");float ratio=w/(float)Math.max(1,h);
                            boolean fits=tall?ratio>=.55f&&ratio<=.80f:ratio>=1.5f&&ratio<=2.05f;
                            names.add("Изображение "+urls.size()+" · "+w+" × "+h+(fits?" · подходит":" · другие пропорции"));
                        }
                    }
                }catch(Exception ignored){}
                android.util.Log.i("RuFilmTV-DIAG","GALLERY173_VISIBLE count="+urls.size()+" source="+source);
                if(urls.isEmpty()){
                    Toast.makeText(MainActivity.this,"На экране нет доступных изображений. Откройте оригинал.",Toast.LENGTH_LONG).show();return;
                }
                galleryDialog().setTitle("Картинки на текущем экране")
                    .setItems(names.toArray(new String[0]),(d,i)->{
                        java.util.ArrayList<String> chosen=new java.util.ArrayList<>();
                        chosen.add(urls.get(i));fetchCandidates172(chosen);
                    }).setNegativeButton("Назад",null).show();
            });
        }
        void pickAt(float px,float py){''')
# Fallback uses an explicit local user selection, not an automated search.
once('''                    Toast.makeText(MainActivity.this,"Не удалось определить картинку. Откройте её крупнее и кликните по самому изображению.",Toast.LENGTH_LONG).show();
                    return;''',
'''                    galleryDialog().setTitle("Картинка не распознана")
                        .setMessage("Можно выбрать из изображений, видимых на текущем экране, или повторить выбор курсором.")
                        .setPositiveButton("На экране",(d,w)->gallery173Visible())
                        .setNegativeButton("Повторить",(d,w)->{setSelecting(true);view.requestFocus();}).show();
                    return;''')
# Direct image documents and long-click selection use the same checked
# download/preview route as pointer selection.
a=s.index('        void fetch(String address){')
b=s.index('        void preview(Bitmap pixels',a)
s=s[:a]+'''        void fetch(String address){
            if(busy||closed||view==null||address==null)return;
            if(!gallery171Https(address)&&!address.startsWith("data:image/")){
                Toast.makeText(MainActivity.this,"Этот адрес изображения не поддерживается",Toast.LENGTH_LONG).show();return;
            }
            java.util.ArrayList<String> one=new java.util.ArrayList<>();
            one.add(address);fetchCandidates172(one);
        }
''' + s[b:]

# Remember the original view even when the remote overlay was disabled.
# This also lets the newly saved artwork appear without a catalog reload.
once('    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){',
'''    private final java.util.WeakHashMap<ImageView,Gallery167ArtTarget> gallery173Originals=new java.util.WeakHashMap<>();
    private void mazeCover(FrameLayout art,ImageView original,String title,String url,String meta,boolean tall){
        if(original!=null)gallery173Originals.put(original,new Gallery167ArtTarget(title,url,meta,tall));''')
# A user-owned image is local and must never wait for an online worker.
once('    private void requestCover(ImageView view,int scene,String title,String url,String meta,boolean tall){',
'''    private void requestCover(ImageView view,int scene,String title,String url,String meta,boolean tall){
        if(mazeCurrent(scene)&&gallery170HasManual(url)){
            Bitmap local=manual165Bitmap(url,tall);
            if(local!=null){
                view.setVisibility(View.VISIBLE);view.setImageBitmap(local);
                galleryCoverCompleted.put(view,COVER_PACK);gallery167MissAt.remove(view);
                if(tall)recordCover(url,COVER_PACK);
                rememberCover(url,local);
                return;
            }
        }''')
a=s.index('    private void gallery171Refresh(String url,boolean tall,boolean removed){')
b=s.index('    private void gallery171Remove(',a)
s=s[:a]+'''    private void gallery171Refresh(String url,boolean tall,boolean removed){
        if(isDestroyed()||isFinishing())return;
        String path=gallery170Path(url);
        Bitmap local=removed?null:gallery170LocalBitmap(url,tall);
        if(!removed&&local==null){
            Toast.makeText(this,"Файл сохранён, но не удалось прочитать изображение",Toast.LENGTH_LONG).show();return;
        }
        int updated=0;
        // A card created before manual artwork existed may not have an
        // overlay at all. Create the normal overlay on that exact card.
        if(!removed)for(java.util.Map.Entry<ImageView,Gallery167ArtTarget> entry:
            new java.util.ArrayList<>(gallery173Originals.entrySet())){
            ImageView original=entry.getKey();Gallery167ArtTarget art=entry.getValue();
            if(original==null||art==null||!original.isAttachedToWindow()||art.tall!=tall||
                !path.equals(gallery170Path(art.url)))continue;
            Object tag=original.getTag();
            if(!(tag instanceof ImageView)||!((ImageView)tag).isAttachedToWindow()){
                if(original.getParent() instanceof FrameLayout)
                    mazeCover((FrameLayout)original.getParent(),original,art.title,art.url,art.meta,tall);
            }
        }
        for(java.util.Map.Entry<ImageView,Gallery167ArtTarget> entry:
            new java.util.ArrayList<>(gallery167Targets.entrySet())){
            ImageView layer=entry.getKey();Gallery167ArtTarget art=entry.getValue();
            if(layer==null||art==null||!layer.isAttachedToWindow()||art.tall!=tall||
                !path.equals(gallery170Path(art.url)))continue;
            gallery167MissAt.remove(layer);
            if(local!=null){
                layer.setVisibility(View.VISIBLE);layer.setImageBitmap(local);
                galleryCoverCompleted.put(layer,COVER_PACK);layer.invalidate();
                if(tall)recordCover(art.url,COVER_PACK);
            }else{
                layer.setImageDrawable(null);galleryCoverCompleted.remove(layer);
                requestCover(layer,mazeScene,art.title,art.url,art.meta,art.tall);
            }
            updated++;
        }
        if(local!=null)rememberCover(url,local);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY173_LOCAL_APPLIED path="+path+" tall="+tall+" views="+updated);
        if(!removed&&updated==0)Toast.makeText(this,
            "Сохранён "+(tall?"вертикальный постер 2:3":"горизонтальная обложка 16:9")+
            ". Будет показан в соответствующем формате карточек.",Toast.LENGTH_LONG).show();
    }
''' + s[b:]
# Apply on the UI thread after the dialog has closed, rather than while
# browser still owns the window. Read back the actual persisted pixels.
once('''                                gallery171Refresh(url,tall,false);
                                Toast.makeText(MainActivity.this,"Постер сохранён",Toast.LENGTH_SHORT).show();
                                if(!closed)dialog.dismiss();''',
'''                                if(!closed)dialog.dismiss();
                                if(gallery170LocalBitmap(url,tall)!=null){
                                    Toast.makeText(MainActivity.this,"Постер сохранён",Toast.LENGTH_SHORT).show();
                                    gallery171Refresh(url,tall,false);
                                }else Toast.makeText(MainActivity.this,"Ошибка чтения сохранённого постера",Toast.LENGTH_LONG).show();''')
# Route file imports through the same direct refresh path.
a=s.index('                if(error==null&&!galleryCatalogHidden&&nativeCatalogLayer!=null&&nativeCatalogLayer.isShown()){')
b=s.index('            });',a)
s=s[:a]+'''                if(error==null)gallery171Refresh(url,tall,false);
'''+s[b:]
# Preserve the manual landscape when the already-revised detail callback completes.
a=s.index('    private void requestDetailWide(')
# Gallery101 replaced detailBackdrop with applyDetailArt and added a cache write.
# Patch the assignment alone, scoped to its function, instead of the obsolete two-line block.
b=s.find('\n    private ',a+1)
if b<0:b=len(s)
part=s[a:b]
import re
part,n=re.subn(r'(?m)^(\s*)detailWide\s*=\s*result\.bitmap\s*;',r'\1Bitmap manual173=manual165Bitmap(path,false);\n\1detailWide=manual173!=null?manual173:result.bitmap;',part,count=1)
# The manual first resolver and immediate detail initialization already cover
# older variants that do not contain this assignment.
if n==1:s=s[:a]+part+s[b:]
else:print("Gallery173: detail callback variant unchanged; manual resolver retained")
p.write_text(s,encoding="utf-8")
print("Gallery173: valid small artwork, toolbar escape and explicit visible-screen image selection")
