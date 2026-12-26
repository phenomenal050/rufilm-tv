#!/usr/bin/env python3
"""Gallery 84: isolated original Okko iframe readiness and episode titles."""
from pathlib import Path
import sys, json
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Gallery84 anchor "+a[:100]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)

# Scan only actual visible player/preview elements. No media extraction or URL rewriting.
scan = r"""
function rf84Okko(u){
 return u.protocol==='https:'&&u.hostname==='embed.okko.tv'&&!u.username&&!u.password&&(!u.port||u.port==='443');
}
function rf84Caption(n){
 function clean(t){t=(t||'').replace(/\s+/g,' ').trim();return t.length<=100&&!/^(смотреть|смотреть онлайн|видео|play|плеер)$/i.test(t)?t:'';}
 var vendor=n.closest('.vendor');
 for(var el=n,depth=0;el&&el!==root&&el!==vendor&&depth<5;el=el.parentElement,depth++){
  for(var q=el.previousSibling,k=0;q&&k<12;q=q.previousSibling,k++){
   if(q.nodeType===1&&(q.matches('iframe,video,a')||q.querySelector('iframe,video,img,a')))break;
   if(q.nodeType!==1&&q.nodeType!==3)continue;
   var t=clean(q.textContent);if(t)return t;
  }
 }
 return clean(n.getAttribute('aria-label')||n.getAttribute('title')||'');
}
var rf84Frames=Array.from(root.querySelectorAll('iframe'));
a.forEach(function(item){try{
 var u=new URL(item.src,location.href),node=rf84Frames[item.index];
 if(!rf84Okko(u)||!node)return;
 item.provider='Okko';item.alloha=false;
 item.episodeCaption=rf84Caption(node);
}catch(e){}});
"""
anchor='          "return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";'
once(anchor,'          '+json.dumps(scan,ensure_ascii=False)+' +\n'+anchor)
# Do not write the scan payload (which can contain provider session data) to logcat.
once('if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN_RESULT " + (raw == null ? "null" : raw));',
     'if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN_RESULT length=" + (raw == null ? 0 : raw.length()));')

once('        cinema.addView(galleryOriginalHolder,playerParams);','''        gallery84Selector=new LinearLayout(this);
        gallery84Selector.setOrientation(LinearLayout.HORIZONTAL);
        HorizontalScrollView gallery84Scroll=new HorizontalScrollView(this);
        gallery84Scroll.setHorizontalScrollBarEnabled(false);
        gallery84Scroll.addView(gallery84Selector,new FrameLayout.LayoutParams(-2,-2));
        gallery84Scroll.setVisibility(View.GONE);
        cinema.addView(gallery84Scroll,new LinearLayout.LayoutParams(-1,-2));
        cinema.addView(galleryOriginalHolder,playerParams);''')
once('    private String galleryCurrentProvider="";','''    private String galleryCurrentProvider="";
    private LinearLayout gallery84Selector;
    private final java.util.LinkedHashMap<String,java.util.ArrayList<org.json.JSONObject>> gallery84Choices=new java.util.LinkedHashMap<>();
    private boolean gallery84OfficialActive;
    private boolean gallery84Host(String value,String provider){
        try{
            java.net.URI u=new java.net.URI(value);
            if(!"https".equalsIgnoreCase(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null||
                (u.getPort()!=-1&&u.getPort()!=443))return false;
            String h=u.getHost().toLowerCase(java.util.Locale.ROOT);
            return "Okko".equals(provider)&&h.equals("embed.okko.tv");
        }catch(Exception e){return false;}
    }
    private void gallery84HideSelector(){
        if(gallery84Selector!=null){
            gallery84Selector.removeAllViews();
            if(gallery84Selector.getParent() instanceof View)((View)gallery84Selector.getParent()).setVisibility(View.GONE);
        }
    }
    private void gallery84StartChoice(String provider,org.json.JSONObject choice,String page,Button selected){
        String src=choice.optString("src","");
        if(!gallery84Host(src,provider))return;
        galleryReleaseOriginal();
        galleryCurrentProvider=provider;
        if(gallery84Selector!=null)for(int i=0;i<gallery84Selector.getChildCount();i++){
            View child=gallery84Selector.getChildAt(i);
            if(child instanceof Button){
                Button b=(Button)child;boolean active=b==selected;b.setSelected(active);
                galleryButtons.put(b,active);b.setBackground(galleryButtonBackground(active));
            }
        }
        galleryOriginalHolder.setVisibility(View.VISIBLE);
        gallery86OpenBorrowed(src,page);
    }
    private boolean gallery84ShowChoices(String provider,String page){
        java.util.ArrayList<org.json.JSONObject> choices=gallery84Choices.get(provider);
        if(choices==null||choices.isEmpty())return false;
        if(!"Okko".equals(provider))return false;
        galleryReleaseOriginal();
        galleryCurrentProvider=provider;
        galleryOriginalHolder.setVisibility(View.VISIBLE);
        gallery84HideSelector();
        Button first=null;
        if(choices.size()>1&&gallery84Selector!=null){
            if(gallery84Selector.getParent() instanceof View)((View)gallery84Selector.getParent()).setVisibility(View.VISIBLE);
            for(int i=0;i<choices.size();i++){
                org.json.JSONObject choice=choices.get(i);
                String title=choice.optString("episodeCaption","").trim();
                if(title.isEmpty())title="Серия "+(i+1);
                Button b=button(title,false);b.setId(View.generateViewId());
                b.setTextSize(14);b.setSingleLine(false);b.setMaxLines(2);b.setMinWidth(dp(100));
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,dp(48));lp.rightMargin=dp(8);
                gallery84Selector.addView(b,lp);
                b.setOnClickListener(v->gallery84StartChoice(provider,choice,page,b));
                if(first==null)first=b;
            }
        }
        gallery84StartChoice(provider,choices.get(0),page,first);
        return true;
    }''')
once('private boolean galleryCursorProvider(){return "RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider);}',
     'private boolean galleryCursorProvider(){return gallery84OfficialActive||"RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider);}')
once('        galleryResumeFirstChannelCatalog();\n        galleryClearRutubeCursor();','        gallery84OfficialActive=false;\n        galleryResumeFirstChannelCatalog();\n        galleryClearRutubeCursor();')
once('        galleryPeerTubeSources.clear();\n        java.util.LinkedHashMap<String,String> providers=','        galleryPeerTubeSources.clear();\n        gallery84Choices.clear();gallery84HideSelector();\n        java.util.LinkedHashMap<String,String> providers=')
once('            if(!providers.containsKey(provider))providers.put(provider,frameSource);','''            if(gallery84Host(frameSource,provider)){
                java.util.ArrayList<org.json.JSONObject> list=gallery84Choices.get(provider);
                if(list==null){list=new java.util.ArrayList<>();gallery84Choices.put(provider,list);}
                boolean duplicate=false;
                for(org.json.JSONObject existing:list)if(frameSource.equals(existing.optString("src"))){duplicate=true;break;}
                if(!duplicate)list.add(f);
            }
            if(!providers.containsKey(provider))providers.put(provider,frameSource);''')
once('        if(galleryEpisodePanel!=null)galleryEpisodePanel.setVisibility(View.GONE);\n        if("Alloha".equals(provider)||"RUTUBE".equals(provider)){','''        if(galleryEpisodePanel!=null)galleryEpisodePanel.setVisibility(View.GONE);
        gallery84HideSelector();
        if(gallery84ShowChoices(provider,pageUrl))return;
        if("Alloha".equals(provider)||"RUTUBE".equals(provider)){''')
once('    private void galleryOpenOriginal(String source,String pageUrl){','''    private void galleryOpenOriginal(String source,String pageUrl){
        galleryOpenOriginal(source,pageUrl,false,false,galleryCurrentProvider);
    }
    private void galleryOpenOriginal(String source,String pageUrl,boolean gallery84Page,boolean gallery84Embedded,String gallery84Provider){''')
once('        final boolean direct=rutube||firstChannel;','''        final boolean gallery84=gallery84Embedded;
        gallery84OfficialActive=gallery84;
        final boolean direct=rutube||firstChannel||gallery84;''')
once('                if(rutube)return !galleryRutubeNavigationAllowed(u.toString());','''                if(gallery84Embedded)return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());
                if(rutube)return !galleryRutubeNavigationAllowed(u.toString());''')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_START','                if(firstChannel&&!gallery84){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_START')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_COMMIT','''                if(gallery84){android.util.Log.i("RuFilmTV-DIAG","OKKO_PAGE_COMMIT");gallery84FitOfficial(v,source,false,0);return;}
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_COMMIT''')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_FINISH','''                if(gallery84){android.util.Log.i("RuFilmTV-DIAG","OKKO_PAGE_FINISH");gallery84FitOfficial(v,source,false,0);return;}
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_FINISH''')
once('        if(firstChannel){\n            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_IN_FRAME");','''        if(gallery84){
            settings.setMediaPlaybackRequiresUserGesture(true);
            player.loadUrl(pageUrl);
        }else if(firstChannel){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_IN_FRAME");''')
once('            galleryPlayerStatus.setText((firstChannel?"Первый канал: ":rutube?"RUTUBE: ":"Alloha: ")+galleryFrameDiagnostic+"\\nНажмите для повтора.");','''            galleryPlayerStatus.setText((gallery84?gallery84Provider+": ":firstChannel?"Первый канал: ":rutube?"RUTUBE: ":"Alloha: ")+galleryFrameDiagnostic+"\\nНажмите для повтора.");''')
once('galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();if(firstChannel)galleryCurrentProvider="Первый канал";galleryOpenOriginal(source,pageUrl);});','''galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();if(gallery84)galleryCurrentProvider=gallery84Provider;else if(firstChannel)galleryCurrentProvider="Первый канал";galleryOpenOriginal(source,pageUrl,gallery84Page,gallery84Embedded,gallery84Provider);});''')
once('if(("Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)',
     'if((gallery84OfficialActive||"Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)')
once('        android.webkit.WebSettings settings=player.getSettings();\n        settings.setJavaScriptEnabled(true);\n        settings.setDomStorageEnabled(true);\n        if(!direct&&web!=null)', '''        if(gallery84Selector!=null&&gallery84Selector.getChildCount()>0&&gallery84Selector.isShown()){
            for(int i=0;i<gallery84Selector.getChildCount();i++){
                View item=gallery84Selector.getChildAt(i);
                item.setNextFocusDownId(player.getId());
                if(item.isSelected())player.setNextFocusUpId(item.getId());
            }
        }
        android.webkit.WebSettings settings=player.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        if(!direct&&web!=null)''')
# Existing user-controlled site ad filter also applies to the Okko parent page.
# Never filter provider requests or use ad filtering to alter provider access.
once('                if(direct||request==null||request.isForMainFrame()||!isAdFilteringEnabled())return super.shouldInterceptRequest(v,request);','''                if(request==null||request.isForMainFrame()||!isAdFilteringEnabled())return super.shouldInterceptRequest(v,request);
                if(gallery84){
                    Uri requestUri=request.getUrl();
                    String host=requestUri.getHost();
                    if(host==null)return super.shouldInterceptRequest(v,request);
                    host=host.toLowerCase(java.util.Locale.ROOT);
                    String refererHost="";
                    for(java.util.Map.Entry<String,String> entry:request.getRequestHeaders().entrySet()){
                        if("referer".equalsIgnoreCase(entry.getKey())&&entry.getValue()!=null){
                            String candidate=Uri.parse(entry.getValue()).getHost();
                            if(candidate!=null)refererHost=candidate.toLowerCase(java.util.Locale.ROOT);
                            break;
                        }
                    }
                    boolean providerHost=host.equals("okko.tv")||host.endsWith(".okko.tv")||host.equals("cdnvideo.okko.tv")||host.endsWith(".cdnvideo.okko.tv");
                    boolean providerRef=refererHost.equals("okko.tv")||refererHost.endsWith(".okko.tv");
                    boolean siteRef=refererHost.equalsIgnoreCase(detail.getHost());
                    String adUrl=requestUri.toString();
                    if(!providerHost&&!providerRef&&!isRuFilmMediaRequest(adUrl)&&
                        (siteRef&&(isKnownAdRequest(adUrl)||isAdRequest(adUrl))||
                         refererHost.isEmpty()&&isKnownAdRequest(adUrl))){
                        android.util.Log.i("RuFilmTV-DIAG","OKKO_SITE_AD_BLOCKED host="+host);
                        return emptyBlockedResponse();
                    }
                    return super.shouldInterceptRequest(v,request);
                }
                if(direct)return super.shouldInterceptRequest(v,request);''')

# Poll the parent DOM independently of WebView finish callbacks.
once('                if(!direct)v.postDelayed(()->{if(galleryOriginal==v&&galleryVisualEpoch==pageEpoch)galleryLocateOriginalFrame(v,source,0);},250L);','''                if(!direct)v.postDelayed(()->{if(galleryOriginal==v&&galleryVisualEpoch==pageEpoch)galleryLocateOriginalFrame(v,source,0);},250L);
                if(gallery84){
                    galleryFrameDiagnostic="OKKO_DOCUMENT_STARTED";
                    android.util.Log.i("RuFilmTV-DIAG","OKKO_DOCUMENT_STARTED");
                    v.postDelayed(()->{if(galleryOriginal==v&&galleryVisualEpoch==pageEpoch)gallery84FitOfficial(v,source,false,0);},800L);
                }''')
once('        },firstChannel?90000L:15000L);','        },(firstChannel||gallery84)?90000L:15000L);')
# Preserve the existing iframe URL and official controls, never recreate its
# session. Public contentId identifies only the selected iframe if its URL
# varies naturally between two document loads.
fit=r'''
(function(src){try{
 if(!document.body)return 'WAIT_BODY';
 if(!document.querySelectorAll)return 'WAIT_DOM';
 function visible(n){var r=n.getBoundingClientRect(),s=getComputedStyle(n);return r.width>30&&r.height>30&&s.display!=='none'&&s.visibility!=='hidden';}
 var want=new URL(src,location.href);
 var all=Array.from(document.querySelectorAll('iframe'));
 var okko=all.filter(function(n){try{
   var u=new URL(n.getAttribute('src')||'',location.href);
   return u.protocol==='https:'&&u.hostname==='embed.okko.tv'&&!u.username&&!u.password&&(!u.port||u.port==='443');
 }catch(e){return false;}});
 var matches=okko.filter(function(n){try{
   var u=new URL(n.getAttribute('src')||'',location.href);
   var id=want.searchParams.get('contentId');return u.href===want.href||(id&&u.pathname===want.pathname&&u.searchParams.get('contentId')===id);
 }catch(e){return false;}});
 if(!matches.length)return 'WAIT_FRAME_'+okko.length;
 if(matches.length!==1)return 'AMBIGUOUS_FRAME_'+matches.length;
 var target=matches[0];
 if(!visible(target))return 'WAIT_VISIBLE';
 var wrapper=target.parentElement;if(!wrapper)return 'WAIT_WRAPPER';
 var w=document.documentElement.clientWidth,h=document.documentElement.clientHeight;
 if(w<8||h<8)return 'WAIT_VIEWPORT';
 if(!wrapper.classList.contains('fluid-width-video-wrapper'))return 'WAIT_WRAPPER';
 if(!window.__rf86Restore){
   var undo=[],sx0=window.scrollX||0,sy0=window.scrollY||0;
   window.__rf86Style=function(n,k,v){
     if(!undo.some(function(x){return x.n===n&&x.k===k;}))undo.push({n:n,k:k,v:n.style.getPropertyValue(k),p:n.style.getPropertyPriority(k)});
     n.style.setProperty(k,v,'important');
   };
   window.__rf86Restore=function(){
     undo.forEach(function(x){try{if(x.v)x.n.style.setProperty(x.k,x.v,x.p);else x.n.style.removeProperty(x.k);}catch(e){}});
     window.__rf85Fitted=null;window.__rf86Style=null;window.__rf86Restore=null;
     window.scrollTo(sx0,sy0);
   };
 }
 function set(n,k,v){window.__rf86Style(n,k,v);}
 // Ordinary site chrome only. Do not hide provider controls, login, consent
 // dialogs, paywalls, warnings, or other access/permission overlays.
 function safeChrome(n){return n&&!n.contains(target)&&!n.querySelector('iframe,video,dialog,[role=dialog],[role=alert],form,input[type=password]')&&!n.closest('dialog,[role=dialog],[role=alert]');}
 document.querySelectorAll('header.banner.navbar,.middle-header,footer.site-footer,a.back-to-top').forEach(function(n){
   if(safeChrome(n)){set(n,'visibility','hidden');set(n,'pointer-events','none');}
 });
 if(window.__rf85Fitted!==target){
   window.__rf85Fitted=target;
   wrapper.scrollIntoView({block:'start',inline:'start'});
 }
 [['position','fixed'],['left','0'],['top','0'],['width',w+'px'],['height',h+'px'],['padding','0'],['padding-top','0'],['margin','0'],['max-width','none'],['box-sizing','border-box']].forEach(function(x){set(wrapper,x[0],x[1]);});
 [['position','absolute'],['left','0'],['top','0'],['width','100%'],['height','100%'],['border','0'],['margin','0']].forEach(function(x){set(target,x[0],x[1]);});
 var rect=target.getBoundingClientRect();
 // Compensate for ordinary transformed layout ancestors, within a bounded
 // range, without changing the frame URL or altering surrounding dialogs.
 if(Math.abs(rect.left)>=8||Math.abs(rect.top)>=8||Math.abs(rect.width-w)>=8||Math.abs(rect.height-h)>=8){
   var sx=rect.width/w,sy=rect.height/h;
   if(sx>0.5&&sx<2&&sy>0.5&&sy<2){
     set(wrapper,'width',(w/sx)+'px');set(wrapper,'height',(h/sy)+'px');
     set(wrapper,'left',(-rect.left/sx)+'px');set(wrapper,'top',(-rect.top/sy)+'px');
     rect=target.getBoundingClientRect();
   }
 }
 if(Math.abs(rect.width-w)>=8||Math.abs(rect.height-h)>=8||Math.abs(rect.left)>=8||Math.abs(rect.top)>=8)return 'WAIT_GEOMETRY';
 var points=[[w/2,h/2],[w*.1,h*.1],[w*.9,h*.1],[w*.1,h*.9],[w*.9,h*.9]];
 var hits=points.map(function(pt){return document.elementFromPoint(pt[0],pt[1]);});
 var covered=hits.filter(function(n){return n!==target;}).length;
 if(covered){
   var types=hits.filter(function(n){return n!==target;}).map(function(n){
     if(!n)return 'NONE';
     if(n.closest('dialog,[role=dialog],[role=alert]'))return 'DIALOG';
     if(n.closest('header,nav,footer'))return 'CHROME';
     if(n.tagName==='IFRAME')return 'IFRAME';
     return 'OTHER';
   });
   return 'WAIT_COVERED_'+covered+'_'+Array.from(new Set(types)).sort().join('_');
 }
 return 'FRAME';
}catch(e){return 'JS_ERROR';}})'''
method='''    private void gallery84FitOfficial(WebView player,String source,boolean unused,int attempt){
        if(galleryOriginal!=player||galleryFrameShown||galleryLocateInFlight)return;
        if(gallery86Borrowed==player&&!isGalleryOriginalTvPage(player.getUrl()))return;
        if(galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")||galleryFrameDiagnostic.startsWith("HTTP_"))return;
        galleryLocateInFlight=true;
        final int epoch=galleryVisualEpoch;
        if(attempt==0)android.util.Log.i("RuFilmTV-DIAG","OKKO_DOM_POLL_STARTED");
        String js='''+json.dumps(fit,ensure_ascii=False)+'''+ "("+org.json.JSONObject.quote(source)+")";
        player.evaluateJavascript(js,value->{
            if(galleryOriginal!=player||galleryVisualEpoch!=epoch)return;
            galleryLocateInFlight=false;
            if(galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")||galleryFrameDiagnostic.startsWith("HTTP_"))return;
            String state=value==null?"NO_JS_RESULT":value.replace("\\\"","");
            if(!state.matches("(WAIT_[A-Z_0-9]+|AMBIGUOUS_FRAME_[0-9]+|FRAME|JS_ERROR|NO_JS_RESULT)"))state="NO_JS_RESULT";
            if(!state.equals(galleryFrameDiagnostic)||attempt%10==0)
                android.util.Log.i("RuFilmTV-DIAG","OKKO_DOM_STATE "+state+" attempt="+attempt);
            galleryFrameDiagnostic=state;
            if("FRAME".equals(state)){
                galleryRevealDirectRutube(player);
                return;
            }
            if(attempt<80)player.postDelayed(()->{if(galleryOriginal==player&&galleryVisualEpoch==epoch)gallery84FitOfficial(player,source,false,attempt+1);},1000L);
        });
    }
'''
once('    private void galleryRevealDirectRutube(WebView player){',method+'    private void galleryRevealDirectRutube(WebView player){')

# Use the real catalog document already loaded in the primary WebView.
# Restore the existing parent, view properties, and CSS on selection/navigation.
borrow=r'''
    private WebView gallery86Borrowed;
    private ViewGroup gallery86Parent;
    private ViewGroup.LayoutParams gallery86Params;
    private int gallery86Index,gallery86Visibility,gallery86Id,gallery86Up;
    private float gallery86Alpha;
    private boolean gallery86Focusable,gallery86TouchFocusable;
    private void gallery86RestoreBorrowed(){
        WebView player=gallery86Borrowed;
        if(player==null)return;
        gallery86Borrowed=null;
        if(galleryOriginal==player)galleryOriginal=null;
        galleryVisualEpoch++;
        galleryLocateInFlight=false;galleryRevealPending=false;galleryFrameShown=false;
        player.evaluateJavascript("(function(){if(window.__rf86Restore)window.__rf86Restore();})()",null);
        if(player.getParent() instanceof ViewGroup)((ViewGroup)player.getParent()).removeView(player);
        ViewGroup parent=gallery86Parent;gallery86Parent=null;
        ViewGroup.LayoutParams params=gallery86Params;gallery86Params=null;
        if(parent!=null){
            parent.addView(player,Math.max(0,Math.min(gallery86Index,parent.getChildCount())),params);
        }
        player.setId(gallery86Id);player.setNextFocusUpId(gallery86Up);
        player.setAlpha(gallery86Alpha);
        player.setFocusable(gallery86Focusable);player.setFocusableInTouchMode(gallery86TouchFocusable);
        player.setVisibility(gallery86Visibility);
        android.util.Log.i("RuFilmTV-DIAG","OKKO_BORROWED_RESTORED");
    }
    private void gallery86OpenBorrowed(String source,String page){
        if(galleryOriginalHolder==null||web==null)return;
        if(!gallery84Host(source,"Okko")||!java.util.Objects.equals(web.getUrl(),page)||!isGalleryOriginalTvPage(page)||!(web.getParent() instanceof ViewGroup)){
            galleryOriginalHolder.removeAllViews();
            TextView warning=text("Okko: исходная страница недоступна",15,Color.WHITE,true);
            warning.setGravity(Gravity.CENTER);
            galleryOriginalHolder.addView(warning,new FrameLayout.LayoutParams(-1,-1));
            android.util.Log.w("RuFilmTV-DIAG","OKKO_BORROWED_PAGE_UNAVAILABLE");
            return;
        }
        final WebView player=web;
        gallery86Parent=(ViewGroup)player.getParent();
        gallery86Index=gallery86Parent.indexOfChild(player);
        gallery86Params=player.getLayoutParams();
        gallery86Visibility=player.getVisibility();gallery86Alpha=player.getAlpha();
        gallery86Id=player.getId();gallery86Up=player.getNextFocusUpId();
        gallery86Focusable=player.isFocusable();gallery86TouchFocusable=player.isFocusableInTouchMode();
        gallery86Borrowed=player;galleryOriginal=player;gallery84OfficialActive=true;
        galleryCurrentProvider="Okko";galleryVisualEpoch++;
        final int epoch=galleryVisualEpoch;
        galleryLocateInFlight=false;galleryRevealPending=false;galleryFrameShown=false;
        galleryFrameDiagnostic="OKKO_BORROWED_DOCUMENT";
        player.setVisibility(View.INVISIBLE);player.setAlpha(0f);
        gallery86Parent.removeView(player);
        galleryOriginalHolder.removeAllViews();
        galleryOriginalHolder.addView(player,new FrameLayout.LayoutParams(-1,-1));
        if(player.getId()==View.NO_ID)player.setId(View.generateViewId());
        player.setFocusable(false);player.setFocusableInTouchMode(false);
        player.setVisibility(View.VISIBLE);
        if(gallery84Selector!=null)for(int i=0;i<gallery84Selector.getChildCount();i++){
            View item=gallery84Selector.getChildAt(i);
            item.setNextFocusDownId(player.getId());
            if(item.isSelected())player.setNextFocusUpId(item.getId());
        }
        galleryPlayerStatus=text("Загрузка оригинального плеера…",15,Color.WHITE,true);
        galleryPlayerStatus.setGravity(Gravity.CENTER);galleryPlayerStatus.setBackgroundColor(bg|0xff000000);
        galleryPlayerStatus.setElevation(dp(12));galleryPlayerStatus.setClickable(true);
        galleryOriginalHolder.addView(galleryPlayerStatus,new FrameLayout.LayoutParams(-1,-1));
        galleryPlayerStatus.bringToFront();
        android.util.Log.i("RuFilmTV-DIAG","OKKO_BORROWED_ATTACHED adFilter="+isAdFilteringEnabled());
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            if(gallery86Borrowed==player&&galleryVisualEpoch==epoch&&java.util.Objects.equals(page,player.getUrl()))
                gallery84FitOfficial(player,source,false,0);
        },450L);
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            if(gallery86Borrowed!=player||galleryVisualEpoch!=epoch||galleryFrameShown||galleryPlayerStatus==null)return;
            galleryPlayerStatus.setText("Okko: "+galleryFrameDiagnostic+"\nНажмите для повтора.");
            galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();gallery86OpenBorrowed(source,page);});
            android.util.Log.w("RuFilmTV-DIAG","OKKO_BORROWED_TIMEOUT");
        },90000L);
    }
'''
once('    private void galleryRevealDirectRutube(WebView player){',borrow+'    private void galleryRevealDirectRutube(WebView player){')
once('        if(galleryFullscreenOwner!=null)galleryExitFullscreen();\n        if(galleryOriginal!=null){',
     '        if(galleryFullscreenOwner!=null)galleryExitFullscreen();\n        gallery86RestoreBorrowed();\n        if(galleryOriginal!=null){')
once('galleryResumeFirstChannelCatalog();web.goBack();return;', 'if(gallery86Borrowed!=null)galleryReleaseOriginal();else galleryResumeFirstChannelCatalog();web.goBack();return;')
once('galleryResumeFirstChannelCatalog();galleryCatalogPages.clear();navigate(menuIndex);',
     'if(gallery86Borrowed!=null)galleryReleaseOriginal();else galleryResumeFirstChannelCatalog();galleryCatalogPages.clear();navigate(menuIndex);')
once('        if("Первый канал".equals(galleryCurrentProvider)&&galleryOriginal!=null)return;',
     '        if(gallery86Borrowed==web&&gallery86Borrowed!=null&&"Okko".equals(galleryCurrentProvider))return;\n        if("Первый канал".equals(galleryCurrentProvider)&&galleryOriginal!=null)return;')
once('        galleryFrameShown=true;\n        player.setAlpha(1f);player.setFocusable(true);player.setFocusableInTouchMode(true);',
     '        galleryFrameShown=true;\n        if(gallery86Borrowed==player)android.util.Log.i("RuFilmTV-DIAG","OKKO_BORROWED_FRAME_VISIBLE");\n        player.setAlpha(1f);player.setFocusable(true);player.setFocusableInTouchMode(true);')
p.write_text(s,encoding="utf-8")
print("Gallery86 reuses existing Okko parent WebView")
