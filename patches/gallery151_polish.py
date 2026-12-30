from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
 global s
 assert s.count(a)==1,("Gallery151 anchor",a[:120],s.count(a))
 s=s.replace(a,b,1)
once('    private static int galleryPageSize(int style){','    private static int galleryPageSize(int style){\n        if(style==12)return 15;\n        if(style==11)return 14;')
once('    private int galleryTint(int style){','''    private int galleryTint(int style){
        int custom=prefs.getInt("gallery_color151_"+style,0);
        if(custom!=0)return custom;''')
once('    private void showGalleryOptions(){','''    private void galleryColor151(){
        String[] names={"По умолчанию","Белый","Серебристый","Графитовый","Красный","Бордовый","Розовый","Оранжевый","Янтарный","Жёлтый","Зелёный","Мятный","Бирюзовый","Голубой","Синий","Фиолетовый","Бежевый"};
        int[] colors={0,0xffffffff,0xffbfc4cc,0xff707780,0xffe05252,0xffa34462,0xffe397ba,0xffed934d,0xffe6b94f,0xffe5d85c,0xff65b878,0xff9ee4be,0xff58c8c3,0xff78c9f5,0xff658de5,0xffa28be5,0xffd6bea0};
        String key="gallery_color151_"+galleryStyle;
        int selected=0;
        for(int i=0;i<colors.length;i++)if(colors[i]==prefs.getInt(key,0))selected=i;
        galleryDialog().setTitle("Смена цвета").setSingleChoiceItems(names,selected,(d,i)->{
            prefs.edit().putInt(key,colors[i]).apply();
            d.dismiss();menuStyle=-1;saveGalleryOptions();
        }).setNegativeButton("Закрыть",null).show();
    }
    private void showGalleryOptions(){''')
# Insert an independent menu action rather than changing existing choice indices.
once('    private void pickGalleryStyle(){','    private void pickGalleryStyle(){')
# The last existing choice is the launcher appearance.
once('"Оформление приложения"};', '"Оформление приложения","Смена цвета"};')
once('else if(which==6)showLauncherAppearance();','else if(which==6)showLauncherAppearance();\n            else if(which==7)galleryColor151();')
# Classic theme has its own palette synchronization.
once('        if(galleryStyle!=4){syncStyleColors();return;}','        if(galleryStyle!=4){syncStyleColors();return;}')
# Override classic accent after its existing palette has been initialized.
# Use the established accent before rebuilding buttons and cards.
once('    private void galleryRefreshNativeStyle(){','    private void galleryRefreshNativeStyle(){\n        int custom151=prefs.getInt("gallery_color151_"+galleryStyle,0);\n        if(custom151!=0)accent=custom151;')
once('int h=Math.round(2.3f*unit);','int h=Math.round((mono150()?1.65f:2.3f)*unit);')
once('int radius=galleryStyle==5||galleryStyle==9?h/2:Math.max(2,h*controlRadius()/40);','int radius=mono150()?h/3:galleryStyle==5||galleryStyle==9?h/2:Math.max(2,h*controlRadius()/40);')
# Filter at the collector, before virtual page sizing and deduplication.
once('function append(state,data){data.items.forEach(function(x){if(!state.seen[x.url])','function append(state,data){data.items.forEach(function(x){var category=new URL(key).pathname.split(\'/\')[1];if(category===\'all-video\')category=\'films\';if(['+"'serials','tv-show','films','cartoon','trailers'"+'].indexOf(category)>=0&&new URL(x.url).pathname.split(\'/\')[1]!==category)return;if(!state.seen[x.url])')
# The existing layout uses centered text; remove the persistent outlines for monochrome.
once('            b.setBackground(states);\n            lp.height=h;', '''            if(mono150()){
                b.setBackground(softNavStates(accent,Math.max(2,h/3),false));
                b.setActivated(current);
                b.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,h*.53f);
                b.setGravity(Gravity.CENTER);
                b.setIncludeFontPadding(false);
                b.setPadding(0,0,0,0);
            }else b.setBackground(states);
            lp.height=h;''')
p.write_text(s,encoding="utf-8")
