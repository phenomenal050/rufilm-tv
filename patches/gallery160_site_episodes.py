"""Gallery160: native selector for the site's own AJAX episode dropdown."""
from pathlib import Path
import json,sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery160 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# Keep the established frame inventory and provider routing. Read only the
# actual site's dropdown, including exact labels and opaque entry identifiers.
inventory="Array.from(document.querySelectorAll('.choose-player .drop-videos[aria-labelledby=dropdownMenu2] .dropdown-item')).filter(function(e){return e.matches('.link-aj,.link-aj_multi')&&e.hasAttribute('postid');}).map(function(e){return {label:(e.textContent||'').trim(),key:JSON.stringify(['data-id','postid','group_name','video_id','metakey'].map(function(k){return e.getAttribute(k)||'';}))};}).filter(function(e){return e.label;})"
once('return JSON.stringify({frames:a});','return JSON.stringify({frames:a,siteEpisodes:'+inventory+'});')
once('                org.json.JSONArray frames = payload.optJSONArray("frames");','''                gallery160Install(container,scanView,scanPage,payload.optJSONArray("siteEpisodes"));
                org.json.JSONArray frames = payload.optJSONArray("frames");''')
once('    private void loadNativePlayerFrameButtons(LinearLayout container, int attempt) {','''    private void loadNativePlayerFrameButtons(LinearLayout container, int attempt) {
        if(gallery160Busy&&gallery160Container==container)return;''')
# Execute the site's own click handler rather than guessing its AJAX endpoint.
# Poll the changed media DOM, never download streams or bypass provider controls.
click=r"""(function(key,token){try{
var menu=document.querySelector('.choose-player .drop-videos[aria-labelledby=dropdownMenu2]');
if(!menu)return 'missing';
var entry=Array.from(menu.querySelectorAll('.dropdown-item')).find(function(e){
return e.matches('.link-aj,.link-aj_multi')&&JSON.stringify(['data-id','postid','group_name','video_id','metakey'].map(function(k){return e.getAttribute(k)||'';}))===key;});
if(!entry)return 'missing';
function snapshot(){
var root=document.querySelector('main')||document.querySelector('article')||document.body;
var nodes=Array.from(root.querySelectorAll('iframe,video,a[href] img,a[onclick] img')).filter(function(e){
if(e.closest('header,footer,nav,aside,form,.choose-player'))return false;
var a=e.closest('a'),u=[e.getAttribute('src'),e.getAttribute('data-src'),e.getAttribute('data-lazy-src'),e.getAttribute('srcdoc'),e.getAttribute('poster'),a&&a.getAttribute('href'),a&&a.getAttribute('onclick')].join('|');
if(/doubleclick|googlesyndication|adfox|yandex[.]ru[/]ads|adservice/i.test(u))return false;
if(e.tagName==='IMG'&&(!a||!/window[.]open|1tv[.]ru|ntv[.]ru|rutube[.]ru|5-tv[.]ru|u-tv[.]ru|vk[.]ru|vkvideo[.]ru|ok[.]ru|smotrim[.]ru|tvcenter|tvc[.]ru|mail[.]ru/i.test(u)))return false;
return true;});
return {nodes:nodes,signature:JSON.stringify(nodes.map(function(e){var a=e.closest('a');return [e.tagName,e.getAttribute('src'),e.getAttribute('data-src'),e.getAttribute('data-lazy-src'),e.getAttribute('srcdoc'),e.getAttribute('poster'),a&&a.getAttribute('href'),a&&a.getAttribute('onclick')];}))};}
var before=snapshot();
window.__rf160Switch={token:token,before:before,snapshot:snapshot,last:'',stable:0,changedAt:0};
entry.click();
return 'clicked';
}catch(e){return 'error';}})"""
poll=r"""(function(token){try{
var s=window.__rf160Switch;if(!s||s.token!==token)return 'missing';
var now=s.snapshot(),changed=now.signature!==s.before.signature||now.nodes.some(function(e,i){return e!==s.before.nodes[i];});
if(!changed||!now.nodes.length){s.last='';s.stable=0;s.changedAt=0;return 'pending';}
if(s.last!==now.signature){s.last=now.signature;s.stable=1;s.changedAt=Date.now();return 'pending';}
s.stable++;return s.stable>=3&&Date.now()-s.changedAt>=650?'ready':'pending';
}catch(e){return 'error';}})"""
java=r'''
    private LinearLayout gallery160Container;
    private Button gallery160Button;
    private org.json.JSONArray gallery160Items;
    private String gallery160Page="",gallery160SelectedKey="";
    private boolean gallery160Busy;
    private int gallery160Epoch;

    private boolean gallery160SamePage(String a,String b){
        return a!=null&&b!=null&&a.split("#",2)[0].equals(b.split("#",2)[0]);
    }
    private boolean gallery160Valid(LinearLayout container,WebView view,String page){
        return gallery160Container==container&&container!=null&&container.isAttachedToWindow()&&
            view!=null&&web==view&&gallery160SamePage(page,view.getUrl())&&
            nativeFilmDetailLayer!=null&&nativeFilmDetailLayer.getVisibility()==View.VISIBLE;
    }
    private void gallery160Install(LinearLayout container,WebView view,String page,org.json.JSONArray items){
        if(gallery160Container!=container||!gallery160SamePage(gallery160Page,page)){
            gallery160Epoch++;gallery160Busy=false;gallery160Container=container;
            gallery160Page=page;gallery160SelectedKey="";gallery160Button=null;
        }
        if(items==null||items.length()<2){
            if(gallery160Button!=null&&gallery160Button.getParent()==container)container.removeView(gallery160Button);
            gallery160Button=null;gallery160Items=null;return;
        }
        gallery160Items=items;
        if(gallery160Button!=null&&gallery160Button.getParent()==container)return;
        final Button chooser=button("Выбрать видео  ▾",false);
        chooser.setId(View.generateViewId());chooser.setFocusable(true);chooser.setFocusableInTouchMode(true);
        chooser.setSingleLine(true);chooser.setEllipsize(android.text.TextUtils.TruncateAt.END);
        chooser.setOnClickListener(v->gallery160Choose(container,view,page));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,dp(44));
        lp.topMargin=dp(6);lp.bottomMargin=dp(4);
        int at=container.indexOfChild(galleryEpisodePanel);
        if(at<0)container.addView(chooser,lp);else container.addView(chooser,at,lp);
        gallery160Button=chooser;
        android.util.Log.i("RuFilmTV-DIAG","GALLERY160_EPISODES count="+items.length());
    }
    private void gallery160Choose(LinearLayout container,WebView view,String page){
        if(!gallery160Valid(container,view,page)||gallery160Busy||gallery160Items==null)return;
        final java.util.ArrayList<String> keys=new java.util.ArrayList<>(),labels=new java.util.ArrayList<>();
        int selected=-1;
        for(int i=0;i<gallery160Items.length();i++){
            org.json.JSONObject item=gallery160Items.optJSONObject(i);if(item==null)continue;
            String key=item.optString("key",""),label=item.optString("label","").trim();
            if(key.isEmpty()||label.isEmpty()||keys.contains(key))continue;
            if(key.equals(gallery160SelectedKey))selected=keys.size();
            keys.add(key);labels.add(label);
        }
        if(keys.size()<2)return;
        galleryDialog().setTitle("Выбрать видео")
            .setSingleChoiceItems(labels.toArray(new String[0]),selected,(d,which)->{
                d.dismiss();
                if(which>=0&&which<keys.size()&&gallery160Valid(container,view,page))
                    gallery160Select(container,view,page,keys.get(which),labels.get(which));
            }).setNegativeButton("Закрыть",null).show();
    }
    private void gallery160Select(LinearLayout container,WebView view,String page,String key,String label){
        if(gallery160Busy||!gallery160Valid(container,view,page))return;
        final int epoch=++gallery160Epoch;
        gallery160Busy=true;
        final Button chooser=gallery160Button;
        chooser.setEnabled(false);chooser.setText("Загрузка: "+label+"…");
        // Stop the previous selected playback before dispatching the user's click.
        galleryReleaseOriginal();
        clearCapturedMediaForNativeSelection();
        if(gallerySourceButtons!=null)gallerySourceButtons.removeAllViews();
        if(galleryEpisodePanel!=null){galleryEpisodePanel.removeAllViews();galleryEpisodePanel.setVisibility(View.GONE);}
        if(nativeEpisodeOptionsView!=null&&nativeEpisodeOptionsView.getParent()==container)
            container.removeView(nativeEpisodeOptionsView);
        if(galleryOriginalHolder!=null){
            galleryOriginalHolder.removeAllViews();
            TextView status=text("Загрузка выбранного видео…",14,Color.WHITE,true);
            status.setGravity(Gravity.CENTER);
            galleryOriginalHolder.addView(status,new FrameLayout.LayoutParams(-1,-1));
            galleryOriginalHolder.setVisibility(View.VISIBLE);
        }
        final String js=CLICK_JS+"("+org.json.JSONObject.quote(key)+","+epoch+")";
        view.evaluateJavascript(js,raw->{
            if(epoch!=gallery160Epoch||!gallery160Valid(container,view,page))return;
            if(!"\"clicked\"".equals(raw)){gallery160Finish(container,view,page,epoch,key,label,false);return;}
            android.util.Log.i("RuFilmTV-DIAG","GALLERY160_CLICK "+label);
            container.postDelayed(()->gallery160Poll(container,view,page,epoch,key,label,0),450L);
        });
    }
    private void gallery160Poll(LinearLayout container,WebView view,String page,int epoch,String key,String label,int attempt){
        if(epoch!=gallery160Epoch||!gallery160Valid(container,view,page))return;
        final String js=POLL_JS+"("+epoch+")";
        view.evaluateJavascript(js,raw->{
            if(epoch!=gallery160Epoch||!gallery160Valid(container,view,page))return;
            if("\"ready\"".equals(raw)){gallery160Finish(container,view,page,epoch,key,label,true);return;}
            if(attempt>=27||"\"missing\"".equals(raw)||"\"error\"".equals(raw)){
                gallery160Finish(container,view,page,epoch,key,label,false);return;
            }
            container.postDelayed(()->gallery160Poll(container,view,page,epoch,key,label,attempt+1),450L);
        });
    }
    private void gallery160Finish(LinearLayout container,WebView view,String page,int epoch,String key,String label,boolean changed){
        if(epoch!=gallery160Epoch||!gallery160Valid(container,view,page))return;
        gallery160Busy=false;
        if(gallery160Button!=null){
            gallery160Button.setEnabled(true);
            gallery160Button.setText(changed?label+"  ▾":"Выбрать видео  ▾");
        }
        if(changed)gallery160SelectedKey=key;else gallery160SelectedKey="";
        if(galleryOriginalHolder!=null){galleryOriginalHolder.removeAllViews();galleryOriginalHolder.setVisibility(View.GONE);}
        android.util.Log.i("RuFilmTV-DIAG","GALLERY160_SWITCH changed="+changed+" label="+label);
        if(!changed)Toast.makeText(this,"Смена видео не подтверждена. Выберите выпуск повторно.",Toast.LENGTH_LONG).show();
        // Rescan only the current detail container through the existing provider pipeline.
        loadNativePlayerFrameButtons(container,0);
    }
'''
java=java.replace("CLICK_JS",json.dumps(click,ensure_ascii=False)).replace("POLL_JS",json.dumps(poll,ensure_ascii=False))
once('    private void loadNativePlayerFrameButtons(LinearLayout container) {',java+'\n    private void loadNativePlayerFrameButtons(LinearLayout container) {')
p.write_text(s,encoding="utf-8")
