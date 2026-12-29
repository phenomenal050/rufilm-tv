"""Gallery144: isolate visible media frames and use theme-aware detail insets."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery144 anchor",a[:120],s.count(a))
    s=s.replace(a,b,1)

# Preserve Gallery143's two-column hierarchy and aspect ratios.
once('        page.setPadding(dp(16),dp(3),dp(16),dp(10));',
     '        page.setPadding(dp(16),dp(sideMenuStyle()||galleryStyle==4||galleryStyle==5?16:12),dp(16),dp(10));')
# The holder must clip its content to the existing player viewport.
once('        galleryOriginalHolder=new FrameLayout(this);',
     '''        galleryOriginalHolder=new FrameLayout(this);
        galleryOriginalHolder.setClipChildren(true);
        galleryOriginalHolder.setClipToPadding(true);''')

# Existing parent-page embed fitting already identifies the chosen iframe.
# Hide other media frames in that document only, without touching source
# URLs, selected iframe, browser sessions, or provider scripts.
# Do not suppress unrelated dialogs, alerts or emergency overlays.
a="""            "function style(el,values){Object.keys(values).forEach(function(k){el.style.setProperty(k,values[k],'important');});}"+"""
b=a+'''
            "function gallery144HideOtherMedia(){if(!f.isConnected)return;var count=0;document.querySelectorAll('iframe,video').forEach(function(el){if(el===f||el.contains(f)||el.closest('dialog,[role=dialog],[role=alert]'))return;var media=el.tagName==='VIDEO';if(!media){var src=(el.getAttribute('src')||'')+' '+(el.getAttribute('data-src')||'')+' '+(el.getAttribute('data-lazy-src')||'')+' '+(el.getAttribute('title')||'');media=/alloha|vkvideo|vk[.]ru|vk[.]com|ok[.]ru|odnoklassniki|rutube|youtube|youtu[.]be|mail[.]ru|dzen|peertube|ntv[.]ru|1tv[.]ru|5-tv[.]ru|u-tv[.]ru|video_ext|videoembed|player|плеер/i.test(src);}if(media&&el.style.getPropertyValue('visibility')!=='hidden'){style(el,{visibility:'hidden','pointer-events':'none'});count++;}});if(count)console.info('GALLERY144_OTHER_MEDIA_HIDDEN count='+count);}"+
            "gallery144HideOtherMedia();if(window.__rf144Frame!==f){if(window.__rf144Observer)window.__rf144Observer.disconnect();window.__rf144Frame=f;var queued=false;window.__rf144Observer=new MutationObserver(function(records){if(queued||!records.some(function(m){return m.type==='childList'||m.target.tagName==='IFRAME'||m.target.tagName==='VIDEO';}))return;queued=true;setTimeout(function(){queued=false;if(window.__rf144Frame===f)gallery144HideOtherMedia();},120);});window.__rf144Observer.observe(document.body,{childList:true,subtree:true,attributes:true,attributeFilter:['src','data-src','data-lazy-src','title','style','class']});}"+'''
once(a,b)

# Invalidate the old visual callbacks, then remove only the old original
# holder's children after its WebView is detached. Never destroy the
# backing catalogue WebView or the currently selected provider.
once('    private void galleryReleaseOriginal(){',
     '''    private void galleryReleaseOriginal(){
        galleryVisualEpoch++;
        galleryRevealPending=false;galleryFrameShown=false;galleryLocateInFlight=false;''')
once('            old.stopLoading();old.onPause();old.destroy();',
     '''            old.stopLoading();old.onPause();old.destroy();
            if(galleryOriginalHolder!=null)galleryOriginalHolder.removeAllViews();
            galleryPlayerStatus=null;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY144_ORIGINAL_RELEASED");''')

# Reuse the proven native-selection cancellation path, but only when the
# user switches away from a VK/OK source, not during ordinary same-source
# callbacks or native player return.
once('    private void gallerySelectSource(String provider,String src,String pageUrl,LinearLayout section){\n        if(gallerySourceButtons==null||galleryOriginalHolder==null)return;',
     '''    private void gallerySelectSource(String provider,String src,String pageUrl,LinearLayout section){
        if(gallerySourceButtons==null||galleryOriginalHolder==null)return;
        if(!provider.equals(galleryCurrentProvider)&&
            ("VK".equalsIgnoreCase(nativeSelectedProvider)||"OK.ru".equalsIgnoreCase(nativeSelectedProvider))){
            clearCapturedMediaForNativeSelection();
            if(web!=null)web.setVisibility(View.INVISIBLE);
            syncDetailWebShield();
            android.util.Log.i("RuFilmTV-DIAG","GALLERY144_PREVIOUS_NATIVE_SOURCE_CLEARED");
        }''')
# Provider strip now sits below the original player (Gallery143).
once('                player.setNextFocusUpId(first.getId());\n                first.setNextFocusDownId(player.getId());',
     '''                player.setNextFocusDownId(first.getId());
                first.setNextFocusUpId(player.getId());''')
p.write_text(s,encoding="utf-8")
print("Gallery144 detail inset and selected-frame presentation isolation installed")
