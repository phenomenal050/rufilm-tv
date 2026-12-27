from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery100 anchor",a[:160],s.count(a))
    s=s.replace(a,b,1)
def section(a,b,replacement):
    global s
    assert s.count(a)==1,("Gallery100 section",a,s.count(a))
    i=s.index(a);j=s.index(b,i+len(a));s=s[:i]+replacement+s[j:]

# Normalize BEFORE old suffix regex can leave behind a stray episode number.
section("            String clean=title.trim().replaceFirst(", "            java.util.regex.Matcher m=", """            String clean=GalleryArtworkNames.searchTitle(title);
""")
section("            clean=clean.replaceFirst(\"(?iu)", "            name=clean;normalized=mazeNormalize(name);channel=station;", "")
section("        int titleScore(String candidate){","        boolean accepts(String candidate,String premiered){","""        boolean episodic(){return "series".equals(kind)||"show".equals(kind);}
        int titleScore(String candidate){return GalleryArtworkNames.searchTitleScore(name,candidate,episodic());}
        String[] searchNames(){return GalleryArtworkNames.searchTerms(name,episodic());}
""")
for old,new in [("show98|","show100|"),("poisk98|","poisk100|"),("ku98|","ku100|"),("tmdb98|","tmdb100|"),("commons68|","commons100|")]:
    once('"'+old+'"','"'+new+'"')

# Consume BACK before the WebView can navigate, only when a provider row is available.
once("    private boolean galleryExitFullscreen(){","""    private View galleryFrameReturnTarget(){
        if(galleryOriginal==null||gallerySourceButtons==null||!gallerySourceButtons.isShown()||
            nativeFilmDetailLayer==null||!nativeFilmDetailLayer.isShown()||gallerySourceButtons.getChildCount()<2)return null;
        View chosen=gallerySourceButtons.findViewWithTag(galleryCurrentProvider);
        if(chosen!=null&&chosen.isFocusable()&&chosen.isEnabled()&&chosen.isShown())return chosen;
        for(int i=0;i<gallerySourceButtons.getChildCount();i++){
            View v=gallerySourceButtons.getChildAt(i);
            if(v.isFocusable()&&v.isEnabled()&&v.isShown())return v;
        }
        return null;
    }
    private boolean galleryLeaveFrame(){
        View target=galleryFrameReturnTarget();
        if(target==null||!galleryOriginal.hasFocus())return false;
        galleryClearRutubeCursor();
        if(!target.requestFocus())return false;
        android.graphics.Rect r=new android.graphics.Rect(0,0,target.getWidth(),target.getHeight());
        target.requestRectangleOnScreen(r,true);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_FRAME_BACK_TO_PROVIDER "+galleryCurrentProvider);
        return true;
    }
    private boolean galleryFrameBackDown;
    private boolean galleryExitFullscreen(){""")
once("    @Override public boolean dispatchKeyEvent(KeyEvent event) {\n        if(galleryFullscreenOwner!=null){","""    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if(event.getKeyCode()==KeyEvent.KEYCODE_BACK){
            if(event.getAction()==KeyEvent.ACTION_DOWN&&event.getRepeatCount()==0)
                galleryFrameBackDown=galleryFullscreenOwner==null&&customView==null&&galleryOriginal!=null&&galleryOriginal.hasFocus()&&galleryFrameReturnTarget()!=null;
            if(galleryFrameBackDown){
                if(event.getAction()==KeyEvent.ACTION_UP){
                    galleryFrameBackDown=false;
                    if(!event.isCanceled())galleryLeaveFrame();
                }
                return true;
            }
        }
        if(galleryFullscreenOwner!=null){""")
once("if(customView!=null){hideCustomView();return;}if(galleryOriginal!=null&&nativeFilmDetailLayer","if(customView!=null){hideCustomView();return;}if(galleryLeaveFrame())return;if(galleryOriginal!=null&&nativeFilmDetailLayer")
# Suppress a delayed ready callback from stealing focus back after BACK.
once("    private boolean galleryFrameBackDown;","    private boolean galleryFrameBackDown;\n    private WebView galleryBackReleasedFrame;")
once("        if(!target.requestFocus())return false;","        if(!target.requestFocus())return false;\n        galleryBackReleasedFrame=galleryOriginal;")
once("        galleryCurrentProvider=\"\";\n    }\n    private void galleryFilterProvider","        galleryBackReleasedFrame=null;galleryFrameBackDown=false;\n        galleryCurrentProvider=\"\";\n    }\n    private void galleryFilterProvider")
# Leave fullscreen handling unchanged. Re-enter the frame by selecting its source.
once('if(("Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider)||"YouTube".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)galleryOriginal.requestFocus();','if(galleryOriginal!=null&&galleryFrameShown){galleryBackReleasedFrame=null;galleryOriginal.requestFocus();}')
# The two ordinary ready paths only, not the separate YouTube activity.
once('        if(!player.isInTouchMode())player.requestFocus();\n        android.util.Log.i("RuFilmTV-DIAG","Первый канал"','        if(!player.isInTouchMode()&&galleryBackReleasedFrame!=player)player.requestFocus();\n        android.util.Log.i("RuFilmTV-DIAG","Первый канал"')
once('                            if(!player.isInTouchMode())player.requestFocus();\n                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ORIGINAL_FRAME_VISIBLE','                            if(!player.isInTouchMode()&&galleryBackReleasedFrame!=player)player.requestFocus();\n                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ORIGINAL_FRAME_VISIBLE')

# Detail panel: a stable portrait slot, full-width heading, separate episode/facts
# and a bounded scrollable synopsis. The player column is unchanged.
once('        TextView detailHeading=styleLabel(title,18,false,true);','''        String mainHeading=GalleryArtworkNames.searchTitle(title);
        TextView detailHeading=styleLabel(mainHeading,20,false,true);''')
once('        info.addView(detailHeading,new LinearLayout.LayoutParams(-1,-2));','''        info.addView(detailHeading,new LinearLayout.LayoutParams(-1,-2));
        if(!title.equals(mainHeading)&&title.startsWith(mainHeading)){
            String episodeLabel=title.substring(mainHeading.length()).replaceFirst("^[\\\\s,.:;–—-]+","").trim();
            if(!episodeLabel.isEmpty()){
                TextView episodeInfo=styleLabel(episodeLabel,13,true,false);
                episodeInfo.setSingleLine(false);
                info.addView(episodeInfo,new LinearLayout.LayoutParams(-1,-2));
            }
        }''')
once('        overview.setGravity(Gravity.CENTER_VERTICAL);\n        int artworkWidth=Math.max(dp(48),Math.round((detailsWidth-dp(24))*.38f));\n        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(artworkWidth,Math.round(artworkWidth*9f/16f));\n        artworkFit.gravity=Gravity.CENTER_VERTICAL;', '''        overview.setGravity(Gravity.TOP);
        int artworkWidth=Math.max(dp(48),Math.round((detailsWidth-dp(24))*.40f));
        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(artworkWidth,Math.round(artworkWidth*3f/2f));
        artworkFit.gravity=Gravity.TOP;''')
once('        if(descriptionScroll.getParent()==info)info.removeView(descriptionScroll);\n        overview.addView(info,new LinearLayout.LayoutParams(0,-2,1));\n        details.addView(overview,new LinearLayout.LayoutParams(-1,-2));','''        if(descriptionScroll.getParent()==info)info.removeView(descriptionScroll);
        info.removeView(detailHeading);
        detailHeading.setSingleLine(false);
        LinearLayout.LayoutParams headingParams=new LinearLayout.LayoutParams(-1,-2);
        headingParams.bottomMargin=dp(12);
        details.addView(detailHeading,headingParams);
        overview.addView(info,new LinearLayout.LayoutParams(0,-2,1));
        details.addView(overview,new LinearLayout.LayoutParams(-1,-2));''')
once('            LinearLayout.LayoutParams synopsisParams=new LinearLayout.LayoutParams(-1,dp(140));\n            synopsisParams.topMargin=dp(10);\n            details.addView(descriptionScroll,synopsisParams);','''            TextView synopsisHeading=styleLabel("Описание",14,false,true);
            LinearLayout.LayoutParams synopsisHeadingParams=new LinearLayout.LayoutParams(-1,-2);
            synopsisHeadingParams.topMargin=dp(14);
            details.addView(synopsisHeading,synopsisHeadingParams);
            LinearLayout.LayoutParams synopsisParams=new LinearLayout.LayoutParams(-1,dp(140));
            synopsisParams.topMargin=dp(4);
            details.addView(descriptionScroll,synopsisParams);''')
section("    private void fitDetailArtwork(ImageView poster,FrameLayout frame){","    private void applyDetailArt(","""    private void fitDetailArtwork(ImageView poster,FrameLayout frame){
        if(!(frame.getParent() instanceof LinearLayout)||nativeFilmDetailLayer==null)return;
        LinearLayout parent=(LinearLayout)frame.getParent();
        int viewport=nativeFilmDetailLayer.getHeight();
        if(parent.getWidth()<=0||viewport<=0)return;
        int available=Math.round((parent.getWidth()-parent.getPaddingLeft()-parent.getPaddingRight())*.40f);
        int width=Math.max(1,Math.min(available,Math.round(viewport*.36f*2f/3f)));
        int height=Math.round(width*3f/2f);
        LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)frame.getLayoutParams();
        if(lp.width!=width||lp.height!=height){
            lp.width=width;lp.height=height;lp.gravity=Gravity.TOP;frame.setLayoutParams(lp);
        }
    }
""")
once('            int fixed=page.getPaddingTop()+page.getPaddingBottom()+details.getPaddingTop()+details.getPaddingBottom()+Math.max(posterFrame.getHeight(),info.getHeight())+dp(10);\n            int height=Math.max(dp(72),viewport-fixed-dp(6));','''            int fixed=page.getPaddingTop()+page.getPaddingBottom()+details.getPaddingTop()+details.getPaddingBottom();
            for(int i=0;i<details.getChildCount();i++){
                View child=details.getChildAt(i);
                if(child==descriptionScroll||child.getVisibility()==View.GONE)continue;
                fixed+=child.getHeight();
                ViewGroup.LayoutParams childParams=child.getLayoutParams();
                if(childParams instanceof ViewGroup.MarginLayoutParams){
                    ViewGroup.MarginLayoutParams margins=(ViewGroup.MarginLayoutParams)childParams;
                    fixed+=margins.topMargin+margins.bottomMargin;
                }
            }
            int height=Math.max(dp(88),viewport-fixed-dp(10));''')
once('        page.post(fitSynopsis);\n        final FrameLayout currentPlayerHolder=galleryOriginalHolder;','''        detailHeading.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        overview.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        page.post(fitSynopsis);
        final FrameLayout currentPlayerHolder=galleryOriginalHolder;''')
p.write_text(s,encoding="utf-8")
