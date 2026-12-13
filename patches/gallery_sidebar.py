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
        nav.setPadding(0,dp(10),0,dp(6));
        final String[] sidebarSymbols={"⌂","▣","▤","◇","▦","▶"};
        for(int i=0;i<labels.length;i++){
            if(tabs[i]==null){
                final int index=i;
                Button tab=button(labels[i],false);
                tabs[i]=tab;
                tab.setOnClickListener(v->navigate(index));
                nav.addView(tab,Math.min(i,nav.getChildCount()));
            }
            Button tab=tabs[i];
            tab.setText(sidebarSymbols[i]+"  "+labels[i]);
            tab.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
            tab.setSingleLine(true);
            tab.setTextSize(12);
            tab.setPadding(dp(6),0,dp(4),0);
            LinearLayout.LayoutParams tlp=new LinearLayout.LayoutParams(-1,dp(44));
            tlp.bottomMargin=dp(4);
            tab.setLayoutParams(tlp);
        }
        catalogFilterButton.setText("☷  Фильтр");
        catalogFilterButton.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
        catalogFilterButton.setPadding(dp(6),0,dp(4),0);
        catalogFilterButton.setLayoutParams(new LinearLayout.LayoutParams(-1,dp(44)));
        LinearLayout side=new LinearLayout(this);
        side.setOrientation(LinearLayout.VERTICAL);
        side.setPadding(dp(6),dp(16),dp(6),dp(6));
        side.setBackgroundColor(bg);
        side.setClipChildren(false);
        side.setClipToPadding(false);
        brandBox.setPadding(dp(6),0,0,0);
        side.addView(brandBox,new LinearLayout.LayoutParams(-1,-2));
        side.addView(nav,new LinearLayout.LayoutParams(-1,-2));
        // Move the original buttons, rather than creating duplicates: listeners and state survive.
        LinearLayout toolsMenu=new LinearLayout(this);
        toolsMenu.setOrientation(LinearLayout.VERTICAL);
        toolsMenu.setPadding(0,dp(6),0,dp(6));
        toolsMenu.setClipChildren(false);
        toolsMenu.setClipToPadding(false);
        Button[] actions={search,refreshButton,moreButton};
        String[] actionLabels={"⌕  Поиск","↻  Обновить","⋯  Ещё"};
        for(int i=0;i<actions.length;i++){
            Button action=actions[i];
            if(action.getParent() instanceof ViewGroup)((ViewGroup)action.getParent()).removeView(action);
            action.setText(actionLabels[i]);
            action.setContentDescription(actionLabels[i].substring(3));
            action.setTextSize(12);
            action.setGravity(Gravity.CENTER_VERTICAL|Gravity.START);
            action.setSingleLine(true);
            action.setMinimumWidth(0);
            action.setPadding(dp(6),0,dp(4),0);
            LinearLayout.LayoutParams actionParams=new LinearLayout.LayoutParams(-1,dp(44));
            actionParams.bottomMargin=dp(4);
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
        return Math.min(dp(154),Math.max(dp(100),screen/8));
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
once("states.addState(new int[]{android.R.attr.state_focused},galleryUnderline());\n        states.addState(new int[]{android.R.attr.state_pressed},galleryUnderline());\n        states.addState(new int[]{},activeTab?galleryUnderline():new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));","states.addState(new int[]{android.R.attr.state_focused},galleryRim(true,true,10));\n        states.addState(new int[]{android.R.attr.state_pressed},galleryRim(true,true,10));\n        states.addState(new int[]{},activeTab?galleryRim(false,true,10):new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));")
once("new int[]{accent,activeTab?accent:0xffd3d7dc}","new int[]{Color.WHITE,activeTab?accent:0xffd3d7dc}")
# Existing pagination stays intact; horizontally scroll the actual page buttons if needed.
once("        nativeCatalogGrid.addView(bar, lp);","""        HorizontalScrollView pageStrip=new HorizontalScrollView(this);
        pageStrip.setHorizontalScrollBarEnabled(false);
        pageStrip.setFillViewport(true);
        pageStrip.addView(bar,new FrameLayout.LayoutParams(-2,-2));
        nativeCatalogGrid.addView(pageStrip, lp);""")
# Keep native playback logic unchanged in this first visual validation build.
once("                    Button item = button(label, false);\n                    item.setTextSize(13);","                    Button item = button(label, false);\n                    sidebarProviderIcon(item,provider);\n                    item.setTextSize(13);")
once("    private int sidebarWidth(){","""    private void sidebarProviderIcon(Button b,String provider){
        int id="VK".equalsIgnoreCase(provider)?R.drawable.rf_side_vk:
            "OK.ru".equalsIgnoreCase(provider)?R.drawable.rf_side_ok:
            "Alloha".equalsIgnoreCase(provider)?R.drawable.rf_side_alloha:0;
        if(id==0)return;
        android.graphics.drawable.Drawable icon=getDrawable(id);
        if(icon==null)return;
        icon.setBounds(0,0,dp(20),dp(20));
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
"vk": [("#0077FF","M2,3 L20,3 Q22,3 22,5 L22,19 Q22,21 20,21 L2,21 Z"),("#FF3E52","M2,3 L12,3 L22,21 L2,21 Q0,21 0,19 L0,5 Q0,3 2,3 Z"),("#FFFFFF","M9,7 L17,12 L9,17 Z")],
"ok": [("#FF7700","M12,1 A5,5 0,1 0,12 11 A5,5 0,1 0,12 1 M12,4 A2,2 0,1 1,12 8 A2,2 0,1 1,12 4"),("#FF7700","M4,11 Q5,10 7,12 Q12,15 17,12 Q19,10 20,11 Q22,13 19,15 L15,17 L19,21 Q20,23 18,23 L16,23 L12,19 L8,23 L6,23 Q4,22 5,21 L9,17 L5,15 Q2,13 4,11")],
"alloha": [("#12D6CB","M2,21 L10,3 L14,3 L22,21 L17,21 L12,9 L7,21 Z"),("#12D6CB","M10,14 L16,18 L10,22 Z")]
}
for name,paths in icons.items():
    xml='<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">'+''.join('<path android:fillColor="'+color+'" android:pathData="'+data+'"/>' for color,data in paths)+'</vector>'
    (res/("rf_side_"+name+".xml")).write_text(xml,encoding="utf-8")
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
