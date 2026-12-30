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
    private void buildMono150(int w,int h){
        ScrollView vertical=new ScrollView(this);
        vertical.setVerticalScrollBarEnabled(false);
        vertical.setFocusable(false);
        vertical.setClipToPadding(false);
        LinearLayout stack=new LinearLayout(this);
        stack.setOrientation(LinearLayout.VERTICAL);
        stack.setClipChildren(false);stack.setClipToPadding(false);
        int pad=Math.max(dp(12),w/36),gap=Math.max(dp(5),w/100);
        int width=Math.max(1,(w-2*pad-6*gap)/7);
        int height=galleryStyle==11?Math.round(width*1.5f):Math.round(width*9f/16f);
        stack.setPadding(pad,gap,pad,gap);
        vertical.addView(stack,new ScrollView.LayoutParams(-1,-2));
        showcase.addView(vertical,new FrameLayout.LayoutParams(-1,-1));
        shelfCards=new View[galleryData.length()];
        String[] kinds={"/serials/","/tv-show/","/films/","/cartoon/"};
        String[] names={"Сериалы","ТВ-передачи","Фильмы","Мультфильмы"};
        int[] routes={2,4,1,3};
        int rows=galleryHome?4:1;
        View first=null;
        for(int k=0;k<rows;k++){
            final int route=routes[k];
            LinearLayout header=new LinearLayout(this);
            header.setGravity(Gravity.CENTER_VERTICAL);
            TextView title=sceneText(galleryHome?names[k]:pageTitle.getText().toString(),Math.max(dp(16),w/65),Color.WHITE,true,1);
            header.addView(title,new LinearLayout.LayoutParams(0,dp(34),1));
            if(galleryHome){
                TextView all=sceneText("Смотреть все",Math.max(dp(11),w/100),0xffdddddd,false,1);
                all.setFocusable(true);all.setClickable(true);
                all.setOnClickListener(v->navigate(route));
                all.setOnFocusChangeListener((v,on)->v.setBackground(on?shape(0xff444444,6):null));
                header.addView(all,new LinearLayout.LayoutParams(-2,dp(34)));
            }
            stack.addView(header,new LinearLayout.LayoutParams(-1,-2));
            HorizontalScrollView scroll=new HorizontalScrollView(this);
            scroll.setHorizontalScrollBarEnabled(false);scroll.setFocusable(false);
            scroll.setClipToPadding(false);
            LinearLayout row=new LinearLayout(this);row.setClipChildren(false);
            scroll.addView(row,new FrameLayout.LayoutParams(-2,-2));
            stack.addView(scroll,new LinearLayout.LayoutParams(-1,-2));
            int count=0;
            for(int i=0;i<galleryData.length();i++){
                org.json.JSONObject item=galleryData.optJSONObject(i);
                if(item==null)continue;
                String url=item.optString("url"),path=Uri.parse(url).getPath();
                if(galleryHome&&(path==null||!path.startsWith(kinds[k])))continue;
                if(galleryHome&&count>=12)break;
                String name=item.optString("title"),meta=item.optString("meta");
                FrameLayout card=galleryCard(name,url,item.optString("image"),meta,galleryDataGeneration,false);
                galleryCards.remove(card);
                FrameLayout art=(FrameLayout)card.getChildAt(0);
                ImageView image=(ImageView)art.getChildAt(0);
                card.setPadding(0,0,0,0);
                card.setBackground(null);
                art.setBackground(shape(0xff171717,7));
                art.setClipToOutline(true);
                mazeCover(art,image,name,url,meta,galleryStyle==11);
                GradientDrawable border=shape(Color.TRANSPARENT,7);
                border.setStroke(Math.max(2,dp(2)),Color.WHITE);
                final int position=i;
                card.setOnFocusChangeListener((v,on)->{
                    card.setForeground(on?border:null);
                    if(!on)return;
                    lastSceneCard=card;galleryPosition=position;
                    cancelPreview();
                    chosenPoster=image;previewPath=coverPath(url);wideWanted=previewPath;
                    showBackdrop(image);
                    requestPersonalBackdrop(name,url,meta,null);
                    if(galleryStyle==11)requestPreviewWide(name,url,meta);
                });
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,height);
                lp.rightMargin=gap;lp.bottomMargin=gap;
                row.addView(card,lp);
                shelfCards[i]=card;
                if(first==null||i==galleryPosition)first=card;
                count++;
            }
            if(count==0){
                TextView empty=sceneText("Открыть каталог",dp(14),0xffbdbdbd,false,1);
                empty.setFocusable(true);empty.setOnClickListener(v->navigate(route));
                row.addView(empty,new LinearLayout.LayoutParams(width,height));
            }
        }
        if(first!=null){final View target=first;target.post(()->{if(target.isShown())target.requestFocus();});}
        if(sidebarPagination!=null&&galleryHome)sidebarPagination.setVisibility(View.GONE);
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
