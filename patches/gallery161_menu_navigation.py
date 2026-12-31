"""Gallery161: settings back stack, circular D-pad lists and canonical active category."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery161 anchor",a[:120],s.count(a))
    s=s.replace(a,b,1)

# The Gallery dialog factory is shared with playback and confirmations.
# Track only the More/settings subtree, never other dialogs.
a='    private AlertDialog.Builder galleryDialog(){'
i=s.index(a)
j=s.index('            @Override public AlertDialog show(){',i)
s=s[:i]+r'''    private Runnable gallery161MenuParent;
    private AlertDialog.Builder galleryDialog(){
        final Runnable parent=gallery161MenuParent;
        return new AlertDialog.Builder(this,galleryStyle==3?android.R.style.Theme_Material_Light_Dialog_Alert:android.R.style.Theme_Material_Dialog_Alert){
            private boolean menuTree=parent!=null;
            private int returnPosition=-1;
            @Override public AlertDialog.Builder setTitle(CharSequence title){
                if("Ещё".contentEquals(title==null?"":title))menuTree=true;
                return super.setTitle(title);
            }
            private android.content.DialogInterface.OnClickListener menuClick(android.content.DialogInterface.OnClickListener callback){
                if(callback==null)return null;
                return (d,which)->{
                    if(!menuTree){callback.onClick(d,which);return;}
                    returnPosition=which;
                    Runnable previous=gallery161MenuParent;
                    gallery161MenuParent=()->{
                        if(!isFinishing()&&!isDestroyed())show();
                    };
                    try{callback.onClick(d,which);}
                    finally{gallery161MenuParent=previous;}
                };
            }
            @Override public AlertDialog.Builder setItems(CharSequence[] items,android.content.DialogInterface.OnClickListener listener){
                return super.setItems(items,menuClick(listener));
            }
            @Override public AlertDialog.Builder setSingleChoiceItems(CharSequence[] items,int checked,android.content.DialogInterface.OnClickListener listener){
                return super.setSingleChoiceItems(items,checked,menuClick(listener));
            }
'''+s[j:]
once('                return dialog;\n            }\n        };',r'''                if(menuTree){
                    if(list!=null&&returnPosition>=0){
                        final int restore=returnPosition;
                        list.post(()->{
                            if(dialog.isShowing()&&restore<list.getCount()){
                                list.requestFocus();list.setSelection(restore);
                            }
                        });
                    }
                    dialog.setOnKeyListener((d,key,event)->{
                        if(key==KeyEvent.KEYCODE_BACK&&parent!=null){
                            if(event.getAction()==KeyEvent.ACTION_UP&&!event.isCanceled()){
                                dialog.dismiss();
                                getWindow().getDecorView().post(parent);
                            }
                            return true;
                        }
                        if(list==null||!list.hasFocus()||
                            (key!=KeyEvent.KEYCODE_DPAD_UP&&key!=KeyEvent.KEYCODE_DPAD_DOWN))return false;
                        int count=list.getCount(),pos=list.getSelectedItemPosition();
                        if(count<2||pos<0)return false;
                        android.widget.ListAdapter adapter=list.getAdapter();
                        int first=0,last=count-1;
                        while(first<count&&!adapter.isEnabled(first))first++;
                        while(last>=0&&!adapter.isEnabled(last))last--;
                        if(first>=last)return false;
                        if((key==KeyEvent.KEYCODE_DPAD_UP&&pos==first)||(key==KeyEvent.KEYCODE_DPAD_DOWN&&pos==last)){
                            if(event.getAction()==KeyEvent.ACTION_DOWN){
                                list.setSelection(key==KeyEvent.KEYCODE_DPAD_UP?last:first);
                            }
                            return true;
                        }
                        return false;
                    });
                }
                return dialog;
            }
        };''')
# Custom theme chooser is a scroll of focusable views, not a ListView.
once('        choices[galleryStyle].requestFocus();',r'''        for(int k=0;k<choices.length;k++){
            final int index=k;
            choices[k].setOnKeyListener((v,key,event)->{
                if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
                int next=key==KeyEvent.KEYCODE_DPAD_UP&&index==0?choices.length-1:
                    key==KeyEvent.KEYCODE_DPAD_DOWN&&index==choices.length-1?0:-1;
                if(next<0)return false;
                View target=choices[next];
                target.requestFocus();
                target.requestRectangleOnScreen(new android.graphics.Rect(0,0,target.getWidth(),target.getHeight()),true);
                return true;
            });
        }
        choices[galleryStyle].requestFocus();''')

# A category is not a focus target. Keep the actual route independent of
# incidental updates from the underlying WebView and style refresh.
once('    private void updateTabs(){',r'''    private int gallery161ActiveRoute=-1;
    private int gallery161RouteFromUrl(String url){
        try{
            if(!isNativeFilmsCatalogUrl(url))return -1;
            Uri u=Uri.parse(url);
            if(!java.util.Objects.equals(u.getHost(),Uri.parse(BASE).getHost()))return -1;
            String path=u.getPath();
            if(path==null)return -1;
            String[] parts=path.split("/");
            String segment=parts.length>1?parts[1].toLowerCase(java.util.Locale.ROOT):"";
            switch(segment){
                case "":case "page":return 0;
                case "films":case "all-video":return 1;
                case "serials":return 2;
                case "cartoon":return 3;
                case "tv-show":return 4;
                case "trailers":return 5;
                default:return -1;
            }
        }catch(Exception ignored){return -1;}
    }
    private void gallery161SyncRoute(String url){
        int route=gallery161RouteFromUrl(url);
        if(route>=0){
            gallery161ActiveRoute=route;
            active=route;
            updateTabs();
        }
    }
    private void gallery161ParkCatalogFocus(){
        View focus=getCurrentFocus();
        boolean inCatalog=focus==null;
        for(View v=focus;v!=null;){
            if(v==nativeCatalogLayer){inCatalog=true;break;}
            android.view.ViewParent parent=v.getParent();
            v=parent instanceof View?(View)parent:null;
        }
        if(!inCatalog||tabs==null)return;
        int index=gallery161ActiveRoute>=0?gallery161ActiveRoute:active;
        if(index<0||index>=tabs.length)return;
        View target=galleryStyle==4?tabs[index]:menuItems!=null&&index<menuItems.length?menuItems[index]:null;
        if(target!=null&&target.isShown())target.requestFocus();
    }
    private void updateTabs(){
        if(gallery161ActiveRoute>=0)active=gallery161ActiveRoute;''')
m=re.search(r'(String\[\] routes153=\{[^\n]+\};\s*)active=(\w+);',s)
assert m,"Gallery153 route anchor missing"
s=s[:m.start()]+m.group(1)+'gallery161ActiveRoute='+m.group(2)+';\n            active='+m.group(2)+';'+s[m.end():]
once('                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_START",url);','''                if(view==web)gallery161SyncRoute(url);
                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_START",url);''')
once('    private void showNativeCatalogLoading() {','''    private void showNativeCatalogLoading() {
        gallery161ParkCatalogFocus();''')
# Refresh only from real category URLs; details do not reset it to Home.
once('        if(menuItems!=null)for(int i=0;i<tabs.length;i++)menuItems[i].setActivated(i==active);','''        if(menuItems!=null)for(int i=0;i<menuItems.length;i++)
            if(menuItems[i]!=null)menuItems[i].setActivated(i<tabs.length&&i==active);''')
p.write_text(s,encoding="utf-8")
