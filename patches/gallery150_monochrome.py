from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery150 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
once('"Кассета 2"};', '"Кассета 2","Monochrome 2:3","Monochrome 16:9"};')
once('"Иконки слева · три ряда видео"};', '"Иконки слева · три ряда видео","Верхнее меню · вертикальные ленты","Верхнее меню · широкие ленты"};')
once('CONTROL_RADII={10,8,5,7,10,24,6,14,4,20,4};','CONTROL_RADII={10,8,5,7,10,24,6,14,4,20,4,7,7};')
once('    private int galleryPaper(int style){','    private int galleryPaper(int style){\n        if(style>=11)return Color.BLACK;')
once('    private int galleryTint(int style){','    private int galleryTint(int style){\n        if(style>=11)return 0xffe4e4e4;')
once('        if(style==10)style=8;','        if(style==10)style=8;') if False else None
once('    private void buildShowcase(){','''    private boolean mono150(){return galleryStyle==11||galleryStyle==12;}
    private final org.json.JSONArray[] monoRows151=new org.json.JSONArray[4];
    private final String[] monoKinds151={"/serials/","/tv-show/","/films/","/cartoon/"};
    private final String[] monoNames151={"Сериалы","ТВ-передачи","Фильмы","Мультфильмы"};
    private final int[] monoRoutes151={2,4,1,3};
    private int monoRequest151=-1;
    private ScrollView monoVertical151;
    private LinearLayout monoStack151;
    private int monoSectionHeight151;
    private void monoFetch151(){
        if(web==null||monoRequest151==nativeCatalogGeneration)return;
        final int generation=nativeCatalogGeneration;
        monoRequest151=generation;
        // Fetch each category from the same origin in the existing WebView session.
        String js="(async function(){let out=await Promise.all( ['/serials/','/tv-show/','/films/','/cartoon/'].map(async path=>{let best=[];for(let attempt=0;attempt<3;attempt++){let items=[];try{let response=await fetch(path,{credentials:'same-origin',cache:'no-store'});if(!response.ok)throw Error('HTTP');let doc=new DOMParser().parseFromString(await response.text(),'text/html');let seen=new Set();for(let a of doc.querySelectorAll('a[href]')){let u=new URL(a.getAttribute('href'),location.origin);if(u.origin!==location.origin||!u.pathname.startsWith(path)||!u.pathname.endsWith('.html')||seen.has(u.href))continue;let node=a,img=null,title='';for(let n=0;n<5&&node;n++,node=node.parentElement){let links=node.querySelectorAll('a[href]');if(n>0&&Array.from(links).filter(x=>{try{return new URL(x.getAttribute('href'),location.origin).pathname.startsWith(path)&&new URL(x.getAttribute('href'),location.origin).pathname.endsWith('.html')}catch(e){return false}}).length>3)break;img=img||node.querySelector('img');let head=node.querySelector('h1,h2,h3,h4,.title,.name,[class*=title]');title=title||(head?head.textContent.trim():'')||(a.getAttribute('title')||'');if(img&&title)break;}if(!img)continue;title=title||img.getAttribute('alt')||a.textContent.trim();let src=img.getAttribute('data-original')||img.getAttribute('data-lazy-src')||img.getAttribute('data-src')||img.getAttribute('src');if(!title||!src||src.startsWith('data:'))continue;seen.add(u.href);items.push({title:title,url:u.href,image:new URL(src,location.origin).href,meta:''});if(items.length>=12)break;}}catch(e){}if(items.length>best.length)best=items;if(best.length>=12)break;await new Promise(r=>setTimeout(r,700*(attempt+1)));}return best;}));window.__rfMono151=JSON.stringify(out);})()";
        web.evaluateJavascript("window.__rfMono151=null;"+js,null);
        monoPoll151(generation,0);
    }
    private void monoPoll151(int generation,int attempt){
        if(attempt>=180||generation!=nativeCatalogGeneration||!mono150()||!galleryHome||web==null)return;
        galleryClock.postDelayed(()->{
            if(generation!=nativeCatalogGeneration||!mono150()||!galleryHome)return;
            web.evaluateJavascript("window.__rfMono151||null",raw->{
                if(generation!=nativeCatalogGeneration||!mono150()||!galleryHome)return;
                try{
                    Object decoded=new org.json.JSONTokener(raw).nextValue();
                    if(decoded instanceof String){
                        org.json.JSONArray data=new org.json.JSONArray((String)decoded);
                        for(int i=0;i<4;i++){org.json.JSONArray fresh=data.optJSONArray(i);if(fresh!=null&&(monoRows151[i]==null||fresh.length()>=monoRows151[i].length()))monoRows151[i]=fresh;android.util.Log.i("RuFilmTV-DIAG","MONO152 category="+monoKinds151[i]+" count="+(fresh==null?0:fresh.length()));}
                        if(showcase.isShown())queueShowcase();
                        return;
                    }
                }catch(Exception ignored){}
                monoPoll151(generation,attempt+1);
            });
        },250);
    }
    private FrameLayout monoCard151(org.json.JSONObject item,int position){
        String url=item.optString("url"),name=item.optString("title"),meta=item.optString("meta");
        FrameLayout card=galleryCard(name,url,item.optString("image"),meta,galleryDataGeneration,false);
        galleryCards.remove(card);
        FrameLayout art=(FrameLayout)card.getChildAt(0);
        ImageView image=(ImageView)art.getChildAt(0);
        card.setPadding(0,0,0,0);card.setBackground(null);
        art.setBackground(shape(0xff171717,7));art.setClipToOutline(true);
        if(galleryStyle==12)image.setScaleType(ImageView.ScaleType.CENTER_CROP);
        mazeCover(art,image,name,url,meta,galleryStyle==11);
        for(int j=0;j<art.getChildCount();j++){View child=art.getChildAt(j);if(child instanceof TextView){TextView label=(TextView)child;label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,label.getTextSize()+getResources().getDisplayMetrics().scaledDensity);}}
        GradientDrawable border=shape(Color.TRANSPARENT,7);border.setStroke(Math.max(2,dp(2)),accent);
        card.setOnFocusChangeListener((v,on)->{
            card.setForeground(on?border:null);
            if(!on)return;
            lastSceneCard=card;galleryPosition=position;cancelPreview();
            chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;showBackdrop(image);
            requestPersonalBackdrop(name,url,meta,null);
            requestPreviewWide(name,url,meta);
        });
        return card;
    }
    private void buildMono150(int w,int h){
        final int pad=galleryStyle==12?Math.max(dp(8),w/36):Math.max(dp(12),w/36);
        final int gap=galleryStyle==12?Math.max(dp(4),w/160):Math.max(dp(5),w/100);
        final int heading=galleryStyle==12?Math.max(dp(20),h/29):Math.max(dp(24),h/22);
        int available=w-2*pad;
        final int columns=galleryStyle==12?4:7, rows=galleryStyle==12?3:2;
        final int wideSection=h/3;
        final int headerGap157=galleryStyle==12?Math.max(dp(6),h/100):0;
        final int wideCardWidth=Math.max(1,(available-(columns-1)*gap)/columns);
        final int cardWidth=galleryStyle==12?wideCardWidth:Math.max(1,Math.min((available-(columns-1)*gap)/columns,(int)((h-(rows+1)*gap)/(float)rows*(2f/3f))));
        if(!galleryHome){
            int width=cardWidth;
            width=Math.max(1,width);
            int height=galleryStyle==12?Math.max(1,Math.min(Math.round(width*9f/16f),(h-3*gap)/3)):Math.round(width*1.5f);
            LinearLayout grid=new LinearLayout(this);grid.setOrientation(LinearLayout.VERTICAL);grid.setGravity(Gravity.CENTER_HORIZONTAL|Gravity.CENTER_VERTICAL);
            showcase.addView(grid,new FrameLayout.LayoutParams(-1,-1));
            shelfCards=new View[galleryData.length()];
            for(int r=0;r<rows;r++){
                LinearLayout row=new LinearLayout(this);row.setGravity(Gravity.CENTER_HORIZONTAL);
                grid.addView(row,new LinearLayout.LayoutParams(-1,height+gap));
                for(int c=0;c<columns;c++){
                    int i=r*columns+c;org.json.JSONObject item=galleryData.optJSONObject(i);if(item==null)continue;
                    FrameLayout card=monoCard151(item,i);shelfCards[i]=card;
                    final int pos=i;
                    card.setOnKeyListener((v,key,event)->catalogPageKey(v,key,event,pos,columns,Math.min(rows*columns,galleryData.length()))||moveToGalleryMenu(pos,key,event));
                    LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,height);if(c>0)lp.leftMargin=gap;row.addView(card,lp);
                }
            }
            int pos=Math.max(0,Math.min(galleryPosition,shelfCards.length-1));
            if(shelfCards.length>0&&shelfCards[pos]!=null)shelfCards[pos].post(()->shelfCards[pos].requestFocus());
            return;
        }
        monoFetch151();
        int width=galleryStyle==12?cardWidth:Math.max(1,(available-(columns-1)*gap)/columns);
        int height=galleryStyle==12?Math.max(1,Math.min(Math.round(width*9f/16f),wideSection-heading-2*gap-headerGap157)):Math.round(width*1.5f);
        monoSectionHeight151=galleryStyle==12?(h+2)/3:Math.max(h/2+1,height+heading+2*gap);
        final int visibleSections=galleryStyle==12?3:2;
        monoVertical151=new ScrollView(this){
            @Override public boolean requestChildRectangleOnScreen(View child,android.graphics.Rect rect,boolean immediate){return false;}
        };
        monoVertical151.setVerticalScrollBarEnabled(false);monoVertical151.setFocusable(false);
        monoStack151=new LinearLayout(this);monoStack151.setOrientation(LinearLayout.VERTICAL);
        monoVertical151.addView(monoStack151,new ScrollView.LayoutParams(-1,-2));
        showcase.addView(monoVertical151,new FrameLayout.LayoutParams(-1,-1));
        shelfCards=new View[48];
        for(int k=0;k<4;k++){
            final int section=k,route=monoRoutes151[k];
            LinearLayout block=new LinearLayout(this);block.setOrientation(LinearLayout.VERTICAL);block.setPadding(pad,gap,pad,0);
            monoStack151.addView(block,new LinearLayout.LayoutParams(-1,monoSectionHeight151));
            LinearLayout header=new LinearLayout(this);header.setGravity(Gravity.CENTER_VERTICAL);
            TextView title=sceneText(monoNames151[k],Math.max(dp(16),w/65),Color.WHITE,true,1);
            header.addView(title,new LinearLayout.LayoutParams(0,heading,1));
            TextView all=sceneText("Смотреть все",Math.max(dp(11),w/100),0xffdddddd,false,1);
            all.setFocusable(true);all.setOnClickListener(v->navigate(route));
            all.setOnFocusChangeListener((v,on)->v.setBackground(on?shape(0xff444444,6):null));
            header.addView(all,new LinearLayout.LayoutParams(-2,heading));block.addView(header);
            HorizontalScrollView scroll=new HorizontalScrollView(this){
                @Override public boolean requestChildRectangleOnScreen(View child,android.graphics.Rect rect,boolean immediate){return false;}
            };
            scroll.setHorizontalScrollBarEnabled(false);scroll.setFocusable(false);
            LinearLayout row=new LinearLayout(this);
            scroll.addView(row,new FrameLayout.LayoutParams(-2,-2));
            LinearLayout.LayoutParams shelfLp155=new LinearLayout.LayoutParams(columns*width+(columns-1)*gap,height);
            if(galleryStyle==12){shelfLp155.gravity=Gravity.CENTER_HORIZONTAL;shelfLp155.topMargin=headerGap157;}
            block.addView(scroll,shelfLp155);
            org.json.JSONArray items=monoRows151[k];
            if(items==null){
                items=new org.json.JSONArray();
                for(int i=0;i<galleryData.length();i++){
                    org.json.JSONObject item=galleryData.optJSONObject(i);
                    if(item!=null&&item.optString("url").contains(monoKinds151[k]))items.put(item);
                }
            }
            int count=Math.min(12,items.length());
            for(int c=0;c<count;c++){
                org.json.JSONObject item=items.optJSONObject(c);if(item==null)continue;
                final int col=c,pos=k*12+c;
                FrameLayout card=monoCard151(item,pos);shelfCards[pos]=card;
                View.OnFocusChangeListener old=card.getOnFocusChangeListener();
                card.setOnFocusChangeListener((v,on)->{
                    old.onFocusChange(v,on);
                    if(on){
                        int start=Math.max(0,Math.min(col,Math.max(0,count-columns)));
                        int current=scroll.getScrollX()/(width+gap);
                        if(col<current)scroll.scrollTo(col*(width+gap),0);
                        else if(col>=current+columns)scroll.scrollTo(Math.max(0,col-columns+1)*(width+gap),0);
                        int top=Math.min(section,Math.max(0,4-visibleSections))*monoSectionHeight151;
                        int currentY=monoVertical151.getScrollY();
                        if(section*monoSectionHeight151<currentY||(section+1)*monoSectionHeight151>currentY+showcase.getHeight())monoVertical151.scrollTo(0,top);
                    }
                });
                card.setOnKeyListener((v,key,event)->{
                    if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
                    int next=key==KeyEvent.KEYCODE_DPAD_RIGHT?pos+1:key==KeyEvent.KEYCODE_DPAD_LEFT?pos-1:key==KeyEvent.KEYCODE_DPAD_DOWN?pos+12:key==KeyEvent.KEYCODE_DPAD_UP?pos-12:-1;
                    if(key==KeyEvent.KEYCODE_DPAD_RIGHT&&col==count-1)return all.requestFocus();
                    if(key==KeyEvent.KEYCODE_DPAD_LEFT&&col==0)return true;
                    if(next>=0&&next<shelfCards.length&&shelfCards[next]!=null)return shelfCards[next].requestFocus();
                    if(key==KeyEvent.KEYCODE_DPAD_UP&&section==0&&menuItems!=null)return menuItems[0].requestFocus();
                    if(key==KeyEvent.KEYCODE_DPAD_DOWN||key==KeyEvent.KEYCODE_DPAD_UP){
                        int target=section+(key==KeyEvent.KEYCODE_DPAD_DOWN?1:-1);
                        if(target>=0&&target<4&&shelfCards[target*12]!=null)return shelfCards[target*12].requestFocus();
                        return true;
                    }
                    return false;
                });
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,height);if(c>0)lp.leftMargin=gap;row.addView(card,lp);
            }
            if(count==0){
                TextView empty=sceneText("Открыть каталог",dp(14),0xffbdbdbd,false,1);
                empty.setFocusable(true);empty.setOnClickListener(v->navigate(route));row.addView(empty,new LinearLayout.LayoutParams(width,height));
            }
        }
        int wanted=Math.max(0,Math.min(47,galleryPosition));
        View target=shelfCards[wanted];
        if(target==null)for(View card:shelfCards)if(card!=null){target=card;break;}
        if(target!=null){final View focus=target;focus.post(()->{if(focus.isShown())focus.requestFocus();});}
        if(galleryStyle==12){int tail=Math.max(0,h-visibleSections*monoSectionHeight151);monoStack151.addView(new View(this),new LinearLayout.LayoutParams(-1,tail));}
        if(sidebarPagination!=null)sidebarPagination.setVisibility(View.GONE);
    }
    private void buildShowcase(){''')
once('        final boolean journal=galleryStyle==3,vertical=galleryStyle==2,grid=galleryStyle==1;', '        if(mono150()){buildMono150(w,h);return;}\n        final boolean journal=galleryStyle==3,vertical=galleryStyle==2,grid=galleryStyle==1;')
once('    private android.graphics.drawable.Drawable cinemaSurface(Bitmap image,boolean detail){','''    private android.graphics.drawable.Drawable cinemaSurface(Bitmap image,boolean detail){
        if(mono150()&&image==null)return new android.graphics.drawable.ColorDrawable(Color.BLACK);''')
once('        photo.setFilterBitmap(true);','''        photo.setFilterBitmap(true);
        if(mono150()){
            GradientDrawable shade=new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,new int[]{0xb0000000,0x85000000,0xd0000000});
            return new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{photo,shade});
        }''')
# Avoid array indexing by the two appended style IDs in typography helpers.
once('    private static int themeCardTitlePixels(int style,float scale,int availableWidth,int availableHeight,boolean vertical){','    private static int themeCardTitlePixels(int style,float scale,int availableWidth,int availableHeight,boolean vertical){\n        if(style>=11)style=2;')
once('    private static int themeHeroTitlePixels(int style,float scale,int room){','    private static int themeHeroTitlePixels(int style,float scale,int room){\n        if(style>=11)style=2;')
p.write_text(s,encoding="utf-8")
