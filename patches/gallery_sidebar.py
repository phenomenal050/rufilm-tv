#!/usr/bin/env python3
"""Isolated Gallery concept 1: sidebar, 7-column catalog, focus and provider icons."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Sidebar anchor missing or ambiguous: "+a[:160]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)
def all_required(a,b):
    global s
    if a not in s: raise SystemExit("Sidebar anchor missing: "+a[:160])
    s=s.replace(a,b)
once("        setContentView(root);updateTabs();applyTheme(false);", """        // Move the existing navigation and brand, preserving route callbacks.
        header.removeView(nav);
        header.removeView(brandBox);
        nav.setOrientation(LinearLayout.VERTICAL);
        nav.setGravity(Gravity.TOP);
        nav.setPadding(0,dp(8),0,0);
        final int[] sidebarIcons={R.drawable.rf_nav_home,R.drawable.rf_nav_films,R.drawable.rf_nav_series,R.drawable.rf_nav_cartoon,R.drawable.rf_nav_tv,R.drawable.rf_nav_trailer};
        for(int i=0;i<labels.length;i++){
            if(tabs[i]==null){
                final int index=i;
                Button tab=button(labels[i],false);
                tabs[i]=tab;
                tab.setOnClickListener(v->navigate(index));
                nav.addView(tab,Math.min(i,nav.getChildCount()));
            }
            Button tab=tabs[i];
            final int menuIndex=i;
            tab.setOnClickListener(v->{galleryCatalogPages.clear();navigate(menuIndex);});
            sidebarMenuButton(tab,labels[i],sidebarIcons[Math.min(i,sidebarIcons.length-1)]);
            LinearLayout.LayoutParams tlp=new LinearLayout.LayoutParams(-1,dp(36));
            tlp.bottomMargin=dp(3);
            tab.setLayoutParams(tlp);
        }
        sidebarMenuButton(catalogFilterButton,"Фильтр",R.drawable.rf_nav_filter);
        LinearLayout.LayoutParams filterParams=new LinearLayout.LayoutParams(-1,dp(36));
        filterParams.bottomMargin=dp(3);
        catalogFilterButton.setLayoutParams(filterParams);
        LinearLayout side=new LinearLayout(this);
        side.setOrientation(LinearLayout.VERTICAL);
        side.setPadding(dp(8),dp(12),dp(8),dp(8));
        side.setBackgroundColor(bg);
        side.setClipChildren(true);
        side.setClipToPadding(true);
        sidebarLogo=new SidebarLogo();
        sidebarLogo.setContentDescription("RUFILM TV. ТВОЙ ОНЛАЙН КИНОТЕАТР");
        side.addView(sidebarLogo,new LinearLayout.LayoutParams(-1,dp(56)));
        View brandRule=new View(this);
        brandRule.setBackgroundColor(0x304f858b);
        LinearLayout.LayoutParams ruleParams=new LinearLayout.LayoutParams(-1,dp(1));
        ruleParams.setMargins(dp(6),dp(5),dp(6),dp(3));
        side.addView(brandRule,ruleParams);
        side.addView(nav,new LinearLayout.LayoutParams(-1,-2));
        // Move the original buttons, rather than creating duplicates: listeners and state survive.
        LinearLayout toolsMenu=new LinearLayout(this);
        toolsMenu.setOrientation(LinearLayout.VERTICAL);
        toolsMenu.setPadding(0,dp(6),0,0);
        toolsMenu.setClipChildren(false);
        toolsMenu.setClipToPadding(false);
        Button[] actions={search,refreshButton,moreButton};
        String[] actionLabels={"Поиск","Обновить","Ещё"};
        int[] actionIcons={R.drawable.rf_nav_search,R.drawable.rf_nav_refresh,R.drawable.rf_nav_more};
        for(int i=0;i<actions.length;i++){
            Button action=actions[i];
            if(action.getParent() instanceof ViewGroup)((ViewGroup)action.getParent()).removeView(action);
            sidebarMenuButton(action,actionLabels[i],actionIcons[i]);
            LinearLayout.LayoutParams actionParams=new LinearLayout.LayoutParams(-1,dp(36));
            actionParams.bottomMargin=dp(3);
            toolsMenu.addView(action,actionParams);
        }
        side.addView(toolsMenu,new LinearLayout.LayoutParams(-1,-2));
        // Keep the existing header attached for lifecycle callbacks; collapse when it is empty.
        if(header.getChildCount()==0)header.setVisibility(View.GONE);
        ScrollView rail=new ScrollView(this);
        rail.setFillViewport(true);
        rail.setVerticalScrollBarEnabled(false);
        rail.setFocusable(false);
        rail.setClipChildren(true);
        rail.setClipToPadding(true);
        rail.addView(side,new ScrollView.LayoutParams(-1,-2));
        LinearLayout shell=new LinearLayout(this);
        shell.setOrientation(LinearLayout.HORIZONTAL);
        shell.setBackground(galleryBackground());
        shell.setClipChildren(false);
        shell.addView(rail,new LinearLayout.LayoutParams(sidebarWidth(),-1));
        shell.addView(root,new LinearLayout.LayoutParams(0,-1,1));
        rootLayout=shell;
        setContentView(shell);updateTabs();applyTheme(false);""")
once("    private int galleryColumns=5;", """    private int sidebarWidth(){
        int screen=getResources().getDisplayMetrics().widthPixels;
        return Math.min(dp(150),Math.max(dp(116),screen/8));
    }
    private int sidebarContentWidth(){
        return Math.max(dp(180),getResources().getDisplayMetrics().widthPixels-sidebarWidth());
    }
    private int galleryColumns=7;""")
once("galleryColumns=5;\n        nativeCatalogGrid.setColumnCount(galleryColumns);","galleryColumns=7;\n        nativeCatalogGrid.setColumnCount(galleryColumns);")
once("galleryColumns=screenDp<520?2:home?4:5;","galleryColumns=screenDp<520?2:7;")
once("int screen=getResources().getDisplayMetrics().widthPixels;\n        int width=Math.max(dp(84),(screen-dp(28)-dp(10)*galleryColumns)/galleryColumns);","int screen=sidebarContentWidth();\n        int width=Math.max(dp(30),(screen-dp(28)-dp(10)*galleryColumns)/galleryColumns);")
once("int available=getResources().getDisplayMetrics().widthPixels-dp(28);","int available=sidebarContentWidth()-dp(28);")
once("int usableWidth=Math.max(dp(160),getResources().getDisplayMetrics().widthPixels-dp(64));","int usableWidth=Math.max(dp(160),sidebarContentWidth()-dp(64));")
once("int posterWidth=Math.min(dp(537),narrow?usableWidth:Math.round(usableWidth*0.60f));","int posterWidth=Math.min(dp(537),narrow?usableWidth:Math.round(usableWidth*0.48f));")
once("        info.setPadding(0,dp(4),narrow?0:dp(22),0);","        info.setPadding(narrow?0:dp(22),dp(4),0,0);")
once("        if(narrow){artworkParams.topMargin=dp(18);}\n        hero.addView(posterFrame,artworkParams);","        if(narrow){artworkParams.bottomMargin=dp(18);}\n        hero.addView(posterFrame,0,artworkParams);")
# Source/episode rows span the complete detail width, below the hero.
once("            loadNativeEpisodeButtons(info);\n            loadNativePlayerFrameButtons(info);","            loadNativeEpisodeButtons(page);\n            loadNativePlayerFrameButtons(page);")
all_required("Math.max(dp(960),getResources().getDisplayMetrics().widthPixels)","sidebarContentWidth()")
all_required("Math.max(dp(960),r-l)","Math.max(1,r-l)")
all_required("hasFocus ? 1.025f : 1.0f","hasFocus ? 1.04f : 1.0f")
all_required("focused?1.025f:1f","focused?1.04f:1f")
once("int inset=dp(focused?2:1);","int inset=dp(focused?4:1);")
once("card.setPadding(dp(2),dp(2),dp(2),dp(2));","card.setPadding(dp(4),dp(4),dp(4),dp(4));")
once("v.setElevation(focused?dp(4):0);","v.setElevation(focused?dp(10):0);")
once("states.addState(new int[]{android.R.attr.state_focused},galleryUnderline());\n        states.addState(new int[]{android.R.attr.state_pressed},galleryUnderline());\n        states.addState(new int[]{},activeTab?galleryUnderline():new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));","states.addState(new int[]{android.R.attr.state_focused},sidebarMenuBackground(true,activeTab));\n        states.addState(new int[]{android.R.attr.state_pressed},sidebarMenuBackground(true,activeTab));\n        states.addState(new int[]{},activeTab?sidebarMenuBackground(false,true):new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));")
once("new int[]{accent,activeTab?accent:0xffd3d7dc}));","new int[]{Color.WHITE,activeTab?accent:0xffd3d7dc}));\n        b.setCompoundDrawableTintList(b.getTextColors());")
once("        if(gallerySlogan!=null)gallerySlogan.setTextColor(accent);","        if(gallerySlogan!=null)gallerySlogan.setTextColor(accent);\n        if(sidebarLogo!=null)sidebarLogo.invalidate();")
once("    private int sidebarWidth(){","""    private SidebarLogo sidebarLogo;
    private class SidebarLogo extends View {
        private final android.graphics.Paint paint=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        SidebarLogo(){super(MainActivity.this);}
        @Override protected void onDraw(android.graphics.Canvas c){
            super.onDraw(c);
            float x=dp(6),w=getWidth()-2*x;
            if(w<=0)return;
            float mark=Math.min(dp(30),w*.24f),top=(getHeight()-mark)/2f;
            float corner=mark*.24f;
            paint.setShader(null);
            paint.setStyle(android.graphics.Paint.Style.FILL);
            paint.setColor((accent&0x00ffffff)|0x22000000);
            c.drawRoundRect(x,top,x+mark,top+mark,corner,corner,paint);
            paint.setStyle(android.graphics.Paint.Style.STROKE);
            paint.setStrokeWidth(Math.max(1f,dp(1)));
            paint.setColor(accent);
            c.drawRoundRect(x,top,x+mark,top+mark,corner,corner,paint);
            paint.setStyle(android.graphics.Paint.Style.FILL);
            android.graphics.Path triangle=new android.graphics.Path();
            triangle.moveTo(x+mark*.36f,top+mark*.23f);
            triangle.lineTo(x+mark*.36f,top+mark*.77f);
            triangle.lineTo(x+mark*.77f,top+mark*.50f);
            triangle.close();paint.setColor(accent);c.drawPath(triangle,paint);
            float tx=x+mark+dp(6),available=w-mark-dp(6);
            if(available<=0)return;
            android.graphics.Typeface titleFace=android.graphics.Typeface.create("sans-serif-medium",android.graphics.Typeface.NORMAL);
            android.graphics.Typeface sloganFace=android.graphics.Typeface.create("sans-serif-condensed",android.graphics.Typeface.NORMAL);
            String title="RUFILM TV",slogan="ТВОЙ ОНЛАЙН КИНОТЕАТР";
            paint.setTextScaleX(1f);
            // Measure vector outlines at a large reference size, then scale uniformly.
            // This avoids integer text-bound rounding at the small TV logo size.
            final float unit=100f;
            android.graphics.Path titleWhite=new android.graphics.Path(),titleAccent=new android.graphics.Path(),tagPath=new android.graphics.Path(),titlePath=new android.graphics.Path();
            paint.setTypeface(titleFace);paint.setTextSize(unit);
            paint.getTextPath("RUFILM",0,6,0,0,titleWhite);
            paint.getTextPath("TV",0,2,paint.measureText("RUFILM "),0,titleAccent);
            titlePath.addPath(titleWhite);titlePath.addPath(titleAccent);
            android.graphics.RectF tb=new android.graphics.RectF(),sb=new android.graphics.RectF();
            titlePath.computeBounds(tb,true);
            paint.setTypeface(sloganFace);paint.setTextSize(unit);
            paint.getTextPath(slogan,0,slogan.length(),0,0,tagPath);
            tagPath.computeBounds(sb,true);
            if(tb.width()<=0||sb.width()<=0)return;
            float gap=dp(4);
            float width=Math.min(available,tb.width()*Math.min(dp(18),mark*.62f)/unit);
            float heightsPerWidth=tb.height()/tb.width()+sb.height()/sb.width();
            width=Math.min(width,(mark-gap)/heightsPerWidth);
            if(width<=0)return;
            float ts=width/tb.width(),ss=width/sb.width();
            float titleHeight=tb.height()*ts,sloganHeight=sb.height()*ss;
            float textTop=top+(mark-titleHeight-gap-sloganHeight)/2f;
            c.save();
            c.translate(tx,textTop);c.scale(ts,ts);c.translate(-tb.left,-tb.top);
            paint.setColor(Color.WHITE);c.drawPath(titleWhite,paint);
            paint.setColor(accent);c.drawPath(titleAccent,paint);
            c.restore();
            c.save();
            c.translate(tx,textTop+titleHeight+gap);c.scale(ss,ss);c.translate(-sb.left,-sb.top);
            paint.setColor(0xffc6d3d7);c.drawPath(tagPath,paint);
            c.restore();
        }
    }
    private void sidebarMenuButton(Button b,String label,int iconId){
        b.setText(label);b.setContentDescription(label);
        b.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
        b.setSingleLine(true);b.setTextSize(12);b.setAllCaps(false);
        b.setMinWidth(0);b.setMinimumWidth(0);b.setMinHeight(0);b.setMinimumHeight(0);
        b.setPadding(dp(7),0,dp(5),0);
        android.graphics.drawable.Drawable icon=getDrawable(iconId);
        if(icon!=null){icon=icon.mutate();icon.setBounds(0,0,dp(15),dp(15));}
        b.setCompoundDrawables(icon,null,null,null);
        b.setCompoundDrawablePadding(dp(7));
        b.setCompoundDrawableTintList(b.getTextColors());
        b.setOnFocusChangeListener((v,focused)->{v.setScaleX(1f);v.setScaleY(1f);v.setElevation(0);});
        b.setScaleX(1f);b.setScaleY(1f);
    }
    private GradientDrawable sidebarMenuBackground(boolean focused,boolean active){
        GradientDrawable d=new GradientDrawable();
        d.setCornerRadius(dp(7));
        d.setColor(focused?0x442c777e:0x262c777e);
        d.setStroke(dp(1),focused?accent:galleryEdge);
        return d;
    }
    private int sidebarWidth(){""")
# Existing pagination stays intact; horizontally scroll the actual page buttons if needed.
once("        nativeCatalogGrid.addView(bar, lp);","""        HorizontalScrollView pageStrip=new HorizontalScrollView(this);
        pageStrip.setHorizontalScrollBarEnabled(false);
        pageStrip.setFillViewport(true);
        pageStrip.addView(bar,new FrameLayout.LayoutParams(-2,-2));
        nativeCatalogGrid.addView(pageStrip, lp);""")
# Keep native playback logic unchanged in this first visual validation build.
once("                    Button item = button(label, false);\n                    item.setTextSize(13);","                    Button item = button(label, false);\n                    sidebarProviderIcon(item,provider);\n                    item.setTextSize(13);")
once("    private int sidebarWidth(){","""    private void sidebarProviderIcon(Button b,String provider){
        if("RUTUBE".equalsIgnoreCase(provider)){
            try{
                byte[] raw=android.util.Base64.decode("iVBORw0KGgoAAAANSUhEUgAAACgAAAAoCAMAAAC7IEhfAAABCGlDQ1BJQ0MgUHJvZmlsZQAAeJxjYGA8wQAELAYMDLl5JUVB7k4KEZFRCuwPGBiBEAwSk4sLGHADoKpv1yBqL+viUYcLcKakFicD6Q9ArFIEtBxopAiQLZIOYWuA2EkQtg2IXV5SUAJkB4DYRSFBzkB2CpCtkY7ETkJiJxcUgdT3ANk2uTmlyQh3M/Ck5oUGA2kOIJZhKGYIYnBncAL5H6IkfxEDg8VXBgbmCQixpJkMDNtbGRgkbiHEVBYwMPC3MDBsO48QQ4RJQWJRIliIBYiZ0tIYGD4tZ2DgjWRgEL7AwMAVDQsIHG5TALvNnSEfCNMZchhSgSKeDHkMyQx6QJYRgwGDIYMZAKbWPz9HbOBQAAAASFBMVEXY2t0rOEsLGi9cZXL3EkEJHDI8S2EYFjCgFDmSmKJxFTVudoQpN0cgLkJ/iJe5vsW8wckJGzf+/v4WJDkAAAAdK0A5RlqiqbM94/lcAAAAGHRSTlP//5v//x3///////83nf////7//QD9//8kbqyiAAAA30lEQVR42q3U2xLDEBAG4BVUjm3FJt7/TRs0xUTYi/5XGfNlsRKAR+Zlu49ZZmcAUXa6kU462HZeAhLcIRGkJkVCq+DYj74kmLrrhRC9e2hAJVzUH+FlamavGZ48buaE+1rMm/1K1+EaV9aA61SEkCZAW4RMmySDf/cGpi3kRKgnasUK5PsjhsM9LMRSIaeeDPEIrSnDiZ8JG1FJEzJoVNbsuMBKH8P5sTbUfvIXAYaRoQ3D5OU+Qv5RQDb2hYa55H+kH9u3HLYDmgo7muvo1x75IqVfzeTLHh01lTiG+AEY2WWK5O3wigAAAABJRU5ErkJggg==",android.util.Base64.DEFAULT);
                android.graphics.Bitmap bm=android.graphics.BitmapFactory.decodeByteArray(raw,0,raw.length);
                if(bm!=null){
                    android.graphics.drawable.BitmapDrawable icon=new android.graphics.drawable.BitmapDrawable(getResources(),bm);
                    icon.setBounds(0,0,dp(24),dp(24));b.setCompoundDrawableTintList(null);
                    b.setCompoundDrawables(icon,null,null,null);b.setCompoundDrawablePadding(dp(4));
                }
            }catch(Exception ignored){}
            return;
        }
        int id="VK".equalsIgnoreCase(provider)?R.drawable.rf_side_vk:
            "OK.ru".equalsIgnoreCase(provider)?R.drawable.rf_side_ok:
            "Alloha".equalsIgnoreCase(provider)?R.drawable.rf_side_alloha:
            "PeerTube".equalsIgnoreCase(provider)?R.drawable.rf_side_peertube:
            "ВГТРК".equals(provider)?R.drawable.rf_side_russia1:
            "РЕН ТВ".equals(provider)?R.drawable.rf_side_ren:
            "NTV".equalsIgnoreCase(provider)?R.drawable.rf_side_ntv:0;
        if(id==0)return;
        android.graphics.drawable.Drawable icon=getDrawable(id);
        if(icon==null)return;
        if("ВГТРК".equals(provider)){
            icon.setBounds(0,0,dp(96),dp(22));b.setText("");b.setContentDescription("Россия 1");
        }else if("NTV".equalsIgnoreCase(provider)||"РЕН ТВ".equals(provider)){
            icon.setBounds(0,0,dp(28),dp(25));
        }else icon.setBounds(0,0,dp(20),dp(20));
        b.setCompoundDrawableTintList(null);
        b.setCompoundDrawables(icon,null,null,null);
        b.setCompoundDrawablePadding(dp(4));
    }
    private int sidebarWidth(){""")

# Seven explicit columns sized from the measured grid, not display metrics.
# Pagination is a sibling of the grid, so a spanning footer cannot change its geometry.
once("    private int galleryColumns=7;", """    private int galleryColumns=7;
    private LinearLayout sidebarPagination,sidebarHomeColumn;
    private FrameLayout sidebarFixedGrid;
    private boolean sidebarFixedCatalog;
    private void sidebarCatalogMode(boolean home){
        if(sidebarFixedGrid==null||sidebarHomeColumn==null||galleryCatalogScroll==null)return;
        sidebarFixedCatalog=!home;
        ViewGroup target=home?sidebarHomeColumn:sidebarFixedGrid;
        if(nativeCatalogGrid.getParent()!=target){
            if(nativeCatalogGrid.getParent() instanceof ViewGroup)((ViewGroup)nativeCatalogGrid.getParent()).removeView(nativeCatalogGrid);
            if(home)sidebarHomeColumn.addView(nativeCatalogGrid,new LinearLayout.LayoutParams(-1,-2));
            else sidebarFixedGrid.addView(nativeCatalogGrid,new FrameLayout.LayoutParams(-2,-2,Gravity.CENTER));
        }
        galleryCatalogScroll.setVisibility(home?View.VISIBLE:View.GONE);
        sidebarFixedGrid.setVisibility(home?View.GONE:View.VISIBLE);
        if(home)galleryCatalogScroll.scrollTo(0,0);
    }
    private int sidebarCardWidth(int available){
        int gap=dp(6);
        if(sidebarFixedCatalog&&sidebarFixedGrid!=null&&sidebarFixedGrid.getWidth()>0){
            available=sidebarFixedGrid.getWidth()-sidebarFixedGrid.getPaddingLeft()-sidebarFixedGrid.getPaddingRight();
            int height=sidebarFixedGrid.getHeight()-sidebarFixedGrid.getPaddingTop()-sidebarFixedGrid.getPaddingBottom();
            int maxByHeight=(int)Math.floor(Math.max(1,height/4-2*gap)*16f/9f);
            if(height>0)return Math.max(1,Math.min((available-2*gap*galleryColumns)/galleryColumns,maxByHeight));
        }
        return Math.max(1,(available-2*gap*galleryColumns)/galleryColumns);
    }
    private void sidebarResizeCatalogCards(int available){
        if(nativeCatalogGrid==null || available<=0)return;
        int fittedWidth=sidebarCardWidth(available);
        for(int i=0;i<nativeCatalogGrid.getChildCount();i++){
            View card=nativeCatalogGrid.getChildAt(i);
            if(!Boolean.TRUE.equals(galleryCards.get(card)))continue;
            int width=fittedWidth;
            GridLayout.LayoutParams lp=(GridLayout.LayoutParams)card.getLayoutParams();
            int height=Math.round(width*9f/16f);
            if(lp.width!=width||lp.height!=height){
                lp.width=width;lp.height=height;card.setLayoutParams(lp);
            }
        }
    }
""")
once("galleryColumn.addView(nativeCatalogGrid,new LinearLayout.LayoutParams(-1,-2));", """galleryColumn.addView(nativeCatalogGrid,new LinearLayout.LayoutParams(-1,-2));
        nativeCatalogGrid.setOrientation(GridLayout.HORIZONTAL);
        nativeCatalogGrid.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(r-l!=or-ol) sidebarResizeCatalogCards(r-l);
        });
        sidebarPagination=new LinearLayout(this);
        sidebarPagination.setOrientation(LinearLayout.VERTICAL);
        sidebarHomeColumn=galleryColumn;""")
once("        nativeCatalogLayer.addView(nativeCatalogScroll, new FrameLayout.LayoutParams(-1, -1));", """        LinearLayout catalogShell=new LinearLayout(this);
        catalogShell.setOrientation(LinearLayout.VERTICAL);
        catalogShell.setClipChildren(false);
        FrameLayout catalogBody=new FrameLayout(this);
        catalogBody.setClipChildren(false);
        catalogBody.addView(nativeCatalogScroll,new FrameLayout.LayoutParams(-1,-1));
        sidebarFixedGrid=new FrameLayout(this);
        sidebarFixedGrid.setPadding(dp(12),dp(8),dp(12),dp(8));
        sidebarFixedGrid.setClipChildren(false);
        sidebarFixedGrid.setClipToPadding(false);
        sidebarFixedGrid.setVisibility(View.GONE);
        catalogBody.addView(sidebarFixedGrid,new FrameLayout.LayoutParams(-1,-1));
        catalogShell.addView(catalogBody,new LinearLayout.LayoutParams(-1,0,1));
        sidebarPagination.setGravity(Gravity.CENTER);
        sidebarPagination.setPadding(dp(10),0,dp(10),dp(4));
        catalogShell.addView(sidebarPagination,new LinearLayout.LayoutParams(-1,-2));
        nativeCatalogLayer.addView(catalogShell,new FrameLayout.LayoutParams(-1,-1));
        sidebarFixedGrid.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(sidebarFixedCatalog&&(r-l!=or-ol||b-t!=ob-ot))sidebarResizeCatalogCards(r-l);
        });""")
all_required("nativeCatalogGrid.removeAllViews();","nativeCatalogGrid.removeAllViews();\n        if(sidebarPagination!=null)sidebarPagination.removeAllViews();")
once("galleryColumns=screenDp<520?2:7;","galleryColumns=7;")
once("        int screen=sidebarContentWidth();\n        int width=Math.max(dp(30),(screen-dp(28)-dp(10)*galleryColumns)/galleryColumns);","""        int available=nativeCatalogGrid.getWidth();
        if(available<=0)available=Math.max(dp(70),sidebarContentWidth()-dp(28));
        int index=nativeCatalogGrid.getChildCount();
        int gap=dp(6);
        int column=index%galleryColumns;
        int width=sidebarCardWidth(available);""")
once("        lp.setMargins(dp(5),dp(5),dp(5),dp(8));\n        nativeCatalogGrid.addView(card,lp);","""        lp.rowSpec=GridLayout.spec(index/galleryColumns);
        lp.columnSpec=GridLayout.spec(column);
        lp.setMargins(gap,gap,gap,dp(6));
        nativeCatalogGrid.addView(card,lp);""")
once("        nativeCatalogGrid.addView(pageStrip, lp);","""        if(sidebarPagination!=null){
            sidebarPagination.removeAllViews();
            LinearLayout.LayoutParams footerParams=new LinearLayout.LayoutParams(-1,-2);
            footerParams.topMargin=dp(10);
            sidebarPagination.addView(pageStrip,footerParams);
        }""")
once("                addNativeFilmPagination(pages);","""                addNativeFilmPagination(pages);
                nativeCatalogGrid.post(()->sidebarResizeCatalogCards(nativeCatalogGrid.getWidth()));""")

# Gallery 5: five larger landscape cards per row, preserving measured-width sizing.
if s.count("galleryColumns=7;") != 3:
    raise SystemExit("Unexpected catalog column configuration")
s=s.replace("galleryColumns=7;","galleryColumns=4;")
# Reduce outside gaps while preserving 16:9 and the actual measured width.
s=s.replace("focused?1.04f:1f","focused?1.06f:1f")
once("                boolean home=galleryIsHome(requestedCatalogUrl);","                boolean home=galleryIsHome(requestedCatalogUrl);\n                sidebarCatalogMode(home);")
s=s.replace("footerParams.topMargin=dp(10);","footerParams.topMargin=dp(4);")
p.write_text(s,encoding="utf-8")
res=Path("rufilm-tv-2.9/app/src/main/res/drawable")
res.mkdir(parents=True,exist_ok=True)
icons={
"peertube":[("#F1680D","M3,1 L12,6 L3,12 Z M12,6 L22,12 L12,18 Z M3,12 L12,18 L3,23 Z")],
"russia1":[("#0056A7","M0,4 L16,4 L16,20 L0,20 Z"),("#E32636","M16,4 L24,4 L24,20 L16,20 Z"),("#FFFFFF","M18,9 L20,7 L22,7 L22,17 L20,17 L20,10 L18,11 Z M2,8 L11,8 L11,12 L4,12 L4,16 L2,16 Z")],
"ren":[("#F58220","M2,3 L22,3 L22,9 L15,12 L22,15 L22,21 L2,21 L2,15 L11,12 L2,9 Z"),("#FFFFFF","M7,7 L17,7 L13,12 L17,17 L7,17 L11,12 Z")],
"ntv":[("#169B43","M2,2 L22,2 L22,18 Q22,22 18,22 L6,22 Q2,22 2,18 Z"),("#FFFFFF","M4,5 L7,5 L7,10 L10,10 L10,5 L13,5 L13,13 L10,13 L10,12 L7,12 L7,13 L4,13 Z M14,5 L20,5 L20,7 L18,7 L18,13 L16,13 L16,7 L14,7 Z M12,15 A3,3 0,1 0,12 21 A3,3 0,1 0,12 15")],
"vk": [("#0077FF","M2,3 L20,3 Q22,3 22,5 L22,19 Q22,21 20,21 L2,21 Z"),("#FF3E52","M2,3 L12,3 L22,21 L2,21 Q0,21 0,19 L0,5 Q0,3 2,3 Z"),("#FFFFFF","M9,7 L17,12 L9,17 Z")],
"ok": [("#FF7700","M12,1 A5,5 0,1 0,12 11 A5,5 0,1 0,12 1 M12,4 A2,2 0,1 1,12 8 A2,2 0,1 1,12 4"),("#FF7700","M4,11 Q5,10 7,12 Q12,15 17,12 Q19,10 20,11 Q22,13 19,15 L15,17 L19,21 Q20,23 18,23 L16,23 L12,19 L8,23 L6,23 Q4,22 5,21 L9,17 L5,15 Q2,13 4,11")],
"alloha": [("#12D6CB","M2,21 L10,3 L14,3 L22,21 L17,21 L12,9 L7,21 Z"),("#12D6CB","M10,14 L16,18 L10,22 Z")]
}
for name,paths in icons.items():
    if name in ("russia1","ntv","ren"):continue
    xml='<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">'+''.join('<path android:fillColor="'+color+'" android:pathData="'+data+'"/>' for color,data in paths)+'</vector>'
    (res/("rf_side_"+name+".xml")).write_text(xml,encoding="utf-8")
import base64
bitmap_dir=res.parent/"drawable-nodpi"
bitmap_dir.mkdir(parents=True,exist_ok=True)
for name,encoded in {"russia1":"iVBORw0KGgoAAAANSUhEUgAAAIQAAAAeBAMAAAAfl6uxAAAAMFBMVEX//////f38/f7n7PjBzOiksNujiq4/edUhZM/QKyvGAAEnQZkBM6oARsQAOLkAM68F8jjyAAACzElEQVR42s2Vu08UQRzHPzNznjbKHEe0Eld8xMSoC6fYWdydif8AWthgokdrY6WFJrZqjQmBykZNrIwPQCsfxIONNhb3WInGxHjs2JhI2BmLvZNF0Yha+G1mfzvz+/7eM6LOGmGbZuUPyV/jbyhcsmRurlVRHegwPDisATJ/YDxK1pmxwQggE6V3hU7EnDMpaSU6RmfGxGq56BiITFpaFTNjECxz2mnoHoB42uSLwIumyJWwU0bs9CdlkdqbEvEjkMUVDC7tVhUwRTsZ0KBIbQrUjt6HAczvb70r0por2ckA1hXTDLQDyTSAbUivMdu3FCi/OtvXW6eA8WqB8p0CLI9VuBRIr4ENYTdVlAXE0bj6zYuQHf6mwLYo6o2PbTPI9EEjZsCDEBdasC1K2r4LgfAIxIA42vtdOvswRmm6MY5+ACO99lYdMEp3go8BgTi09dbq3SnoTIAR7Q50JtF1qWNNcWjf7U9hkgtnQOPcQnK6CxdBUs0I0BCF3rzBmS5wBtYTelDwZ0wnnQaIcM2WxGASH1L2DLSknnfdtqFDlXhoGyjdALdgU71WB/WzfjYCECzfCkavbNcyEE9Jr7vc9fFtmaWpnr3TO33gnigDrubCYxteHdQHrkory4BSZwB4GojkI1MBvpzfdSo7zH0qfL6QHb6SrQDPqACLo1YOvqSiLzP0/H0FiOdyyyOVqkiuMgzaGcbRuXY23UR7us8CblZd+o0rx4svuiqe4DVcx4vnWJwAjgEshlL/BsVpnozcyQwrv37i+G1Oc2Pk5COQ/QBxWPjZzKavnLwf1DioKQUPUabHD26yoR0HV9n9a4rEwvohGRSOw7mwKvNkh2SwfRf5PaD6eVPwyW9ZlUIsJKVPAh01IxpYvCYqGj6Mbz5FJDQRuYgckdBAPJc02N0JMaq/UawJP1D8i0dgzYqd2g5m+VOKDnrK/8eD2MZXshsZl7KE8/UAAAAASUVORK5CYII=","ntv":"iVBORw0KGgoAAAANSUhEUgAAADgAAAApCAMAAABX0hoSAAAASFBMVEX///////7//v/+/v78/vz8/fz7/fro9ebP6sut26Z8xXJnvFxat05ErTY7qSw6qSs6qCs5qSs5qCs5qCo3pyg0piUxpCErohtHF3ibAAACpElEQVR42q2W23brIAxEaSHcwZxy+/8/PSMwtpM2bVZX9ZBQ29sSo0ENy78M9ndgfBIfP4ClPYnyLZhKcE8ilPQNGJtnT8K1+APIfw8K+RDiJVAw6x/C4G0vgb223nur+1e3uPgS2GJAnrgl+gqxPQMvba5ugM1in75WL4VwdYF40z3Y+tHmPktFce8DhMSuz1LxUC0xXsDi7BGOnrEhWM4HKN649YHEMc46H/sqGOBH0XcN4xxlCs4myOZffHRXauN7TifIBV/Qav8JXt8J1tRB7hn5HpOdywWeQTkZM+0CMu3hY08bNGOFXe0g7HAY3SKFhHbxBA16XiGp3Ff2BB0uICrZoRomuS4pXUF03w0wxnIPlg1dAFdj7nrc2I49KmN8XeBmjD73qI0B5o0x8ADeKIeJJiiwZ/KLE1IQqEijCZIkMmSYhzGV4mHbVSqXgkDGRkYlbpSxUEZxE2oHdY77HtJ0DqrAi20rVI9tCRlv0Bl7K04jgwpllOprrNQBcNOrpQfJSeUC6TCUqFRdrIkl9oA1wFSGOI22uNqRcz1Akj0RKH1XLFRsyo2M6xbZVu2q5gJzi1FqwMpXAjXqdjTXEhQAWDydgLpVqtVcxGGCX8Xh+KztYxxtw5c40G+qE+q2m/y2t4NLPttBn3HOBMMm+C7oKoEc/VgGuEnp2mEAJfU6dylrOUAMO2xugDd/gMwEH7YFZh+s6zNhtzb4LecxfWqMw3NQ7fRquXg1d6tCx+MJ7bCdhhK8CjfDxDjVuv775nSoIapV63SMfzzByrfZyIvJEViwfcUZJ6+yYfIVWtFRNrtzSFXJHkfHOR7vBhIe1LFsXw6rI2bGh1C2lLjGo9FfBln74ZKxoeftGMjl6/h8q/ZeYvrFj4cUY/r7Xx0vxn+b73UJp5EhvgAAAABJRU5ErkJggg==","ren":"iVBORw0KGgoAAAANSUhEUgAAACkAAAAwCAMAAAC7Z6OXAAAASFBMVEX///////7//v3//fz//Pz93sb6uHz6pEP4nFX4ljf3jzr3jDT2hzj1gTL1fDH0dzD0ci7zby7zbS7zaS3yZi3yYCvxWifwUBztJJ3yAAABfElEQVR42u2VV7aEIAxAaUGwgMqI+9/pSyyIjZkFvPuhlHtyMAZg7AIXfHmxMlwIfILWgvOyhw8FuqoqzUQ5plw0Agoqx3CmShRUwbStql/Uq/muXk1bqRdVXmNarZ5ztZg2A1Uh+C8mgmnlj2ZzEW0DOPyT+aw+mtY+5IrM+kZT31U0u7pZwPmthU1zS2tmNqZJ1J1RlwSg6doVB6lJPUyreDWZOannBKDp245oPXCFarfR+k3lK5LrfpvqQTBV+y7hKAHZatF0BJo4Aa3b6VwHuG+02an9NuPPXaTXtBNd6Df8DnWGo4sDQAUMLh97ZDC0SMkAo/UlfFgLBdVxKBJatZwFpH7GAsOUUo9Jj2N4Ywz+KBJSw+eFELO/yUn9vJKXqMB/OU+JmDObU4EKOpXiLmrI2T48r6V5DTbNUDwRlTxMLZU8uO4jlcXU2CvE/DfjFGfM/FeTtMmAKl5xZMY5thq+XJmLOWqQVFjlqxA3KdDqvmipoOTrAv8ABhIwdJ7oyIQAAAAASUVORK5CYII="}.items():
    (res/("rf_side_"+name+".xml")).unlink(missing_ok=True)
    (bitmap_dir/("rf_side_"+name+".png")).write_bytes(base64.b64decode(encoded,validate=True))
nav_icons={
"home":"M3,11 L12,3 L21,11 M5,10 L5,21 L10,21 L10,15 L14,15 L14,21 L19,21 L19,10",
"films":"M3,5 L21,5 L21,19 L3,19 Z M7,5 L7,19 M17,5 L17,19 M3,10 L7,10 M3,14 L7,14 M17,10 L21,10 M17,14 L21,14",
"series":"M5,4 L21,4 L21,16 L5,16 Z M3,8 L3,20 L18,20 M10,7 L16,10 L10,13 Z",
"cartoon":"M12,3 L15,9 L22,10 L17,15 L18,22 L12,18 L6,22 L7,15 L2,10 L9,9 Z",
"tv":"M3,7 L21,7 L21,20 L3,20 Z M8,2 L12,7 L16,2 M7,11 L15,11 L15,16 L7,16 Z M18,12 L18,13",
"trailer":"M6,3 L20,12 L6,21 Z",
"filter":"M3,5 L21,5 M6,12 L18,12 M9,19 L15,19",
"search":"M10,3 A7,7 0,1 0,10 17 A7,7 0,1 0,10 3 M15,15 L21,21",
"refresh":"M20,9 A8,8 0,1 0,20 15 M20,3 L20,9 L14,9",
"more":"M4,12 L6,12 M11,12 L13,12 M18,12 L20,12"
}
for name,path in nav_icons.items():
    xml='<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24"><path android:fillColor="#00000000" android:strokeColor="#FFFFFF" android:strokeWidth="1.7" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="'+path+'"/></vector>'
    (res/("rf_nav_"+name+".xml")).write_text(xml,encoding="utf-8")
manifest=Path("rufilm-tv-2.9/app/src/main/AndroidManifest.xml")
ET.register_namespace("android","http://schemas.android.com/apk/res/android")
tree=ET.parse(manifest)
a="{http://schemas.android.com/apk/res/android}"
app=tree.getroot().find("application")
app.set(a+"label","RuFilmTV Gallery")
for comp in app.findall("activity-alias"):
    comp.set(a+"label","RuFilmTV Gallery")
tree.write(manifest,encoding="utf-8",xml_declaration=True)
print("Gallery sidebar UI installed")

# Only the isolated Gallery workflow runs this stage.
import runpy
runpy.run_path(str(Path(__file__).with_name("gallery_layouts.py")),run_name="__main__")
