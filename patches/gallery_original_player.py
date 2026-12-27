#!/usr/bin/env python3
"""Gallery 4: original provider WebView and a denser catalog of real entries."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:raise SystemExit("Gallery4 anchor: "+a[:120]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)

# Do not use native Alloha inventory or the old native season/episode selectors.
once("            loadNativeEpisodeButtons(page);\n            loadNativePlayerFrameButtons(page);","            loadNativePlayerFrameButtons(page);")
a=s.index("                boolean seasonLoading = false;",s.index("    private void loadNativePlayerFrameButtons(LinearLayout container, int attempt)"))
b=s.index("                LinearLayout section = new LinearLayout(this);",a)
s=s[:a]+s[b:]
a=s.index("                    if (alloha) {",s.index("    private void loadNativePlayerFrameButtons(LinearLayout container, int attempt)"))
b=s.index("                    final String frameSource =",a)
s=s[:a]+'''                    if (alloha) continue;
'''+s[b:]
a=s.index('          "if(!window.__rfNativeSeasonInventory&&!window.__rfNativeSeasonInventoryPromise&&seasonList.length)')
b=s.index('          "function vkEpisodeCaption',a)
s=s[:a]+'''          "var seasons=seasonList;" +
'''+s[b:]
once("                section.setTag(\"rf-native-alloha-chooser\");\n                nativeEpisodeOptionsView = section;\n                container.addView(section);","""                section.setTag("rf-native-alloha-chooser");
                nativeEpisodeOptionsView = section;
                container.addView(section);
                galleryConfigureSources(frames,section,scanPage);""")
once('                        LinearLayout cell = new LinearLayout(this);','                        LinearLayout cell = new LinearLayout(this);\n                        cell.setTag("rf-provider:"+provider);')
once('                        buttons.addView(item, bp);','                        item.setTag("rf-provider:"+provider);\n                        buttons.addView(item, bp);')
once('                    final String frameSource = frame.optString("src", "");','                    final String frameSource = frame.optString("src", "");\n                    if(galleryPeerTubeId(frameSource)!=null||galleryRutubeId(frameSource)!=null)continue;')
a=s.index('                    String label = "VK".equalsIgnoreCase(provider) ? "VK "')
b=s.index('\n',a)
s=s[:a]+'''                    if("VK".equalsIgnoreCase(provider))vkEpisodeNumber++;
                    String label=galleryEpisodeLabel(frame,frames,provider,i);'''+s[b:]
once('        String second = status.isEmpty() ? " " : status;','        if(status.isEmpty())return label;\n        String second = status;')
once('                web.setVisibility(View.INVISIBLE);web.loadUrl(target);','                web.setVisibility(View.INVISIBLE);\n                if(isNativeFilmDetailUrl(target)&&nativeFilmDetailLayer!=null){nativeFilmDetailLayer.setVisibility(View.VISIBLE);nativeFilmDetailLayer.bringToFront();showNativeFilmDetailLoading();}\n                web.loadUrl(target);')
# The synopsis has its own focusable, bounded viewport; no truncation or popup.
once('        if (!description.isEmpty()) {\n            TextView synopsis = text(description, 15, muted, false);','''        final ScrollView descriptionScroll=new ScrollView(this);
        descriptionScroll.setFillViewport(false);
        descriptionScroll.setVerticalScrollBarEnabled(true);
        descriptionScroll.setScrollbarFadingEnabled(false);
        descriptionScroll.setNestedScrollingEnabled(true);
        descriptionScroll.setFocusable(true);
        descriptionScroll.setFocusableInTouchMode(true);
        descriptionScroll.setContentDescription("Описание фильма");
        descriptionScroll.setDescendantFocusability(ViewGroup.FOCUS_BLOCK_DESCENDANTS);
        descriptionScroll.setVisibility(View.GONE);
        descriptionScroll.setOnFocusChangeListener((v,focused)->v.setBackground(focused?galleryRim(true,false,8):null));
        if (!description.isEmpty()) {
            TextView synopsis = text(description, 15, muted, false);''')
once('            info.addView(synopsis, new LinearLayout.LayoutParams(-1, -2));','''            synopsis.setPadding(dp(5),dp(8),dp(8),dp(8));
            descriptionScroll.addView(synopsis,new ScrollView.LayoutParams(-1,-2));
            descriptionScroll.setVisibility(View.VISIBLE);
            info.addView(descriptionScroll,new LinearLayout.LayoutParams(-1,dp(140)));''')
once('        page.addView(hero, new LinearLayout.LayoutParams(-1, -2));','''        galleryReleaseOriginal();
        gallerySourceButtons=new LinearLayout(this);
        gallerySourceButtons.setOrientation(LinearLayout.HORIZONTAL);
        gallerySourceButtons.setGravity(Gravity.CENTER_VERTICAL);
        gallerySourceButtons.setClipChildren(false);
        HorizontalScrollView sourceScroll=new HorizontalScrollView(this);
        sourceScroll.setHorizontalScrollBarEnabled(false);
        sourceScroll.addView(gallerySourceButtons,new FrameLayout.LayoutParams(-2,-2));
        LinearLayout.LayoutParams sourceParams=new LinearLayout.LayoutParams(-1,-2);
        sourceParams.topMargin=dp(12);
        // Cinema layout: a large player on the left and a narrow portrait card on the right.
        hero.removeView(posterFrame);
        hero.removeView(info);
        hero.setOrientation(narrow?LinearLayout.VERTICAL:LinearLayout.HORIZONTAL);
        hero.setGravity(Gravity.TOP);
        LinearLayout cinema=new LinearLayout(this);
        cinema.setOrientation(LinearLayout.VERTICAL);
        cinema.setClipChildren(false);
        cinema.setClipToPadding(false);
        int splitGap=narrow?0:dp(16);
        int cinemaWidth=narrow?usableWidth:Math.round((usableWidth-splitGap)*0.64f);
        int detailsWidth=narrow?usableWidth:usableWidth-splitGap-cinemaWidth;
        galleryOriginalHolder=new FrameLayout(this);
        galleryOriginalHolder.setBackground(galleryRim(false,false,12));
        galleryOriginalHolder.setPadding(dp(3),dp(3),dp(3),dp(3));
        galleryOriginalHolder.setVisibility(View.GONE);
        LinearLayout.LayoutParams playerParams=new LinearLayout.LayoutParams(-1,Math.round(Math.max(1,cinemaWidth-dp(6))*9f/16f)+dp(6));
        sourceParams.topMargin=0;
        sourceParams.bottomMargin=dp(12);
        cinema.addView(sourceScroll,sourceParams);
        cinema.addView(galleryOriginalHolder,playerParams);
        galleryEpisodePanel=new LinearLayout(this);
        galleryEpisodePanel.setOrientation(LinearLayout.VERTICAL);
        galleryEpisodePanel.setClipChildren(false);
        galleryEpisodePanel.setVisibility(View.GONE);
        cinema.addView(galleryEpisodePanel,new LinearLayout.LayoutParams(-1,-2));
        final String originalTvPage=web==null?"":web.getUrl();
        if(isGalleryOriginalTvPage(originalTvPage)){
            galleryOriginalHolder.setVisibility(View.VISIBLE);
            TextView searching=text("Поиск видеоплеера…",15,Color.WHITE,true);
            searching.setGravity(Gravity.CENTER);
            galleryOriginalHolder.addView(searching,new FrameLayout.LayoutParams(-1,-1));
        }
        hero.addView(cinema,narrow?new LinearLayout.LayoutParams(-1,-2):new LinearLayout.LayoutParams(0,-2,0.64f));
        LinearLayout details=new LinearLayout(this);
        details.setOrientation(LinearLayout.VERTICAL);
        details.setPadding(dp(12),dp(12),dp(12),dp(12));
        details.setBackground(shape(panel,12));
        int artworkWidth=Math.max(dp(80),detailsWidth-dp(24));
        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(-1,Math.round(artworkWidth*9f/16f));
        artworkFit.bottomMargin=dp(8);
        poster.setScaleType(ImageView.ScaleType.FIT_CENTER);
        details.addView(posterFrame,artworkFit);
        posterFrame.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            int width=r-l;
            if(width<=0)return;
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)v.getLayoutParams();
            int height=Math.round(width*9f/16f);
            if(lp.height!=height){lp.height=height;v.setLayoutParams(lp);}
        });
        info.setPadding(0,0,0,0);
        details.addView(info,new LinearLayout.LayoutParams(-1,-2));
        LinearLayout.LayoutParams detailsParams=narrow?new LinearLayout.LayoutParams(-1,-2):new LinearLayout.LayoutParams(0,-2,0.36f);
        if(narrow)detailsParams.topMargin=dp(14);else detailsParams.leftMargin=splitGap;
        hero.addView(details,detailsParams);
        page.addView(hero,new LinearLayout.LayoutParams(-1,-2));
        Runnable fitSynopsis=()->{
            if(descriptionScroll.getVisibility()!=View.VISIBLE||posterFrame.getHeight()<=0)return;
            int viewport=nativeFilmDetailLayer.getHeight();
            if(viewport<=0)return;
            int fixed=page.getPaddingTop()+page.getPaddingBottom()+details.getPaddingTop()+details.getPaddingBottom()+posterFrame.getHeight()+dp(8)+info.getPaddingTop()+info.getPaddingBottom();
            for(int i=0;i<info.getChildCount();i++){
                View child=info.getChildAt(i);
                if(child==descriptionScroll||child.getVisibility()==View.GONE)continue;
                fixed+=child.getHeight();
                ViewGroup.LayoutParams raw=child.getLayoutParams();
                if(raw instanceof ViewGroup.MarginLayoutParams){
                    ViewGroup.MarginLayoutParams margins=(ViewGroup.MarginLayoutParams)raw;
                    fixed+=margins.topMargin+margins.bottomMargin;
                }
            }
            int height=Math.max(dp(72),viewport-fixed-dp(6));
            if(narrow)height=Math.min(height,dp(240));
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)descriptionScroll.getLayoutParams();
            if(lp.height!=height){lp.height=height;descriptionScroll.setLayoutParams(lp);}
        };
        page.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        info.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        posterFrame.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitSynopsis.run());
        page.post(fitSynopsis);
        final FrameLayout currentPlayerHolder=galleryOriginalHolder;
        Runnable fitPlayer=()->{
            if(galleryOriginalHolder!=currentPlayerHolder||cinema.getWidth()<=0)return;
            int width=cinema.getWidth();
            int height=Math.round(Math.max(1,width-dp(6))*9f/16f)+dp(6);
            LinearLayout.LayoutParams params=(LinearLayout.LayoutParams)currentPlayerHolder.getLayoutParams();
            if(params.height!=height){params.height=height;currentPlayerHolder.setLayoutParams(params);}
        };
        cinema.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitPlayer.run());
        cinema.post(fitPlayer);''')
once('        page.setPadding(dp(32), dp(24), dp(32), dp(28));','        page.setPadding(dp(16),dp(10),dp(16),dp(18));')
once('int usableWidth=Math.max(dp(160),sidebarContentWidth()-dp(64));','int usableWidth=Math.max(dp(160),sidebarContentWidth()-dp(32));')
once('int posterWidth=Math.min(dp(537),narrow?usableWidth:Math.round(usableWidth*0.48f));','int posterWidth=Math.min(dp(537),narrow?usableWidth:Math.min(Math.round(usableWidth*0.42f),Math.round(getResources().getDisplayMetrics().heightPixels*0.50f)));')
once('            loadNativePlayerFrameButtons(page);','            loadNativePlayerFrameButtons(cinema);')
once('        info.addView(text(title, 25, Color.WHITE, true), new LinearLayout.LayoutParams(-1, -2));','        info.addView(text(title, 20, Color.WHITE, true), new LinearLayout.LayoutParams(-1, -2));')
# Page changes and activity lifecycle clean up the independent WebView.
once('                galleryClearHero();\n                if (appTitleBar != null) appTitleBar.setVisibility(View.VISIBLE);','                galleryReleaseOriginal();\n                galleryClearHero();\n                if (appTitleBar != null) appTitleBar.setVisibility(View.VISIBLE);')
once('    @Override protected void onPause(){\n        galleryPauseHero();','    @Override protected void onPause(){\n        galleryPauseHero();\n        if(galleryOfficialDialog!=null)galleryOfficialDialog.dismiss();\n        if(galleryOriginal!=null)galleryOriginal.onPause();')
once('        galleryScheduleHero();\n        boolean returningFromNativePlayer','        galleryScheduleHero();\n        if(galleryOriginal!=null)galleryOriginal.onResume();\n        boolean returningFromNativePlayer')
once('if(customView!=null){hideCustomView();return;}if(web!=null&&web.canGoBack())','if(customView!=null){hideCustomView();return;}if(galleryOriginal!=null&&nativeFilmDetailLayer!=null&&nativeFilmDetailLayer.getVisibility()==View.VISIBLE&&web!=null&&web.canGoBack()){galleryResumeFirstChannelCatalog();web.goBack();return;}if(web!=null&&web.canGoBack())')
# Resume only the independently paused catalog before explicit sidebar navigation.
once("tab.setOnClickListener(v->{galleryCatalogPages.clear();navigate(menuIndex);});","tab.setOnClickListener(v->{galleryResumeFirstChannelCatalog();galleryCatalogPages.clear();navigate(menuIndex);});")
# Alloha fullscreen owns a separate display surface without reloading its document.
once('    @Override public void onBackPressed(){if(videoFullscreenMode)', '    @Override public void onBackPressed(){if(galleryExitFullscreen())return;if(videoFullscreenMode)')
once('    private void hideCustomView(){','    private void hideCustomView(){\n        if(galleryExitFullscreen())return;')
# Give the original WebView first access to ordinary Android TV keys.
# Mouse, touch and hover continue along the original Android input paths.
once('    @Override public boolean dispatchKeyEvent(KeyEvent event) {','''    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if(galleryFullscreenOwner!=null){
            int key=event.getKeyCode();
            if(key==KeyEvent.KEYCODE_BACK){if(event.getAction()==KeyEvent.ACTION_UP)galleryExitFullscreen();return true;}
            if(galleryPlayerKey(key)){
                WebView owner=galleryFullscreenOwner;
                View surface=customView;
                if(galleryCursorProvider()&&galleryRutubeCursorKey(event,surface,fullscreenContainer))return true;
                boolean handled=surface!=null&&surface.dispatchKeyEvent(event);
                if(!handled&&galleryFullscreenOwner==owner)handled=owner.dispatchKeyEvent(event);
                if(event.getAction()==KeyEvent.ACTION_DOWN)android.util.Log.d("RuFilmTV-DIAG","GALLERY_FULLSCREEN_KEY "+key+" handled="+handled);
                return handled;
            }
            return super.dispatchKeyEvent(event);
        }
        if(customView==null&&galleryOriginal!=null&&galleryOriginal.hasFocus()){
            int key=event.getKeyCode();
            if(galleryCursorProvider()&&galleryFrameShown&&
                galleryRutubeCursorKey(event,galleryOriginal,galleryOriginalHolder))return true;
            if(key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_DPAD_DOWN||
               key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT||
               key==KeyEvent.KEYCODE_DPAD_CENTER||key==KeyEvent.KEYCODE_ENTER||
               key==KeyEvent.KEYCODE_NUMPAD_ENTER||key==KeyEvent.KEYCODE_TAB||
               key==KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE||key==KeyEvent.KEYCODE_MEDIA_PLAY||
               key==KeyEvent.KEYCODE_MEDIA_PAUSE||key==KeyEvent.KEYCODE_MEDIA_FAST_FORWARD||
               key==KeyEvent.KEYCODE_MEDIA_REWIND){
                return super.dispatchKeyEvent(event);
            }
        }''')
methods=r'''
    private final java.util.HashMap<String,Integer> galleryCatalogPages=new java.util.HashMap<>();
    private WebView galleryOriginal;
    private WebView galleryFullscreenOwner;
    private int galleryVisualEpoch;
    private boolean galleryRevealPending,galleryFrameShown;
    private long galleryReadySince;
    private boolean galleryLocateInFlight;
    private boolean galleryYoutubeEmbed(String raw){
        try{Uri u=Uri.parse(raw);String h=u.getHost();return "https".equalsIgnoreCase(u.getScheme())&&("www.youtube.com".equalsIgnoreCase(h)||"youtube.com".equalsIgnoreCase(h)||"www.youtube-nocookie.com".equalsIgnoreCase(h)||"youtube-nocookie.com".equalsIgnoreCase(h))&&u.getPath()!=null&&u.getPath().startsWith("/embed/");}catch(Exception e){return false;}
    }
    private boolean galleryCursorProvider(){return "RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider)||"NTV".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider);}
    private View galleryRutubeCursor, galleryRutubeCursorTarget;
    private float galleryRutubeCursorX, galleryRutubeCursorY;
    private final Runnable galleryRutubeHideCursor=()->{
        if(galleryRutubeCursor!=null)galleryRutubeCursor.setVisibility(View.INVISIBLE);
    };
    private void galleryClearRutubeCursor(){
        if(galleryRutubeCursor!=null){
            galleryRutubeCursor.removeCallbacks(galleryRutubeHideCursor);
            if(galleryRutubeCursor.getParent() instanceof ViewGroup)
                ((ViewGroup)galleryRutubeCursor.getParent()).removeView(galleryRutubeCursor);
        }
        galleryRutubeCursor=null;galleryRutubeCursorTarget=null;
    }
    private boolean galleryRutubeCursorKey(KeyEvent event,View target,FrameLayout host){
        int key=event.getKeyCode();
        boolean arrow=key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT||
            key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_DPAD_DOWN;
        boolean click=key==KeyEvent.KEYCODE_DPAD_CENTER||key==KeyEvent.KEYCODE_ENTER||key==KeyEvent.KEYCODE_NUMPAD_ENTER;
        if(!arrow&&!click)return false;
        if(target==null||host==null||target.getWidth()<=0||target.getHeight()<=0)return false;
        if(galleryRutubeCursorTarget!=target||galleryRutubeCursor==null||galleryRutubeCursor.getParent()!=host){
            galleryClearRutubeCursor();
            galleryRutubeCursorTarget=target;
            galleryRutubeCursorX=target.getWidth()/2f;galleryRutubeCursorY=target.getHeight()/2f;
            galleryRutubeCursor=new View(this){
                @Override protected void onDraw(android.graphics.Canvas c){
                    super.onDraw(c);
                    float w=getWidth(),h=getHeight();
                    android.graphics.Paint p=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                    if("NTV".equals(galleryCurrentProvider)||"YouTube".equals(galleryCurrentProvider)){
                        p.setStrokeCap(android.graphics.Paint.Cap.SQUARE);
                        p.setStyle(android.graphics.Paint.Style.STROKE);
                        p.setStrokeWidth(dp(5));p.setColor(Color.BLACK);
                        c.drawLine(w/2f,h*.08f,w/2f,h*.92f,p);
                        c.drawLine(w*.08f,h/2f,w*.92f,h/2f,p);
                        p.setStrokeWidth(dp(2));p.setColor(Color.WHITE);
                        c.drawLine(w/2f,h*.08f,w/2f,h*.92f,p);
                        c.drawLine(w*.08f,h/2f,w*.92f,h/2f,p);
                    }else{
                        android.graphics.Path path=new android.graphics.Path();
                        path.moveTo(w*.12f,h*.08f);path.lineTo(w*.12f,h*.83f);
                        path.lineTo(w*.37f,h*.59f);path.lineTo(w*.55f,h*.93f);
                        path.lineTo(w*.72f,h*.83f);path.lineTo(w*.55f,h*.51f);
                        path.lineTo(w*.87f,h*.51f);path.close();
                        p.setColor(Color.BLACK);p.setStyle(android.graphics.Paint.Style.STROKE);p.setStrokeWidth(dp(3));c.drawPath(path,p);
                        p.setColor(Color.WHITE);p.setStyle(android.graphics.Paint.Style.FILL);c.drawPath(path,p);
                    }
                }
            };
            galleryRutubeCursor.setFocusable(false);galleryRutubeCursor.setClickable(false);
            galleryRutubeCursor.setImportantForAccessibility(View.IMPORTANT_FOR_ACCESSIBILITY_NO);
            galleryRutubeCursor.setElevation(dp(24));
            host.addView(galleryRutubeCursor,new FrameLayout.LayoutParams(dp(28),dp(28)));
        }
        if(arrow&&event.getAction()==KeyEvent.ACTION_DOWN){
            float step=dp(event.getRepeatCount()>4?28:14);
            if(key==KeyEvent.KEYCODE_DPAD_LEFT)galleryRutubeCursorX-=step;
            if(key==KeyEvent.KEYCODE_DPAD_RIGHT)galleryRutubeCursorX+=step;
            if(key==KeyEvent.KEYCODE_DPAD_UP)galleryRutubeCursorY-=step;
            if(key==KeyEvent.KEYCODE_DPAD_DOWN)galleryRutubeCursorY+=step;
        }
        galleryRutubeCursorX=Math.max(1,Math.min(target.getWidth()-2,galleryRutubeCursorX));
        galleryRutubeCursorY=Math.max(1,Math.min(target.getHeight()-2,galleryRutubeCursorY));
        int[] t=new int[2],h=new int[2];target.getLocationInWindow(t);host.getLocationInWindow(h);
        galleryRutubeCursor.setTranslationX(t[0]-h[0]+galleryRutubeCursorX-dp(3));
        galleryRutubeCursor.setTranslationY(t[1]-h[1]+galleryRutubeCursorY-dp(2));
        galleryRutubeCursor.setVisibility(View.VISIBLE);
        galleryRutubeCursor.removeCallbacks(galleryRutubeHideCursor);
        galleryRutubeCursor.postDelayed(galleryRutubeHideCursor,5000L);
        long now=android.os.SystemClock.uptimeMillis();
        if(arrow&&event.getAction()==KeyEvent.ACTION_DOWN){
            android.view.MotionEvent hover=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_HOVER_MOVE,galleryRutubeCursorX,galleryRutubeCursorY,0);
            hover.setSource(android.view.InputDevice.SOURCE_MOUSE);target.dispatchGenericMotionEvent(hover);hover.recycle();
        }else if(click&&event.getAction()==KeyEvent.ACTION_UP&&!event.isCanceled()){
            android.view.MotionEvent down=android.view.MotionEvent.obtain(now,now,android.view.MotionEvent.ACTION_DOWN,galleryRutubeCursorX,galleryRutubeCursorY,0);
            android.view.MotionEvent up=android.view.MotionEvent.obtain(now,now+1,android.view.MotionEvent.ACTION_UP,galleryRutubeCursorX,galleryRutubeCursorY,0);
            down.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);up.setSource(android.view.InputDevice.SOURCE_TOUCHSCREEN);
            target.dispatchTouchEvent(down);target.dispatchTouchEvent(up);down.recycle();up.recycle();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_CURSOR_CLICK");
        }
        return true;
    }
    private boolean galleryPlayerKey(int key){
        return key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_DPAD_DOWN||
            key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT||
            key==KeyEvent.KEYCODE_DPAD_CENTER||key==KeyEvent.KEYCODE_ENTER||
            key==KeyEvent.KEYCODE_NUMPAD_ENTER||key==KeyEvent.KEYCODE_TAB||
            key==KeyEvent.KEYCODE_MEDIA_PLAY_PAUSE||key==KeyEvent.KEYCODE_MEDIA_PLAY||
            key==KeyEvent.KEYCODE_MEDIA_PAUSE||key==KeyEvent.KEYCODE_MEDIA_FAST_FORWARD||
            key==KeyEvent.KEYCODE_MEDIA_REWIND;
    }
    private int galleryRootVisibility=View.VISIBLE;
    private boolean galleryFullscreenKeepScreen;
    private boolean galleryExitFullscreen(){
        WebView owner=galleryFullscreenOwner;
        if(owner==null)return false;
        galleryFullscreenOwner=null;
        galleryClearRutubeCursor();
        android.webkit.WebChromeClient.CustomViewCallback callback=customViewCallback;
        customViewCallback=null;customView=null;
        View decor=getWindow().getDecorView();
        if(fullscreenContainer!=null){
            fullscreenContainer.removeAllViews();
            ((ViewGroup)decor).removeView(fullscreenContainer);
            fullscreenContainer=null;
        }
        rootLayout.setVisibility(galleryRootVisibility);
        decor.setSystemUiVisibility(previousSystemUiVisibility);
        if(!galleryFullscreenKeepScreen)getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if(callback!=null)callback.onCustomViewHidden();
        if(galleryOriginal==owner){
            owner.post(()->{if(galleryOriginal==owner&&galleryFullscreenOwner==null){owner.requestFocus();owner.scrollTo(0,0);}});
        }
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_FULLSCREEN_RETURN_SAME_WEBVIEW");
        return true;
    }
    private TextView galleryPlayerStatus;
    private String galleryFrameDiagnostic="WAITING_DOCUMENT";
    private FrameLayout galleryOriginalHolder;
    private WebView galleryFirstChannelPausedCatalog;
    private LinearLayout gallerySourceButtons,galleryEpisodePanel;
    private final java.util.LinkedHashMap<String,java.util.ArrayList<Button>> galleryEpisodeButtons=new java.util.LinkedHashMap<>();
    private void galleryCollectEpisodeButtons(View v){
        Object tag=v.getTag();
        if(tag instanceof String&&((String)tag).startsWith("rf-provider:")){
            Button item=v instanceof Button?(Button)v:null;
            if(item==null&&v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)if(g.getChildAt(i) instanceof Button){item=(Button)g.getChildAt(i);break;}}
            if(item!=null){
                String provider=((String)tag).substring("rf-provider:".length());
                java.util.ArrayList<Button> list=galleryEpisodeButtons.get(provider);
                if(list==null){list=new java.util.ArrayList<>();galleryEpisodeButtons.put(provider,list);}
                list.add(item);
            }
            return;
        }
        if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++)galleryCollectEpisodeButtons(g.getChildAt(i));}
    }
    private String galleryEpisodeLabel(org.json.JSONObject frame,org.json.JSONArray frames,String provider,int index){
        String caption=frame.optString("episodeCaption","").trim();
        if(!caption.isEmpty())return caption;
        int total=0,number=0;
        for(int i=0;i<frames.length();i++){
            org.json.JSONObject item=frames.optJSONObject(i);
            if(item==null||item.optBoolean("alloha",false)||galleryPeerTubeId(item.optString("src",""))!=null||!provider.equals(item.optString("provider","Плеер")))continue;
            total++;if(i<=index)number++;
        }
        return total<=1?"Смотреть":"Серия "+number;
    }
    private void galleryRenderEpisodeTiles(java.util.ArrayList<Button> items,int page,TextView state){
        if(galleryEpisodePanel==null)return;
        galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.VISIBLE);
        int count=items.size(),size=12,pages=Math.max(1,(count+size-1)/size),current=Math.max(0,Math.min(page,pages-1));
        LinearLayout head=new LinearLayout(this);head.setGravity(Gravity.CENTER_VERTICAL);head.setPadding(dp(2),dp(16),dp(2),dp(6));
        head.addView(text(count<=1?"Воспроизведение":"Серии",20,Color.WHITE,true),new LinearLayout.LayoutParams(0,-2,1));
        if(pages>1){
            head.addView(text((current*size+1)+"–"+Math.min(count,(current+1)*size)+" из "+count,13,muted,false));
            Button prev=button("‹",false),next=button("›",false);
            prev.setEnabled(current>0);next.setEnabled(current+1<pages);
            for(Button b:new Button[]{prev,next}){b.setMinWidth(0);b.setMinimumWidth(0);LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(dp(38),dp(34));lp.leftMargin=dp(6);head.addView(b,lp);}
            prev.setOnClickListener(v->galleryRenderEpisodeTiles(items,current-1,state));next.setOnClickListener(v->galleryRenderEpisodeTiles(items,current+1,state));
        }
        galleryEpisodePanel.addView(head,new LinearLayout.LayoutParams(-1,-2));
        if(count==0){galleryEpisodePanel.addView(text("Нет доступных серий",14,muted,false));return;}
        int columns=count==1?1:Math.min(5,Math.max(1,(galleryEpisodePanel.getWidth()>0?galleryEpisodePanel.getWidth():Math.round(sidebarContentWidth()*.60f))/dp(96)));
        LinearLayout row=null;
        for(int i=current*size;i<Math.min(count,(current+1)*size);i++){
            if((i-current*size)%columns==0){row=new LinearLayout(this);row.setBaselineAligned(false);row.setGravity(Gravity.TOP);row.setClipChildren(false);galleryEpisodePanel.addView(row,new LinearLayout.LayoutParams(-1,-2));}
            Button item=items.get(i);
            if(item.getParent() instanceof ViewGroup)((ViewGroup)item.getParent()).removeView(item);
            item.setMinWidth(0);item.setMinimumWidth(0);item.setMinHeight(0);item.setMinimumHeight(0);
            item.setTextSize(19.5f);item.setGravity(Gravity.CENTER);item.setSingleLine(false);item.setMaxLines(2);item.setPadding(dp(4),dp(2),dp(4),dp(2));
            LinearLayout.LayoutParams lp=count==1?new LinearLayout.LayoutParams(dp(234),dp(62)):new LinearLayout.LayoutParams(0,dp(64),1);
            lp.gravity=Gravity.TOP;lp.setMargins(dp(3),dp(4),dp(3),dp(4));row.addView(item,lp);
            if(i==Math.min(count,(current+1)*size)-1&&count>1)for(int j=(i-current*size)%columns+1;j<columns;j++){View spacer=new View(this);LinearLayout.LayoutParams sp=new LinearLayout.LayoutParams(0,1,1);sp.setMargins(dp(3),0,dp(3),0);row.addView(spacer,sp);}
        }
        if(state!=null){if(state.getParent() instanceof ViewGroup)((ViewGroup)state.getParent()).removeView(state);galleryEpisodePanel.addView(state,new LinearLayout.LayoutParams(-1,-2));}
        final Button first=items.get(current*size);
        if(first.getId()==View.NO_ID)first.setId(View.generateViewId());
        first.post(()->{
            if(!first.isShown()||!first.isEnabled()||galleryEpisodePanel==null||!galleryEpisodePanel.isShown())return;
            if(gallerySourceButtons!=null){
                View source=gallerySourceButtons.findViewWithTag(galleryCurrentProvider);
                if(source!=null&&source.isFocusable()){
                    first.setNextFocusUpId(source.getId());
                    source.setNextFocusDownId(first.getId());
                }else first.setNextFocusUpId(View.NO_ID);
            }
            first.requestFocus();
        });
    }
    private String galleryCurrentProvider="";
    private final java.util.ArrayList<String> galleryPeerTubeSources=new java.util.ArrayList<>();
    private int galleryPeerTubeRequest;
    private boolean galleryPeerTubeLoading;
    // Recognize only explicitly supported HTTPS PeerTube watch/embed URLs.
    private String galleryPeerTubeId(String source){
        try{
            java.net.URI u=new java.net.URI(source);
            if(!"https".equalsIgnoreCase(u.getScheme())||!"tankie.tube".equalsIgnoreCase(u.getHost())||
               u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))return null;
            java.util.regex.Matcher m=java.util.regex.Pattern.compile("^/(?:w/|videos/(?:watch|embed)/)([A-Za-z0-9-]{16,64})/?$").matcher(u.getPath());
            return m.matches()?m.group(1):null;
        }catch(Exception e){return null;}
    }
    private void galleryShowPeerTube(){
        if(galleryEpisodePanel==null)return;
        java.util.ArrayList<Button> items=new java.util.ArrayList<>();
        TextView state=text("",13,muted,false);
        for(int i=0;i<galleryPeerTubeSources.size();i++){
            final String source=galleryPeerTubeSources.get(i);
            Button play=button(galleryPeerTubeSources.size()==1?"Смотреть":("Видео "+(i+1)),false);
            play.setOnClickListener(v->galleryPlayPeerTube(source,state));items.add(play);
        }
        galleryRenderEpisodeTiles(items,0,state);
    }
    private void galleryPlayPeerTube(String source,TextView state){
        String id=galleryPeerTubeId(source);
        if(id==null||galleryPeerTubeLoading)return;
        galleryPeerTubeLoading=true;
        final int request=++galleryPeerTubeRequest;
        state.setText("PeerTube: получение сведений о видео…");
        new Thread(()->{
            String media=null,mime=null;
            String error="Не удалось получить доступный поток";
            java.net.HttpURLConnection connection=null;
            try{
                java.net.URL api=new java.net.URL("https://tankie.tube/api/v1/videos/"+id);
                connection=(java.net.HttpURLConnection)api.openConnection();
                connection.setInstanceFollowRedirects(false);
                connection.setConnectTimeout(12000);connection.setReadTimeout(12000);
                connection.setRequestProperty("Accept","application/json");
                int status=connection.getResponseCode();
                if(status!=200)throw new java.io.IOException("HTTP "+status);
                java.io.ByteArrayOutputStream data=new java.io.ByteArrayOutputStream();
                try(java.io.InputStream input=connection.getInputStream()){
                    byte[] bytes=new byte[8192];int count;
                    while((count=input.read(bytes))!=-1){
                        if(data.size()+count>2*1024*1024)throw new java.io.IOException("API response too large");
                        data.write(bytes,0,count);
                    }
                }
                org.json.JSONObject video=new org.json.JSONObject(data.toString("UTF-8"));
                org.json.JSONObject privacy=video.optJSONObject("privacy");
                if(privacy==null||privacy.optInt("id",-1)!=1||video.optBoolean("nsfw",true))
                    throw new java.io.IOException("Видео недоступно для публичного воспроизведения");
                org.json.JSONArray lists=video.optJSONArray("streamingPlaylists");
                if(lists!=null)for(int i=0;i<lists.length();i++){
                    org.json.JSONObject list=lists.optJSONObject(i);
                    if(list==null||list.optInt("type",-1)!=1)continue;
                    String url=list.optString("playlistUrl","");
                    if(NativePlayerActivity.isPeerTubePublicMedia(url,"application/x-mpegURL")){media=url;mime="application/x-mpegURL";break;}
                }
                if(media==null){
                    org.json.JSONArray files=video.optJSONArray("files");int best=-1;
                    if(files!=null)for(int i=0;i<files.length();i++){
                        org.json.JSONObject file=files.optJSONObject(i);if(file==null)continue;
                        org.json.JSONObject resolution=file.optJSONObject("resolution");
                        int height=resolution==null?0:resolution.optInt("id",0);
                        String url=file.optString("fileUrl","");
                        if(height>0&&height>best&&file.optBoolean("hasAudio",true)&&file.optBoolean("hasVideo",true)&&NativePlayerActivity.isPeerTubePublicMedia(url,"video/mp4")){
                            best=height;media=url;mime="video/mp4";
                        }
                    }
                }
            }catch(Exception e){
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_PEERTUBE_API_ERROR "+e.getClass().getSimpleName());
            }finally{if(connection!=null)connection.disconnect();}
            final String result=media,resultMime=mime,message=error;
            runOnUiThread(()->{
                if(request!=galleryPeerTubeRequest)return;
                galleryPeerTubeLoading=false;
                if(isFinishing()||isDestroyed()||!state.isAttachedToWindow()||!"PeerTube".equals(galleryCurrentProvider))return;
                if(result==null){state.setText(message);return;}
                state.setText("PeerTube · Media3");
                Intent intent=new Intent(MainActivity.this,NativePlayerActivity.class);
                intent.putExtra(NativePlayerActivity.EXTRA_PEERTUBE_PUBLIC,true);
                intent.putExtra(NativePlayerActivity.EXTRA_URL,result);
                intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,resultMime);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_PEERTUBE_NATIVE_OPEN mime="+resultMime);
                startActivity(intent);
            });
        },"GalleryPeerTube").start();
    }
    private void galleryPauseFirstChannelCatalog(){
        if(galleryFirstChannelPausedCatalog!=null||web==null||web==galleryOriginal||
            web.getVisibility()==View.VISIBLE||!isGalleryOriginalTvPage(web.getUrl()))return;
        galleryFirstChannelPausedCatalog=web;
        web.onPause();
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_CATALOG_PAUSED");
    }
    private void galleryResumeFirstChannelCatalog(){
        WebView catalog=galleryFirstChannelPausedCatalog;
        galleryFirstChannelPausedCatalog=null;
        if(catalog!=null&&catalog==web&&!isFinishing()&&!isDestroyed()){
            catalog.onResume();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_CATALOG_RESUMED");
        }
    }
    private void galleryReleaseOriginal(){
        galleryResumeFirstChannelCatalog();
        galleryClearRutubeCursor();
        galleryPeerTubeRequest++;galleryPeerTubeLoading=false;
        if(galleryFullscreenOwner!=null)galleryExitFullscreen();
        if(galleryOriginal!=null){
            WebView old=galleryOriginal;galleryOriginal=null;
            if(old.getParent() instanceof ViewGroup)((ViewGroup)old.getParent()).removeView(old);
            old.stopLoading();old.onPause();old.destroy();
        }
        galleryCurrentProvider="";
    }
    private void galleryFilterProvider(View v,String provider){
        Object tag=v.getTag();
        if(tag instanceof String&&((String)tag).startsWith("rf-provider:")){
            v.setVisibility(((String)tag).equals("rf-provider:"+provider)?View.VISIBLE:View.GONE);
            return;
        }
        if(v instanceof ViewGroup){
            ViewGroup g=(ViewGroup)v;
            for(int i=0;i<g.getChildCount();i++)galleryFilterProvider(g.getChildAt(i),provider);
        }
    }
    private void galleryConfigureSources(org.json.JSONArray frames,LinearLayout section,String pageUrl){
        if(gallerySourceButtons==null||galleryOriginalHolder==null)return;
        if("Первый канал".equals(galleryCurrentProvider)&&galleryOriginal!=null)return;
        gallerySourceButtons.removeAllViews();
        galleryEpisodeButtons.clear();galleryCollectEpisodeButtons(section);
        galleryPeerTubeSources.clear();
        java.util.LinkedHashMap<String,String> providers=new java.util.LinkedHashMap<>();
        for(int i=0;i<frames.length();i++){
            org.json.JSONObject f=frames.optJSONObject(i);
            if(f==null||f.optInt("index",-1)<0)continue;
            String frameSource=f.optString("src","");
            String provider=f.optBoolean("alloha",false)?"Alloha":f.optString("provider","Плеер");
            if(galleryFirstChannelEmbed(frameSource))provider="Первый канал";
            if(isGalleryNtvPage(frameSource))provider="NTV";
            if(galleryYoutubeEmbed(frameSource))provider="YouTube";
            if("Первый канал".equals(provider)&&!isGalleryFirstChannelPage(frameSource)&&!galleryFirstChannelEmbed(frameSource))continue;
            if(galleryPeerTubeId(frameSource)!=null){
                provider="PeerTube";
                if(!galleryPeerTubeSources.contains(frameSource))galleryPeerTubeSources.add(frameSource);
            }
            if(!providers.containsKey(provider))providers.put(provider,frameSource);
        }
        String[] priority={"Alloha","OK.ru","VK","PeerTube","RUTUBE"};
        java.util.ArrayList<String> order=new java.util.ArrayList<>();
        for(String provider:priority)if(providers.containsKey(provider))order.add(provider);
        for(String provider:providers.keySet())if(!order.contains(provider))order.add(provider);
        final boolean multiple=order.size()>1;
        for(String provider:order){
            String label="VK".equals(provider)?"VK Видео":("ВГТРК".equals(provider)?"Россия 1":("NTV".equals(provider)?"НТВ":provider));
            Button badge=button(label,false);
            sidebarProviderIcon(badge,provider);
            if("YouTube".equals(provider)){
                try{
                    byte[] bytes=android.util.Base64.decode("iVBORw0KGgoAAAANSUhEUgAAAKAAAAAjBAMAAADhxRxoAAABCGlDQ1BJQ0MgUHJvZmlsZQAAeJxjYGA8wQAELAYMDLl5JUVB7k4KEZFRCuwPGBiBEAwSk4sLGHADoKpv1yBqL+viUYcLcKakFicD6Q9ArFIEtBxopAiQLZIOYWuA2EkQtg2IXV5SUAJkB4DYRSFBzkB2CpCtkY7ETkJiJxcUgdT3ANk2uTmlyQh3M/Ck5oUGA2kOIJZhKGYIYnBncAL5H6IkfxEDg8VXBgbmCQixpJkMDNtbGRgkbiHEVBYwMPC3MDBsO48QQ4RJQWJRIliIBYiZ0tIYGD4tZ2DgjWRgEL7AwMAVDQsIHG5TALvNnSEfCNMZchhSgSKeDHkMyQx6QJYRgwGDIYMZAKbWPz9HbOBQAAAAMFBMVEUAAAD+ATH+/v7////////////8ABz9ADH8LFT8ATL/AFz6VXT6kqb6dI37ucZ/AACYboNVAAAAEHRSTlMA/fkOXqMPoP9mAv////8CaxzzUQAAA5dJREFUeNqVlsFrJEUUxn/VNYluNJkeRIJiZmZzEIJ2UmufBbMIshddVk97cWDBi5f9BwRhj168COLF8RKQLBi8C9GAB6G1NuVNdhyMkkUnO8WuiTqmpj30ZqZ6ZjrOPGi6qt+rr76q+uq9FjS2bqy3e00GNt8IVr7b6jGlxTjtdcXC6bvN8aj5KzSlwmmkIhkByCyZjC8aYmfS9zk7JUW5SQePYml+e2Lcvw3X3KSDYZOOvyRVCgFIdx2ApEXVev7SZwuTZ16Imy2qlqBFJedYamXMChgH1wscWzciRQgRUjODlYo90mLaEfRnwSNQRZt96ixAOOp4sLoKly5Wi3i0Cxx9TFoXEBIt6ngoEg2yxtFuXkqZFGOnz1kySARSY4kT4gSpcDoG6CJjIJGKTDGJBKRKZJyIwRE+tnMlJ+2uo0ZF11iSSUwSJ8N5alSt9jq7sdOgdOy08gAXvnjFRzx21Fj6sSpb0dN3eel2rK/xh52r93eoUc0a1/jJ1KgG7aDsDG9oLu7KC4PdnPv8Y//SfFRO1+4tH5SF7Tg4vGzvnRyW/+bn3y0hWUOcHC7/ElI6JH3eLj/TBlsNfFLv3fQ6u2AJI1L3MsD+BDWm2esIMEZagIc5wD+3b+YGWDQ42ebSU7io+PAqINiHSh2RA+Tktt8zBhlSF3D3+wmCHNgLSYggItB7o4AcP+v3NhBgBcjoPMCHMeAgVRu4EUD+8pPjDxAiAS0VxTfaYXAAWo/f5W/XvMC429dSp0hccXo5S2uhRYn7jDC8sJabWkGKmjoxjDN84td8RBtSN32mGWO48NZ4UDQ9wbR7P8/wyTc/zEeYYAXLbOYD3mrkUnYPUmYBlAooNQY6+fRqLtscM6v1t8Hbw3+uFp3d1Iix4twES668/c9p68ugebVbqhcVGw/RAagDkDL1VUL3UUBkJRYULUpFC3Klnj80C1s8CnJ7UctCXQAShBZVGRSu4XRYrli8A23AGG9B/WgjaxzIOikGEa1DsFWAd/0T7/799jrISJHWjLezD6x6JGhNqvq4Y0s/eLsA8GR46CFOIzQWWD/7uA8EWQ2uAysuUjhYCXqT1TLXHOQ/fUeBXIzMNxCcVR33ooLnsvbXimBPmy+BYE/M88H743iPv0Yz077TKLNJxzhUqXwks3LstGSzqxXOKJxRDo2SlfQrJWg034lbDH9h5xusJj3/D1ZGOnsccqhGpVH6zC8dZM9/+3FMpKjThf8AAAAASUVORK5CYII=",android.util.Base64.DEFAULT);
                    android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                    if(bitmap!=null){
                        android.graphics.drawable.BitmapDrawable logo=new android.graphics.drawable.BitmapDrawable(getResources(),bitmap);
                        logo.setBounds(0,0,dp(68),dp(15));badge.setText("");badge.setCompoundDrawables(logo,null,null,null);badge.setGravity(Gravity.CENTER);
                    }
                }catch(Exception ignored){}
            }
            if("Первый канал".equals(provider)){
                try{
                    byte[] bytes=android.util.Base64.decode("iVBORw0KGgoAAAANSUhEUgAAAGAAAAA0CAMAAABCWc3rAAABCGlDQ1BJQ0MgUHJvZmlsZQAAeJxjYGA8wQAELAYMDLl5JUVB7k4KEZFRCuwPGBiBEAwSk4sLGHADoKpv1yBqL+viUYcLcKakFicD6Q9ArFIEtBxopAiQLZIOYWuA2EkQtg2IXV5SUAJkB4DYRSFBzkB2CpCtkY7ETkJiJxcUgdT3ANk2uTmlyQh3M/Ck5oUGA2kOIJZhKGYIYnBncAL5H6IkfxEDg8VXBgbmCQixpJkMDNtbGRgkbiHEVBYwMPC3MDBsO48QQ4RJQWJRIliIBYiZ0tIYGD4tZ2DgjWRgEL7AwMAVDQsIHG5TALvNnSEfCNMZchhSgSKeDHkMyQx6QJYRgwGDIYMZAKbWPz9HbOBQAAAAYFBMVEUaodc1oboQp99Tpqv/AAAEsO9/f3////85f7ljY7H//wAA//9Vqv8AAP8/f38HsOx/f/+/fz8AAAAAre0As/QLqeQGq+gEq+oIquYOqOMPqOMTptwTqNkUpt0tmNEmqddvoa8AAAAAIHRSTlMXB2MIAdYCAQQDAQEDAQSlAgQA/P5vsM6PTzAsFE8MDMauFP8AAAPxSURBVHjatZfZdts6DEUpeUrS3qEkAXDQ8P9/WYCSEoKWna5U4YOWJ2FTOMABbeyfLNOP9ovLfP6TKQXy8bsAA0d33jvzLYBpie6dR3s8YM7L3mV5OBrQpY/oHN+lQwEvKroAaDgOcEqgowvg6xI0gOtO9L+ToAa87UeXlQ4ALNF3w3uaqxsCBjNVEQBzyBZiQAy5XCAOLSDrvTcgH+odcU31ufqAHHCfI/BdBHIn8M1hqgAZUNeMdxhqgvKJmSUPCsA/jhb4Dh9QelJeEaDZAKbesLxE4CeugconGABUa0IgTjVybMd5kG85CKMoroBYh+fokr8bqS64KYADVz+BJCeWbcJgUkomMkcS5qYFsGVjiz6wauahBAwgBbgGTnzkbVaZfMsjPwWCfGBu8mwSnSCtteRMVCJHDQhYA+YeBRC8ksoE3hc53q8ZSt5LdJtKLXHfhocS2EEyXQFOhgQg21TdApImfnbZLEc/Lx/6pW/flATaJwxnSGmQSpnh3cwATh0zTR/y9V2vJW5Ozj/0CYO8jRoAfgW0hlUKV3mRKXE9vYCSIOsRB6gBuAHgpAFwB4hb0eATq57GRpUNoPu7qMWfzUY/U+lbozIU9G3nUToqxdhHvsSYqMjLjdWePK78TQ8V4GeRlvsju0c+saW2mA6iXMrbFwYEbH+J/G2oAHkrGi1BY9UTbaYD8koU8eEXBwO63wpQDYhrkTYS/GwATsK64ppyKW+NRTe6e0B0NWDtrjQ9k0DMzrlRfH/8Ty4oUo6WCO6SidT7SoNpkYDm6J9JMInv35pMM4Cz1vzUiOtHU3fkIoH2ifY8IdYStJQi7+KpakWWwFVluvpEPD/xibW6x5MC9G7cAXTkosOq0RZXdUN6fp4oANXJrPYoE60BgC+ymLo6RAKrJUg7AAzpbmRmagCjFDOdqlPFvk/MOwDAdmSO3EQaEGXCyWg1WgKX5ucSMGBnZI56ovEQkHz0UJ2LzqsE0ycSMGBnZI7LRHvtpm7uhhxCMZDpWgHmRYJPfKIAMKiROeI60TyEC11K7HKyAHWye+AT0w5Aj8yXj5EpBlJic31up5Z3wNpd+alVPxiZkiLazKkvJzyCQZ9NX1efOMenVl3OC0BUAyIR7zZcLqG/ECFfMA6mPfzmbcfPfYLXP/9OXfejdr+u605WLvLqderOe6frtbui1UV6s3+9TCUBF+lw1P+OBtDRWqTRH/S/owEsByHe8acSfBGwdlee3iXw3u8V6VcBi0/Q/+n9TwKFaOxhgHVahnIYK8f41NmDlvmwalcanrc+2AOX2SSQ03HHo+TQ6BsAl7zYH2d7+DLLDEFI9nuWAHIc7Let3/RpbndyXFOEAAAAAElFTkSuQmCC",android.util.Base64.DEFAULT);
                    android.graphics.Bitmap bitmap=android.graphics.BitmapFactory.decodeByteArray(bytes,0,bytes.length);
                    if(bitmap!=null){
                        android.graphics.drawable.BitmapDrawable logo=new android.graphics.drawable.BitmapDrawable(getResources(),bitmap);
                        logo.setBounds(0,0,dp(55),dp(30));
                        badge.setText("");badge.setCompoundDrawables(logo,null,null,null);
                        badge.setGravity(Gravity.CENTER);
                    }
                }catch(Exception ignored){}
            }
            badge.setTextSize(14);badge.setMinWidth(dp(88));badge.setTag(provider);badge.setId(View.generateViewId());
            badge.setContentDescription(label);
            badge.setFocusable(multiple);badge.setFocusableInTouchMode(multiple);
            badge.setClickable(multiple);badge.setLongClickable(false);
            LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-2,dp(44));bp.rightMargin=dp(8);
            gallerySourceButtons.addView(badge,bp);
            if(multiple)badge.setOnClickListener(v->{
                if(provider.equals(galleryCurrentProvider)){
                    if(("Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider)||"YouTube".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)galleryOriginal.requestFocus();
                    else if(galleryEpisodePanel!=null){
                        java.util.ArrayList<View> focusable=galleryEpisodePanel.getFocusables(View.FOCUS_DOWN);
                        for(View item:focusable)if(item instanceof Button&&item.isEnabled()&&item.isShown()){item.requestFocus();break;}
                    }
                    return;
                }
                gallerySelectSource(provider,providers.get(provider),pageUrl,section);
            });
        }
        if(!order.isEmpty()){
            String first=order.get(0);
            gallerySelectSource(first,providers.get(first),pageUrl,section);
        }
    }
    private void gallerySelectSource(String provider,String src,String pageUrl,LinearLayout section){
        if(gallerySourceButtons==null||galleryOriginalHolder==null)return;
        for(int i=0;i<gallerySourceButtons.getChildCount();i++){
            Button b=(Button)gallerySourceButtons.getChildAt(i);
            boolean selected=provider.equals(b.getTag());
            b.setVisibility(View.VISIBLE);
            b.setSelected(selected);
            galleryButtons.put(b,selected);
            b.setBackground(galleryButtonBackground(selected));
        }
        section.setVisibility(View.GONE);
        if(galleryEpisodePanel!=null)galleryEpisodePanel.setVisibility(View.GONE);
        if("Alloha".equals(provider)||"RUTUBE".equals(provider)){
            if(galleryOriginal!=null&&!provider.equals(galleryCurrentProvider))galleryReleaseOriginal();
            section.setVisibility(View.GONE);
            galleryOriginalHolder.setVisibility(View.VISIBLE);
            if(galleryOriginal==null)galleryOpenOriginal(src,pageUrl);
        }else if("Первый канал".equals(provider)){
            galleryReleaseOriginal();
            galleryCurrentProvider=provider;
            if(galleryEpisodePanel!=null){
                galleryEpisodePanel.removeAllViews();
                galleryEpisodePanel.setVisibility(View.GONE);
            }
            galleryOriginalHolder.setVisibility(View.VISIBLE);
            if(isGalleryFirstChannelPage(src)||galleryFirstChannelEmbed(src)){
                clearCapturedMediaForNativeSelection();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_AUTO_FRAME");
                galleryOpenOriginal(src,pageUrl);
            }
        }else if("YouTube".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;
            if(galleryEpisodePanel!=null){galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.GONE);}
            galleryOriginalHolder.setVisibility(View.VISIBLE);clearCapturedMediaForNativeSelection();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_PARENT_IN_FRAME");galleryOpenOriginal(src,pageUrl);
        }else if("NTV".equals(provider)){
            galleryReleaseOriginal();galleryCurrentProvider=provider;
            if(galleryEpisodePanel!=null){galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.GONE);}
            galleryOriginalHolder.setVisibility(View.VISIBLE);clearCapturedMediaForNativeSelection();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_AUTO_FRAME");galleryOpenOriginal(src,pageUrl);
        }else if("PeerTube".equals(provider)){
            galleryReleaseOriginal();
            section.setVisibility(View.GONE);
            galleryOriginalHolder.setVisibility(View.GONE);
            galleryShowPeerTube();
        }else{
            galleryReleaseOriginal();
            galleryOriginalHolder.setVisibility(View.GONE);
            java.util.ArrayList<Button> items=galleryEpisodeButtons.get(provider);
            if(items==null)items=new java.util.ArrayList<>();
            galleryRenderEpisodeTiles(items,0,null);
        }
        galleryCurrentProvider=provider;
    }
    private void galleryShowUnresolvedTvPage(String page){
        if(!isGalleryOriginalTvPage(page)||galleryOriginal!=null||galleryOriginalHolder==null||galleryEpisodePanel==null||
            web==null||!java.util.Objects.equals(page,web.getUrl())||!galleryOriginalHolder.isAttachedToWindow())return;
        galleryOriginalHolder.setVisibility(View.GONE);
        galleryEpisodePanel.removeAllViews();
        galleryEpisodePanel.setVisibility(View.VISIBLE);
        Button openOriginal=button("СМОТРЕТЬ",false);
        openOriginal.setOnClickListener(w->galleryStartFirstChannel(page));
        openOriginal.setOnLongClickListener(w->{new android.app.AlertDialog.Builder(this).setMessage("Открыть страницу вручную?").setPositiveButton("Открыть",(dlg,which)->galleryOpenOfficialProvider(page,false)).setNegativeButton("Отмена",null).show();return true;});
        galleryEpisodePanel.addView(openOriginal,new LinearLayout.LayoutParams(-1,dp(64)));
    }
    private boolean galleryFirstChannelEmbed(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            return galleryOfficialNavigationAllowed(value,false)&&"static.1tv.ru".equalsIgnoreCase(u.getHost())&&
                "/eump/embeds/public_vod.html".equals(u.getPath());
        }catch(Exception ignored){return false;}
    }
    private boolean galleryStartFirstChannelInFrame(String source){
        if(!isGalleryOriginalTvPage(source)&&!isGalleryFirstChannelPage(source)&&!galleryFirstChannelEmbed(source))return false;
        if(galleryOriginalHolder==null||!galleryOriginalHolder.isAttachedToWindow()||
            nativeFilmDetailLayer==null||nativeFilmDetailLayer.getVisibility()!=View.VISIBLE||web==null)return false;
        String page=web.getUrl();
        if(!isGalleryOriginalTvPage(page))return false;
        galleryReleaseOriginal();
        galleryCurrentProvider="Первый канал";
        galleryOriginalHolder.setVisibility(View.VISIBLE);
        galleryOpenOriginal(source,page);
        return true;
    }
    private void galleryPollFirstChannelFrame(WebView player,long deadline){
        if(galleryOriginal!=player||galleryFrameShown||isFinishing()||isDestroyed())return;
        if(android.os.SystemClock.uptimeMillis()>=deadline)return;
        String page=player.getUrl();
        if(galleryFirstChannelEmbed(page)){
            galleryRevealDirectRutube(player);return;
        }
        boolean original=isGalleryOriginalTvPage(page);
        if(!original&&!isGalleryFirstChannelPage(page)){
            player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1000L);return;
        }
        // Keep the actual provider document and its existing iframe together.
        // Do not replace iframe src, recreate its session, or impersonate its parent origin.
        String script=original?
            "(function(){var embedded=Array.from(document.querySelectorAll('iframe[src]')).map(function(f){try{return new URL(f.getAttribute('src'),location.href).href;}catch(e){return '';}});return [embedded,"+galleryFirstChannelLinksScript()+"];})()":
            "(function(){return [Array.from(document.querySelectorAll('iframe[src],iframe[data-src],iframe[data-lazy-src]')).map(function(f){try{return new URL(f.getAttribute('src')||f.getAttribute('data-src')||f.getAttribute('data-lazy-src'),location.href).href;}catch(e){return '';}}),[]];})()";
        player.evaluateJavascript(script,value->{
            if(galleryOriginal!=player||galleryFrameShown||isFinishing()||isDestroyed())return;
            if(!java.util.Objects.equals(page,player.getUrl())){
                player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1200L);return;
            }
            try{
                org.json.JSONArray data=new org.json.JSONArray(value);
                org.json.JSONArray frames=data.getJSONArray(0),links=data.getJSONArray(1);
                java.util.LinkedHashSet<String> embeds=new java.util.LinkedHashSet<>();
                for(int i=0;i<frames.length();i++)if(galleryFirstChannelEmbed(frames.optString(i)))embeds.add(frames.optString(i));
                if(embeds.size()==1){
                    galleryFitFirstChannelIframe(player,page,embeds.iterator().next(),deadline);
                    return;
                }
                if(original){
                    java.util.LinkedHashSet<String> candidates=new java.util.LinkedHashSet<>(),pictures=new java.util.LinkedHashSet<>();
                    for(int i=0;i<links.length();i++){
                        org.json.JSONArray row=links.optJSONArray(i);
                        if(row==null||!isGalleryFirstChannelPage(row.optString(0)))continue;
                        candidates.add(row.optString(0));
                        if(row.optBoolean(1,false))pictures.add(row.optString(0));
                    }
                    if(!pictures.isEmpty())candidates=pictures;
                    if(candidates.size()==1){
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_FRAME_LINK_FOUND");
                        player.getSettings().setMediaPlaybackRequiresUserGesture(false);
                        player.loadUrl(candidates.iterator().next());
                        player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1500L);
                        return;
                    }
                }
            }catch(Exception ignored){}
            player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1200L);
        });
    }
    private void galleryFitFirstChannelIframe(WebView player,String page,String embed,long deadline){
        if(galleryOriginal!=player||galleryFrameShown||!java.util.Objects.equals(page,player.getUrl()))return;
        // Fit the real player container, keeping the iframe and all official
        // controls, dialogs, permissions and overlays in their original DOM.
        String js="(function(src){try{var f=Array.from(document.querySelectorAll('iframe.playerFrame[src]')).find(function(n){try{return new URL(n.getAttribute('src'),location.href).href===src;}catch(e){return false;}});"+
            "if(!f||!f.isConnected)return 'WAIT_FRAME';var st=getComputedStyle(f),b=f.getBoundingClientRect();"+
            "if(st.display==='none'||st.visibility==='hidden'||b.width<8||b.height<8)return 'WAIT_VISIBLE';"+
            "var fw=f.closest('.playerFrameWrap'),inner=f.closest('.playerInner'),wrap=f.closest('.playerWrap');"+
            "if(!fw||!inner||!wrap||!wrap.contains(inner)||!inner.contains(fw))return 'WAIT_WRAPPERS';"+
            "var w=document.documentElement.clientWidth,h=document.documentElement.clientHeight;if(w<8||h<8)return 'WAIT_VIEWPORT';"+
            "function set(el,k,v){if(el.style.getPropertyValue(k)!==v||el.style.getPropertyPriority(k)!=='important')el.style.setProperty(k,v,'important');}"+
            "function size(el,w,h){[['width',w+'px'],['height',h+'px'],['min-width','0px'],['min-height','0px'],['max-width','none'],['max-height','none'],['box-sizing','border-box'],['margin','0px'],['padding','0px']].forEach(function(p){set(el,p[0],p[1]);});}"+
            "function fit(){if(!f.isConnected||document.fullscreenElement)return;var w=document.documentElement.clientWidth,h=document.documentElement.clientHeight;if(w<8||h<8)return;"+
            "size(wrap,w,h);size(inner,w,h);size(fw,w,h);"+
            "set(wrap,'position','fixed');set(wrap,'inset','auto');set(wrap,'left','0px');set(wrap,'top','0px');set(wrap,'right','auto');set(wrap,'bottom','auto');"+
            "set(inner,'position','relative');set(fw,'position','relative');"+
            "set(inner,'border-radius','0px');set(inner,'mask-image','none');set(inner,'-webkit-mask-image','none');"+
            "set(f,'position','absolute');set(f,'inset','auto');set(f,'left','0px');set(f,'top','0px');set(f,'right','auto');set(f,'bottom','auto');"+
            "size(f,w,h);set(f,'border','0px');"+
            "var r=wrap.getBoundingClientRect();if(r.width>8&&r.height>8){var sx=r.width/w,sy=r.height/h;if(sx>0.5&&sx<2&&sy>0.5&&sy<2){"+
            "var cw=w/sx,ch=h/sy;size(wrap,cw,ch);size(inner,cw,ch);size(fw,cw,ch);size(f,cw,ch);set(wrap,'left',(-r.left/sx)+'px');set(wrap,'top',(-r.top/sy)+'px');}}}"+
            "if(window.__rfFirstChannelFitted!==f){window.__rfFirstChannelFitted=f;wrap.scrollIntoView({block:'start',inline:'start'});fit();"+
            "if(window.__rfFirstChannelResize)window.removeEventListener('resize',window.__rfFirstChannelResize);"+
            "window.__rfFirstChannelResize=function(){if(f.isConnected&&!document.fullscreenElement)fit();};window.addEventListener('resize',window.__rfFirstChannelResize,{passive:true});"+
            "setTimeout(function(){if(f.isConnected&&!document.fullscreenElement)fit();},700);"+
            "return 'WAIT_FIT';}"+
            "b=f.getBoundingClientRect();var r=wrap.getBoundingClientRect(),ir=inner.getBoundingClientRect(),fr=fw.getBoundingClientRect();"+
            "function aligned(q){var t=4;return Math.abs(q.left)<=t&&Math.abs(q.top)<=t&&Math.abs(q.right-w)<=t&&Math.abs(q.bottom-h)<=t;}"+
            "var pts=[[2,2],[w-3,2],[2,h-3],[w-3,h-3],[w/2,h/2]],hits=pts.map(function(p){var n=document.elementFromPoint(p[0],p[1]);if(n===f)return 'FRAME';if(!n)return 'NONE';if(n.closest('.playerInnerOverlay'))return 'PLAYER_OVERLAY';if(wrap.contains(n))return 'PLAYER_WRAPPER';return 'PAGE';});"+
            "function geo(q){return Math.round(q.width)+'x'+Math.round(q.height)+'_AT_'+Math.round(q.left)+'_'+Math.round(q.top);}"+
            "var ok=aligned(b)&&aligned(r)&&aligned(ir)&&aligned(fr);"+
            "return (ok?'FRAME_ATTACHED_':'FRAME_OFFSET_')+geo(b)+'_WRAP_'+geo(r)+'_INNER_'+geo(ir)+'_FRAMEWRAP_'+geo(fr)+'_VIEW_'+w+'x'+h+'_HITS_'+hits.join(',');"+
            "}catch(e){return 'WAIT_JS';}})("+org.json.JSONObject.quote(embed)+")";
        player.evaluateJavascript(js,value->{
            if(galleryOriginal!=player||galleryFrameShown)return;
            if(!java.util.Objects.equals(page,player.getUrl())){
                player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1200L);return;
            }
            String state=value==null?"WAIT_RESULT":value.replace("\"","");
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_FRAME "+state);
            if(state.startsWith("FRAME_ATTACHED_")||state.startsWith("FRAME_OFFSET_")){
                galleryFrameDiagnostic=state;
                // Do not suppress any official overlay even if it covers the frame.
                galleryRevealDirectRutube(player);
                if(galleryFrameShown)galleryPauseFirstChannelCatalog();
                return;
            }
            if(android.os.SystemClock.uptimeMillis()<deadline)
                player.postDelayed(()->galleryPollFirstChannelFrame(player,deadline),1200L);
        });
    }
    private String galleryFirstChannelPageKind(String url){
        if(galleryFirstChannelEmbed(url))return "EMBED";
        if(isGalleryFirstChannelPage(url))return "OFFICIAL_PAGE";
        if(isGalleryOriginalTvPage(url))return "ORIGINAL_PAGE";
        if("about:blank".equals(url))return "BLANK";
        return url==null?"NONE":"OTHER";
    }
    private void galleryCheckFirstChannelVideo(WebView player,boolean[] embedVisible,long deadline){
        if(galleryOriginal!=player||galleryFrameShown||isFinishing()||isDestroyed()||
            android.os.SystemClock.uptimeMillis()>=deadline)return;
        String page=player.getUrl();
        if(!galleryFirstChannelEmbed(page)){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_STATE "+galleryFirstChannelPageKind(page)+" shown="+galleryFrameShown+" alpha="+player.getAlpha()+" overlay="+(galleryPlayerStatus!=null&&galleryPlayerStatus.getVisibility()==View.VISIBLE));
            player.postDelayed(()->galleryCheckFirstChannelVideo(player,embedVisible,deadline),5000L);
            return;
        }
        // Read only standard media state from the approved official document.
        // Never read media URLs, headers, tokens or provider internals.
        String js="(function(){return Array.from(document.querySelectorAll('video')).slice(0,4).map(function(v){return {readyState:v.readyState,paused:v.paused,currentTime:Math.round((v.currentTime||0)*10)/10,width:v.videoWidth,height:v.videoHeight,error:v.error?v.error.code:0};});})()";
        player.evaluateJavascript(js,value->{
            if(galleryOriginal!=player||isFinishing()||isDestroyed())return;
            if(java.util.Objects.equals(page,player.getUrl())){
                try{
                    org.json.JSONArray states=new org.json.JSONArray(value);
                    boolean playing=false;
                    for(int i=0;i<states.length();i++){
                        org.json.JSONObject state=states.optJSONObject(i);
                        if(state==null)continue;
                        if(state.optInt("readyState",0)>=2&&!state.optBoolean("paused",true)&&state.optDouble("currentTime",0)>0)playing=true;
                    }
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_VIDEO_STATE "+states.toString()+
                        " alpha="+player.getAlpha()+" shown="+galleryFrameShown+
                        " overlay="+(galleryPlayerStatus!=null&&galleryPlayerStatus.getVisibility()==View.VISIBLE));
                    if(playing){
                        galleryFrameDiagnostic="PLAYING";
                        galleryRevealDirectRutube(player);
                        embedVisible[0]=galleryFrameShown;
                        if(galleryFrameShown&&galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                        if(galleryFrameShown)player.setAlpha(1f);
                    }
                }catch(Exception ignored){}
            }
            if(!galleryFrameShown&&android.os.SystemClock.uptimeMillis()<deadline)
                player.postDelayed(()->galleryCheckFirstChannelVideo(player,embedVisible,deadline),5000L);
        });
    }
    private void galleryOpenOriginal(String source,String pageUrl){
        final Uri original;
        final Uri detail;
        try{
            original=Uri.parse(source);
            detail=Uri.parse(pageUrl);
            if(!"https".equalsIgnoreCase(original.getScheme())||original.getHost()==null||
               !"https".equalsIgnoreCase(detail.getScheme())||detail.getHost()==null)throw new IllegalArgumentException();
        }catch(Exception e){
            TextView message=text("Оригинальный плеер недоступен",15,Color.WHITE,true);
            galleryOriginalHolder.removeAllViews();galleryOriginalHolder.addView(message);
            return;
        }
        final boolean rutube="rutube.ru".equalsIgnoreCase(original.getHost())||"www.rutube.ru".equalsIgnoreCase(original.getHost());
        final boolean firstChannel=isGalleryOriginalTvPage(source)||isGalleryFirstChannelPage(source)||galleryFirstChannelEmbed(source);
        final boolean ntv=isGalleryNtvPage(source);
        final boolean youtube=galleryYoutubeEmbed(source);
        final boolean direct=rutube||firstChannel||ntv;
        final long firstDeadline=android.os.SystemClock.uptimeMillis()+90000L;
        final boolean[] firstEmbedVisible={false};
        galleryOriginalHolder.removeAllViews();
        WebView player=new WebView(this){
            @Override public android.view.PointerIcon onResolvePointerIcon(android.view.MotionEvent event,int pointerIndex){
                if(android.os.Build.VERSION.SDK_INT>=24&&event!=null&&event.isFromSource(android.view.InputDevice.SOURCE_MOUSE))
                    return android.view.PointerIcon.getSystemIcon(MainActivity.this,android.view.PointerIcon.TYPE_ARROW);
                return super.onResolvePointerIcon(event,pointerIndex);
            }
        };
        if(android.os.Build.VERSION.SDK_INT>=24)
            player.setPointerIcon(android.view.PointerIcon.getSystemIcon(this,android.view.PointerIcon.TYPE_ARROW));
        galleryOriginal=player;
        galleryVisualEpoch++;
        galleryRevealPending=false;galleryFrameShown=false;galleryLocateInFlight=false;
        galleryReadySince=0L;
        galleryFrameDiagnostic="WAITING_DOCUMENT";
        player.setBackgroundColor(Color.BLACK);
        player.setVerticalScrollBarEnabled(false);
        player.setHorizontalScrollBarEnabled(false);
        player.setOverScrollMode(View.OVER_SCROLL_NEVER);
        player.setVisibility(View.VISIBLE);
        // Keep the renderer attached and measured, but never expose the unprepared page.
        player.setAlpha(youtube?1f:0f);
        player.setFocusable(false);
        player.setFocusableInTouchMode(false);
        player.setId(View.generateViewId());
        player.setOnFocusChangeListener((v,focused)->{
            if(galleryOriginal!=player)return;
            galleryOriginalHolder.setBackground(galleryRim(focused,false,12));
            if(!direct&&!youtube&&focused&&!player.isInTouchMode()&&galleryPlayerStatus!=null&&galleryPlayerStatus.getVisibility()!=View.GONE)galleryLocateOriginalFrame(player,source,0);
        });
        if(gallerySourceButtons!=null&&gallerySourceButtons.getChildCount()>0){
            View first=gallerySourceButtons.findViewWithTag(firstChannel?"Первый канал":ntv?"NTV":rutube?"RUTUBE":galleryYoutubeEmbed(source)?"YouTube":"Alloha");
            if(first!=null&&first.isFocusable()){
                player.setNextFocusUpId(first.getId());
                first.setNextFocusDownId(player.getId());
            }
        }
        android.webkit.WebSettings settings=player.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        if(!direct&&!youtube&&web!=null)settings.setUserAgentString(web.getSettings().getUserAgentString());
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(!firstChannel||isGalleryOriginalTvPage(source)||galleryFirstChannelEmbed(source));
        settings.setSupportMultipleWindows(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        if(web!=null){
            settings.setCacheMode(web.getSettings().getCacheMode());
            if(android.os.Build.VERSION.SDK_INT>=21){
                android.webkit.CookieManager cm=android.webkit.CookieManager.getInstance();
                cm.setAcceptThirdPartyCookies(player,youtube||cm.acceptThirdPartyCookies(web));
            }
        }
        android.util.Log.i("RuFilmTV-DIAG","GALLERY_AD_FILTER_ENABLED "+isAdFilteringEnabled());
        if(youtube)android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_UNFILTERED_DEFAULT_UA");
        player.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public android.webkit.WebResourceResponse shouldInterceptRequest(WebView v,android.webkit.WebResourceRequest request){
                if(youtube||request==null||request.isForMainFrame()||!isAdFilteringEnabled()||(direct&&!ntv))return super.shouldInterceptRequest(v,request);
                Uri u=request.getUrl();
                String requestUrl=u.toString();
                // NTV is a direct player, but its subresources still pass through the ad filter.
                // Keep first-party NTV media and all recognized stream/segment requests intact.
                boolean filterHost=ntv||!java.util.Objects.equals(original.getHost(),u.getHost());
                if(ntv&&galleryIsNtvAdRequest(requestUrl)){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_AD_BLOCK exact="+u.getHost()+u.getPath());
                    return emptyBlockedResponse();
                }
                if(filterHost&&!isRuFilmMediaRequest(requestUrl)
                        &&(isKnownAdRequest(requestUrl)||isAdRequest(requestUrl))){
                    if(ntv)android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_AD_BLOCK host="+u.getHost());
                    return emptyBlockedResponse();
                }
                return super.shouldInterceptRequest(v,request);
            }
            @Override public boolean shouldOverrideUrlLoading(WebView v,android.webkit.WebResourceRequest request){
                if(!request.isForMainFrame())return false;
                Uri u=request.getUrl();
                if(rutube)return !galleryRutubeNavigationAllowed(u.toString());
                if(firstChannel)return !(galleryFirstChannelEmbed(u.toString())||isGalleryFirstChannelPage(u.toString())||isGalleryOriginalTvPage(u.toString()));
                if(ntv)return !galleryNtvNavigationAllowed(u.toString());
                if(youtube)return true;
                return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());
            }
            @Override public void onPageStarted(WebView v,String url,android.graphics.Bitmap icon){
                if(galleryOriginal!=v)return;
                if(ntv){
                    v.evaluateJavascript("(function(){if(window.__galleryNtvEarlyAdHook)return;window.__galleryNtvEarlyAdHook=true;var stop=Date.now()+45000;var timer=setInterval(function(){try{var vjs=window.videojs;if(vjs&&vjs.getPlayers){var ps=vjs.getPlayers();Object.keys(ps).forEach(function(k){var pl=ps[k];if(!pl||!pl.ads)return;var ads=pl.ads;if(!pl.__galleryNtvAdsHook){pl.__galleryNtvAdsHook=true;var suppressPreroll=false;var skip=function(reason){try{if(typeof ads.isWaitingForAdBreak==='function'&&ads.isWaitingForAdBreak()&&typeof ads.skipLinearAdMode==='function'){ads.skipLinearAdMode();console.log('GALLERY_NTV_SKIP_AD_BREAK '+reason);return true;}}catch(e){console.log('GALLERY_NTV_SKIP_ERROR '+e);}return false;};pl.on('readyforpreroll',function(){suppressPreroll=true;skip('readyforpreroll');setTimeout(function(){suppressPreroll=false;},0);});pl.on('readyforpostroll',function(){suppressPreroll=true;skip('readyforpostroll');setTimeout(function(){suppressPreroll=false;},0);});}if(!ads.__galleryNtvStartWrapped&&typeof ads.startLinearAdMode==='function'){var original=ads.startLinearAdMode;var suppress=function(){try{return typeof ads.isWaitingForAdBreak==='function'&&ads.isWaitingForAdBreak();}catch(e){return false;}};ads.startLinearAdMode=function(){if(suppressPreroll||suppress()){skip('startLinearAdMode');console.log('GALLERY_NTV_AD_BREAK_SKIPPED');return;}return original.apply(this,arguments);};ads.__galleryNtvStartWrapped=true;}});}}catch(e){}if(Date.now()>stop)clearInterval(timer);},50);})();",null);
                }
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_START "+galleryFirstChannelPageKind(url)+" shown="+galleryFrameShown);
                    // Once the approved official embed is visible, do not cover it for
                    // transient internal navigation or another load of the same embed.
                    if(firstEmbedVisible[0]&&(galleryFirstChannelEmbed(url)||"about:blank".equals(url))){
                        galleryVisualEpoch++;
                        v.setAlpha(1f);
                        if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                        android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_KEEP_FRAME_VISIBLE");
                        return;
                    }
                    if(galleryFrameShown&&(isGalleryFirstChannelPage(url)||isGalleryOriginalTvPage(url))){
                        final long nextDeadline=android.os.SystemClock.uptimeMillis()+90000L;
                        v.postDelayed(()->galleryPollFirstChannelFrame(v,nextDeadline),1200L);
                        v.postDelayed(()->{
                            if(galleryOriginal==v&&!galleryFrameShown&&isGalleryFirstChannelPage(v.getUrl()))
                                galleryRevealDirectRutube(v);
                        },90000L);
                    }
                    firstEmbedVisible[0]=false;
                    galleryFrameDiagnostic="WAITING_DOCUMENT";
                }
                galleryVisualEpoch++;
                galleryRevealPending=false;galleryFrameShown=false;galleryLocateInFlight=false;
                galleryReadySince=0L;
                v.setAlpha(youtube?1f:0f);
                v.setFocusable(false);v.setFocusableInTouchMode(false);
                if(galleryPlayerStatus!=null){
                    galleryPlayerStatus.setText("Загрузка оригинального плеера…");
                    galleryPlayerStatus.setVisibility(View.VISIBLE);
                    galleryPlayerStatus.bringToFront();
                }
                final int pageEpoch=galleryVisualEpoch;
                if(!direct&&!youtube)v.postDelayed(()->{if(galleryOriginal==v&&galleryVisualEpoch==pageEpoch)galleryLocateOriginalFrame(v,source,0);},250L);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_DOCUMENT_START");
            }
            @Override public void onReceivedError(WebView v,android.webkit.WebResourceRequest request,android.webkit.WebResourceError error){
                if(galleryOriginal!=v)return;
                if(youtube)android.util.Log.w("RuFilmTV-DIAG","GALLERY_YOUTUBE_NETWORK "+error.getErrorCode()+" "+request.getUrl().getHost()+request.getUrl().getPath());
                if(!request.isForMainFrame()){
                    if(java.util.Objects.equals(original.getHost(),request.getUrl().getHost()))
                        android.util.Log.w("RuFilmTV-DIAG","GALLERY_PROVIDER_RESOURCE_ERROR code="+error.getErrorCode());
                    return;
                }
                galleryFrameDiagnostic="DOCUMENT_ERROR_"+error.getErrorCode();
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_DOCUMENT_ERROR code="+error.getErrorCode());
            }
            @Override public void onReceivedHttpError(WebView v,android.webkit.WebResourceRequest request,android.webkit.WebResourceResponse response){
                if(galleryOriginal!=v)return;
                if(youtube)android.util.Log.w("RuFilmTV-DIAG","GALLERY_YOUTUBE_HTTP "+response.getStatusCode()+" "+request.getUrl().getHost()+request.getUrl().getPath());
                if(!request.isForMainFrame()){
                    if(java.util.Objects.equals(original.getHost(),request.getUrl().getHost()))
                        android.util.Log.w("RuFilmTV-DIAG","GALLERY_PROVIDER_RESOURCE_HTTP status="+response.getStatusCode());
                    return;
                }
                galleryFrameDiagnostic="HTTP_"+response.getStatusCode();
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_DOCUMENT_HTTP status="+response.getStatusCode());
            }
            @Override public void onPageCommitVisible(WebView v,String url){
                if(galleryOriginal!=v)return;
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_COMMIT "+galleryFirstChannelPageKind(url));
                    if(galleryFirstChannelEmbed(url)&&galleryFirstChannelEmbed(v.getUrl())){
                        galleryRevealDirectRutube(v);
                        firstEmbedVisible[0]=galleryFrameShown;
                    }
                }else if(youtube)galleryRevealYoutube(v);else if(rutube)galleryRevealDirectRutube(v);else galleryLocateOriginalFrame(v,source,0);
            }
            @Override public void onPageFinished(WebView v,String url){
                if(galleryOriginal!=v)return;
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_FINISH "+galleryFirstChannelPageKind(url));
                    if(galleryFirstChannelEmbed(url)&&galleryFirstChannelEmbed(v.getUrl())){
                        galleryRevealDirectRutube(v);
                        firstEmbedVisible[0]=galleryFrameShown;
                    }
                    return;
                }
                if(rutube){galleryRevealDirectRutube(v);return;}
                if(ntv){galleryFitNtvPlayer(v,0);return;}
                if(youtube){galleryRevealYoutube(v);return;}
                galleryLocateOriginalFrame(v,source,0);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_DOCUMENT_FINISH");
                String color=String.format(java.util.Locale.US,"#%06X",accent&0xffffff);
                String css=":focus-visible{outline:3px solid "+color+" !important;outline-offset:2px !important;}";
                v.evaluateJavascript("(function(){var s=document.createElement('style');s.textContent="+org.json.JSONObject.quote(css)+";document.head.appendChild(s);})()",null);
            }
        });
        player.setWebChromeClient(new android.webkit.WebChromeClient(){
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(galleryOriginal!=player||customView!=null){callback.onCustomViewHidden();return;}
                galleryClearRutubeCursor();
                galleryFullscreenOwner=player;
                galleryRootVisibility=rootLayout.getVisibility();
                galleryFullscreenKeepScreen=(getWindow().getAttributes().flags&WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)!=0;
                customView=view;customViewCallback=callback;
                View decor=getWindow().getDecorView();
                previousSystemUiVisibility=decor.getSystemUiVisibility();
                fullscreenContainer=new CursorVisibleFrame(MainActivity.this);
                fullscreenContainer.setBackgroundColor(Color.BLACK);
                fullscreenContainer.addView(view,new FrameLayout.LayoutParams(-1,-1));
                ((ViewGroup)decor).addView(fullscreenContainer,new ViewGroup.LayoutParams(-1,-1));
                rootLayout.setVisibility(View.INVISIBLE);
                installFullscreenCursor(view);
                if(view instanceof ViewGroup)((ViewGroup)view).setDescendantFocusability(ViewGroup.FOCUS_AFTER_DESCENDANTS);
                view.setFocusable(true);view.setFocusableInTouchMode(true);
                view.requestFocus();
                view.post(()->{if(galleryFullscreenOwner==player&&!view.hasFocus())view.requestFocus();});
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_FULLSCREEN_ENTER_SAME_WEBVIEW");
                decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            }
            @Override public void onHideCustomView(){if(galleryFullscreenOwner==player)galleryExitFullscreen();}
        });
        galleryOriginalHolder.addView(player,new FrameLayout.LayoutParams(-1,-1));
        galleryPlayerStatus=text("Загрузка оригинального плеера…",15,Color.WHITE,true);
        galleryPlayerStatus.setGravity(Gravity.CENTER);
        galleryPlayerStatus.setBackgroundColor(bg|0xff000000);
        galleryPlayerStatus.setClickable(true);
        galleryPlayerStatus.setElevation(dp(12));
        galleryPlayerStatus.setAlpha(1f);
        galleryOriginalHolder.addView(galleryPlayerStatus,new FrameLayout.LayoutParams(-1,-1));
        galleryPlayerStatus.bringToFront();
        // Navigate normally to the real detail document. The site creates
        // its own iframe and supplies its own player session and permissions.
        // Do not rewrite frame URLs, provider tokens, headers or access checks.
        if(firstChannel){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_IN_FRAME");
            player.loadUrl(galleryFirstChannelEmbed(source)?pageUrl:source);
            player.postDelayed(()->galleryPollFirstChannelFrame(player,firstDeadline),1000L);
            player.postDelayed(()->galleryCheckFirstChannelVideo(player,firstEmbedVisible,firstDeadline+30000L),3000L);
        }else if(rutube){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_RUTUBE_EMBED_IN_FRAME");
            player.loadUrl(source);
        }else if(ntv){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_OFFICIAL_PAGE_IN_FRAME");
            player.loadUrl(source);
        }else if(youtube){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_LIGHTWEIGHT_EMBED");
            if(web!=null&&web!=player&&web.getVisibility()!=View.VISIBLE&&galleryFirstChannelPausedCatalog==null){
                galleryFirstChannelPausedCatalog=web;
                web.stopLoading();
                web.onPause();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_CATALOG_PAUSED");
            }
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_OPAQUE_FRAME hardware="+player.isHardwareAccelerated()+" layer="+player.getLayerType());
            String html="<!doctype html><html><head><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\"><meta name=\"referrer\" content=\"strict-origin-when-cross-origin\"><style>html,body{margin:0;width:100%;height:100%;overflow:hidden;background:#000}iframe{display:block;width:100%;height:100%;border:0}</style></head><body><div style=\"width:100%;height:100%\"><iframe src=\""+android.text.TextUtils.htmlEncode(source)+"\" title=\"YouTube video player\" referrerpolicy=\"strict-origin-when-cross-origin\" allow=\"accelerometer; autoplay; encrypted-media; gyroscope; picture-in-picture; fullscreen\" allowfullscreen></iframe></div></body></html>";
            player.loadDataWithBaseURL("https://tv.rufilm.gallery.test/",html,"text/html","UTF-8",null);
        }else player.loadUrl(pageUrl);
        // onPageStarted owns the readiness polling for this navigation.
        // A separate UI deadline also covers navigation errors and missing callbacks.
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            if(galleryOriginal!=player||galleryPlayerStatus==null||galleryPlayerStatus.getVisibility()!=View.VISIBLE)return;
            if(firstChannel&&(galleryFirstChannelEmbed(player.getUrl())||isGalleryFirstChannelPage(player.getUrl()))&&
                !galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")&&!galleryFrameDiagnostic.startsWith("HTTP_")){
                galleryRevealDirectRutube(player);
                firstEmbedVisible[0]=galleryFrameShown;
                if(galleryFrameShown){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_TIMEOUT_SHOW_OFFICIAL_PAGE");
                    return;
                }
            }
            galleryRevealPending=false;
            galleryPlayerStatus.setText((firstChannel?"Первый канал: ":ntv?"НТВ: ":rutube?"RUTUBE: ":galleryYoutubeEmbed(source)?"YouTube: ":"Alloha: ")+galleryFrameDiagnostic+"\nНажмите для повтора.");
            galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();if(firstChannel)galleryCurrentProvider="Первый канал";else if(galleryYoutubeEmbed(source))galleryCurrentProvider="YouTube";galleryOpenOriginal(source,pageUrl);});
            android.util.Log.w("RuFilmTV-DIAG","GALLERY_ORIGINAL_TIMEOUT");
        },(firstChannel||ntv)?90000L:15000L);
    }
    private boolean galleryIsNtvAdRequest(String rawUrl){
        if(rawUrl==null)return false;
        try{
            Uri u=Uri.parse(rawUrl);
            String host=u.getHost(),path=u.getPath();
            if(host==null||path==null)return false;
            host=host.toLowerCase(java.util.Locale.ROOT);
            path=path.toLowerCase(java.util.Locale.ROOT);
            // The NTV log identifies this exact Yandex video-ad bootstrap.
            // Do not block yastatic.net generally: it may serve legitimate assets.
            return (host.equals("yastatic.net")||host.endsWith(".yastatic.net"))&&
                path.equals("/pcode-static/measurers/122/video/adserving.js");
        }catch(Exception ignored){return false;}
    }
    private void galleryFitNtvPlayer(WebView player,int attempt){
        if(galleryOriginal!=player||galleryFrameShown||isFinishing()||isDestroyed())return;
        if(attempt>=60){
            galleryFrameDiagnostic="NTV_PLAYER_NOT_FOUND";
            if(galleryPlayerStatus!=null)galleryPlayerStatus.setText("НТВ: плеер не найден\\nНажмите для повтора.");
            return;
        }
        String js="(function(){try{var p=document.querySelector('.ntv-player')||document.querySelector('#video-vod')||document.querySelector('#vod-player__wrapp')||document.querySelector('#video-vod .video-js')||document.querySelector('#vod-player__wrapp video');if(!p)return 'WAIT_PLAYER';" +
            "function css(e,o){Object.keys(o).forEach(function(k){e.style.setProperty(k,o[k],'important');});}" +
            "var adCss=document.createElement('style');adCss.id='gallery-ntv-ad-cleanup';adCss.textContent='[id^=adfox_],[class*=adfox],iframe[src*=adfox],[data-adfox],.ntv-banner-ad,.ntv-ad-banner{display:none!important;visibility:hidden!important;pointer-events:none!important;width:0!important;height:0!important;min-width:0!important;min-height:0!important;max-width:0!important;max-height:0!important}';(document.head||document.documentElement).appendChild(adCss);" +
            "function cleanNtvAds(){document.querySelectorAll('[id^=adfox_],[class*=adfox],iframe[src*=adfox],[data-adfox],.ntv-banner-ad,.ntv-ad-banner').forEach(function(e){if(e.matches('video,video *, .video-js,.video-js *')||e.querySelector('video'))return;e.style.setProperty('display','none','important');e.style.setProperty('visibility','hidden','important');e.style.setProperty('pointer-events','none','important');});}" +
            "cleanNtvAds();if(!document.__galleryNtvAdObserver&&document.documentElement){document.__galleryNtvAdObserver=new MutationObserver(cleanNtvAds);document.__galleryNtvAdObserver.observe(document.documentElement,{childList:true,subtree:true});}" +
            "var video=p.matches&&p.matches('video')?p:p.querySelector('video.vjs-tech,video');" +
            "var root=p.matches&&p.matches('video')?(p.closest('.video-js,.ntv-player,#video-vod,#vod-player__wrapp')||p):p;" +
            "for(var n=root;n&&n!==document.body;n=n.parentElement){if(n.parentElement)Array.from(n.parentElement.children).forEach(function(x){if(x!==n&&!x.contains(root))css(x,{display:'none'});});}" +
            "css(document.documentElement,{width:'100%',height:'100%',margin:'0',padding:'0',overflow:'hidden',background:'#000'});" +
            "css(document.body,{width:'100%',height:'100%',margin:'0',padding:'0',overflow:'hidden',background:'#000'});" +
            "css(root,{position:'fixed',inset:'0',left:'0',top:'0',right:'0',bottom:'0',width:'100vw',height:'100vh',minWidth:'0',minHeight:'0',maxWidth:'none',maxHeight:'none',margin:'0',padding:'0',border:'0',boxSizing:'border-box',overflow:'hidden',background:'#000',zIndex:'999999',transform:'none',aspectRatio:'auto'});" +
            "root.querySelectorAll('.video-js').forEach(function(e){css(e,{position:'absolute',inset:'0',width:'100%',height:'100%',margin:'0',padding:'0',aspectRatio:'auto',overflow:'hidden',boxSizing:'border-box'});});" +
            "root.querySelectorAll('video.vjs-tech,video').forEach(function(e){css(e,{position:'absolute',inset:'0',width:'100%',height:'100%',margin:'0',padding:'0',objectFit:'contain',maxWidth:'none',maxHeight:'none'});});" +
            "if(!video)return 'WAIT_VIDEO';return 'READY';" +
            "}catch(e){return 'NTV_JS_ERROR';}})()";
        player.evaluateJavascript(js,result->{
            if(galleryOriginal!=player||galleryFrameShown)return;
            String state=result==null?"NO_RESULT":result.replace("\"","");
            if("READY".equals(state)){
                galleryFrameDiagnostic="NTV_PLAYER_READY";
                galleryRevealDirectRutube(player);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_NTV_FRAME_VISIBLE");
            }else{
                galleryFrameDiagnostic=state;
                player.postDelayed(()->galleryFitNtvPlayer(player,attempt+1),500L);
            }
        });
    }
    private void galleryRevealYoutube(WebView player){
        if(galleryOriginal!=player||galleryFrameShown||galleryRevealPending)return;
        if(galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")||galleryFrameDiagnostic.startsWith("HTTP_"))return;
        final int epoch=galleryVisualEpoch;
        galleryRevealPending=true;
        player.postVisualStateCallback(epoch,new WebView.VisualStateCallback(){
            @Override public void onComplete(long requestId){
                if(galleryOriginal!=player||galleryVisualEpoch!=epoch)return;
                galleryRevealPending=false;galleryFrameShown=true;
                player.setFocusable(true);player.setFocusableInTouchMode(true);
                if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                if(!player.isInTouchMode())player.requestFocus();
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_YOUTUBE_READY hardware="+player.isHardwareAccelerated()+" layer="+player.getLayerType()+" size="+player.getWidth()+"x"+player.getHeight());
            }
        });
    }
    private void galleryRevealDirectRutube(WebView player){
        if(galleryOriginal!=player||galleryFrameShown)return;
        if(galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")||galleryFrameDiagnostic.startsWith("HTTP_"))return;
        galleryFrameShown=true;
        player.setAlpha(1f);player.setFocusable(true);player.setFocusableInTouchMode(true);
        if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
        if(!player.isInTouchMode())player.requestFocus();
        android.util.Log.i("RuFilmTV-DIAG","Первый канал".equals(galleryCurrentProvider)?"GALLERY_1TV_FRAME_VISIBLE":"NTV".equals(galleryCurrentProvider)?"GALLERY_NTV_FRAME_VISIBLE":"GALLERY_RUTUBE_EMBED_VISIBLE");
    }
    private void galleryLocateOriginalFrame(WebView player,String source,int attempt){
        if(galleryOriginal!=player||galleryRevealPending||galleryFrameShown||galleryLocateInFlight)return;
        galleryLocateInFlight=true;
        final int epoch=galleryVisualEpoch;
        String js="(function(src,focus){try{if(!document.body||location.protocol!=='https:')return 'DOCUMENT_NOT_READY';var want=new URL(src,location.href);"+
            "var frames=Array.from(document.querySelectorAll('iframe'));"+
            "var f=frames.find(function(x){try{return new URL(x.getAttribute('src')||'',location.href).href===want.href;}catch(e){return false;}});"+
            "if(!f){var matches=frames.filter(function(x){try{var u=new URL(x.getAttribute('src')||'',location.href);return u.origin===want.origin&&u.pathname===want.pathname;}catch(e){return false;}});if(matches.length===1)f=matches[0];}"+
            "if(!f)return 'FRAME_NOT_FOUND_'+frames.length;"+
            "var st=getComputedStyle(f),before=f.getBoundingClientRect();if(st.visibility==='hidden'||st.display==='none'||before.width<8||before.height<8)return 'FRAME_HIDDEN';"+
            "if(innerWidth<8||innerHeight<8)return 'VIEWPORT_NOT_READY';"+
            "var w=f.parentElement;if(!w)return 'WRAPPER_NOT_FOUND';var wrap=w.classList.contains('fluid-width-video-wrapper');"+
            "function style(el,values){Object.keys(values).forEach(function(k){el.style.setProperty(k,values[k],'important');});}"+
            "var vw=Math.min(innerWidth,document.documentElement.clientWidth||innerWidth),vh=Math.min(innerHeight,document.documentElement.clientHeight||innerHeight);"+
            "function hideChrome(el){if(!el||el===document.body||el===document.documentElement||el.contains(f)||el.querySelector('iframe,video,dialog,[role=dialog],[role=alert]'))return;style(el,{visibility:'hidden','pointer-events':'none'});}"+
            "function outerChrome(){if(!f.isConnected)return;document.querySelectorAll('header.banner.navbar,.middle-header,footer.site-footer,a.back-to-top,nav,aside,[role=navigation]').forEach(function(el){if(!el.querySelector('form'))hideChrome(el);});"+
            "document.querySelectorAll('form').forEach(function(el){if(el.contains(f)||el.querySelector('input[type=password],iframe,video'))return;var search=el.querySelector('input[type=search],input[name=search],input[name=story],input[name=q]');var submit=Array.from(el.querySelectorAll('button,input[type=submit]')).some(function(b){return (b.textContent||b.value||'').trim().toLowerCase()==='поиск';});if(search&&submit)hideChrome(el);});"+
            "document.querySelectorAll('button,input[type=submit],input[type=button]').forEach(function(el){if((el.textContent||el.value||'').trim().toLowerCase()==='поиск'){var form=el.closest('form');if(form&&!form.querySelector('input[type=password]'))hideChrome(form);else if(!form)hideChrome(el);}});"+
            "var links=Array.from(document.querySelectorAll('a[href]')).filter(function(el){if(el.contains(f)||el.closest('dialog,[role=dialog],[role=alert]'))return false;try{var u=new URL(el.href,location.href);return u.origin===location.origin&&/смотреть онлайн|все серии/i.test(el.textContent||'');}catch(e){return false;}});"+
            "links.forEach(function(el){var group=null;for(var n=el.parentElement,k=0;n&&k<5;n=n.parentElement,k++){if(n===document.body||n.contains(f)||n.querySelector('iframe,video,form,dialog,[role=dialog],[role=alert]'))break;var aa=Array.from(n.querySelectorAll('a[href]'));if(aa.length>=2&&aa.length<=40&&aa.every(function(a){return links.indexOf(a)>=0;}))group=n;}hideChrome(group||el);});}"+
            "if(window.__rfGalleryFittedFrame!==f){outerChrome();window.__rfGalleryFittedFrame=f;if(window.__rfGalleryChromeObserver)window.__rfGalleryChromeObserver.disconnect();var pending=false;var observer=new MutationObserver(function(){if(pending)return;pending=true;setTimeout(function(){pending=false;outerChrome();},500);});window.__rfGalleryChromeObserver=observer;observer.observe(document.body,{childList:true,subtree:true});setTimeout(function(){observer.disconnect();},8000);}"+
            "style(document.documentElement,{overflow:'hidden','overscroll-behavior':'none'});"+
            "style(document.body,{overflow:'hidden','overscroll-behavior':'none'});"+
            "if(wrap)style(w,{position:'fixed',left:'0',top:'0',right:'auto',bottom:'auto',width:vw+'px',height:vh+'px','padding-top':'0',padding:'0',margin:'0','box-sizing':'border-box','max-width':'none','max-height':'none'});"+
            "style(f,wrap?{width:'100%',height:'100%',left:'0',top:'0',margin:'0',border:'0','box-sizing':'border-box'}:{position:'fixed',width:vw+'px',height:vh+'px',left:'0',top:'0',right:'auto',bottom:'auto',margin:'0',border:'0','box-sizing':'border-box'});"+
            "window.scrollTo(0,0);"+
            "if(!window.__rfGalleryOuterScrollLock){window.__rfGalleryOuterScrollLock=true;window.addEventListener('scroll',function(){if(window.scrollX||window.scrollY)window.scrollTo(0,0);},{passive:true});}"+
            "function fits(b){var dx=Math.max(4,vw*.035),dy=Math.max(4,vh*.035);return b.width>=vw*.965&&b.height>=vh*.965&&Math.abs(b.left)<=dx&&Math.abs(b.top)<=dy&&Math.abs(b.right-vw)<=dx&&Math.abs(b.bottom-vh)<=dy;}"+
            "var b=f.getBoundingClientRect();"+
            "if(!fits(b))return 'FRAME_GEOMETRY_'+Math.round(b.width)+'x'+Math.round(b.height)+'_AT_'+Math.round(b.left)+'_'+Math.round(b.top)+'_VIEW_'+vw+'x'+vh;"+
            "var l=Math.max(0,b.left),t=Math.max(0,b.top),r=Math.min(vw,b.right),d=Math.min(vh,b.bottom),ix=Math.min(8,(r-l)/4),iy=Math.min(8,(d-t)/4);"+
            "var points=[[l+ix,t+iy],[r-ix,t+iy],[l+ix,d-iy],[r-ix,d-iy],[(l+r)/2,(t+d)/2],[r-(r-l)*.10,d-(d-t)*.07],[r-(r-l)*.05,d-(d-t)*.07],[r-(r-l)*.16,d-(d-t)*.07]];"+
            "var covered=points.filter(function(q){return document.elementFromPoint(q[0],q[1])!==f;}).length;"+
            "if(focus&&covered===0&&document.activeElement!==f)f.focus({preventScroll:true});"+
            "return covered===0?'READY':'READY_WITH_OVERLAY_'+covered;}catch(e){return 'JS_ERROR';}})("+org.json.JSONObject.quote(source)+","+(player.hasFocus()&&!player.isInTouchMode())+")";
        player.evaluateJavascript(js,result->{
            if(galleryOriginal!=player||galleryVisualEpoch!=epoch)return;
            galleryLocateInFlight=false;
            if(galleryRevealPending||galleryFrameShown)return;
            String status=result==null?"NO_JS_RESULT":result.replace("\"","");
            if(!galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")&&!galleryFrameDiagnostic.startsWith("HTTP_"))galleryFrameDiagnostic=status;
            if("READY".equals(status)){
                galleryFrameDiagnostic=status;
                galleryRevealPending=true;
                player.postVisualStateCallback(epoch,new WebView.VisualStateCallback(){
                    @Override public void onComplete(long requestId){
                        if(galleryOriginal!=player||galleryVisualEpoch!=epoch||!galleryRevealPending)return;
                        player.postOnAnimation(()->{
                            if(galleryOriginal!=player||galleryVisualEpoch!=epoch||!galleryRevealPending)return;
                            galleryRevealPending=false;galleryFrameShown=true;
                            player.setAlpha(1f);
                            player.setFocusable(true);player.setFocusableInTouchMode(true);
                            if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                            if(!player.isInTouchMode())player.requestFocus();
                            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ORIGINAL_FRAME_VISIBLE "+status);
                        });
                    }
                });
            }else if(attempt<45){
                galleryReadySince=0L;
                if(attempt%5==0)android.util.Log.i("RuFilmTV-DIAG","GALLERY_FRAME_STATUS "+status+" attempt="+attempt);
                player.postDelayed(()->{if(galleryOriginal==player&&galleryVisualEpoch==epoch)galleryLocateOriginalFrame(player,source,attempt+1);},300L);
            }else{
                player.setFocusable(false);
                if(galleryPlayerStatus!=null){
                    galleryPlayerStatus.setText((galleryRutubeId(source)!=null?"RUTUBE: ":galleryYoutubeEmbed(source)?"YouTube: ":"Alloha: ")+galleryFrameDiagnostic+"\nНажмите для повтора.");
                    galleryPlayerStatus.setVisibility(View.VISIBLE);
                }
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_FRAME_FINAL "+galleryFrameDiagnostic);
            }
        });
    }
'''
once("    private void sidebarProviderIcon(Button b,String provider){",methods+"\n    private void sidebarProviderIcon(Button b,String provider){")
# Catalog: use the actual next numbered page to provide a denser, non-duplicated group.
a=s.index("    private void loadNativeFilmsFromPage(WebView view) {")
b=s.index("    private void addNativeFilmPagination",a)
catalog=s[a:b]
def cat(old,new):
    global catalog
    if catalog.count(old)!=1:raise SystemExit("catalog group anchor "+old[:100])
    catalog=catalog.replace(old,new,1)
cat('"var out=[],seen={},usedImages={};function clean(s)', '"function collect(doc,base){var out=[],seen={},usedImages={};function clean(s)')
cat('new URL(s,location.href).href','new URL(s,base).href')
cat('new URL(s,location.href);return u.origin===location.origin','new URL(s,base);return u.origin===location.origin')
cat("document.querySelectorAll('a[href]')","doc.querySelectorAll('a[href]')")
cat("document.querySelectorAll('.pagination a", "doc.querySelectorAll('.pagination a")
cat(r'''          "return JSON.stringify({items:out.slice(0,120),pages:pg});}catch(e){return '{\\\"items\\\":[],\\\"pages\\\":[]}';}})( )";''',r'''          "return {items:out.slice(0,120),pages:pg};}" +
          "var key=location.href,requested="+requestedGalleryPage+",size=16,wanted=requested*size+1;" +
          "function number(url){try{var u=new URL(url),m=u.pathname.match(/\\/page\\/(\\d+)\\/?$/i);return m?Number(m[1]):Number(u.searchParams.get('page')||1);}catch(e){return 1;}}" +
          "function nextLink(data,base,n){var direct=data.pages.find(function(p){return Number(p.label)===n+1;});var next=direct||data.pages.find(function(p){return /^(?:›|»|next|след|вперед)/i.test(p.label);});try{if(!next)return null;var u=new URL(next.url,base);return u.origin===location.origin&&u.href!==base?u.href:null;}catch(e){return null;}}" +
          "function append(state,data){data.items.forEach(function(x){if(!state.seen[x.url]){state.seen[x.url]=true;state.items.push(x);}});}" +
          "var c=window.__rfGalleryNumbered;if(!c||c.key!==key){var first=collect(document,key),n=number(key);c={key:key,items:[],seen:Object.create(null),visited:Object.create(null),next:nextLink(first,key,n),source:n,pending:false,error:false};c.visited[key]=true;append(c,first);window.__rfGalleryNumbered=c;}" +
          "function result(){var count=Math.max(1,Math.ceil(c.items.length/size)),last=count+(c.next&&c.items.length%size===0?1:0),page=Math.min(requested,last),pages=[];function add(label,i){if(i>=1&&i<=last)pages.push({label:label,url:key,active:i===page&&label===String(i),galleryPage:i});}if(page>1)add('‹',page-1);var lo=Math.max(1,page-3),hi=Math.min(last,page+3);if(lo>1)add('1',1);for(var i=lo;i<=hi;i++)add(String(i),i);if(page<last)add('›',page+1);return JSON.stringify({items:c.items.slice((page-1)*size,page*size),pages:pages,loadError:c.error});}" +
          "if(c.items.length>=wanted||!c.next)return result();if(c.pending)return JSON.stringify({pending:true});if(c.error){c.error=false;return result();}" +
          "c.pending=true;var stop=false,timeout=setTimeout(function(){stop=true;c.pending=false;c.error=true;},12000);" +
          "function finish(error){if(stop)return;clearTimeout(timeout);c.pending=false;c.error=!!error;stop=true;}" +
          "function fill(){if(stop)return;if(c.items.length>=wanted||!c.next){finish(false);return;}var url=c.next;if(c.visited[url]){c.next=null;finish(false);return;}fetch(url,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw Error('HTTP '+r.status);return r.text();}).then(function(html){if(stop)return;var data=collect(new DOMParser().parseFromString(html,'text/html'),url);if(!data.items.length){finish(true);return;}c.visited[url]=true;append(c,data);c.source++;c.next=nextLink(data,url,c.source);fill();}).catch(function(){finish(true);});}" +
          "fill();return JSON.stringify({pending:true});" +
          "}catch(e){return '{\\\"items\\\":[],\\\"pages\\\":[]}';}})( )";''')
cat('    private void loadNativeFilmsFromPage(WebView view) {','''    private void loadNativeFilmsFromPage(WebView view) {
        Integer saved=view==null?null:galleryCatalogPages.get(view.getUrl());
        loadNativeFilmsFromPage(view,saved==null?1:saved);
    }
    private void loadNativeFilmsFromPage(WebView view,int requestedGalleryPage) {''')
cat('                org.json.JSONArray items = payload.optJSONArray("items");','''                if(payload.optBoolean("pending",false)){
                    new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
                        if(generation==nativeCatalogGeneration&&java.util.Objects.equals(requestedCatalogUrl,view.getUrl()))
                            loadNativeFilmsFromPage(view,requestedGalleryPage);
                    },250L);
                    return;
                }
                if(payload.optBoolean("loadError",false))
                    android.util.Log.w("RuFilmTV-DIAG","GALLERY_CATALOG_NEXT_SOURCE_FAILED");
                org.json.JSONArray items = payload.optJSONArray("items");''')
s=s[:a]+catalog+s[b:]
# A single numbered footer switches virtual pages; do not navigate or split into "parts".
once('''            button.setOnClickListener(v -> {
                if (web == null) return;
                nativeCatalogGeneration++;
                showNativeCatalogLoading();
                nativeCatalogLayer.setVisibility(View.VISIBLE);
                web.setVisibility(View.INVISIBLE);
                web.loadUrl(url);
            });''','''            button.setOnClickListener(v -> {
                if (web == null) return;
                int virtualPage=page.optInt("galleryPage",0);
                if(virtualPage>0){
                    if(web.getUrl()!=null)galleryCatalogPages.put(web.getUrl(),virtualPage);
                    nativeCatalogGeneration++;
                    showNativeCatalogLoading();
                    loadNativeFilmsFromPage(web,virtualPage);
                    return;
                }
                nativeCatalogGeneration++;
                showNativeCatalogLoading();
                nativeCatalogLayer.setVisibility(View.VISIBLE);
                web.setVisibility(View.INVISIBLE);
                web.loadUrl(url);
            });''')
once('        bar.setPadding(0, dp(22), 0, dp(28));','        bar.setPadding(0,dp(2),0,dp(2));')
once('            button.setTextSize(14);\n            button.setMinWidth(dp(46));','''            boolean current=page.optBoolean("active",false);
            button.setTextSize(12);
            button.setMinWidth(0);button.setMinimumWidth(0);
            button.setMinHeight(0);button.setMinimumHeight(0);
            button.setPadding(dp(6),0,dp(6),0);''')
once('            LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(-2, dp(44));\n            bp.setMargins(dp(4), 0, dp(4), 0);\n            bar.addView(button, bp);','''            LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(dp(current?62:60),dp(current?34:31));
            bp.gravity=Gravity.CENTER_VERTICAL;
            bp.setMargins(dp(3),0,dp(3),0);
            bar.addView(button,bp);''')
p.write_text(s,encoding="utf-8")
print("Gallery 4: original embed, provider tabs and dense catalog installed")
