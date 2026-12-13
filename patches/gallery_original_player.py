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
        cinema.addView(galleryOriginalHolder,playerParams);
        cinema.addView(sourceScroll,sourceParams);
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
once('    @Override protected void onPause(){\n        galleryPauseHero();','    @Override protected void onPause(){\n        galleryPauseHero();\n        if(galleryOriginal!=null)galleryOriginal.onPause();')
once('        galleryScheduleHero();\n        boolean returningFromNativePlayer','        galleryScheduleHero();\n        if(galleryOriginal!=null)galleryOriginal.onResume();\n        boolean returningFromNativePlayer')
once('if(customView!=null){hideCustomView();return;}if(web!=null&&web.canGoBack())','if(customView!=null){hideCustomView();return;}if(galleryOriginal!=null&&galleryOriginal.hasFocus()&&gallerySourceButtons!=null&&gallerySourceButtons.getChildCount()>0){gallerySourceButtons.getChildAt(0).requestFocus();return;}if(web!=null&&web.canGoBack())')
# Give the original WebView first access to ordinary Android TV keys.
# Mouse, touch and hover continue along the original Android input paths.
once('    @Override public boolean dispatchKeyEvent(KeyEvent event) {','''    @Override public boolean dispatchKeyEvent(KeyEvent event) {
        if(customView==null&&galleryOriginal!=null&&galleryOriginal.hasFocus()){
            int key=event.getKeyCode();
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
    private WebView galleryOriginal;
    private TextView galleryPlayerStatus;
    private FrameLayout galleryOriginalHolder;
    private LinearLayout gallerySourceButtons;
    private String galleryCurrentProvider="";
    private void galleryReleaseOriginal(){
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
        gallerySourceButtons.removeAllViews();
        java.util.LinkedHashMap<String,String> providers=new java.util.LinkedHashMap<>();
        for(int i=0;i<frames.length();i++){
            org.json.JSONObject f=frames.optJSONObject(i);
            if(f==null||f.optInt("index",-1)<0)continue;
            String provider=f.optBoolean("alloha",false)?"Alloha":f.optString("provider","Плеер");
            if(!providers.containsKey(provider))providers.put(provider,f.optString("src",""));
        }
        String[] priority={"Alloha","OK.ru","VK"};
        java.util.ArrayList<String> order=new java.util.ArrayList<>();
        for(String provider:priority)if(providers.containsKey(provider))order.add(provider);
        for(String provider:providers.keySet())if(!order.contains(provider))order.add(provider);
        for(String provider:order){
            String label="VK".equals(provider)?"VK Видео":provider;
            Button b=button(label,false);
            sidebarProviderIcon(b,provider);
            b.setTextSize(14);
            b.setMinWidth(dp(88));
            LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(-2,dp(44));
            bp.rightMargin=dp(8);
            gallerySourceButtons.addView(b,bp);
            final String src=providers.get(provider);
            b.setId(View.generateViewId());
            b.setOnClickListener(v->{
                gallerySelectSource(provider,src,pageUrl,section);
                if("Alloha".equals(provider)&&galleryOriginal!=null&&!v.isInTouchMode()&&galleryOriginal.getVisibility()==View.VISIBLE){
                    galleryOriginal.requestFocus();
                }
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
            boolean selected=b.getText().toString().equals("VK".equals(provider)?"VK Видео":provider);
            galleryButtons.put(b,selected);
            b.setBackground(galleryButtonBackground(selected));
        }
        if("Alloha".equals(provider)){
            section.setVisibility(View.GONE);
            galleryOriginalHolder.setVisibility(View.VISIBLE);
            if(galleryOriginal==null)galleryOpenOriginal(src,pageUrl);
        }else{
            galleryReleaseOriginal();
            galleryOriginalHolder.setVisibility(View.GONE);
            galleryFilterProvider(section,provider);
            section.setVisibility(View.VISIBLE);
        }
        galleryCurrentProvider=provider;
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
        galleryOriginalHolder.removeAllViews();
        WebView player=new WebView(this);
        galleryOriginal=player;
        player.setBackgroundColor(Color.BLACK);
        player.setVisibility(View.VISIBLE);
        player.setFocusable(false);
        player.setFocusableInTouchMode(false);
        player.setId(View.generateViewId());
        player.setOnFocusChangeListener((v,focused)->{
            if(galleryOriginal!=player)return;
            galleryOriginalHolder.setBackground(galleryRim(focused,false,12));
            if(focused&&!player.isInTouchMode())galleryLocateOriginalFrame(player,source,0);
        });
        if(gallerySourceButtons!=null&&gallerySourceButtons.getChildCount()>0){
            View first=gallerySourceButtons.getChildAt(0);
            player.setNextFocusDownId(first.getId());
            first.setNextFocusUpId(player.getId());
        }
        android.webkit.WebSettings settings=player.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        if(web!=null)settings.setUserAgentString(web.getSettings().getUserAgentString());
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        settings.setSupportMultipleWindows(false);
        settings.setJavaScriptCanOpenWindowsAutomatically(false);
        player.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v,android.webkit.WebResourceRequest request){
                if(!request.isForMainFrame())return false;
                Uri u=request.getUrl();
                return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());
            }
            @Override public void onPageFinished(WebView v,String url){
                if(galleryOriginal!=v)return;
                String color=String.format(java.util.Locale.US,"#%06X",accent&0xffffff);
                String css=":focus-visible{outline:3px solid "+color+" !important;outline-offset:2px !important;}";
                v.evaluateJavascript("(function(){var s=document.createElement('style');s.textContent="+org.json.JSONObject.quote(css)+";document.head.appendChild(s);})()",null);
                galleryLocateOriginalFrame(v,source,0);
            }
        });
        player.setWebChromeClient(new android.webkit.WebChromeClient(){
            @Override public void onShowCustomView(View view,CustomViewCallback callback){
                if(customView!=null){callback.onCustomViewHidden();return;}
                customView=view;customViewCallback=callback;
                View decor=getWindow().getDecorView();
                previousSystemUiVisibility=decor.getSystemUiVisibility();
                fullscreenContainer=new CursorVisibleFrame(MainActivity.this);
                fullscreenContainer.setBackgroundColor(Color.BLACK);
                fullscreenContainer.addView(view,new FrameLayout.LayoutParams(-1,-1));
                ((ViewGroup)decor).addView(fullscreenContainer,new ViewGroup.LayoutParams(-1,-1));
                rootLayout.setVisibility(View.GONE);
                decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_FULLSCREEN|View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY);
                getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            }
            @Override public void onHideCustomView(){hideCustomView();}
        });
        galleryOriginalHolder.addView(player,new FrameLayout.LayoutParams(-1,-1));
        galleryPlayerStatus=text("Загрузка оригинального плеера…",15,Color.WHITE,true);
        galleryPlayerStatus.setGravity(Gravity.CENTER);
        galleryPlayerStatus.setBackgroundColor(bg);
        galleryPlayerStatus.setClickable(true);
        galleryOriginalHolder.addView(galleryPlayerStatus,new FrameLayout.LayoutParams(-1,-1));
        // Navigate normally to the real detail document. The site creates
        // its own iframe and supplies its own player session and permissions.
        // Do not rewrite frame URLs, provider tokens, headers or access checks.
        player.loadUrl(pageUrl);
        // A separate UI deadline also covers navigation errors and missing callbacks.
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            if(galleryOriginal!=player||galleryPlayerStatus==null||galleryPlayerStatus.getVisibility()!=View.VISIBLE)return;
            galleryPlayerStatus.setText("Не удалось загрузить оригинальный плеер. Нажмите для повтора.");
            galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();galleryOpenOriginal(source,pageUrl);});
            android.util.Log.w("RuFilmTV-DIAG","GALLERY_ORIGINAL_TIMEOUT");
        },20000L);
    }
    private void galleryLocateOriginalFrame(WebView player,String source,int attempt){
        if(galleryOriginal!=player)return;
        String js="(function(src,focus){try{var want=new URL(src,location.href);"+
            "var frames=Array.from(document.querySelectorAll('iframe'));"+
            "var f=frames.find(function(x){try{return new URL(x.getAttribute('src')||'',location.href).href===want.href;}catch(e){return false;}});"+
            "if(!f){var matches=frames.filter(function(x){try{var u=new URL(x.getAttribute('src')||'',location.href);return u.origin===want.origin&&u.pathname===want.pathname;}catch(e){return false;}});if(matches.length===1)f=matches[0];}"+
            "if(!f||f.getBoundingClientRect().width<8||f.getBoundingClientRect().height<8)return false;"+
            "var st=getComputedStyle(f);if(st.visibility==='hidden'||st.display==='none')return false;"+
            "var sizes={position:'fixed',left:'0',top:'0',right:'auto',bottom:'auto',width:'100vw',height:'100vh','min-width':'0','min-height':'0','max-width':'none','max-height':'none',margin:'0',padding:'0',border:'0','box-sizing':'border-box'};"+
            "Object.keys(sizes).forEach(function(k){f.style.setProperty(k,sizes[k],'important');});"+
            "var b=f.getBoundingClientRect();if(Math.abs(b.left)>3||Math.abs(b.top)>3||Math.abs(b.width-innerWidth)>3||Math.abs(b.height-innerHeight)>3)return false;"+
            "var points=[[2,2],[innerWidth-3,2],[2,innerHeight-3],[innerWidth-3,innerHeight-3],[innerWidth/2,innerHeight/2]];"+
            "if(!points.every(function(q){return document.elementFromPoint(q[0],q[1])===f;}))return false;"+
            "if(focus&&document.activeElement!==f)f.focus({preventScroll:true});return true;}catch(e){return false;}})("+org.json.JSONObject.quote(source)+","+(player.hasFocus()&&!player.isInTouchMode())+")";
        player.evaluateJavascript(js,result->{
            if(galleryOriginal!=player)return;
            if("true".equals(result)){
                player.setVisibility(View.VISIBLE);
                player.setFocusable(true);
                player.setFocusableInTouchMode(true);
                if(galleryPlayerStatus!=null)galleryPlayerStatus.setVisibility(View.GONE);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_ORIGINAL_FRAME_VISIBLE");
            }else if(attempt<15){
                new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->galleryLocateOriginalFrame(player,source,attempt+1),400L);
            }else{
                player.setFocusable(false);
                if(galleryPlayerStatus!=null){
                    galleryPlayerStatus.setText("Не удалось отобразить оригинальный плеер в окне");
                    galleryPlayerStatus.setVisibility(View.VISIBLE);
                }
                android.util.Log.w("RuFilmTV-DIAG","GALLERY_ORIGINAL_FRAME_NOT_FOUND_OR_OCCLUDED");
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
          "var key=location.href,c=window.__rfGalleryGroup;if(c&&c.key===key)return JSON.stringify(c.data||{pending:true});" +
          "var result=collect(document,key),m=location.pathname.match(/\\/page\\/(\\d+)/),n=m?Number(m[1]):Number(new URL(key).searchParams.get('page')||1);" +
          "var next=result.pages.find(function(p){return Number(p.label)===n+1;});" +
          "function mark(last){result.pages=result.pages.filter(function(p){return Number(p.label)!==n&&Number(p.label)!==last;});result.pages.unshift({label:last===n?String(n):n+'–'+last,url:key,active:true});}" +
          "if(result.items.length>=28||!next){mark(n);window.__rfGalleryGroup={key:key,data:result};return JSON.stringify(result);}" +
          "var state={key:key,data:null};window.__rfGalleryGroup=state;" +
          "var done=false;function finish(last){if(done)return;done=true;mark(last);state.data=result;}" +
          "setTimeout(function(){finish(n);},5000);" +
          "fetch(next.url,{credentials:'same-origin'}).then(function(r){if(!r.ok)throw Error();return r.text();}).then(function(html){if(done)return;var extra=collect(new DOMParser().parseFromString(html,'text/html'),next.url),seen={};result.items.forEach(function(x){seen[x.url]=true;});extra.items.forEach(function(x){if(!seen[x.url]){seen[x.url]=true;result.items.push(x);}});extra.pages.forEach(function(x){if(!result.pages.some(function(y){return y.url===x.url;}))result.pages.push(x);});finish(extra.items.length?n+1:n);}).catch(function(){finish(n);});return JSON.stringify({pending:true});" +
          "}catch(e){return '{\\\"items\\\":[],\\\"pages\\\":[]}';}})( )";''')
cat('                org.json.JSONArray items = payload.optJSONArray("items");','''                if(payload.optBoolean("pending",false)){
                    view.postDelayed(()->{if(generation==nativeCatalogGeneration&&java.util.Objects.equals(requestedCatalogUrl,view.getUrl()))loadNativeFilmsFromPage(view);},250L);
                    return;
                }
                org.json.JSONArray items = payload.optJSONArray("items");''')
s=s[:a]+catalog+s[b:]
# Current source group is a status, not a navigation action.
once('            button.setTextSize(14);\n            button.setMinWidth(dp(46));','            button.setTextSize(14);\n            button.setMinWidth(dp(46));\n            if(page.optBoolean("active",false))button.setContentDescription("Текущая страница "+label);')
# Five rows per local page; preserve all server items and navigation.
once('''                for (int i = 0; i < items.length(); i++) {
                    org.json.JSONObject item = items.getJSONObject(i);
                    addNativeFilmCard(item.optString("title"), item.optString("url"),
                        item.optString("image"), item.optString("meta"), generation);
                }
                addNativeFilmPagination(pages);''','''                if(items.length()>0)galleryRenderCatalogSlice(items,pages,generation,0);
                else addNativeFilmPagination(pages);''')
once("    private void addNativeFilmPagination(org.json.JSONArray pages) {",'''    private void galleryRenderCatalogSlice(org.json.JSONArray items,org.json.JSONArray pages,int generation,int slice){
        if(generation!=nativeCatalogGeneration||nativeCatalogGrid==null)return;
        int pageSize=galleryColumns==5?25:30;
        int count=Math.max(1,(items.length()+pageSize-1)/pageSize);
        int index=Math.max(0,Math.min(slice,count-1));
        nativeCatalogGrid.removeAllViews();
        if(sidebarPagination!=null)sidebarPagination.removeAllViews();
        for(int i=index*pageSize;i<Math.min(items.length(),(index+1)*pageSize);i++){
            org.json.JSONObject item=items.optJSONObject(i);
            if(item!=null)addNativeFilmCard(item.optString("title"),item.optString("url"),item.optString("image"),item.optString("meta"),generation);
        }
        addNativeFilmPagination(pages);
        if(count>1&&sidebarPagination!=null){
            LinearLayout local=new LinearLayout(this);
            local.setGravity(Gravity.CENTER);
            Button prev=button("‹",false),next=button("›",false);
            prev.setEnabled(index>0);next.setEnabled(index+1<count);
            prev.setOnClickListener(v->galleryRenderCatalogSlice(items,pages,generation,index-1));
            next.setOnClickListener(v->galleryRenderCatalogSlice(items,pages,generation,index+1));
            local.addView(prev,new LinearLayout.LayoutParams(dp(50),dp(36)));
            TextView number=text("Часть "+(index+1)+" / "+count,13,Color.WHITE,false);
            number.setGravity(Gravity.CENTER);
            local.addView(number,new LinearLayout.LayoutParams(dp(105),dp(36)));
            local.addView(next,new LinearLayout.LayoutParams(dp(50),dp(36)));
            sidebarPagination.addView(local,0,new LinearLayout.LayoutParams(-1,-2));
        }
        nativeCatalogGrid.post(()->{
            if(generation!=nativeCatalogGeneration)return;
            sidebarResizeCatalogCards(nativeCatalogGrid.getWidth());
            if(galleryCatalogScroll!=null)galleryCatalogScroll.scrollTo(0,0);
            if(nativeCatalogGrid.getChildCount()>0)nativeCatalogGrid.getChildAt(0).requestFocus();
        });
    }
    private void addNativeFilmPagination(org.json.JSONArray pages) {''')
p.write_text(s,encoding="utf-8")
print("Gallery 4: original embed, provider tabs and dense catalog installed")
