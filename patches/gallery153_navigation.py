from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
 global s
 assert s.count(a)==1,("Gallery153 anchor",a[:120],s.count(a))
 s=s.replace(a,b,1)
# Use named routes, not the historical positional paths array.
m=re.search(r'private\s+void\s+navigate\s*\(\s*int\s+(\w+)\s*\)\s*\{',s)
assert m,"navigate method missing"
arg=m.group(1)
s=s[:m.end()]+'''
        if('''+arg+'''>=0&&'''+arg+'''<6&&web!=null){
            String[] routes153={"/","/films/","/serials/","/cartoon/","/tv-show/","/trailers/"};
            active='''+arg+''';
            updateTabs();
            catalogSnapshots.evictAll();
            galleryCatalogPages.clear();
            restoredCatalogUrl="";
            forceCatalogRefresh=true;
            nativeCatalogGeneration++;
            showNativeCatalogLoading();
            web.stopLoading();
            web.loadUrl(BASE+routes153['''+arg+''']);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY153_ROUTE "+active+" "+routes153['''+arg+''']);
            return;
        }
'''+s[m.end():]
# Preserve the existing navigation code for any other route.
# Disable page button scaling and give its focus outline breathing room.
once('            lp.height=h;\n            lp.width=', '''            if(mono150()){
                b.setOnFocusChangeListener((v,focused)->{
                    v.animate().cancel();v.setScaleX(1f);v.setScaleY(1f);v.setElevation(0);
                });
                b.setScaleX(1f);b.setScaleY(1f);
                b.setStateListAnimator(null);
                row.setClipChildren(false);row.setClipToPadding(false);
                ((HorizontalScrollView)scroll).setClipChildren(false);
                ((HorizontalScrollView)scroll).setClipToPadding(false);
                sidebarPagination.setClipChildren(false);sidebarPagination.setClipToPadding(false);
                sidebarPagination.setPadding(dp(10),dp(3),dp(10),dp(7));
                row.setPadding(0,dp(4),0,dp(4));
            }
            lp.height=h;
            lp.width=''')
# Reject cross-category next links before fetching them; collector already filters entries.
once('return u.origin===location.origin&&u.href!==base?u.href:null;', 'return u.origin===location.origin&&u.href!==base&&u.pathname.split(\'/\')[1]===new URL(base).pathname.split(\'/\')[1]?u.href:null;')
p.write_text(s,encoding="utf-8")
