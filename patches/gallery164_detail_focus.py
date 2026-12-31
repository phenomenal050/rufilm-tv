"""Gallery164: return to synopsis, restore passive single-provider badges and episode D-pad."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery164 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)

# A single provider is a label, not another remote-control stop. Multiple
# providers must remain selectable to preserve the existing switching UI.
once('            badge.setFocusable(true);badge.setFocusableInTouchMode(true);\n            badge.setClickable(true);badge.setLongClickable(false);','''            badge.setFocusable(multiple);badge.setFocusableInTouchMode(multiple);
            badge.setClickable(multiple);badge.setLongClickable(false);''')
once('            badge.setOnClickListener(v->{\n                if(provider.equals(galleryCurrentProvider)){','''            if(multiple)badge.setOnClickListener(v->{
                if(provider.equals(galleryCurrentProvider)){''')

# The current detail already contains a focusable synopsis ScrollView.
# Save the exact instance; on pages without a synopsis use the title.
once('        galleryDetailPanel=descriptionBlock;galleryDetailPoster=poster;galleryDetailScroll=scroll;',
     r'''        galleryDetailPanel=descriptionBlock;galleryDetailPoster=poster;galleryDetailScroll=scroll;
        gallery164Description=descriptionScroll;
        gallery164Title=detailHeading;
        if(descriptionScroll.getId()==View.NO_ID)descriptionScroll.setId(View.generateViewId());
        if(detailHeading.getId()==View.NO_ID)detailHeading.setId(View.generateViewId());
        if(descriptionScroll.getVisibility()!=View.VISIBLE){
            detailHeading.setFocusable(true);detailHeading.setFocusableInTouchMode(true);
            detailHeading.setOnFocusChangeListener((v,focused)->v.setBackground(focused?galleryRim(true,false,8):null));
        }''')
a=s.index('    private View gallery163FallbackTarget(){')
b=s.index('    private boolean galleryLeaveFrame(){',a)
s=s[:a]+r'''    private View gallery164Description,gallery164Title;
    private boolean gallery164Usable(View v){
        return v!=null&&v.isAttachedToWindow()&&v.isShown()&&v.isEnabled()&&v.isFocusable();
    }
    private View gallery164DescriptionTarget(){
        if(nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown())return null;
        if(gallery164Usable(gallery164Description))return gallery164Description;
        if(gallery164Usable(gallery164Title))return gallery164Title;
        return null;
    }
    private View galleryFrameReturnTarget(){
        return galleryOriginal==null?null:gallery164DescriptionTarget();
    }
    private View gallery164CinemaChild(View v){
        if(gallery160Container==null)return null;
        while(v!=null){
            android.view.ViewParent parent=v.getParent();
            if(parent==gallery160Container)return v;
            v=parent instanceof View?(View)parent:null;
        }
        return null;
    }
    private View gallery164FirstBelowChooser(View chooser){
        LinearLayout box=gallery160Container;
        if(box==null||chooser.getParent()!=box)return null;
        int start=box.indexOfChild(chooser);
        for(int i=start+1;i<box.getChildCount();i++){
            View child=box.getChildAt(i);
            if(!child.isShown())continue;
            for(View v:child.getFocusables(View.FOCUS_DOWN))
                if(gallery164Usable(v))return v;
        }
        return null;
    }
    private View gallery164NativePlaybackTarget(){
        if(galleryEpisodePanel!=null&&galleryEpisodePanel.isShown()){
            for(View v:galleryEpisodePanel.getFocusables(View.FOCUS_DOWN))
                if(gallery164Usable(v))return v;
        }
        if(nativeEpisodeOptionsView!=null&&nativeEpisodeOptionsView.isShown()){
            for(View v:nativeEpisodeOptionsView.getFocusables(View.FOCUS_DOWN))
                if(gallery164Usable(v))return v;
        }
        if(gallery164Usable(galleryOriginal))return galleryOriginal;
        return null;
    }
    private boolean gallery164DetailKey(KeyEvent event){
        if(event.getAction()!=KeyEvent.ACTION_DOWN||galleryFullscreenOwner!=null||customView!=null||
            nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown())return false;
        View focused=getCurrentFocus();
        if(focused==null||(galleryOriginal!=null&&galleryOriginal.hasFocus()))return false;
        int key=event.getKeyCode();
        View chooser=gallery162SiteEpisodeTarget(),description=gallery164DescriptionTarget();
        if(focused==description&&(key==KeyEvent.KEYCODE_DPAD_LEFT||
             (key==KeyEvent.KEYCODE_DPAD_UP&&getResources().getDisplayMetrics().widthPixels<dp(600)))){
            View target=chooser!=null?chooser:gallery164NativePlaybackTarget();
            if(target!=null){
                if(target==galleryOriginal)galleryBackReleasedFrame=null;
                return target.requestFocus();
            }
        }
        if(chooser==null)return false;
        if(focused==chooser){
            if(key==KeyEvent.KEYCODE_DPAD_RIGHT&&description!=null)return description.requestFocus();
            if(key==KeyEvent.KEYCODE_DPAD_DOWN){
                View target=gallery164FirstBelowChooser(chooser);
                if(target!=null)return target.requestFocus();
            }
            return false;
        }
        // Do not skip the site selector when leaving the first native
        // watch/episode row. Keep ordinary navigation inside later rows.
        View child=gallery164CinemaChild(focused);
        if(key==KeyEvent.KEYCODE_DPAD_UP&&child!=null&&
            gallery160Container.indexOfChild(child)>gallery160Container.indexOfChild(chooser)){
            View next=focused.focusSearch(View.FOCUS_UP);
            View nextChild=gallery164CinemaChild(next);
            if(nextChild==null||gallery160Container.indexOfChild(nextChild)<=gallery160Container.indexOfChild(chooser))
                return chooser.requestFocus();
        }
        return false;
    }
'''+s[b:]
# All DPAD keys handled by the embedded WebView remain untouched.
once('    @Override public boolean dispatchKeyEvent(KeyEvent event) {\n        if(event.getKeyCode()==KeyEvent.KEYCODE_BACK){',
     '''    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if(gallery164DetailKey(event))return true;
        if(event.getKeyCode()==KeyEvent.KEYCODE_BACK){''')
# Explicitly link description and chooser whenever the selector is installed.
# The same chooser can survive provider rescans.
once('        if(gallery160Button!=null&&gallery160Button.getParent()==container)return;',
     '''        if(gallery160Button!=null&&gallery160Button.getParent()==container){
            gallery160Button.setFocusable(true);gallery160Button.setFocusableInTouchMode(true);
            return;
        }''')
# The previous return code only relinks if the target is the selector; now
# BACK always returns to the synopsis/title, not a logo or selector.
once('''        if(target==gallery160Button){
            gallery162LinkEpisodeFrame(galleryOriginal);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY162_BACK_TO_SITE_EPISODES provider="+galleryCurrentProvider);
        }''','''        android.util.Log.i("RuFilmTV-DIAG","GALLERY164_BACK_TO_DESCRIPTION provider="+galleryCurrentProvider);''')
p.write_text(s,encoding="utf-8")
