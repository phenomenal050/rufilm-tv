#!/usr/bin/env python3
"""Compact top navigation: reuse existing routes and filter handlers."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Topbar patch anchor missing or ambiguous: "+a[:100])
    s=s.replace(a,b,1)

old_nav = '''        LinearLayout nav=new LinearLayout(this);nav.setPadding(dp(4),dp(7),dp(4),dp(7));nav.setBackgroundColor(panel);
        for(int i=0;i<labels.length;i++){
            final int index=i;Button b=button(labels[i],false);tabs[i]=b;b.setPadding(dp(1),dp(8),dp(1),dp(8));
            b.setOnClickListener(v->navigate(index));nav.addView(b,new LinearLayout.LayoutParams(0,dp(50),1));
        }
        bottomNav=nav;root.addView(nav);setContentView(root);updateTabs();applyTheme(false);'''
once(old_nav,'        setContentView(root);updateTabs();applyTheme(false);')
once('        header.addView(brandBox,new LinearLayout.LayoutParams(0,-2,1));', '''        header.addView(brandBox,new LinearLayout.LayoutParams(dp(174),-2));
        LinearLayout nav=new LinearLayout(this);
        nav.setGravity(Gravity.CENTER_VERTICAL);
        nav.setPadding(dp(3),0,dp(3),0);
        nav.setClipChildren(false);
        nav.setClipToPadding(false);
        for(int i=0;i<labels.length;i++){
            final int index=i;
            Button b=button(labels[i],false);tabs[i]=b;
            b.setTextSize(10);
            b.setSingleLine(true);
            b.setMinimumWidth(0);
            b.setPadding(dp(3),0,dp(3),0);
            b.setOnClickListener(v->navigate(index));
            LinearLayout.LayoutParams tabParams=new LinearLayout.LayoutParams(0,dp(38),i==3?1.6f:1f);
            tabParams.rightMargin=dp(5);
            nav.addView(b,tabParams);
        }
        Button catalogFilterButton=button("Фильтр",false);
        catalogFilterButton.setTextSize(10);
        catalogFilterButton.setSingleLine(true);
        catalogFilterButton.setMinimumWidth(0);
        catalogFilterButton.setPadding(dp(3),0,dp(3),0);
        catalogFilterButton.setOnClickListener(v->showCatalogFilterMenu());
        nav.addView(catalogFilterButton,new LinearLayout.LayoutParams(0,dp(38),1f));
        header.addView(nav,new LinearLayout.LayoutParams(0,-2,1f));
        bottomNav=nav;''')
once('        appHeader=header;\n        root.addView(header);', '''        // Keep a single row; on narrow phone screens the header can scroll.
        HorizontalScrollView topHeaderScroll=new HorizontalScrollView(this);
        topHeaderScroll.setHorizontalScrollBarEnabled(false);
        topHeaderScroll.setFillViewport(true);
        topHeaderScroll.setClipToPadding(false);
        topHeaderScroll.setClipChildren(false);
        int topWidth=Math.max(dp(960),getResources().getDisplayMetrics().widthPixels);
        topHeaderScroll.addView(header,new android.widget.FrameLayout.LayoutParams(topWidth,-2));
        topHeaderScroll.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            int width=Math.max(dp(960),r-l);
            android.view.ViewGroup.LayoutParams lp=header.getLayoutParams();
            if(lp.width!=width){lp.width=width;header.setLayoutParams(lp);}
        });
        appHeader=topHeaderScroll;
        root.addView(topHeaderScroll,new LinearLayout.LayoutParams(-1,-2));''')
once('        header.addView(search,sp);','''        header.addView(search,sp);
        videoFullscreenButton.setVisibility(View.GONE);''')
start=s.index('        // Native catalog filter controls.')
end=s.index('        root.addView(catalogFilters, new LinearLayout.LayoutParams(-1, dp(48)));',start)
end+=len('        root.addView(catalogFilters, new LinearLayout.LayoutParams(-1, dp(48)));')
s=s[:start]+s[end:]
once('"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы"};', '"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы", "Во весь экран Media3", "Тест качества DASH", "Тест качества HLS"};')
once('            else if (which == 5) updateFilterLists();', '''            else if (which == 5) updateFilterLists();
            else if (which == 6) startMedia3FromFullscreenButton();
            else if (which == 7 || which == 8) {
                android.content.Intent test = new android.content.Intent(this, NativePlayerActivity.class);
                test.putExtra(NativePlayerActivity.EXTRA_QUALITY_TEST, which == 7 ? "DASH" : "HLS");
                startActivity(test);
            }''')
once('    private void showCatalogFilter(String key) {', '''    private void showCatalogFilterMenu() {
        String[] names={"Все видео","Категории","Страна","Жанры","Год"};
        String[] keys={"all","category","country","genre","year"};
        new AlertDialog.Builder(this).setTitle("Фильтр")
            .setItems(names,(dialog,which)->showCatalogFilter(keys[which]))
            .setNegativeButton("Закрыть",null).show();
    }

    private void showCatalogFilter(String key) {''')
# The old bottom-bar detector must not hide the new main navigation on detail pages.
start=s.index('    private void updateBottomNavForPage(String url) {')
end=s.index('    private String titleFor(String url){',start)
s=s[:start]+'''    private void updateBottomNavForPage(String url) {
        if (bottomNav != null && !videoFullscreenMode && customView == null)
            bottomNav.setVisibility(View.VISIBLE);
    }
'''.replace(' && !videoFullscreenMode','')+s[end:]
p.write_text(s,encoding="utf-8")
print("Native compact top navigation applied.")
