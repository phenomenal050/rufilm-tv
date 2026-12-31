"""Gallery163: consistent two-step BACK for every embedded player."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery163 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)

# Even a single provider badge is a usable native focus destination.
# The existing click handler re-enters the current player, without reload.
once('            badge.setFocusable(multiple);badge.setFocusableInTouchMode(multiple);\n            badge.setClickable(multiple);badge.setLongClickable(false);','''            badge.setFocusable(true);badge.setFocusableInTouchMode(true);
            badge.setClickable(true);badge.setLongClickable(false);''')
once('            if(multiple)badge.setOnClickListener(v->{','            badge.setOnClickListener(v->{')

# Preserve the page-level and provider-specific episode targets before
# selecting an ordinary source badge. Only the current detail can qualify.
a=s.index('    private View galleryFrameReturnTarget(){')
b=s.index('    private boolean galleryLeaveFrame(){',a)
part=s[a:b]
old='gallerySourceButtons.getChildCount()<2'
assert part.count(old)==1,("Gallery163 source count guard",part)
part=part.replace(old,'gallerySourceButtons.getChildCount()<1')
# Provide a final fallback even for the unresolved-TV entry with no badges.
part=part.replace('        return null;\n    }','        return gallery163FallbackTarget();\n    }')
part=part.replace('gallerySourceButtons==null||!gallerySourceButtons.isShown()||\n            nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown()||gallerySourceButtons.getChildCount()<1)return null;', '''nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown())return null;
        if(gallerySourceButtons==null||!gallerySourceButtons.isShown()||gallerySourceButtons.getChildCount()<1)
            return gallery163FallbackTarget();''')
assert 'gallery163FallbackTarget()' in part and 'getChildCount()<2' not in part
s=s[:a]+r'''    private View gallery163FallbackTarget(){
        if(galleryOriginal==null||nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown())return null;
        if(galleryEpisodePanel!=null&&galleryEpisodePanel.isShown()){
            for(View v:galleryEpisodePanel.getFocusables(View.FOCUS_DOWN))
                if(v.isShown()&&v.isEnabled()&&v.isFocusable())return v;
        }
        // A fallback player may have no provider strip or episode list.
        // The native frame is then the focus target, not its child WebView.
        if(galleryOriginalHolder==null||!galleryOriginalHolder.isShown())return null;
        galleryOriginalHolder.setFocusable(true);
        galleryOriginalHolder.setFocusableInTouchMode(true);
        galleryOriginalHolder.setDescendantFocusability(ViewGroup.FOCUS_BEFORE_DESCENDANTS);
        galleryOriginalHolder.setContentDescription("Видеоплеер");
        galleryOriginalHolder.setOnClickListener(v->{
            if(galleryOriginal!=null&&galleryFrameShown){
                galleryBackReleasedFrame=null;galleryOriginal.requestFocus();
            }
        });
        return galleryOriginalHolder;
    }
'''+part+s[b:]
# Native fallback holder must not remain focusable when another source opens.
once('    private void galleryReleaseOriginal(){','''    private void galleryReleaseOriginal(){
        if(galleryOriginalHolder!=null){
            galleryOriginalHolder.setOnClickListener(null);
            galleryOriginalHolder.setClickable(false);
            galleryOriginalHolder.setFocusableInTouchMode(false);
            galleryOriginalHolder.setFocusable(false);
            galleryOriginalHolder.setDescendantFocusability(ViewGroup.FOCUS_AFTER_DESCENDANTS);
        }''')
# Suppress any delayed reveal after focus has been returned. This does not
# change fullscreen handling or Media3's separate activity.
s=s.replace('if(!player.isInTouchMode())player.requestFocus();','if(!player.isInTouchMode()&&galleryBackReleasedFrame!=player)player.requestFocus();')
p.write_text(s,encoding="utf-8")
