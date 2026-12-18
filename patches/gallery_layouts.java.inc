    // Native Gallery presentation. Dimensions are derived from the measured app window.
    private final String[] galleryStyles={"Кинозал","Эфир","Афиша","Журнал","Классика · 58","Панорама","Галерея","Дуэт","Кассета","Премьера"};
    private final String[] galleryMotion={"Без анимации","Быстро","Плавно"};
    private int galleryStyle,gallerySpeed,galleryType,galleryPosition,galleryDataGeneration;
    private boolean galleryHome,galleryDynamic;
    private FrameLayout showcase;
    private org.json.JSONArray galleryData;
    private ImageView chosenPoster,sceneFront,sceneBack;
    private TextView sceneKind,sceneTitle,sceneMeta,sceneNumber;
    private Runnable pendingPreview;
    private final Runnable redrawShowcase=()->buildShowcase();
    private final android.util.LruCache<String,Bitmap> posterMemory =
        new android.util.LruCache<String,Bitmap>((int)Math.min(20L*1024*1024,Runtime.getRuntime().maxMemory()/12L)){
            @Override protected int sizeOf(String key,Bitmap value){return value.getAllocationByteCount();}
        };

    private void readGalleryOptions(){
        loadMissing();
        updatePack(false);
        galleryStyle=Math.max(0,Math.min(galleryStyles.length-1,prefs.getInt("catalog_style",0)));
        gallerySpeed=Math.max(0,Math.min(2,prefs.getInt("catalog_motion",1)));
        galleryType=Math.max(0,Math.min(2,prefs.getInt("catalog_text",1)));
        mazeEnabled=prefs.getBoolean("gallery_tvmaze",true);
        galleryDynamic=prefs.getBoolean("catalog_art",true);
    }
    private String galleryResolution(){
        View decor=getWindow().getDecorView();
        String report="Окно "+decor.getWidth()+"×"+decor.getHeight();
        android.view.Display display=decor.getDisplay();
        if(display!=null){
            android.view.Display.Mode mode=display.getMode();
            report+=" · экран "+mode.getPhysicalWidth()+"×"+mode.getPhysicalHeight();
        }
        return report;
    }
    private void showGalleryOptions(){
        String[] choices={"Стиль каталога · "+galleryStyles[galleryStyle],
            "Текст · "+new String[]{"Обычный","Крупный","Очень крупный"}[galleryType],
            "Переходы · "+galleryMotion[gallerySpeed],
            "Динамический фон · "+(galleryDynamic?"вкл":"выкл"),galleryResolution(),
            "Обложки · "+coverSources(),"Оформление приложения"};
        galleryDialog().setTitle("Стиль интерфейса").setItems(choices,(dialog,which)->{
            if(which==0) pickGalleryStyle();
            else if(which==1) galleryDialog().setTitle("Размер текста в каталоге")
                .setSingleChoiceItems(new String[]{"Обычный","Крупный","Очень крупный"},galleryType,(d,i)->{
                    d.dismiss();galleryType=i;saveGalleryOptions();
                }).show();
            else if(which==2) galleryDialog().setTitle("Переходы")
                .setSingleChoiceItems(galleryMotion,gallerySpeed,(d,i)->{
                    d.dismiss();gallerySpeed=i;saveGalleryOptions();
                }).show();
            else if(which==3){galleryDynamic=!galleryDynamic;saveGalleryOptions();}
            else if(which==5)coverSettings();
            else if(which==6)showLauncherAppearance();
            else galleryDialog().setTitle("Разрешение интерфейса").setMessage(galleryResolution()+
                "\n\nAndroid задаёт размер окна. Текст и рамки рисуются прямо в этом разрешении.").setPositiveButton("Закрыть",null).show();
        }).show();
    }
    private void pickGalleryStyle(){
        String[] hints={"Меню сверху и часы · крупный фон","Иконки слева · два ряда передач","Меню сверху и часы · постеры",
            "Меню сверху и часы · светлый список","Боковое меню · сетка и карусель",
            "Меню снизу · панорамный фон","Иконки слева · два ряда постеров","Список слева · кадр справа",
            "Иконки справа · три ряда видео","Крупные постеры · описание слева"};
        LinearLayout column=new LinearLayout(this);
        column.setOrientation(LinearLayout.VERTICAL);
        final View[] choices=new View[galleryStyles.length];
        for(int i=0;i<choices.length;i++){
            final int n=i;
            LinearLayout row=new LinearLayout(this);
            row.setFocusable(true);row.setClickable(true);row.setGravity(Gravity.CENTER_VERTICAL);
            row.setBackground(galleryButtonBackground(n==galleryStyle));row.setPadding(dp(12),dp(6),dp(12),dp(6));
            row.addView(new View(this){
                final android.graphics.Paint brush=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                @Override protected void onDraw(android.graphics.Canvas c){
                    float w=getWidth(),h=getHeight();
                    c.drawColor(galleryPaper(n));
                    if(n>=5){
                        CollectionPlan box=new CollectionPlan(n,800,450,10,5);
                        c.scale(w/800,h/450);
                        brush.setColor(0xff495361);
                        if(n==7)c.drawRoundRect(360,20,780,430,15,15,brush);
                        if(n==5)c.drawRoundRect(24,18,776,box.y-20,15,15,brush);
                        if(n==9)c.drawRoundRect(20,148,276,210,8,8,brush);
                        for(int k=0;k<box.rows*box.columns;k++){
                            int x=box.x+5+k%box.columns*(box.cw+10),y=box.y+5+k/box.columns*(box.ch+10);
                            brush.setColor(k==0?galleryTint(n):0xff6d7884);
                            c.drawRoundRect(x,y,x+box.cw,y+box.ch,10,10,brush);
                        }
                        return;
                    }
                    brush.setColor(n==3?0xff853727:0xff7f919e);
                    if(n!=4)c.drawRoundRect(n==3?3:w*.46f,3,n==3?w*.48f:w-3,n==3?h-3:h*.48f,3,3,brush);
                    int cols=n==3?1:n==2?6:4,rows=n==3||n==4?3:n==1?2:1;
                    float left=n==3?w*.52f:0,top=n==3||n==4?0:h*.5f;
                    float dx=(w-left)/cols,dy=(h-top)/rows;
                    for(int j=0;j<rows*cols;j++){
                        float x=left+(j%cols)*dx,y=top+(j/cols)*dy;
                        brush.setColor(j==0?(n==3?0xffb64d26:accent):0xff445464);
                        c.drawRoundRect(x+2,y+2,x+dx-2,y+dy-2,2,2,brush);
                    }
                }
            },new LinearLayout.LayoutParams(dp(76),dp(43)));
            TextView title=text((n==galleryStyle?"✓  ":"")+galleryStyles[n]+"\n"+hints[n],14,Color.WHITE,true);
            title.setPadding(dp(12),0,0,0);
            row.addView(title,new LinearLayout.LayoutParams(0,-2,1));

            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,-2);lp.bottomMargin=dp(4);
            column.addView(row,lp);choices[n]=row;
        }
        ScrollView scroll=new ScrollView(this);scroll.addView(column);
        AlertDialog picker=galleryDialog().setTitle("Выбрать оформление").setView(scroll).show();
        for(int i=0;i<choices.length;i++){
            final int n=i;
            choices[i].setOnClickListener(v->{picker.dismiss();galleryStyle=n;saveGalleryOptions();});
        }
        choices[galleryStyle].requestFocus();
    }
    private void saveGalleryOptions(){
        prefs.edit().putInt("catalog_style",galleryStyle).putInt("catalog_motion",gallerySpeed)
            .putInt("catalog_text",galleryType).putBoolean("catalog_art",galleryDynamic).apply();
        gallerySyncPalette();
        updateGalleryMenu();
        galleryRefreshNativeStyle();
        if(galleryData!=null && galleryDataGeneration==nativeCatalogGeneration &&
                nativeCatalogLayer.isShown()){
            displayGalleryPage();
            if(!showingNewLayout())focusClassicPage();
        }
    }
    private boolean showingNewLayout(){return galleryStyle!=4 && galleryData!=null && galleryData.length()>0;}
    private void cancelPreview(){
        if(pendingPreview!=null)galleryClock.removeCallbacks(pendingPreview);
        pendingPreview=null;
    }
    private View[] shelfCards=new View[0];
    private void clearScene(){
        pageReturnCard=null;
        shelfCards=new View[0];
        mazeScene++;
        closeCoverCheck();
        verticalTargets.clear();sceneCovers.clear();previewPath="";
        cancelPreview();
        showcase.removeCallbacks(redrawShowcase);
        showcase.removeAllViews();
        lastSceneCard=null;
        chosenPoster=sceneFront=sceneBack=null;
        sceneTitle=sceneKind=sceneMeta=sceneNumber=null;
    }
    private void forgetShowcase(){
        galleryData=null;
        if(showcase!=null){clearScene();showcase.setVisibility(View.GONE);}
    }
    private void displayGalleryPage(){
        org.json.JSONArray items=galleryData;
        boolean home=galleryHome;
        int generation=galleryDataGeneration;
        clearScene();
        galleryClearHero();
        nativeCatalogGrid.removeAllViews();
        if(appTitleBar!=null)appTitleBar.setVisibility(home||showingNewLayout()?View.GONE:View.VISIBLE);
        if(showingNewLayout()){
            sidebarFixedCatalog=false;
            sidebarFixedGrid.setVisibility(View.GONE);
            galleryCatalogScroll.setVisibility(View.GONE);
            showcase.setVisibility(View.VISIBLE);
            queueShowcase();
            return;
        }
        showcase.setVisibility(View.GONE);
/* ORIGINAL_GRID */
    }
    private void focusClassicPage(){
        if(galleryCatalogScroll!=null)galleryCatalogScroll.scrollTo(0,0);
        if(galleryHome){
            if(tabs[0]!=null)tabs[0].requestFocus();
            galleryScheduleHero();
        }else if(nativeCatalogGrid.getChildCount()>0)nativeCatalogGrid.getChildAt(0).requestFocus();
    }
    private void queueShowcase(){
        showcase.removeCallbacks(redrawShowcase);
        showcase.post(redrawShowcase);
    }
    private FrameLayout.LayoutParams sceneBox(int x,int y,int w,int h){
        FrameLayout.LayoutParams lp=new FrameLayout.LayoutParams(w,h,Gravity.TOP|Gravity.LEFT);
        lp.leftMargin=x;lp.topMargin=y;return lp;
    }
    private TextView sceneText(String value,int size,int color,boolean bold,int lines){
        TextView t=text(value,14,color,bold);
        t.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,Math.max(1,size));
        t.setIncludeFontPadding(false);t.setMaxLines(lines);
        t.setEllipsize(android.text.TextUtils.TruncateAt.END);
        t.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
        return t;
    }
    private int sceneColor(){
        return galleryTint(galleryStyle);
    }
    private int sceneDuration(){return gallerySpeed==0?0:gallerySpeed==1?165:270;}
    private ImageView sceneImage(FrameLayout host){
        ImageView image=new ImageView(this);image.setScaleType(ImageView.ScaleType.CENTER_CROP);
        image.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->frameBackdrop(image));
        host.addView(image,new FrameLayout.LayoutParams(-1,-1));return image;
    }
    private void sceneShade(FrameLayout host,boolean bottom){
        View mask=new View(this);
        mask.setBackground(new GradientDrawable(bottom?GradientDrawable.Orientation.TOP_BOTTOM:GradientDrawable.Orientation.LEFT_RIGHT,
                bottom?new int[]{0x00080a0e,0x55080a0e,0xf9080a0e}:new int[]{0xf9080d14,0xaa080d14,0x08080d14}));
        host.addView(mask,new FrameLayout.LayoutParams(-1,-1));
    }
    private void buildShowcase(){
        if(!showingNewLayout()||galleryDataGeneration!=nativeCatalogGeneration||!showcase.isShown())return;
        int w=showcase.getWidth(),h=showcase.getHeight();
        if(w<64||h<64)return;
        clearScene();
        final boolean journal=galleryStyle==3,vertical=galleryStyle==2,grid=galleryStyle==1;

        // Scale against the visible canvas. At 4K this is real type, never a stretched text bitmap.
        int u=Math.max(1,Math.min(w/80,h/42)),gap=Math.max(3,u/2);
        float unit=Math.min(w/820f,h/435f);
        float type=unit*(galleryType==0?1f:galleryType==1?1.12f:1.25f);
        if(galleryStyle>=5){buildCollection(w,h,u,gap,type);return;}
        int pad=2*u,ink=journal?0xff1b2022:Color.WHITE;
        showcase.setBackgroundColor(journal?0xffeeede8:0xff0a0d12);
        int sx=journal?Math.round(w*.565f):pad,sw=w-sx-pad;
        int rows=grid?2:journal?5:1;
        int portraitLimit=Math.max(1,Math.round(h*.50f)-2*gap);
        int columns=journal?1:vertical?Math.max(6,Math.round(sw/(portraitLimit/1.66f+2*gap))):4;
        int cardW=sw/columns-2*gap;
        if(vertical)cardW=Math.max(1,Math.min(cardW,(int)(portraitLimit/1.66f)));
        int cardH=journal?(h-6*u)/rows-2*gap:vertical?Math.round(cardW*1.66f):
            Math.min(Math.round(cardW*9f/16f),(int)(h*(grid?.285f:.30f))-2*gap);
        cardH=Math.max(1,cardH);
        int shelfH=(cardH+2*gap)*rows,sy=h-shelfH-u;
        int topH=sy-4*u;
        FrameLayout hero=new FrameLayout(this);
        if(journal){hero.setBackground(shape(0xff181e24,16));hero.setClipToOutline(true);}
        showcase.addView(hero,journal?sceneBox(pad,pad,sx-2*pad,h-2*pad):sceneBox(0,0,w,sy));
        sceneBack=sceneImage(hero);sceneFront=sceneImage(hero);
        if(!journal)sceneShade(hero,false);
        sceneShade(hero,true);
        int heroHeight=journal?h-2*pad:topH;
        int heroWidth=journal?sx-2*pad:w;
        int titleSize=Math.max(1,Math.min(Math.round(type*(grid?28:journal?27:34)),heroHeight/5));
        int subSize=Math.min(Math.round(type*14),heroHeight/10);
        int small=Math.min(Math.round(type*12),heroHeight/9);
        int tw=journal?heroWidth-4*u:(int)(heroWidth*.63f);
        int tx=journal?2*u:pad+gap;
        int titleH=Math.round(titleSize*2.42f),metaH=Math.round(subSize*2.5f);
        int labelH=Math.round(small*1.6f);
        int total=titleH+labelH+metaH;
        int ty=Math.max(0,journal?heroHeight-total-2*u:(heroHeight-total)/2);
        sceneKind=sceneText("",small,journal?0xffffd69f:sceneColor(),true,1);
        sceneKind.setLetterSpacing(.1f);
        sceneTitle=sceneText("",titleSize,Color.WHITE,true,2);
        sceneTitle.setTypeface(Typeface.create(vertical||journal?"serif":grid?"sans-serif-condensed":"sans-serif",Typeface.BOLD));
        sceneMeta=sceneText("",subSize,0xffe6e8ec,false,2);
        hero.addView(sceneKind,sceneBox(tx,ty,tw,labelH));
        hero.addView(sceneTitle,sceneBox(tx,ty+labelH,tw,titleH));
        hero.addView(sceneMeta,sceneBox(tx,ty+labelH+titleH,tw,metaH));
        TextView section=sceneText(galleryHome?"Последние добавления":pageTitle.getText().toString(),Math.round(17*type),ink,true,1);
        int sectionY=journal?u:sy-4*u;
        showcase.addView(section,sceneBox(sx+gap,sectionY,sw-9*u,4*u));
        sceneNumber=sceneText("",Math.round(13*type),journal?0xff565c5e:0xffd6dbe2,true,1);
        sceneNumber.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);
        showcase.addView(sceneNumber,sceneBox(sx+sw-8*u,sectionY,7*u,4*u));
        buildShelf(!journal&&!grid,grid,columns,sx,sy,sw,shelfH,cardW,cardH,gap,type);
    }
    private void buildShelf(boolean horizontal,boolean grid,int columns,int sx,int sy,int sw,int shelfH,int cardW,int cardH,int gap,float type){
        int count=galleryData.length();
        shelfCards=new View[count];
        LinearLayout stack=new LinearLayout(this);
        stack.setOrientation(horizontal?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        FrameLayout viewport;
        if(horizontal){
            HorizontalScrollView strip=new HorizontalScrollView(this);
            strip.setHorizontalScrollBarEnabled(false);strip.setSmoothScrollingEnabled(gallerySpeed!=0);
            strip.addView(stack,new FrameLayout.LayoutParams(-2,-1));viewport=strip;
        }else{
            ScrollView scroll=new ScrollView(this);scroll.setVerticalScrollBarEnabled(false);
            scroll.setSmoothScrollingEnabled(gallerySpeed!=0);
            scroll.addView(stack,new FrameLayout.LayoutParams(-1,-2));viewport=scroll;
        }
        viewport.setFocusable(false);
        viewport.setDescendantFocusability(ViewGroup.FOCUS_AFTER_DESCENDANTS);
        showcase.addView(viewport,sceneBox(sx,sy,sw,shelfH));
        LinearLayout row=stack;
        FrameLayout first=null;
        int wanted=Math.min(count-1,galleryPosition);
        for(int i=0;i<count;i++){
            org.json.JSONObject item=galleryData.optJSONObject(i);
            if(item==null)continue;
            if(grid&&i%columns==0){
                row=new LinearLayout(this);stack.addView(row,new LinearLayout.LayoutParams(-1,cardH+2*gap));
            }
            FrameLayout card=sceneCard(item,i,cardW,cardH,gap,type);
            shelfCards[i]=card;
            final int index=i;
            card.setOnKeyListener((v,key,event)->
                catalogPageKey(v,key,event,index,horizontal?count:columns,count)||
                moveToGalleryMenu(index,key,event));
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(cardW,cardH);
            lp.setMargins(gap,gap,gap,gap);row.addView(card,lp);
            if(i==wanted||first==null)first=card;
        }
        if(first!=null){
            final FrameLayout target=first;
            target.post(()->{if(target.isShown() && !isFinishing() && !isDestroyed()){
                target.requestFocus();
                if(sceneTitle!=null && sceneTitle.length()==0 && !target.isFocused())
                    target.getOnFocusChangeListener().onFocusChange(target,true);
            }});
        }
    }
    private FrameLayout sceneCard(org.json.JSONObject item,int position,int width,int height,int gap,float type){
        String title=item.optString("title"),url=item.optString("url"),meta=item.optString("meta");
        boolean journal=galleryStyle==3||galleryStyle==7,vertical=galleryStyle==2||galleryStyle==6||galleryStyle==9;
        FrameLayout card=galleryCard(title,url,item.optString("image"),meta,galleryDataGeneration,false);
        // Keep the original click action, image request and accessibility label.
        galleryCards.remove(card);
        FrameLayout art=(FrameLayout)card.getChildAt(0);
        ImageView image=(ImageView)art.getChildAt(0);
        TextView label=(TextView)art.getChildAt(1);
        int stroke=Math.max(2,Math.round(2.5f*type)),padding=stroke+Math.max(1,gap/3);
        card.setPadding(padding,padding,padding,padding);
        android.graphics.drawable.StateListDrawable border=new android.graphics.drawable.StateListDrawable();
        GradientDrawable ring=shape(Color.TRANSPARENT,11);
        ring.setStroke(stroke,sceneColor());
        border.addState(new int[]{android.R.attr.state_focused},ring);
        border.addState(new int[]{android.R.attr.state_pressed},shape(sceneColor(),11));
        border.addState(new int[]{},shape(Color.TRANSPARENT,11));
        card.setBackground(border);
        int inset=Math.max(2,Math.round(7*type));
        int size=Math.max(1,Math.min(Math.round((journal?15:14)*type),height/4));
        label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,size);
        label.setIncludeFontPadding(false);
        label.setMaxLines(vertical?1:2);
        label.setPadding(inset,2*inset,inset,inset);
        if(vertical){
            // The frame encloses one focusable item. The artwork itself has no text overlay.
            int innerW=Math.max(1,width-2*padding),innerH=Math.max(1,height-2*padding);
            int caption=Math.max(1,innerH-Math.round(innerW*1.5f));
            int font=Math.max(1,Math.min(Math.round(11f*type),Math.round(caption*.61f)));
            art.removeView(label);
            art.setLayoutParams(sceneBox(0,0,innerW,Math.max(1,innerH-caption)));
            label.setBackground(null);
            label.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,font);
            label.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));
            label.setGravity(Gravity.CENTER);
            label.setPadding(0,Math.max(1,caption/12),0,0);
            label.setTextColor(new android.content.res.ColorStateList(
                new int[][]{{android.R.attr.state_focused},{}},new int[]{sceneColor(),0xffe4e7ed}));
            label.setDuplicateParentStateEnabled(true);
            label.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            card.addView(label,sceneBox(0,innerH-caption,innerW,caption));
        }else if(journal){
            int picW=Math.min((int)(width*.43f),Math.round((height-2*padding)*16f/9));
            art.setBackground(shape(galleryStyle==7?0xff36232e:0xfff9f8f5,9));
            image.setLayoutParams(sceneBox(0,0,picW,-1));
            label.setLayoutParams(sceneBox(picW,0,width-2*padding-picW,-1));
            label.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
            label.setPadding(inset,0,inset,0);
            label.setBackground(null);label.setTextColor(galleryStyle==7?0xffffedf0:0xff171b1e);
        }
        mazeCover(art,image,title,url,meta,vertical);
        card.setOnFocusChangeListener((v,on)->{
            v.animate().cancel();
            float scale=on&&!journal?1f+Math.min(.025f,gap*1f/Math.max(width,height)):1f;
            if(sceneDuration()>0)v.animate().scaleX(scale).scaleY(scale).setDuration(sceneDuration()/2).start();
            else{v.setScaleX(scale);v.setScaleY(scale);}
            if(!on||sceneTitle==null||galleryData==null)return;
            lastSceneCard=v;
            galleryPosition=position;
            cancelPreview();
            boolean initial=sceneTitle.length()==0;
            sceneKind.setText(titleFor(url).toUpperCase(java.util.Locale.ROOT));
            sceneTitle.setText(title);
            sceneMeta.setText(meta);
            sceneNumber.setText((position+1)+" / "+galleryData.length());
            chosenPoster=null;
            if(!galleryDynamic||sceneFront==null)return;
            pendingPreview=()->{
                pendingPreview=null;
                if(!v.isShown()||position!=galleryPosition||sceneFront==null)return;
                chosenPoster=image;previewPath=coverPath(url);
                showBackdrop(image);
            };
            if(initial||gallerySpeed==0)pendingPreview.run();
            else galleryClock.postDelayed(pendingPreview,160);
        });
        return card;
    }
    private void showBackdrop(ImageView source){
        if(!galleryDynamic||sceneFront==null||source!=chosenPoster||!showcase.isShown())return;
        android.graphics.drawable.Drawable drawable=source.getDrawable();
        Bitmap match=sceneCover(previewPath);
        if(match!=null)drawable=new android.graphics.drawable.BitmapDrawable(getResources(),match);
        if(drawable==sceneFront.getDrawable())return;
        if(drawable instanceof android.graphics.drawable.BitmapDrawable &&
                sceneFront.getDrawable() instanceof android.graphics.drawable.BitmapDrawable &&
                ((android.graphics.drawable.BitmapDrawable)drawable).getBitmap()==
                ((android.graphics.drawable.BitmapDrawable)sceneFront.getDrawable()).getBitmap())return;
        sceneBack.animate().cancel();sceneFront.animate().cancel();
        ImageView old=sceneFront;sceneFront=sceneBack;sceneBack=old;
        // Separate drawables share immutable pixels, never bounds or callbacks.
        sceneFront.setImageDrawable(drawable==null?null:drawable.getConstantState()!=null?
            drawable.getConstantState().newDrawable(getResources()):null);
        frameBackdrop(sceneFront);
        int ms=sceneDuration();
        if(ms==0||old.getDrawable()==null){
            sceneFront.setAlpha(1f);old.setAlpha(0f);old.setImageDrawable(null);
        }else{
            sceneFront.setAlpha(0f);sceneFront.animate().alpha(1f).setDuration(ms).start();
            old.animate().alpha(0f).setDuration(ms).withEndAction(()->{
                if(old!=sceneFront)old.setImageDrawable(null);
            }).start();
        }
    }
    private static void frameBackdrop(ImageView view){
        android.graphics.drawable.Drawable d=view.getDrawable();
        int w=view.getWidth(),h=view.getHeight();
        if(d==null||w<=0||h<=0||d.getIntrinsicWidth()<=0||d.getIntrinsicWidth()>=d.getIntrinsicHeight()){
            view.setScaleType(ImageView.ScaleType.CENTER_CROP);return;
        }
        // A portrait stays fully visible on the right of the preview.
        float iw=d.getIntrinsicWidth(),ih=d.getIntrinsicHeight(),scale=Math.min(w*.42f/iw,h*.91f/ih);
        android.graphics.Matrix matrix=new android.graphics.Matrix();
        matrix.setScale(scale,scale);
        matrix.postTranslate((w-iw*scale)*.93f,(h-ih*scale)*.5f);
        view.setScaleType(ImageView.ScaleType.MATRIX);
        view.setImageMatrix(matrix);
    }
    private void detailBackdrop(ScrollView scroll,Bitmap image){
        if(!galleryDynamic||scroll.getParent()!=nativeFilmDetailLayer)return;
        if(image.getWidth()<=image.getHeight()){
            int sample=image.getPixel(image.getWidth()/2,image.getHeight()/3);
            scroll.setBackground(new GradientDrawable(GradientDrawable.Orientation.TR_BL,
                new int[]{mixGallery(bg,sample,.32f),galleryMid,galleryEnd}));
            return;
        }
        android.graphics.drawable.BitmapDrawable art=new android.graphics.drawable.BitmapDrawable(getResources(),image){
            final android.graphics.RectF destination=new android.graphics.RectF();
            @Override public void draw(android.graphics.Canvas canvas){
                android.graphics.Rect bounds=getBounds();
                float scale=Math.min(bounds.width()/(float)image.getWidth(),bounds.height()/(float)image.getHeight());
                float dx=(bounds.width()-image.getWidth()*scale)*.5f,dy=(bounds.height()-image.getHeight()*scale)*.5f;
                destination.set(bounds.left+dx,bounds.top+dy,bounds.left+dx+image.getWidth()*scale,bounds.top+dy+image.getHeight()*scale);
                int saved=canvas.save();
                canvas.clipRect(bounds);
                canvas.drawBitmap(image,null,destination,getPaint());
                canvas.restoreToCount(saved);
            }
        };
        art.setFilterBitmap(true);
        GradientDrawable shade=new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{(bg&0xffffff)|0x86000000,(galleryMid&0xffffff)|0xc4000000,galleryEnd});
        scroll.setBackground(new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{new android.graphics.drawable.ColorDrawable(bg),art,shade}));
    }
    @Override protected void onDestroy(){
        forgetShowcase();
        galleryPauseHero();
        galleryClock.removeCallbacks(storeMissing);storeMissing.run();
        packPool.shutdownNow();
        mazePool.shutdownNow();
        keyTicket++;keyCheckPool.shutdownNow();
        posterMemory.evictAll();
        galleryPosterWaiters.clear();
        catalogImagePool.shutdownNow();
        super.onDestroy();
    }
