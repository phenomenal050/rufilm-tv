"""Theme-specific catalogue page sizes, inline controls and seamless styling."""
from pathlib import Path
import sys
path=Path(sys.argv[1])
s=path.read_text(encoding="utf-8")
def once(a,b):
 global s
 if s.count(a)!=1:raise ValueError(f'Gallery.67 anchor {s.count(a)}: {a[:120]}')
 s=s.replace(a,b,1)
def block(a,b,new):
 global s
 i=s.index(a);j=s.index(b,i+1);s=s[:i]+new+s[j:]
once('    private void buildShowcase(){',Path(__file__).with_name('gallery67.java.inc').read_text()+'\n    private void buildShowcase(){')
# Eliminate the local hero rectangles and washes. The single canvas gradient
# already spans navigation, catalogue and pagination, so it is the only wash.
block('    private void sceneShade(FrameLayout host,boolean bottom){','    // Pages are sized to the actual grid','')
s=s.replace('        if(!journal)sceneShade(hero,false);\n        sceneShade(hero,true);\n','')
s=s.replace('        if(journal){hero.setBackground(shape(0x8c181e24,16));hero.setClipToOutline(true);}\n','')
s=s.replace('            if(duet){hero.setBackground(shape(0x38361f2c,16));hero.setClipToOutline(true);}\n','')
block('                GradientDrawable shade=new GradientDrawable(duet?','            int textW=duet?', '')
once('sceneKind=sceneText("",small,journal?0xffffd69f:sceneColor(),true,1);','sceneKind=sceneText("",small,sceneColor(),true,1);')
once('sceneTitle=sceneText("",titleSize,Color.WHITE,true,2);','sceneTitle=sceneText("",titleSize,journal?galleryInk:Color.WHITE,true,2);')
once('sceneMeta=sceneText("",subSize,0xffe6e8ec,false,2);','sceneMeta=sceneText("",subSize,journal?muted:0xffe6e8ec,false,2);')
# Real 5x1 / 9x1 cards with room immediately after the row for inline arrows.
once('int sx=journal?Math.round(w*.565f):pad,sw=w-sx-pad;','int sx=journal?Math.round(w*.565f):pad,sw=w-sx-pad-(arrowPageStyle(galleryStyle)?7*u:0);')
once('int columns=journal?1:vertical?Math.max(6,Math.round(sw/(portraitLimit/1.66f+2*gap))):4;','int columns=journal?1:vertical?9:grid?4:5;')
once('        int shelfH=(cardH+2*gap)*rows,sy=h-shelfH-u;','''        if(arrowPageStyle(galleryStyle)){sw=columns*(cardW+2*gap);sx=(w-sw-7*u)/2;}
        int shelfH=(cardH+2*gap)*rows,sy=h-shelfH-u;''')
once('int room=style==7?w*39/100:style==9?w*58/100:w-pad*2;','int room=style==7?w*39/100:style==9?w*58/100:w-pad*2-(style==5?7*u:0);')
once('x=style==7?pad:style==9?w-pad-sw:(w-sw)/2;','x=style==7?pad:style==9?w-pad-sw:style==5?(w-sw-7*u)/2:(w-sw)/2;')
# Inline controls live inside the list, or after the horizontal shelf. Numbered footer collapses.
once('        sceneNumber.setText((position+1)+" / "+galleryData.length());','        sceneNumber.setText(inlinePageStyle(galleryStyle)?"":(position+1)+" / "+galleryData.length());')
once('        LinearLayout row=stack;\n        FrameLayout first=null;','''        LinearLayout row=stack;
        if(listPageStyle(galleryStyle))addListPageButton(stack,false,cardW,cardH,gap);
        FrameLayout first=null;''')
once('        if(first!=null){\n            final FrameLayout target=first;','''        if(listPageStyle(galleryStyle))addListPageButton(stack,true,cardW,cardH,gap);
        if(arrowPageStyle(galleryStyle))inlineArrows(sx+sw,sy,shelfH,gap);
        if(first!=null){
            final FrameLayout target=first;''')
once('        pageReturnCard=null;\n        shelfCards=new View[0];','        pageReturnCard=null;inlinePrev=inlineNext=null;\n        shelfCards=new View[0];')
once('        if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;\n        if(key==KeyEvent.KEYCODE_PAGE_DOWN)return focusPageNumber(card);','''        if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
        if(inlinePageStyle(galleryStyle)){
            if(key==KeyEvent.KEYCODE_PAGE_DOWN)return focusInlinePage(card,true);
            if(key==KeyEvent.KEYCODE_PAGE_UP)return focusInlinePage(card,false);
            if(arrowPageStyle(galleryStyle)){
                if(key==KeyEvent.KEYCODE_DPAD_RIGHT&&position==count-1)return inlineNext!=null?focusInlinePage(card,true):focusInlinePage(card,false);
                if(key==KeyEvent.KEYCODE_DPAD_DOWN)return inlineNext!=null?focusInlinePage(card,true):focusInlinePage(card,false);
            }else{
                if(key==KeyEvent.KEYCODE_DPAD_DOWN&&position==count-1)return focusInlinePage(card,true);
                if(key==KeyEvent.KEYCODE_DPAD_UP&&position==0)return focusInlinePage(card,false);
            }
        }
        if(key==KeyEvent.KEYCODE_PAGE_DOWN)return focusPageNumber(card);''')
# When style changes, reset the old virtual page index and load the new grid size.
once('        galleryRefreshNativeStyle();\n        if(galleryData!=null && galleryDataGeneration==nativeCatalogGeneration &&','''        galleryRefreshNativeStyle();
        if(galleryLoadedStyle!=galleryStyle){
            galleryCatalogPages.clear();inlinePageLoading=false;inlinePageBackward=false;
            if(web!=null&&nativeCatalogLayer!=null&&nativeCatalogLayer.isShown()&&isNativeFilmsCatalogUrl(web.getUrl())){
                showNativeCatalogLoading();
                loadNativeFilmsFromPage(web,1);
                return;
            }
        }
        if(galleryData!=null && galleryDataGeneration==nativeCatalogGeneration &&''')
once('        forgetShowcase();\n        sidebarCatalogMode(true);','''        forgetShowcase();
        inlinePageLoading=false;inlinePageBackward=false;galleryPages=null;
        if(sidebarPagination!=null)sidebarPagination.setVisibility(View.GONE);
        sidebarCatalogMode(true);''')
once('        final int generation = ++nativeCatalogGeneration;\n        final String requestedCatalogUrl = view.getUrl();','''        final int generation = ++nativeCatalogGeneration;
        final int requestedStyle=galleryStyle;
        final int pageSize=galleryPageSize(requestedStyle);
        final String requestedCatalogUrl = view.getUrl();''')
once('size=16,wanted=requested*size+1','size="+pageSize+",wanted=requested*size+1')
# Clamp requested pages to real loaded items; allow a next link only if more items may exist.
once('page=Math.min(requested,last),pages=[]','page=Math.max(1,Math.min(requested,count)),pages=[]')
once('pages:pages,loadError:c.error','pages:pages,currentPage:page,loadError:c.error')
once('            if (generation != nativeCatalogGeneration || nativeCatalogGrid == null ||','            if (generation != nativeCatalogGeneration || requestedStyle!=galleryStyle || nativeCatalogGrid == null ||')
once('if(generation==nativeCatalogGeneration&&java.util.Objects.equals(requestedCatalogUrl,view.getUrl()))','if(generation==nativeCatalogGeneration&&requestedStyle==galleryStyle&&java.util.Objects.equals(requestedCatalogUrl,view.getUrl()))')
once('                org.json.JSONArray pages = payload.optJSONArray("pages");','''                org.json.JSONArray pages = payload.optJSONArray("pages");
                int actualPage=Math.max(1,payload.optInt("currentPage",requestedGalleryPage));
                boolean goBack=inlinePageLoading&&inlinePageBackward;
                inlinePageLoading=false;inlinePageBackward=false;
                if(items.length()==0&&galleryData!=null&&inlinePageStyle(galleryStyle)){
                    galleryDataGeneration=generation;
                    android.widget.Toast.makeText(this,"Не удалось загрузить страницу. Повторите попытку.",android.widget.Toast.LENGTH_SHORT).show();
                    return;
                }
                galleryPages=pages;currentGalleryPage=actualPage;galleryLoadedStyle=requestedStyle;
                galleryCatalogPages.put(requestedCatalogUrl,actualPage);''')
once('                galleryPosition=0;\n                displayGalleryPage();','''                galleryPosition=goBack&&listPageStyle(galleryStyle)?Math.max(0,items.length()-1):0;
                displayGalleryPage();''')
once('    private void addNativeFilmPagination(org.json.JSONArray pages) {\n        if (nativeCatalogGrid == null) return;','''    private void addNativeFilmPagination(org.json.JSONArray pages) {
        if(nativeCatalogGrid==null||sidebarPagination==null)return;
        sidebarPagination.removeAllViews();
        boolean numbered=!inlinePageStyle(galleryStyle)&&pages!=null&&pages.length()>1;
        sidebarPagination.setVisibility(numbered?View.VISIBLE:View.GONE);
        if(!numbered)return;''')
# Light, readable focus states on every menu. Exit remains a framed real Button.
block('            if(top&&menuActions[i]==exitButton){','            ImageView icon=new ImageView(this);','''            if(menuActions[i]==exitButton){
                int ew=top?w/15:button;
                Button exit=galleryExitControl(ew,button,ink);
                addGalleryAction(exit,i,top,ew,button);
                continue;
            }
''')
once('new int[]{paper,paper,tint,ink});','new int[]{ink,ink,tint,ink});')
block('        int tint=sceneColor();\n        android.graphics.drawable.StateListDrawable bg=new android.graphics.drawable.StateListDrawable();','        // InsetDrawable can contribute padding', '''        int tint=sceneColor();
        view.setBackground(softNavStates(tint,Math.max(2,(int)(height*.23f)),action==exitButton));
''')
once('        d.setColor(focused?0x442c777e:0x262c777e);\n        d.setStroke(dp(1),focused?accent:galleryEdge);','''        d.setColor((accent&0xffffff)|((focused?35:20)<<24));
        d.setStroke(Math.max(1,dp(1)),(accent&0xffffff)|((focused?0xb0:0x48)<<24));''')
once('        b.setBackground(states);\n        b.setTextColor(new android.content.res.ColorStateList(\n            new int[][]{new int[]{android.R.attr.state_focused},new int[]{}},','''        b.setBackground(b==exitButton?softNavStates(accent,dp(7),true):states);
        b.setTextColor(new android.content.res.ColorStateList(
            new int[][]{new int[]{android.R.attr.state_focused},new int[]{}},''')
# A translucent footer control has no opaque plate. Keep focus outlines and current-page indication.
once('GradientDrawable off=shape(current?accent:((panel&0xffffff)|0x44000000),0);','GradientDrawable off=shape(current?((accent&0xffffff)|0x35000000):Color.TRANSPARENT,0);')
once('b.setTextColor(current?bg:galleryInk);','b.setTextColor(current?accent:galleryInk);')
once('if(!current)off.setStroke(Math.max(1,unit/15),galleryEdge);','off.setStroke(Math.max(1,unit/15),(current?accent:galleryEdge)&0xffffff|0x70000000);')
once('GradientDrawable on=shape(current?accent:mixGallery(panel,accent,.18f),0);','GradientDrawable on=shape((accent&0xffffff)|0x32000000,0);')
# No abrupt extra panel gradient behind the artwork; one continuous root wash for all themes.
# Journal needs a sufficiently light mid-tone now that its title is dark.
once('light?new int[]{0xcc000000|tone,0x90000000|tone,0xb8000000|tone}:','light?new int[]{0xdd000000|tone,0xc5000000|tone,0xd5000000|tone}:')
path.write_text(s,encoding='utf-8')
