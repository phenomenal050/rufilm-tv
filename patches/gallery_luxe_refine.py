#!/usr/bin/env python3
"""Gallery Luxe refinement: navigation, detail presentation, dialogs and carousel wrap."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:raise SystemExit("Gallery refinement anchor: "+a[:120])
    s=s.replace(a,b,1)

# Preserve existing route indices (including routes reachable outside the header).
# The sixth tab is hidden from the navigation, not removed from the catalogue.
once('''        for(int i=0;i<labels.length;i++){
            final int index=i;
            Button b=button(labels[i],false);tabs[i]=b;
            b.setTextSize(11);''','''        for(int i=0;i<5;i++){
            final int index=i;
            Button b=button(labels[i],false);tabs[i]=b;
            b.setTextSize(13);''')
once('new LinearLayout.LayoutParams(0,dp(38),i==3?1.7f:i==4?1.5f:1f)','new LinearLayout.LayoutParams(0,dp(44),i==3?1.65f:i==4?1.5f:1f)')
once('catalogFilterButton.setTextSize(10);','catalogFilterButton.setTextSize(12);')
once('nav.addView(catalogFilterButton,new LinearLayout.LayoutParams(0,dp(38),1f));','nav.addView(catalogFilterButton,new LinearLayout.LayoutParams(0,dp(44),1f));')
once('moreButton=button("Ещё",false); moreButton.setTextSize(10);','moreButton=button("Ещё",false); moreButton.setTextSize(13);')

# Desktop/TV: larger 16:9 poster on the right. Mobile: stacked, responsive.
once('int posterWidth=Math.min(dp(358),narrow?usableWidth:usableWidth/2);','int posterWidth=Math.min(dp(537),narrow?usableWidth:Math.round(usableWidth*0.60f));')
once('''        hero.addView(posterFrame,new LinearLayout.LayoutParams(posterWidth,posterHeight));
        LinearLayout info = new LinearLayout(this);''','''        LinearLayout info = new LinearLayout(this);''')
once('''        info.setPadding(narrow?0:dp(26),dp(narrow?16:8),0,0);
        hero.addView(info,narrow?new LinearLayout.LayoutParams(-1,-2):new LinearLayout.LayoutParams(0,-2,1));''','''        info.setPadding(0,dp(4),narrow?0:dp(22),0);
        hero.addView(info,narrow?new LinearLayout.LayoutParams(-1,-2):new LinearLayout.LayoutParams(0,-2,1));''')
once('''        page.addView(hero, new LinearLayout.LayoutParams(-1, -2));
        nativeFilmDetailLayer.addView(scroll,''','''        LinearLayout.LayoutParams artworkParams=new LinearLayout.LayoutParams(posterWidth,posterHeight);
        if(narrow){artworkParams.topMargin=dp(18);}
        hero.addView(posterFrame,artworkParams);
        page.addView(hero, new LinearLayout.LayoutParams(-1, -2));
        nativeFilmDetailLayer.addView(scroll,''')
once('''            loadNativeEpisodeButtons(page);
            loadNativePlayerFrameButtons(page);''','''            loadNativeEpisodeButtons(info);
            loadNativePlayerFrameButtons(info);''')
once('''                final int vkColumns = 9;
                final int vkCellGap = dp(6);''','''                final int vkCellGap = dp(6);''')
once('''                final int vkCellWidth = Math.max(1, Math.min(dp(120),''','''                final int vkColumns=Math.max(1,Math.min(9,gridAvailableWidth/dp(84)));
                final int vkCellWidth = Math.max(1, Math.min(dp(120),''')
# Don't change the season, episode or source selection callbacks.

# The existing two-card strip retains its ImageViews. At either edge, move a
# neighboring existing child to the opposite end, then focus it after layout.
# This gives a cyclic order without loading duplicate posters.
once('''                    int next=current>=max-dp(4)?0:Math.min(max,current+galleryHeroScroll.getWidth());
                    galleryHeroScroll.smoothScrollTo(next,0);''','''                    if(current>=max-dp(4)) galleryAdvanceAtEnd();
                    else galleryHeroScroll.smoothScrollTo(Math.min(max,current+galleryHeroScroll.getWidth()),0);''')
once('''            galleryHeroStrip.addView(card,lp);
        }
        galleryHeroScroll.addView''','''            galleryHeroStrip.addView(card,lp);
            card.setOnKeyListener((v,key,event)->{
                if(event.getAction()!=android.view.KeyEvent.ACTION_DOWN)return false;
                if(key!=android.view.KeyEvent.KEYCODE_DPAD_LEFT&&key!=android.view.KeyEvent.KEYCODE_DPAD_RIGHT)return false;
                return galleryWrapFocus(v,key==android.view.KeyEvent.KEYCODE_DPAD_RIGHT);
            });
        }
        galleryHeroScroll.addView''')
# Use the same dialog shell and selector for all MainActivity menus, including
# the existing filter choices, More menu, and native season/episode selectors.
s=s.replace('new AlertDialog.Builder(this)', 'galleryDialog()')
methods=r'''
    private boolean galleryMovingEdge=false;

    private boolean galleryWrapFocus(View focused,boolean right){
        LinearLayout strip=galleryHeroStrip;
        HorizontalScrollView hs=galleryHeroScroll;
        if(strip==null||hs==null||strip.getChildCount()<2)return false;
        if(galleryMovingEdge)return true;
        int count=strip.getChildCount();
        int position=strip.indexOfChild(focused);
        if(position<0||(right?position!=count-1:position!=0))return false;
        galleryMovingEdge=true;
        View neighbor=strip.getChildAt(right?0:count-1);
        ViewGroup.LayoutParams lp=neighbor.getLayoutParams();
        strip.removeView(neighbor);
        strip.addView(neighbor,right?count-1:0,lp);
        strip.post(()->{
            if(strip==galleryHeroStrip&&hs==galleryHeroScroll){
                neighbor.requestFocus();
                hs.scrollTo(right?Math.max(0,strip.getWidth()-hs.getWidth()):0,0);
            }
            galleryMovingEdge=false;
        });
        return true;
    }

    private void galleryAdvanceAtEnd(){
        LinearLayout strip=galleryHeroStrip;
        HorizontalScrollView hs=galleryHeroScroll;
        if(strip==null||hs==null||strip.getChildCount()<3||galleryMovingEdge)return;
        galleryMovingEdge=true;
        // Last two currently visible: rebase them to the start in the same order.
        int count=strip.getChildCount();
        View a=strip.getChildAt(count-2), b=strip.getChildAt(count-1);
        ViewGroup.LayoutParams ap=a.getLayoutParams(),bp=b.getLayoutParams();
        strip.removeView(a);strip.removeView(b);
        strip.addView(a,0,ap);strip.addView(b,1,bp);
        hs.scrollTo(0,0);
        strip.post(()->{
            if(strip==galleryHeroStrip&&hs==galleryHeroScroll){
                int max=Math.max(0,strip.getWidth()-hs.getWidth());
                hs.smoothScrollTo(Math.min(max,hs.getWidth()),0);
            }
            galleryMovingEdge=false;
        });
    }

    private AlertDialog.Builder galleryDialog(){
        return new AlertDialog.Builder(this,android.R.style.Theme_Material_Dialog_Alert){
            @Override public AlertDialog show(){
                AlertDialog dialog=super.show();
                android.view.Window window=dialog.getWindow();
                if(window!=null){
                    android.graphics.drawable.LayerDrawable rim=galleryRim(false,true,16);
                    android.graphics.drawable.InsetDrawable outer=new android.graphics.drawable.InsetDrawable(rim,dp(8));
                    window.setBackgroundDrawable(outer);
                    View decor=window.getDecorView();
                    decor.setPadding(dp(12),dp(8),dp(12),dp(8));
                    decor.post(()->galleryStyleDialogViews(decor));
                }
                android.widget.ListView list=dialog.getListView();
                if(list!=null){
                    list.setBackgroundColor(Color.TRANSPARENT);
                    list.setCacheColorHint(Color.TRANSPARENT);
                    list.setDivider(null);
                    android.graphics.drawable.StateListDrawable selector=new android.graphics.drawable.StateListDrawable();
                    selector.addState(new int[]{android.R.attr.state_pressed},galleryRim(true,true,9));
                    selector.addState(new int[]{android.R.attr.state_focused},galleryRim(true,true,9));
                    selector.addState(new int[]{android.R.attr.state_selected},galleryRim(true,true,9));
                    selector.addState(new int[]{},galleryGradient(9,panel,galleryMid));
                    list.setSelector(selector);
                    list.setDrawSelectorOnTop(false);
                    list.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->galleryStyleDialogViews(list));
                }
                for(int type:new int[]{AlertDialog.BUTTON_POSITIVE,AlertDialog.BUTTON_NEGATIVE,AlertDialog.BUTTON_NEUTRAL}){
                    Button button=dialog.getButton(type);
                    if(button!=null){
                        button.setTextColor(accent);
                        button.setAllCaps(false);
                        button.setBackground(galleryButtonBackground(false));
                    }
                }
                return dialog;
            }
        };
    }

    private void galleryStyleDialogViews(View view){
        if(view instanceof TextView){
            TextView t=(TextView)view;
            if(!(t instanceof android.widget.EditText)&&!(t instanceof Button)){
                t.setTextColor(Color.WHITE);
                t.setTypeface(Typeface.create("sans-serif",Typeface.NORMAL));
            }
            if(t instanceof android.widget.CheckedTextView){
                ((android.widget.CheckedTextView)t).setCheckMarkTintList(
                    android.content.res.ColorStateList.valueOf(accent));
            }
        }
        if(view instanceof ViewGroup){
            ViewGroup group=(ViewGroup)view;
            for(int i=0;i<group.getChildCount();i++)galleryStyleDialogViews(group.getChildAt(i));
        }
    }

'''
once('    private GradientDrawable shape(int color,int radius) {',methods+'    private GradientDrawable shape(int color,int radius) {')
once('''        galleryHeroScroll=null;galleryHeroStrip=null;''','''        galleryMovingEdge=false;
        galleryHeroScroll=null;galleryHeroStrip=null;''')
p.write_text(s,encoding="utf-8")
print("Gallery Luxe refinement applied: five larger tabs, right-hand poster, responsive episode grid, looped carousel, themed native dialogs.")
