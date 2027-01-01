"""Gallery172: accurate user-selected image hit testing, arrow pointer and direct Kinorium search."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery172 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
once('return source==0?"https://www.kino-teatr.ru/?s":"https://ru.kinorium.com/";',
     'return source==0?"https://www.kino-teatr.ru/?s":"https://ru.kinorium.com/search/?q="+Uri.encode(query);')
once('row=r;url=r.optString("url");tall=t;source=p;query=gallery170Query(r,t);',
     'row=r;url=r.optString("url");tall=t;source=p;query=defaultQuery(p);')
once('        Button button(String text,Runnable action){',
'''        String defaultQuery(int provider){
            if(provider==3){
                MazeQuery q=new MazeQuery(row.optString("title"),row.optString("url"),row.optString("meta"));
                return q.name;
            }
            return gallery170Query(row,tall);
        }
        Button button(String text,Runnable action){''')
once('if(source==0||source==3){','if(source==0){')
once('                source=i;loadSource();',
'''                boolean defaultSearch=query.equals(defaultQuery(source));
                source=i;if(defaultSearch)query=defaultQuery(i);loadSource();''')
once('        boolean selecting,busy,closed;',
'''        boolean selecting,busy,closed;
        boolean hardwareMouse172;
        int document172;''')
once('                    setSelecting(false);updateInfo("Загрузка…");',
'''                    document172++;
                    setSelecting(false);updateInfo("Загрузка…");''')
once('            choose=button("Выбрать",()->{setSelecting(!selecting);view.requestFocus();});',
'''            choose=button("Выбрать",()->{
                if(selecting){setSelecting(false);return;}
                setSelecting(true);view.requestFocus();
                // Direct image documents do not need a second click.
                final int doc=document172;
                view.evaluateJavascript("(function(){var i=document.images;return i.length===1&&document.contentType&&document.contentType.indexOf('image/')===0?(i[0].currentSrc||i[0].src):''})()",raw->{
                    if(closed||busy||!selecting||doc!=document172)return;
                    try{
                        Object value=new org.json.JSONTokener(raw==null?"null":raw).nextValue();
                        if(value instanceof String&&!((String)value).isEmpty())fetch((String)value);
                    }catch(Exception ignored){}
                });
            });''')
once('''                    if(x<0||y<0)return;
                    float r=dp(12);
                    p.setColor(0xff000000);p.setStrokeWidth(dp(4));
                    c.drawLine(x-r,y,x+r,y,p);c.drawLine(x,y-r,x,y+r,p);
                    p.setColor(selecting?0xff58df83:Color.WHITE);p.setStrokeWidth(dp(2));
                    c.drawLine(x-r,y,x+r,y,p);c.drawLine(x,y-r,x,y+r,p);''',
'''                    if(x<0||y<0||hardwareMouse172)return;
                    float u=dp(1);
                    android.graphics.Path arrow=new android.graphics.Path();
                    arrow.moveTo(x,y);arrow.lineTo(x,y+25*u);
                    arrow.lineTo(x+7*u,y+18*u);arrow.lineTo(x+12*u,y+29*u);
                    arrow.lineTo(x+17*u,y+27*u);arrow.lineTo(x+12*u,y+16*u);
                    arrow.lineTo(x+23*u,y+16*u);arrow.close();
                    p.setStyle(android.graphics.Paint.Style.FILL);
                    p.setColor(selecting?0xff58df83:Color.WHITE);c.drawPath(arrow,p);
                    p.setStyle(android.graphics.Paint.Style.STROKE);
                    p.setStrokeJoin(android.graphics.Paint.Join.ROUND);p.setStrokeWidth(dp(1.8f));
                    p.setColor(Color.BLACK);c.drawPath(arrow,p);p.setStyle(android.graphics.Paint.Style.FILL);'''.replace('dp(1.8f)','dp(2)'))
once('            view.setOnTouchListener((v,e)->{',
'''            view.setOnHoverListener((v,e)->{
                if(e.isFromSource(android.view.InputDevice.SOURCE_MOUSE)){
                    hardwareMouse172=e.getActionMasked()!=android.view.MotionEvent.ACTION_HOVER_EXIT;
                    x=e.getX();y=e.getY();cursor.invalidate();
                }
                return false;
            });
            if(android.os.Build.VERSION.SDK_INT>=24)view.setPointerIcon(android.view.PointerIcon.getSystemIcon(MainActivity.this,android.view.PointerIcon.TYPE_ARROW));
            view.setOnTouchListener((v,e)->{
                if(e.isFromSource(android.view.InputDevice.SOURCE_MOUSE))hardwareMouse172=true;''')
once('            if(e.getAction()!=KeyEvent.ACTION_DOWN)return true;\n            float w=view.getWidth()',
'''            if(e.getAction()!=KeyEvent.ACTION_DOWN)return true;
            hardwareMouse172=false;cursor.invalidate();
            float w=view.getWidth()''')
once('Наведите + и нажмите OK или кликните по изображению',
     'Наведите стрелку на картинку и нажмите OK или кликните')
# Inspect only the user-selected point, including underlying preview layers.
# Use a bounded set of visible image candidates, no result-page harvesting.
a=s.index('        void pickAt(float px,float py){')
b=s.index('        void fetch(String address){',a)
s=s[:a]+r'''
        void pickAt(float px,float py){
            if(busy||closed||view==null||view.getWidth()==0||view.getHeight()==0)return;
            float fx=Math.max(0f,Math.min(.999f,px/view.getWidth())),fy=Math.max(0f,Math.min(.999f,py/view.getHeight()));
            final int doc=document172;
            String js="(function(){try{"+
                "var vx="+fx+",vy="+fy+",vv=window.visualViewport;"+
                "var x=vx*(vv?vv.width:window.innerWidth),y=vy*(vv?vv.height:window.innerHeight);"+
                "var out=[],seen={};function abs(v){try{return new URL(v,location.href).href}catch(e){return ''}}"+
                "function add(v,score,kind){if(!v||out.length>=12)return;v=abs(v);"+
                "if(!/^https:\\/\\//i.test(v)&&!/^data:image\\//i.test(v))return;if(v.length>2000000||seen[v])return;"+
                "seen[v]=1;out.push({url:v,score:score,kind:kind});}"+
                "function contains(r,x,y){return r.width>1&&r.height>1&&x>=r.left-3&&x<=r.right+3&&y>=r.top-3&&y<=r.bottom+3}"+
                "function image(i,x,y,boost){if(!i||i.tagName!=='IMG')return;var r=i.getBoundingClientRect();"+
                "if(!contains(r,x,y)||r.width<35||r.height<35)return;"+
                "var w=i.naturalWidth||r.width,h=i.naturalHeight||r.height;"+
                "var score=boost+Math.min(200,Math.sqrt(r.width*r.height)/4)+((w>=240&&h>=180)?80:0);"+
                "var a=i.closest('a[href]');if(a&&/\\.(jpe?g|png|webp|avif)(\\?|#|$)/i.test(a.href))add(a.href,score+35,'link-image');"+
                "add(i.currentSrc||i.src,score,'img');}"+
                "function scan(d,x,y,depth){if(depth>2)return;var stack=d.elementsFromPoint?d.elementsFromPoint(x,y):[d.elementFromPoint(x,y)];"+
                "for(var k=0;k<Math.min(stack.length,12);k++){var e=stack[k];if(!e)continue;"+
                "if(e.tagName==='IFRAME'){try{var r=e.getBoundingClientRect();if(e.contentDocument)scan(e.contentDocument,x-r.left,y-r.top,depth+1)}catch(z){}continue;}"+
                "image(e,x,y,100-k*4);"+
                "var n=e;for(var j=0;j<4&&n&&n!==d.body&&n!==d.documentElement;j++,n=n.parentElement){"+
                "var nr=n.getBoundingClientRect();if(!contains(nr,x,y))continue;"+
                "if(n.tagName==='A'&&/\\.(jpe?g|png|webp|avif)(\\?|#|$)/i.test(n.href))add(n.href,110-k*4,'link');"+
                "var bg=(d.defaultView||window).getComputedStyle(n).backgroundImage;"+
                "if(nr.width>=100&&nr.height>=100&&bg&&bg.indexOf('url(')>=0){var m=bg.match(/url\\((?:\"|')?(.*?)(?:\"|')?\\)/i);if(m)add(m[1],60-k*3,'background');}"+
                "var imgs=n.querySelectorAll('img');if(imgs.length<=24)for(var z=0;z<imgs.length;z++)image(imgs[z],x,y,70-k*3);"+
                "}}}"+
                "scan(document,x,y,0);"+
                "if(!out.length&&vv&&(vv.offsetLeft||vv.offsetTop))scan(document,x+vv.offsetLeft,y+vv.offsetTop,0);"+
                // A single full-size image in a visible modal can be
                // selected even if its transparent overlay covers it.
                "if(!out.length){var mod=document.querySelectorAll('[role=dialog],dialog[open],[aria-modal=true]');"+
                "for(var m=0;m<Math.min(mod.length,8);m++){var r=mod[m].getBoundingClientRect();if(!contains(r,x,y))continue;"+
                "var imgs=mod[m].querySelectorAll('img'),best=null,area=0,tie=false;"+
                "for(var j=0;j<Math.min(imgs.length,30);j++){var q=imgs[j].getBoundingClientRect(),a=q.width*q.height;"+
                "if(q.width<120||q.height<120||q.bottom<=0||q.top>=window.innerHeight)continue;"+
                "if(a>area){tie=area>a*.7;area=a;best=imgs[j]}else if(a>area*.7)tie=true;}"+
                "if(best&&!tie)add(best.currentSrc||best.src,25,'modal');}}"+
                "out.sort(function(a,b){return b.score-a.score});return JSON.stringify(out.slice(0,5));"+
                "}catch(e){return '[]'}})()";
            view.evaluateJavascript(js,raw->{
                if(closed||busy||doc!=document172)return;
                java.util.ArrayList<String> candidates=new java.util.ArrayList<>();
                try{
                    Object value=new org.json.JSONTokener(raw==null?"null":raw).nextValue();
                    if(value instanceof String){
                        org.json.JSONArray list=new org.json.JSONArray((String)value);
                        for(int i=0;i<list.length();i++){
                            org.json.JSONObject item=list.optJSONObject(i);if(item==null)continue;
                            String address=item.optString("url");
                            if(!address.isEmpty()&&!candidates.contains(address))candidates.add(address);
                        }
                    }
                }catch(Exception ignored){}
                if(candidates.isEmpty()){
                    // Native hit testing is useful for a long-pressed
                    // image even if a cross-origin frame hides its DOM.
                    WebView.HitTestResult hit=view.getHitTestResult();
                    if(hit!=null&&hit.getType()==WebView.HitTestResult.IMAGE_TYPE&&hit.getExtra()!=null&&gallery171Https(hit.getExtra()))
                        candidates.add(hit.getExtra());
                }
                android.util.Log.i("RuFilmTV-DIAG","GALLERY172_PICK candidates="+candidates.size()+" source="+source);
                if(candidates.isEmpty()){
                    setSelecting(true);
                    Toast.makeText(MainActivity.this,"Не удалось определить картинку. Откройте её крупнее и кликните по самому изображению.",Toast.LENGTH_LONG).show();
                    return;
                }
                // Try alternative URLs for the same selected point only.
                fetchCandidates172(candidates);
            });
        }
        void fetchCandidates172(java.util.ArrayList<String> candidates){
            if(busy||closed||view==null)return;
            busy=true;setSelecting(false);updateInfo("Загрузка выбранного изображения…");
            final String page=view.getUrl(),ua=view.getSettings().getUserAgentString();
            final int doc=document172;
            gallery171Pool.execute(()->{
                Bitmap bitmap=null;String error=null;int width=0,height=0;
                for(String address:candidates){
                    if(Thread.currentThread().isInterrupted())break;
                    try{
                        byte[] bytes=gallery171Download(address,page,ua);
                        BitmapFactory.Options opts=new BitmapFactory.Options();opts.inJustDecodeBounds=true;
                        BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                        width=opts.outWidth;height=opts.outHeight;gallery171Validate(width,height,tall);
                        opts.inSampleSize=1;
                        while(Math.max(width,height)/opts.inSampleSize>2048)opts.inSampleSize*=2;
                        opts.inJustDecodeBounds=false;
                        bitmap=BitmapFactory.decodeByteArray(bytes,0,bytes.length,opts);
                        if(bitmap==null)throw new java.io.IOException("Невозможно прочитать изображение");
                        error=null;break;
                    }catch(Exception ex){error=ex.getMessage()==null?"Изображение недоступно":ex.getMessage();}
                }
                final Bitmap pixels=bitmap;final String failure=error;final int w=width,h=height;
                runOnUiThread(()->{
                    if(closed||isDestroyed()||doc!=document172){
                        busy=false;if(pixels!=null)pixels.recycle();return;
                    }
                    if(pixels==null){busy=false;setSelecting(true);Toast.makeText(MainActivity.this,
                        failure==null?"Не удалось загрузить изображение":failure,Toast.LENGTH_LONG).show();return;}
                    preview(pixels,w,h);
                });
            });
        }
''' + s[b:]
p.write_text(s,encoding="utf-8")
print("Gallery172: native arrow, selected-point layered image detection and direct Kinorium query")
