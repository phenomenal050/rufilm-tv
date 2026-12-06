#!/usr/bin/env python3
"""Gallery Luxe: native presentation only. Keep all provider, playback and update logic."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(old,new):
    global s
    if s.count(old)!=1: raise SystemExit("Gallery Luxe anchor missing/ambiguous: "+old[:150])
    s=s.replace(old,new,1)

# One authoritative appearance: the enabled launcher alias (05-08).
once('private final int bg = Color.rgb(18,19,24), panel = Color.rgb(31,32,41),','private int bg = Color.rgb(18,19,24), panel = Color.rgb(31,32,41),')
once('    private void buildUi(){','    private void buildUi(){\n        gallerySyncPalette();')
once('root.setBackgroundColor(bg);','root.setBackground(galleryBackground());')
once('header.setBackgroundColor(bg);','header.setBackgroundColor(Color.TRANSPARENT);')
once('bar.setBackgroundColor(bg);','bar.setBackgroundColor(Color.TRANSPARENT);')
once('brandBox.addView(text("ТВОЙ ОНЛАЙН КИНОТЕАТР",9,0xffff7b86,true));','gallerySlogan=text("ТВОЙ ОНЛАЙН КИНОТЕАТР",9,accent,false);\n        brandBox.addView(gallerySlogan);')
once('private final String[] labels = {"Главная","Фильмы","Сериалы","Мультфильмы","ТВ","Трейлеры"};','private final String[] labels = {"Главная","Фильмы","Сериалы","Мультфильмы","ТВ передачи","Трейлеры"};')
once('b.setTextSize(10);\n            b.setSingleLine(true);','b.setTextSize(11);\n            b.setSingleLine(true);')
once('i==3?1.6f:1f','i==3?1.7f:i==4?1.5f:1f')
once('nav.addView(catalogFilterButton,new LinearLayout.LayoutParams(0,dp(38),1f));','nav.addView(catalogFilterButton,new LinearLayout.LayoutParams(0,dp(38),1f));\n        galleryFlatButton(catalogFilterButton,false);')
once('header.addView(search,sp);','header.addView(search,sp);\n        galleryFlatButton(search,false);\n        galleryFlatButton(moreButton,false);\n        galleryFlatButton(refreshButton,false);')
once('if(bold)t.setTypeface(Typeface.DEFAULT,Typeface.BOLD);','t.setTypeface(Typeface.create(bold?"sans-serif-medium":"sans-serif",Typeface.NORMAL));')
once('b.setTextColor(Color.WHITE);b.setBackground(shape(primary?accent:panel,13));','b.setTextColor(Color.WHITE);b.setTypeface(Typeface.create("sans-serif-medium",Typeface.NORMAL));\n        b.setBackgroundTintList(null);\n        galleryButtons.put(b,primary);\n        b.setBackground(galleryButtonBackground(primary));')
once('v.setScaleX(hasFocus ? 1.045f : 1.0f);\n            v.setScaleY(hasFocus ? 1.045f : 1.0f);\n            v.setElevation(hasFocus ? dp(8) : 0);\n            v.setBackground(shape(hasFocus ? accent : (primary ? accent : panel), 13));','v.setScaleX(hasFocus ? 1.025f : 1.0f);\n            v.setScaleY(hasFocus ? 1.025f : 1.0f);\n            v.setElevation(hasFocus ? dp(3) : 0);')
once('tabs[i].setTextColor(i==active?Color.WHITE:muted);\n            tabs[i].setBackground(shape(i==active?accent:panel,12));','galleryFlatButton(tabs[i],i==active);')
old_theme='''    private void showThemeDialog() {
        new AlertDialog.Builder(this).setTitle("Цвет оформления")
            .setSingleChoiceItems(themeNames, selectedTheme, (dialog, which) -> {
                selectedTheme = which; accent = themeColors[which];
                prefs.edit().putInt("theme_index", which).apply();
                applyTheme(true); dialog.dismiss();
            }).setNegativeButton("Закрыть", null).show();
    }'''
once(old_theme,'''    private void showThemeDialog() {
        showLauncherAppearance();
    }''')
once('if (rootLayout != null) rootLayout.setBackgroundColor(bg);','gallerySyncPalette();\n        galleryRefreshNativeStyle();')
once('getSharedPreferences("rufilm_tv_settings", MODE_PRIVATE).edit().putInt("launcher_appearance",chosen).apply();','getSharedPreferences("rufilm_tv_settings", MODE_PRIVATE).edit().putInt("launcher_appearance",chosen).apply();\n            applyTheme(false);')
# Native listing remains based on the existing already-rendered catalog data.
once('nativeCatalogLayer.setBackgroundColor(bg);','nativeCatalogLayer.setBackground(galleryBackground());')
once('nativeFilmDetailLayer.setBackgroundColor(bg);','nativeFilmDetailLayer.setBackground(galleryBackground());')
once('nativeCatalogScroll.addView(nativeCatalogGrid, new ScrollView.LayoutParams(-1, -2));','''galleryCatalogScroll=nativeCatalogScroll;
        LinearLayout galleryColumn=new LinearLayout(this);
        galleryColumn.setOrientation(LinearLayout.VERTICAL);
        galleryColumn.setClipChildren(false);
        galleryColumn.setClipToPadding(false);
        galleryHeroContainer=new LinearLayout(this);
        galleryHeroContainer.setOrientation(LinearLayout.VERTICAL);
        galleryHeroContainer.setVisibility(View.GONE);
        galleryHeroContainer.setClipChildren(false);
        galleryHeroContainer.setClipToPadding(false);
        galleryColumn.addView(galleryHeroContainer,new LinearLayout.LayoutParams(-1,-2));
        nativeCatalogGrid.setClipChildren(false);
        nativeCatalogGrid.setClipToPadding(false);
        galleryColumn.addView(nativeCatalogGrid,new LinearLayout.LayoutParams(-1,-2));
        nativeCatalogScroll.addView(galleryColumn,new ScrollView.LayoutParams(-1,-2));''')
once('                onNativeVkReloadPageStarted(url);','                galleryClearHero();\n                if (appTitleBar != null) appTitleBar.setVisibility(View.VISIBLE);\n                onNativeVkReloadPageStarted(url);')
once('        nativeCatalogGrid.removeAllViews();\n        TextView state = text("Загружаем каталог фильмов…",','        galleryClearHero();\n        nativeCatalogGrid.removeAllViews();\n        galleryColumns=5;\n        nativeCatalogGrid.setColumnCount(galleryColumns);\n        TextView state = text("Загружаем каталог…",')
once('''                nativeCatalogGrid.removeAllViews();
                if (items.length() == 0) {''','''                nativeCatalogGrid.removeAllViews();
                galleryClearHero();
                boolean home=galleryIsHome(requestedCatalogUrl);
                int screenDp=(int)(getResources().getDisplayMetrics().widthPixels/getResources().getDisplayMetrics().density);
                galleryColumns=screenDp<520?2:home?4:5;
                nativeCatalogGrid.setColumnCount(galleryColumns);
                if(home && items.length()>0) galleryBuildHero(items,generation);
                if (items.length() == 0) {''')
if s.count('GridLayout.spec(0, 5)')!=3: raise SystemExit("Gallery grid span count changed")
s=s.replace('GridLayout.spec(0, 5)','GridLayout.spec(0, galleryColumns)')
once('''                if (nativeCatalogGrid.getParent() instanceof ScrollView)
                    ((ScrollView)nativeCatalogGrid.getParent()).scrollTo(0,0);
                if (nativeCatalogGrid.getChildCount() > 0) nativeCatalogGrid.getChildAt(0).requestFocus();''','''                if (galleryCatalogScroll != null) galleryCatalogScroll.scrollTo(0,0);
                if (home) {
                    if (appTitleBar != null) appTitleBar.setVisibility(View.GONE);
                    if(tabs[0]!=null) tabs[0].requestFocus();
                    galleryScheduleHero();
                } else if (nativeCatalogGrid.getChildCount() > 0) {
                    nativeCatalogGrid.getChildAt(0).requestFocus();
                }''')
# Preserve the existing thumbnail-loading network code unchanged. Only share the result
# among views for the same image and generation; no extra source queries or player changes.
start=s.index('    private void addNativeFilmCard(String title, String target, String imageUrl, String meta, int generation) {')
end=s.index('\n    }\n',start)+len('\n    }\n')
old=s[start:end]
load_start=old.index('        if (imageUrl != null && (imageUrl.startsWith("https://") || imageUrl.startsWith("http://"))) {')
loader=old[load_start:old.rindex('\n    }')]
old_result='''                if (result != null) runOnUiThread(() -> {
                    if (generation == nativeCatalogGeneration && poster.getParent() != null) poster.setImageBitmap(result);
                });'''
if loader.count(old_result)!=1: raise SystemExit("Thumbnail loader completion anchor missing")
loader=loader.replace(old_result,'''                runOnUiThread(() -> {
                    java.util.ArrayList<java.lang.ref.WeakReference<ImageView>> completedTargets=galleryPosterWaiters.remove(requestKey);
                    if(result==null || completedTargets==null || generation!=nativeCatalogGeneration)return;
                    for(java.lang.ref.WeakReference<ImageView> ref:completedTargets){
                        ImageView image=ref.get();
                        if(image!=null && image.getParent()!=null)image.setImageBitmap(result);
                    }
                });''')
loader=loader.replace('            catalogImagePool.execute(() -> {','''            final String requestKey=generation+":"+imageUrl;
            java.util.ArrayList<java.lang.ref.WeakReference<ImageView>> targets=galleryPosterWaiters.get(requestKey);
            if(targets!=null){targets.add(new java.lang.ref.WeakReference<>(poster));return;}
            targets=new java.util.ArrayList<>();
            targets.add(new java.lang.ref.WeakReference<>(poster));
            galleryPosterWaiters.put(requestKey,targets);
            catalogImagePool.execute(() -> {''',1)
new_card=r'''    private void addNativeFilmCard(String title,String target,String imageUrl,String meta,int generation){
        int screen=getResources().getDisplayMetrics().widthPixels;
        int width=Math.max(dp(84),(screen-dp(28)-dp(10)*galleryColumns)/galleryColumns);
        FrameLayout card=galleryCard(title,target,imageUrl,meta,generation,false);
        GridLayout.LayoutParams lp=new GridLayout.LayoutParams();
        lp.width=width;lp.height=Math.round(width*9f/16f);
        lp.setMargins(dp(5),dp(5),dp(5),dp(8));
        nativeCatalogGrid.addView(card,lp);
    }

    private FrameLayout galleryCard(String title,String target,String imageUrl,String meta,int generation,boolean featured){
        FrameLayout card=new FrameLayout(this);
        galleryCards.put(card,Boolean.TRUE);
        card.setBackground(galleryCardBackground());
        card.setPadding(dp(2),dp(2),dp(2),dp(2));
        card.setFocusable(true);
        card.setFocusableInTouchMode(true);
        card.setClickable(true);
        card.setContentDescription(title+(meta==null||meta.isEmpty()?"":", "+meta));
        card.setOnFocusChangeListener((v,focused)->{
            v.setScaleX(focused?1.025f:1f);v.setScaleY(focused?1.025f:1f);
            v.setElevation(focused?dp(4):0);
        });
        card.setOnClickListener(v->{
            selectedNativeFilmPoster=imageUrl==null?"":imageUrl;
            selectedNativeFilmTitle=title==null?"":title;
            galleryClearHero();
            if(nativeCatalogLayer!=null)nativeCatalogLayer.setVisibility(View.GONE);
            if(web!=null&&target!=null&&target.startsWith(BASE)){
                web.setVisibility(View.INVISIBLE);web.loadUrl(target);
            }
        });
        FrameLayout art=new FrameLayout(this);
        art.setBackground(shape(0xff10161a,9));art.setClipToOutline(true);
        card.addView(art,new FrameLayout.LayoutParams(-1,-1));
        ImageView poster=new ImageView(this);
        poster.setScaleType(ImageView.ScaleType.CENTER_CROP);
        art.addView(poster,new FrameLayout.LayoutParams(-1,-1));
        TextView name=text(title,featured?21:13,Color.WHITE,true);
        name.setGravity(Gravity.BOTTOM|Gravity.START);
        name.setMaxLines(2);
        name.setEllipsize(android.text.TextUtils.TruncateAt.END);
        name.setPadding(dp(featured?14:9),dp(featured?27:16),dp(8),dp(featured?13:8));
        name.setBackground(new GradientDrawable(GradientDrawable.Orientation.TOP_BOTTOM,
            new int[]{0x00000000,0xb8000000,0xef08090b}));
        art.addView(name,new FrameLayout.LayoutParams(-1,-2,Gravity.BOTTOM));
        galleryLoadPoster(poster,imageUrl,generation);
        return card;
    }

    private void galleryLoadPoster(ImageView poster,String imageUrl,int generation){
'''+loader+'\n    }\n'
s=s[:start]+new_card+s[end:]

# Detail poster grows 15% on TV, responsive on narrower phone screens.
once('''        poster.setBackground(shape(panel, 12));
        hero.addView(poster, new LinearLayout.LayoutParams(dp(311), dp(175)));''','''        int usableWidth=Math.max(dp(160),getResources().getDisplayMetrics().widthPixels-dp(64));
        boolean narrow=usableWidth<dp(650);
        int posterWidth=Math.min(dp(358),narrow?usableWidth:usableWidth/2);
        int posterHeight=Math.round(posterWidth*9f/16f);
        if(narrow)hero.setOrientation(LinearLayout.VERTICAL);
        FrameLayout posterFrame=new FrameLayout(this);
        galleryCards.put(posterFrame,Boolean.TRUE);
        posterFrame.setBackground(galleryCardBackground());
        posterFrame.setPadding(dp(2),dp(2),dp(2),dp(2));
        poster.setBackground(shape(panel,9));poster.setClipToOutline(true);
        posterFrame.addView(poster,new FrameLayout.LayoutParams(-1,-1));
        hero.addView(posterFrame,new LinearLayout.LayoutParams(posterWidth,posterHeight));''')
once('''        info.setPadding(dp(26), dp(8), 0, 0);
        hero.addView(info, new LinearLayout.LayoutParams(0, -2, 1));''','''        info.setPadding(narrow?0:dp(26),dp(narrow?16:8),0,0);
        hero.addView(info,narrow?new LinearLayout.LayoutParams(-1,-2):new LinearLayout.LayoutParams(0,-2,1));''')
# Stop the auto-scroll while paused; restart only for visible Home.
once('    @Override protected void onPause(){','    @Override protected void onPause(){\n        galleryPauseHero();')
once('    @Override protected void onResume(){','    @Override protected void onResume(){\n        galleryScheduleHero();')
# The artwork and all playback methods stay unchanged. These new methods concern
# native layouts, focus, theme state, and existing catalog metadata only.
methods=r'''
    private TextView gallerySlogan;
    private int galleryColumns=5;
    private int galleryMid=0xff0b1116, galleryEnd=0xff142728, galleryEdge=0xff29615e, galleryLight=0xffa2e0d9;
    private final java.util.WeakHashMap<Button,Boolean> galleryButtons=new java.util.WeakHashMap<>();
    private final java.util.WeakHashMap<Button,Boolean> galleryFlat=new java.util.WeakHashMap<>();
    private final java.util.WeakHashMap<View,Boolean> galleryCards=new java.util.WeakHashMap<>();
    private final java.util.HashMap<String,java.util.ArrayList<java.lang.ref.WeakReference<ImageView>>> galleryPosterWaiters=new java.util.HashMap<>();
    private ScrollView galleryCatalogScroll;
    private LinearLayout galleryHeroContainer, galleryHeroStrip;
    private HorizontalScrollView galleryHeroScroll;
    private final android.os.Handler galleryClock=new android.os.Handler(android.os.Looper.getMainLooper());
    private final Runnable galleryTick=new Runnable(){
        @Override public void run(){
            if(!galleryHeroAvailable())return;
            android.graphics.Rect visible=new android.graphics.Rect();
            if(hasWindowFocus() && !galleryHeroScroll.hasFocus() &&
                    galleryHeroScroll.getLocalVisibleRect(visible) &&
                    visible.height()>=galleryHeroScroll.getHeight()*0.75f){
                int max=Math.max(0,galleryHeroStrip.getWidth()-galleryHeroScroll.getWidth());
                int current=galleryHeroScroll.getScrollX();
                if(max>0){
                    int next=current>=max-dp(4)?0:Math.min(max,current+galleryHeroScroll.getWidth());
                    galleryHeroScroll.smoothScrollTo(next,0);
                }
            }
            galleryClock.postDelayed(this,15000L);
        }
    };

    private void gallerySyncPalette(){
        int i=currentLauncherAppearance();
        if(i==1){
            bg=0xff1b1813;galleryMid=0xff111114;galleryEnd=0xff30291e;
            panel=0xff29251e;accent=0xffdcb866;galleryEdge=0xff6f5938;galleryLight=0xffeee0bd;
        }else if(i==2){
            bg=0xff20262c;galleryMid=0xff101419;galleryEnd=0xff28323b;
            panel=0xff272e35;accent=0xffc5cdd8;galleryEdge=0xff596774;galleryLight=0xffedf1f4;
        }else if(i==3){
            bg=0xff220e17;galleryMid=0xff140e13;galleryEnd=0xff35131f;
            panel=0xff301923;accent=0xffee3658;galleryEdge=0xff783149;galleryLight=0xfff3a7b5;
        }else{
            bg=0xff081b1e;galleryMid=0xff0a1116;galleryEnd=0xff123234;
            panel=0xff122a2c;accent=0xff12d6cb;galleryEdge=0xff29615e;galleryLight=0xffa2e0d9;
        }
        muted=0xffb5bbc3;
    }

    private GradientDrawable galleryBackground(){
        return new GradientDrawable(GradientDrawable.Orientation.TL_BR,new int[]{bg,galleryMid,galleryEnd});
    }

    private GradientDrawable galleryGradient(int radius,int... colors){
        GradientDrawable d=new GradientDrawable(GradientDrawable.Orientation.TL_BR,colors);
        d.setCornerRadius(dp(radius));return d;
    }

    private android.graphics.drawable.LayerDrawable galleryRim(boolean focused,boolean primary,int radius){
        int edge=focused?accent:galleryEdge;
        GradientDrawable outer=galleryGradient(radius,focused?galleryLight:galleryEdge,edge,focused?galleryLight:accent);
        GradientDrawable inner=galleryGradient(radius-1,primary?panel:bg,primary?galleryEnd:galleryMid);
        android.graphics.drawable.LayerDrawable result=new android.graphics.drawable.LayerDrawable(
            new android.graphics.drawable.Drawable[]{outer,inner});
        int inset=dp(focused?2:1);
        result.setLayerInset(1,inset,inset,inset,inset);
        return result;
    }

    private android.graphics.drawable.StateListDrawable galleryButtonBackground(boolean primary){
        android.graphics.drawable.StateListDrawable states=new android.graphics.drawable.StateListDrawable();
        states.addState(new int[]{-android.R.attr.state_enabled},galleryGradient(10,0xff25272b,0xff17191c));
        states.addState(new int[]{android.R.attr.state_pressed},galleryRim(true,true,10));
        states.addState(new int[]{android.R.attr.state_focused},galleryRim(true,primary,10));
        states.addState(new int[]{},galleryRim(false,primary,10));
        return states;
    }

    private android.graphics.drawable.StateListDrawable galleryCardBackground(){
        android.graphics.drawable.StateListDrawable states=new android.graphics.drawable.StateListDrawable();
        states.addState(new int[]{android.R.attr.state_focused},galleryGradient(11,galleryLight,accent,galleryLight));
        states.addState(new int[]{},galleryGradient(11,galleryEdge,accent,galleryEdge));
        return states;
    }

    private android.graphics.drawable.Drawable galleryUnderline(){
        GradientDrawable line=galleryGradient(1,galleryEdge,accent,galleryLight);
        android.graphics.drawable.LayerDrawable d=new android.graphics.drawable.LayerDrawable(new android.graphics.drawable.Drawable[]{line});
        d.setLayerGravity(0,Gravity.BOTTOM|Gravity.FILL_HORIZONTAL);
        d.setLayerHeight(0,dp(2));
        d.setLayerInset(0,dp(5),0,dp(5),0);
        return d;
    }

    private void galleryFlatButton(Button b,boolean activeTab){
        if(b==null)return;
        galleryFlat.put(b,activeTab);
        android.graphics.drawable.StateListDrawable states=new android.graphics.drawable.StateListDrawable();
        states.addState(new int[]{android.R.attr.state_focused},galleryUnderline());
        states.addState(new int[]{android.R.attr.state_pressed},galleryUnderline());
        states.addState(new int[]{},activeTab?galleryUnderline():new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
        b.setBackground(states);
        b.setTextColor(new android.content.res.ColorStateList(
            new int[][]{new int[]{android.R.attr.state_focused},new int[]{}},
            new int[]{accent,activeTab?accent:0xffd3d7dc}));
    }

    private void galleryRefreshNativeStyle(){
        if(rootLayout!=null)rootLayout.setBackground(galleryBackground());
        if(nativeCatalogLayer!=null)nativeCatalogLayer.setBackground(galleryBackground());
        if(nativeFilmDetailLayer!=null)nativeFilmDetailLayer.setBackground(galleryBackground());
        if(gallerySlogan!=null)gallerySlogan.setTextColor(accent);
        if(loading!=null)loading.setTextColor(accent);
        for(java.util.Map.Entry<Button,Boolean> e:new java.util.ArrayList<>(galleryButtons.entrySet())){
            Button b=e.getKey();if(b!=null && !galleryFlat.containsKey(b))
                b.setBackground(galleryButtonBackground(Boolean.TRUE.equals(e.getValue())));
        }
        for(java.util.Map.Entry<Button,Boolean> e:new java.util.ArrayList<>(galleryFlat.entrySet()))
            galleryFlatButton(e.getKey(),Boolean.TRUE.equals(e.getValue()));
        for(View v:new java.util.ArrayList<>(galleryCards.keySet()))if(v!=null)v.setBackground(galleryCardBackground());
    }

    private boolean galleryIsHome(String url){
        if(url==null)return false;
        try{
            Uri u=Uri.parse(url);String path=u.getPath();
            return (path==null||path.isEmpty()||"/".equals(path)) &&
                u.getQueryParameter("page")==null && u.getQueryParameter("p")==null &&
                u.getQueryParameter("cstart")==null && u.getQueryParameter("do")==null;
        }catch(Exception ignored){return false;}
    }

    private void galleryBuildHero(org.json.JSONArray items,int generation){
        if(galleryHeroContainer==null)return;
        java.util.ArrayList<org.json.JSONObject> eligible=new java.util.ArrayList<>();
        org.json.JSONObject firstSerial=null,firstTv=null;
        for(int i=0;i<items.length();i++){
            org.json.JSONObject item=items.optJSONObject(i);if(item==null)continue;
            String path=Uri.parse(item.optString("url","")).getPath();
            if(path==null)continue;
            if(path.startsWith("/serials/")){
                if(firstSerial==null)firstSerial=item;
            }else if(path.startsWith("/tv-show/")){
                if(firstTv==null)firstTv=item;
            }else continue;
            if(eligible.size()<8)eligible.add(item);
        }
        if(eligible.isEmpty())return;
        // Only the available catalogue is used. Never fabricate missing titles or dates.
        // Put the first series and TV programme in the first pair if both are available.
        java.util.ArrayList<org.json.JSONObject> ordered=new java.util.ArrayList<>();
        if(firstSerial!=null&&firstTv!=null){
            if(eligible.get(0)==firstTv){ordered.add(firstTv);ordered.add(firstSerial);}
            else {ordered.add(firstSerial);ordered.add(firstTv);}
        }
        for(org.json.JSONObject item:eligible)
            if(!ordered.contains(item)&&ordered.size()<8)ordered.add(item);
        if(ordered.isEmpty())return;
        TextView heading=text("Новые сериалы и ТВ передачи",20,Color.WHITE,true);
        heading.setPadding(dp(5),dp(3),0,dp(8));
        galleryHeroContainer.addView(heading,new LinearLayout.LayoutParams(-1,-2));
        galleryHeroScroll=new HorizontalScrollView(this);
        galleryHeroScroll.setHorizontalScrollBarEnabled(false);
        galleryHeroScroll.setFillViewport(false);
        galleryHeroScroll.setClipChildren(false);
        galleryHeroScroll.setClipToPadding(false);
        galleryHeroScroll.setFocusable(false);
        galleryHeroScroll.setDescendantFocusability(ViewGroup.FOCUS_AFTER_DESCENDANTS);
        galleryHeroStrip=new LinearLayout(this);
        galleryHeroStrip.setOrientation(LinearLayout.HORIZONTAL);
        galleryHeroStrip.setClipChildren(false);
        galleryHeroStrip.setClipToPadding(false);
        int available=getResources().getDisplayMetrics().widthPixels-dp(28);
        int width=Math.max(dp(100),(available-dp(20))/2);
        for(org.json.JSONObject item:ordered){
            FrameLayout card=galleryCard(item.optString("title"),item.optString("url"),item.optString("image"),item.optString("meta"),generation,true);
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,Math.round(width*9f/16f));
            lp.setMargins(dp(5),dp(5),dp(5),dp(8));
            galleryHeroStrip.addView(card,lp);
        }
        galleryHeroScroll.addView(galleryHeroStrip,new FrameLayout.LayoutParams(-2,-2));
        galleryHeroContainer.addView(galleryHeroScroll,new LinearLayout.LayoutParams(-1,-2));
        TextView latest=text("Последние добавления",18,Color.WHITE,true);
        latest.setPadding(dp(5),dp(12),0,dp(4));
        galleryHeroContainer.addView(latest,new LinearLayout.LayoutParams(-1,-2));
        galleryHeroContainer.setVisibility(View.VISIBLE);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_HERO cards="+ordered.size()+" intervalMs=15000");
    }

    private boolean galleryHeroAvailable(){
        return galleryHeroScroll!=null&&galleryHeroStrip!=null&&galleryHeroStrip.getChildCount()>2&&
            nativeCatalogLayer!=null&&nativeCatalogLayer.getVisibility()==View.VISIBLE&&
            galleryHeroContainer!=null&&galleryHeroContainer.isShown()&&
            web!=null&&galleryIsHome(web.getUrl());
    }

    private void galleryPauseHero(){galleryClock.removeCallbacks(galleryTick);}
    private void galleryScheduleHero(){
        galleryPauseHero();
        if(galleryHeroAvailable())galleryClock.postDelayed(galleryTick,15000L);
    }
    private void galleryClearHero(){
        galleryPauseHero();
        galleryHeroScroll=null;galleryHeroStrip=null;
        if(galleryHeroContainer!=null){galleryHeroContainer.removeAllViews();galleryHeroContainer.setVisibility(View.GONE);}
    }

'''
once('    private GradientDrawable shape(int color,int radius) {',methods+'    private GradientDrawable shape(int color,int radius) {')
# Keep all existing UI and playback call sites. Native selection buttons are built by
# the common button factory, including Alloha dropdowns and the combined episode grid.
assert 'dp(358)' in s and '15000L' in s and 'galleryFlatButton(tabs[i],i==active)' in s
p.write_text(s,encoding="utf-8")
print("Gallery Luxe applied: four linked palettes, 16:9 native cards, Home carousel, common season/episode styling and responsive +15% detail poster.")
