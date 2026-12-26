#!/usr/bin/env python3
"""Gallery 83: named official player choices, normal navigation for linked previews."""
from pathlib import Path
import sys, json
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Gallery83 anchor "+a[:100]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)

# Scan only actual visible player/preview elements. No media extraction or URL rewriting.
scan = r"""
function rf83Provider(u){
 var h=u.hostname.toLowerCase();
 if(u.protocol!=='https:'||u.username||u.password||(u.port&&u.port!=='443'))return '';
 if(h==='embed.okko.tv')return 'Okko';
 if(h==='rutube.ru'||h==='www.rutube.ru')return 'RUTUBE';
 if(h==='1tv.ru'||h==='www.1tv.ru'||h==='static.1tv.ru')return 'Первый канал';
 if(h==='ntv.ru'||h==='www.ntv.ru'||h==='video.ntv.ru')return 'NTV';
 if(['u-tv.ru','www.u-tv.ru','utv.ru','www.utv.ru','tv-yu.ru','www.tv-yu.ru'].includes(h))return 'Ю';
 if(h==='ren.tv'||h==='www.ren.tv')return 'РЕН ТВ';
 if(h==='smotrim.ru'||h==='www.smotrim.ru'||h==='vgtrk.com'||h==='player.vgtrk.com')return 'ВГТРК';
 if(['vk.com','vk.ru','vkvideo.ru','www.vkvideo.ru'].includes(h))return 'VK';
 if(h==='ok.ru'||h==='www.ok.ru')return 'OK.ru';
 if(h==='my.mail.ru')return 'Мой Мир';
 if(h==='tankie.tube')return 'PeerTube';
 return '';
}
function rf83Visible(n){var b=n.getBoundingClientRect(),st=getComputedStyle(n);return b.width>8&&b.height>8&&st.display!=='none'&&st.visibility!=='hidden';}
function rf83Caption(n){
 function clean(t){t=(t||'').replace(/\s+/g,' ').trim();return t.length<=100&&!/^(смотреть|смотреть онлайн|видео|play|плеер)$/i.test(t)?t:'';}
 var vendor=n.closest('.vendor');
 if(vendor){
  var parts=[];
  for(var i=0;i<vendor.childNodes.length;i++){
   var c=vendor.childNodes[i];if(c===n||(c.nodeType===1&&c.contains(n)))break;
   if(c.nodeType===3||c.nodeType===1&&!c.querySelector('iframe,video,img,a')){var t=clean(c.textContent);if(t)parts.push(t);}
  }
  if(parts.length)return clean(parts.join(' '));
 }
 for(var el=n,depth=0;el&&el!==root&&depth<4;el=el.parentElement,depth++){
  for(var q=el.previousSibling,k=0;q&&k<5;q=q.previousSibling,k++){
   if(q.nodeType===1&&(q.matches('iframe,video,a')||q.querySelector('iframe,video,img,a')))break;
   var t=clean(q.textContent);if(t)return t;
  }
 }
 return clean(n.getAttribute('aria-label')||n.getAttribute('title')||(n.querySelector('img')||{}).alt||'');
}
var rf83Frames=Array.from(root.querySelectorAll('iframe'));
a.forEach(function(item){try{
 var u=new URL(item.src,location.href),p=rf83Provider(u),node=rf83Frames[item.index];
 if(p==='Okko'||p==='Ю'){item.provider=p;item.alloha=false;}
 if(node&&p&&(!item.episodeCaption||p==='Okko'||p==='Ю'||p==='RUTUBE'||p==='Первый канал')){var caption=rf83Caption(node);if(caption)item.episodeCaption=caption;}
}catch(e){}});
var rf83Seen=new Set();
var rf83Scope=document.querySelector('.video-block,.vendor,#movie_video');
Array.from(root.querySelectorAll('a[href]')).forEach(function(link){try{
 if(rf83Scope&&!link.closest('.video-block,.vendor,#movie_video'))return;
 if(!link.querySelector('img,picture')||!rf83Visible(link))return;
 var u=new URL(link.href,location.href),p=rf83Provider(u);
 if(!p||p==='Okko'||u.pathname==='/'||rf83Seen.has(u.href))return;
 rf83Seen.add(u.href);
 var old=a.find(function(x){return x.src===u.href&&x.provider===p;});
 if(old){old.gallery83Page=true;old.episodeCaption=rf83Caption(link)||old.episodeCaption||'';}
 else a.push({index:100000+a.length,provider:p,src:u.href,alloha:false,gallery83Page:true,episodeCaption:rf83Caption(link)});
}catch(e){}});
"""
anchor='          "return JSON.stringify({frames:a});}catch(e){return JSON.stringify({frames:[],error:String(e)});}})()";'
once(anchor,'          '+json.dumps(scan,ensure_ascii=False)+' +\n'+anchor)
# Do not write the scan payload (which can contain provider session data) to logcat.
once('if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN_RESULT " + (raw == null ? "null" : raw));',
     'if (attempt == 0) android.util.Log.i("RuFilmTV-DIAG", "NATIVE_FRAME_SCAN_RESULT length=" + (raw == null ? 0 : raw.length()));')

once('        cinema.addView(galleryOriginalHolder,playerParams);','''        gallery83Selector=new LinearLayout(this);
        gallery83Selector.setOrientation(LinearLayout.HORIZONTAL);
        HorizontalScrollView gallery83Scroll=new HorizontalScrollView(this);
        gallery83Scroll.setHorizontalScrollBarEnabled(false);
        gallery83Scroll.addView(gallery83Selector,new FrameLayout.LayoutParams(-2,-2));
        gallery83Scroll.setVisibility(View.GONE);
        cinema.addView(gallery83Scroll,new LinearLayout.LayoutParams(-1,-2));
        cinema.addView(galleryOriginalHolder,playerParams);''')
once('    private String galleryCurrentProvider="";','''    private String galleryCurrentProvider="";
    private LinearLayout gallery83Selector;
    private final java.util.LinkedHashMap<String,java.util.ArrayList<org.json.JSONObject>> gallery83Choices=new java.util.LinkedHashMap<>();
    private boolean gallery83OfficialActive;
    private boolean gallery83Host(String value,String provider){
        try{
            java.net.URI u=new java.net.URI(value);
            if(!"https".equalsIgnoreCase(u.getScheme())||u.getHost()==null||u.getUserInfo()!=null||
                (u.getPort()!=-1&&u.getPort()!=443))return false;
            String h=u.getHost().toLowerCase(java.util.Locale.ROOT);
            switch(provider){
                case "Okko":return h.equals("embed.okko.tv");
                case "RUTUBE":return h.equals("rutube.ru")||h.equals("www.rutube.ru");
                case "Первый канал":return h.equals("1tv.ru")||h.equals("www.1tv.ru")||h.equals("static.1tv.ru");
                case "NTV":return h.equals("ntv.ru")||h.equals("www.ntv.ru")||h.equals("video.ntv.ru");
                case "Ю":return java.util.Arrays.asList("u-tv.ru","www.u-tv.ru","utv.ru","www.utv.ru","tv-yu.ru","www.tv-yu.ru").contains(h);
                case "РЕН ТВ":return h.equals("ren.tv")||h.equals("www.ren.tv");
                case "ВГТРК":return java.util.Arrays.asList("smotrim.ru","www.smotrim.ru","vgtrk.com","player.vgtrk.com").contains(h);
                case "VK":return java.util.Arrays.asList("vk.com","vk.ru","vkvideo.ru","www.vkvideo.ru").contains(h);
                case "OK.ru":return h.equals("ok.ru")||h.equals("www.ok.ru");
                case "Мой Мир":return h.equals("my.mail.ru");
                case "PeerTube":return h.equals("tankie.tube");
                default:return false;
            }
        }catch(Exception e){return false;}
    }
    private void gallery83HideSelector(){
        if(gallery83Selector!=null){
            gallery83Selector.removeAllViews();
            if(gallery83Selector.getParent() instanceof View)((View)gallery83Selector.getParent()).setVisibility(View.GONE);
        }
    }
    private void gallery83StartChoice(String provider,org.json.JSONObject choice,String page,Button selected){
        String src=choice.optString("src","");
        if(!gallery83Host(src,provider))return;
        galleryReleaseOriginal();
        galleryCurrentProvider=provider;
        if(gallery83Selector!=null)for(int i=0;i<gallery83Selector.getChildCount();i++){
            View child=gallery83Selector.getChildAt(i);
            if(child instanceof Button){
                Button b=(Button)child;boolean active=b==selected;b.setSelected(active);
                galleryButtons.put(b,active);b.setBackground(galleryButtonBackground(active));
            }
        }
        galleryOriginalHolder.setVisibility(View.VISIBLE);
        boolean external=choice.optBoolean("gallery83Page",false);
        if("Первый канал".equals(provider)||( "RUTUBE".equals(provider)&&!external)){
            galleryOpenOriginal(src,page);
        }else{
            galleryOpenOriginal(src,page,external,!external,provider);
        }
    }
    private boolean gallery83ShowChoices(String provider,String page){
        java.util.ArrayList<org.json.JSONObject> choices=gallery83Choices.get(provider);
        if(choices==null||choices.isEmpty())return false;
        boolean special="Okko".equals(provider)||"Ю".equals(provider);
        for(org.json.JSONObject f:choices)if(f.optBoolean("gallery83Page",false))special=true;
        if(choices.size()>1&&("RUTUBE".equals(provider)||"Первый канал".equals(provider)))special=true;
        if(!special)return false;
        galleryReleaseOriginal();
        galleryCurrentProvider=provider;
        galleryOriginalHolder.setVisibility(View.VISIBLE);
        gallery83HideSelector();
        Button first=null;
        if(choices.size()>1&&gallery83Selector!=null){
            if(gallery83Selector.getParent() instanceof View)((View)gallery83Selector.getParent()).setVisibility(View.VISIBLE);
            for(int i=0;i<choices.size();i++){
                org.json.JSONObject choice=choices.get(i);
                String title=choice.optString("episodeCaption","").trim();
                if(title.isEmpty())title="Серия "+(i+1);
                Button b=button(title,false);b.setId(View.generateViewId());
                b.setTextSize(14);b.setSingleLine(false);b.setMaxLines(2);b.setMinWidth(dp(100));
                LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-2,dp(48));lp.rightMargin=dp(8);
                gallery83Selector.addView(b,lp);
                b.setOnClickListener(v->gallery83StartChoice(provider,choice,page,b));
                if(first==null)first=b;
            }
        }
        gallery83StartChoice(provider,choices.get(0),page,first);
        return true;
    }''')
once('private boolean galleryCursorProvider(){return "RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider);}',
     'private boolean galleryCursorProvider(){return gallery83OfficialActive||"RUTUBE".equals(galleryCurrentProvider)||"Первый канал".equals(galleryCurrentProvider);}')
once('        galleryResumeFirstChannelCatalog();\n        galleryClearRutubeCursor();','        gallery83OfficialActive=false;\n        galleryResumeFirstChannelCatalog();\n        galleryClearRutubeCursor();')
once('        galleryPeerTubeSources.clear();\n        java.util.LinkedHashMap<String,String> providers=','        galleryPeerTubeSources.clear();\n        gallery83Choices.clear();gallery83HideSelector();\n        java.util.LinkedHashMap<String,String> providers=')
once('            if(!providers.containsKey(provider))providers.put(provider,frameSource);','''            if(gallery83Host(frameSource,provider)){
                java.util.ArrayList<org.json.JSONObject> list=gallery83Choices.get(provider);
                if(list==null){list=new java.util.ArrayList<>();gallery83Choices.put(provider,list);}
                boolean duplicate=false;
                for(org.json.JSONObject existing:list)if(frameSource.equals(existing.optString("src"))){duplicate=true;break;}
                if(!duplicate)list.add(f);
            }
            if(!providers.containsKey(provider))providers.put(provider,frameSource);''')
once('        if(galleryEpisodePanel!=null)galleryEpisodePanel.setVisibility(View.GONE);\n        if("Alloha".equals(provider)||"RUTUBE".equals(provider)){','''        if(galleryEpisodePanel!=null)galleryEpisodePanel.setVisibility(View.GONE);
        gallery83HideSelector();
        if(gallery83ShowChoices(provider,pageUrl))return;
        if("Alloha".equals(provider)||"RUTUBE".equals(provider)){''')
once('    private void galleryOpenOriginal(String source,String pageUrl){','''    private void galleryOpenOriginal(String source,String pageUrl){
        galleryOpenOriginal(source,pageUrl,false,false,galleryCurrentProvider);
    }
    private void galleryOpenOriginal(String source,String pageUrl,boolean gallery83Page,boolean gallery83Embedded,String gallery83Provider){''')
once('        final boolean direct=rutube||firstChannel;','''        final boolean gallery83=gallery83Page||gallery83Embedded;
        gallery83OfficialActive=gallery83;
        final boolean direct=rutube||firstChannel||gallery83;''')
once('                if(rutube)return !galleryRutubeNavigationAllowed(u.toString());','''                if(gallery83Page)return !gallery83Host(u.toString(),gallery83Provider);
                if(gallery83Embedded)return !"https".equalsIgnoreCase(u.getScheme())||!java.util.Objects.equals(detail.getHost(),u.getHost());
                if(rutube)return !galleryRutubeNavigationAllowed(u.toString());''')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_START','                if(firstChannel&&!gallery83){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_START')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_COMMIT','''                if(gallery83){gallery83FitOfficial(v,source,gallery83Page,0);return;}
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_COMMIT''')
once('                if(firstChannel){\n                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_FINISH','''                if(gallery83){gallery83FitOfficial(v,source,gallery83Page,0);return;}
                if(firstChannel){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_NAV_FINISH''')
once('        if(firstChannel){\n            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_IN_FRAME");','''        if(gallery83){
            settings.setMediaPlaybackRequiresUserGesture(true);
            player.loadUrl(gallery83Page?source:pageUrl);
        }else if(firstChannel){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_1TV_PARENT_IN_FRAME");''')
once('            galleryPlayerStatus.setText((firstChannel?"Первый канал: ":rutube?"RUTUBE: ":"Alloha: ")+galleryFrameDiagnostic+"\\nНажмите для повтора.");','''            galleryPlayerStatus.setText((gallery83?gallery83Provider+": ":firstChannel?"Первый канал: ":rutube?"RUTUBE: ":"Alloha: ")+galleryFrameDiagnostic+"\\nНажмите для повтора.");''')
once('galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();if(firstChannel)galleryCurrentProvider="Первый канал";galleryOpenOriginal(source,pageUrl);});','''galleryPlayerStatus.setOnClickListener(v->{galleryReleaseOriginal();if(gallery83)galleryCurrentProvider=gallery83Provider;else if(firstChannel)galleryCurrentProvider="Первый канал";galleryOpenOriginal(source,pageUrl,gallery83Page,gallery83Embedded,gallery83Provider);});''')
once('if(("Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)',
     'if((gallery83OfficialActive||"Alloha".equals(provider)||"RUTUBE".equals(provider)||"Первый канал".equals(provider))&&galleryOriginal!=null&&galleryFrameShown)')
once('        android.webkit.WebSettings settings=player.getSettings();\n        settings.setJavaScriptEnabled(true);\n        settings.setDomStorageEnabled(true);\n        if(!direct&&web!=null)', '''        if(gallery83Selector!=null&&gallery83Selector.getChildCount()>0&&gallery83Selector.isShown()){
            for(int i=0;i<gallery83Selector.getChildCount();i++){
                View item=gallery83Selector.getChildAt(i);
                item.setNextFocusDownId(player.getId());
                if(item.isSelected())player.setNextFocusUpId(item.getId());
            }
        }
        android.webkit.WebSettings settings=player.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        if(!direct&&web!=null)''')
# Preserve the official page, existing iframe and all provider overlays.
# On a linked page, scroll to its visible player; if there is no unambiguous
# player, show the actual source page (not a guessed or reconstructed URL).
fit=r'''
(function(src,external){try{
 if(!document.body||document.readyState==='loading')return 'WAIT';
 function visible(n){var r=n.getBoundingClientRect(),s=getComputedStyle(n);return r.width>30&&r.height>30&&s.display!=='none'&&s.visibility!=='hidden';}
 if(external){
   var players=Array.from(document.querySelectorAll('video,iframe')).filter(visible);
   if(players.length===1){players[0].scrollIntoView({block:'center',inline:'center'});return 'PAGE_PLAYER';}
   return 'WAIT';
 }
 var target=Array.from(document.querySelectorAll('iframe')).find(function(n){
   try{return new URL(n.getAttribute('src')||'',location.href).href===src&&visible(n);}catch(e){return false;}
 });
 if(!target)return 'WAIT';
 var wrapper=target.parentElement;if(!wrapper)return 'WAIT';
 var w=document.documentElement.clientWidth,h=document.documentElement.clientHeight;
 if(w<8||h<8)return 'WAIT';
 if(!wrapper.classList.contains('fluid-width-video-wrapper')){target.scrollIntoView({block:'center'});return 'PAGE_PLAYER';}
 function set(n,k,v){n.style.setProperty(k,v,'important');}
 [['position','fixed'],['left','0'],['top','0'],['width',w+'px'],['height',h+'px'],['padding','0'],['margin','0'],['max-width','none'],['box-sizing','border-box']].forEach(function(x){set(wrapper,x[0],x[1]);});
 [['position','absolute'],['left','0'],['top','0'],['width','100%'],['height','100%'],['border','0'],['margin','0']].forEach(function(x){set(target,x[0],x[1]);});
 var rect=target.getBoundingClientRect();
 return Math.abs(rect.width-w)<8&&Math.abs(rect.height-h)<8?'FRAME':'PAGE_PLAYER';
}catch(e){return 'WAIT';}})'''
method='''    private void gallery83FitOfficial(WebView player,String source,boolean external,int attempt){
        if(galleryOriginal!=player||galleryFrameShown||galleryLocateInFlight)return;
        galleryLocateInFlight=true;
        final int epoch=galleryVisualEpoch;
        String js='''+json.dumps(fit,ensure_ascii=False)+'''+ "("+org.json.JSONObject.quote(source)+","+external+")";
        player.evaluateJavascript(js,value->{
            if(galleryOriginal!=player||galleryVisualEpoch!=epoch)return;
            galleryLocateInFlight=false;
            String state=value==null?"WAIT":value.replace("\\\"","");
            if(galleryFrameDiagnostic.startsWith("DOCUMENT_ERROR_")||galleryFrameDiagnostic.startsWith("HTTP_"))return;
            if("FRAME".equals(state)||"PAGE_PLAYER".equals(state)||(external&&attempt>=18)){
                galleryFrameDiagnostic=state;
                galleryRevealDirectRutube(player);
                return;
            }
            if(attempt<28)player.postDelayed(()->{if(galleryOriginal==player&&galleryVisualEpoch==epoch)gallery83FitOfficial(player,source,external,attempt+1);},400L);
        });
    }
'''
once('    private void galleryRevealDirectRutube(WebView player){',method+'    private void galleryRevealDirectRutube(WebView player){')
p.write_text(s,encoding="utf-8")
print("Gallery83 official player choices installed")
