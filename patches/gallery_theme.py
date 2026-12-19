"""Style the finished native Gallery UI after the legacy UI generators."""
from pathlib import Path
import sys
path=Path(sys.argv[1])
src=path.read_text(encoding="utf-8")
def once(a,b):
    global src
    if src.count(a)!=1:raise ValueError('Gallery UI anchor '+str(src.count(a))+' '+a[:88])
    src=src.replace(a,b,1)
def block(a,b,new):
    global src
    i=src.index(a);j=src.index(b,i+1)
    src=src[:i]+new+src[j:]
once('    private void gallerySyncPalette(){',Path(__file__).with_name('gallery_theme.java.inc').read_text()+'''
    private void gallerySyncPalette(){
        if(galleryStyle!=4){syncStyleColors();return;}
        galleryInk=Color.WHITE;''')
once('    private android.graphics.drawable.StateListDrawable galleryButtonBackground(boolean primary){','''    private android.graphics.drawable.StateListDrawable galleryButtonBackground(boolean primary){
        if(galleryStyle!=4)return styleControls(primary);''')
once('        galleryButtons.put(b,primary);','''        galleryButtons.put(b,primary);
        styleButtonInk(b);''')
once('                b.setBackground(galleryButtonBackground(Boolean.TRUE.equals(e.getValue())));','''                {styleButtonInk(b);b.setBackground(galleryButtonBackground(Boolean.TRUE.equals(e.getValue())));}''')
# Apply the page strip after the generic button registry.
once('        for(View v:new java.util.ArrayList<>(galleryCards.keySet()))if(v!=null)v.setBackground(galleryCardBackground());','''        for(View v:new java.util.ArrayList<>(galleryCards.keySet()))if(v!=null)v.setBackground(galleryCardBackground());
        applyGallerySurfaces();''')
once('                addNativeFilmPagination(pages);','''                addNativeFilmPagination(pages);
                stylePageStrip();''')
once('        galleryLoadPoster(poster,imageUrl,generation);','''        galleryLoadPoster(poster,imageUrl,generation);
        if(galleryStyle==4)mazeCover(art,poster,title,target,meta,false);''')
once('        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));','''        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));
        galleryDetailPanel=details;galleryDetailPoster=poster;galleryDetailScroll=scroll;''')
src=src.replace('        nativeFilmDetailLayer.removeAllViews();','''        galleryDetailPanel=null;galleryDetailPoster=null;galleryDetailScroll=null;detailWide=null;detailFound=false;
        nativeFilmDetailLayer.removeAllViews();''')
block('        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(', '        info.setPadding(0,0,0,0);',"""        LinearLayout.LayoutParams artworkFit=new LinearLayout.LayoutParams(artworkWidth,Math.round(artworkWidth*9f/16f));
        artworkFit.gravity=Gravity.CENTER_HORIZONTAL;
        artworkFit.bottomMargin=dp(8);
        poster.setScaleType(ImageView.ScaleType.FIT_CENTER);
        details.addView(posterFrame,artworkFit);
        details.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->fitDetailArtwork(poster,posterFrame));
""")
once('        details.setBackground(shape(panel,12));','        details.setBackground(shape(panel,controlRadius()));')
# Native labels follow the palette, while captions over photography remain white.
import re
lines=[]
for line in src.splitlines(keepends=True):
    if any(k in line for k in ('head.addView(text(', 'galleryEpisodePanel.addView(text(', 'TextView state=text("",13,muted', 'TextView message=text("Оригинальный','galleryPlayerStatus=text(', 'TextView state = text("Загружаем','TextView empty = text(', 'TextView heading = text(', 'info.addView(text(title, 20,','TextView facts = text(meta','TextView synopsis = text(description','TextView searching=text(')):
        line=re.sub(r'\btext\((.*?),\s*(\d+),\s*(muted|Color.WHITE),\s*(true|false)\)',lambda m:'styleLabel('+m[1]+','+m[2]+','+('true' if m[3]=='muted' else 'false')+','+m[4]+')',line)
    lines.append(line)
src=''.join(lines)
once('        return new AlertDialog.Builder(this,android.R.style.Theme_Material_Dialog_Alert){','''        return new AlertDialog.Builder(this,galleryStyle==3?android.R.style.Theme_Material_Light_Dialog_Alert:android.R.style.Theme_Material_Dialog_Alert){''')
once('                    list.setDrawSelectorOnTop(false);','''                    list.setDrawSelectorOnTop(false);
                    list.setOnHierarchyChangeListener(new ViewGroup.OnHierarchyChangeListener(){
                        public void onChildViewAdded(View parent,View child){galleryStyleDialogViews(child);}
                        public void onChildViewRemoved(View parent,View child){}
                    });''')
once('                t.setTextColor(Color.WHITE);','                t.setTextColor(galleryInk);')
once('                    if(button!=null){\n                        button.setTextColor(accent);','''                    if(button!=null){
                        button.setBackgroundTintList(null);
                        button.setTextColor(accent);''')
once('        if(view instanceof TextView){\n            TextView t=(TextView)view;', '''        if(view instanceof android.widget.ProgressBar){
            android.widget.ProgressBar progress=(android.widget.ProgressBar)view;
            progress.setProgressTintList(android.content.res.ColorStateList.valueOf(accent));
            progress.setIndeterminateTintList(android.content.res.ColorStateList.valueOf(accent));
        }
        if(view instanceof TextView){
            TextView t=(TextView)view;''')
once('                label.setTextColor(Color.WHITE);','                label.setTextColor(galleryInk);')
once('        input.setTextColor(Color.WHITE);input.setHintTextColor(muted);','        input.setTextColor(galleryInk);input.setHintTextColor(muted);')
once('        input.setBackground(shape(panel,12));','        input.setBackground(styleSurface(true,false,controlRadius()));')
block('          }).create();\n        dialog.show();dialog.getButton(-1)', '    @Override protected void onActivityResult','''          }).show();
    }
''')
once('new android.app.AlertDialog.Builder(this).setMessage("Открыть страницу вручную?")','galleryDialog().setMessage("Открыть страницу вручную?")')
block('    private void showAppMenu() {','    private android.content.ComponentName brandComponent','''    private void showAppMenu() {
        String[] items={"Стиль интерфейса","Фильтры","Синхронизация звука","Проверить обновления",
                "Обновить списки рекламы","Диагностика"};
        galleryDialog().setTitle("Ещё").setItems(items,(dialog,which)->{
            switch(which){
                case 0:showGalleryOptions();break;
                case 1:showAdFilterDialog();break;
                case 2:showAudioSyncDialog();break;
                case 3:AppUpdateManager.check(MainActivity.this);break;
                case 4:updateFilterLists();break;
                case 5:showLocalDiagnostics();break;
            }
        }).show();
    }
    private Button exitButton;
    private void exitGallery(){
        if(isFinishing())return;
        galleryReleaseOriginal();
        if(web!=null){web.stopLoading();web.loadUrl("about:blank");}
        finishAndRemoveTask();
    }

''')
once('        Button[] actions={search,refreshButton,moreButton};','''        exitButton=button("Выход",false);
        exitButton.setOnClickListener(v->exitGallery());
        galleryFlatButton(exitButton,false);
        Button[] actions={search,refreshButton,moreButton,exitButton};''')
once('String[] actionLabels={"Поиск","Обновить","Ещё"};', 'String[] actionLabels={"Поиск","Обновить","Ещё","Выход"};')
once('int[] actionIcons={R.drawable.rf_nav_search,R.drawable.rf_nav_refresh,R.drawable.rf_nav_more};','int[] actionIcons={R.drawable.rf_nav_search,R.drawable.rf_nav_refresh,R.drawable.rf_nav_more,R.drawable.rf_nav_exit};')
once('        galleryDialog().setTitle("Оформление приложения")','        galleryDialog().setTitle("Оформление приложения · значок и баннер")')
once('        super.onActivityResult(requestCode, resultCode, data);',"""        super.onActivityResult(requestCode, resultCode, data);
        if(requestCode==TMDB_FILE){
            if(resultCode==RESULT_OK&&data!=null)importTmdbFile(data.getData());
            return;
        }""")
path.write_text(src,encoding="utf-8")
drawable=Path('rufilm-tv-2.9/app/src/main/res/drawable/rf_nav_exit.xml')
drawable.parent.mkdir(parents=True,exist_ok=True)
drawable.write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
    <path android:pathData="M12,2 L12,11 M6.2,5.7 A9,9 0,1 0,17.8 5.7" android:strokeColor="#FFFFFFFF" android:strokeWidth="2" android:strokeLineCap="round" android:fillColor="#00000000"/>
</vector>''')

(drawable.parent/"rf_tmdb.xml").write_bytes(Path(__file__).with_name("rf_tmdb.xml").read_bytes())

# Apply the shared cinema background and typography after all existing UI passes.
import runpy
runpy.run_path(str(Path(__file__).with_name('gallery66.py')),run_name='__main__')
runpy.run_path(str(Path(__file__).with_name('gallery67.py')),run_name='__main__')
runpy.run_path(str(Path(__file__).with_name("gallery68.py")),run_name="__main__")
runpy.run_path(str(Path(__file__).with_name("gallery69.py")),run_name="__main__")
runpy.run_path(str(Path(__file__).with_name("gallery70.py")),run_name="__main__")
runpy.run_path(str(Path(__file__).with_name("gallery70_files.py")),run_name="__main__")
