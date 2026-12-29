"""Gallery 143: compact detail screen; independent Cassette 2 left-navigation theme."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery143 anchor",a[:120],s.count(a))
    s=s.replace(a,b,1)
# Append, never renumber the existing themes.
once('"Кассета","Премьера"};', '"Кассета","Премьера","Кассета 2"};')
once('"Иконки справа · три ряда видео","Крупные постеры · описание слева"};',
     '"Иконки справа · три ряда видео","Крупные постеры · описание слева","Иконки слева · три ряда видео"};')
once('CONTROL_RADII={10,8,5,7,10,24,6,14,4,20};','CONTROL_RADII={10,8,5,7,10,24,6,14,4,20,4};')
once('CollectionPlan(int style,int w,int h,int u,int gap){','CollectionPlan(int style,int w,int h,int u,int gap){\n            if(style==10)style=8;')
once('    private int galleryPaper(int style){','    private int galleryPaper(int style){\n        if(style==10)style=8;')
once('    private int galleryTint(int style){','    private int galleryTint(int style){\n        if(style==10)style=8;')
once('        int style=galleryStyle,pad=2*u,paper=galleryPaper(style);','        int style=galleryStyle==10?8:galleryStyle,pad=2*u,paper=galleryPaper(style);')
once('return galleryStyle==1||galleryStyle==6||galleryStyle==8;','return galleryStyle==1||galleryStyle==6||galleryStyle==8||galleryStyle==10;')
once('            case 8:edge=key==KeyEvent.KEYCODE_DPAD_RIGHT','            case 10:edge=key==KeyEvent.KEYCODE_DPAD_LEFT && position%4==0;break;\n            case 8:edge=key==KeyEvent.KEYCODE_DPAD_RIGHT')
once('            case 8:return 12;','            case 10:case 8:return 12;')
# Gallery66 already normalizes both Cassette variants to the shared Onest font.
once('    private static int themeCardTitlePixels(int style,float scale,int availableWidth,int availableHeight,boolean vertical){',
     '    private static int themeCardTitlePixels(int style,float scale,int availableWidth,int availableHeight,boolean vertical){\n        if(style==10)style=8;')
once('    private static int themeHeroTitlePixels(int style,float scale,int room){',
     '    private static int themeHeroTitlePixels(int style,float scale,int room){\n        if(style==10)style=8;')
# Keep the same source widgets and existing source/episode callbacks.
# The provider strip follows the player; where no original player is shown
# it naturally precedes the episode buttons, just as before.
# Gallery101 moved the provider strip outside the player column.
# Move it back, after the holder, and remove its height from the right panel budget.
once('''        page.addView(sourceScroll,sourceParams);
        cinema.addView(galleryOriginalHolder,playerParams);''','''        cinema.addView(galleryOriginalHolder,playerParams);
        sourceParams.topMargin=dp(8);
        sourceParams.bottomMargin=dp(4);
        cinema.addView(sourceScroll,sourceParams);''')
once('int fixed=page.getPaddingTop()+page.getPaddingBottom()+sourceScroll.getHeight()+sourceParams.bottomMargin',
     'int fixed=page.getPaddingTop()+page.getPaddingBottom()')
once('        page.setPadding(dp(16),dp(10),dp(16),dp(18));','        page.setPadding(dp(16),dp(3),dp(16),dp(10));')
# Gallery101 already removed all padding from the right-hand column.
# Reuse actual existing connection status, never display a fabricated ONLINE.
once('    private void fitDetailArtwork(ImageView poster,FrameLayout frame){','''    private java.lang.ref.WeakReference<TextView> gallery143Status=new java.lang.ref.WeakReference<>(null);
    private boolean gallery143StatusWatching;
    private void gallery143UpdateStatus(){
        TextView badge=gallery143Status.get();
        if(badge==null||loading==null)return;
        String value=loading.getText()==null?"":loading.getText().toString().trim();
        String upper=value.toUpperCase(java.util.Locale.ROOT);
        boolean offline=upper.contains("OFFLINE")||upper.contains("НЕТ СВЯЗИ");
        boolean online=!offline&&upper.contains("ONLINE");
        badge.setVisibility(online||offline?View.VISIBLE:View.GONE);
        badge.setText(online?"● ONLINE":offline?"● OFFLINE":"");
        badge.setTextColor(offline?0xffffb0a0:accent);
        android.graphics.drawable.GradientDrawable rim=shape(0xe9161c1a,24);
        rim.setStroke(Math.max(1,dp(1)),offline?0xffa45e53:accent);
        badge.setBackground(rim);
    }
    private void gallery143InstallStatus(FrameLayout frame){
        TextView badge=text("",11,accent,true);
        badge.setSingleLine(true);badge.setIncludeFontPadding(false);
        badge.setPadding(dp(9),dp(5),dp(9),dp(5));
        badge.setFocusable(false);badge.setClickable(false);
        badge.setElevation(dp(4));
        FrameLayout.LayoutParams pos=new FrameLayout.LayoutParams(-2,-2,Gravity.TOP|Gravity.END);
        pos.topMargin=dp(8);pos.rightMargin=dp(8);
        frame.addView(badge,pos);
        gallery143Status=new java.lang.ref.WeakReference<>(badge);
        if(loading!=null&&!gallery143StatusWatching){
            gallery143StatusWatching=true;
            loading.addTextChangedListener(new android.text.TextWatcher(){
                public void beforeTextChanged(CharSequence a,int st,int c,int after){}
                public void onTextChanged(CharSequence a,int st,int before,int count){gallery143UpdateStatus();}
                public void afterTextChanged(android.text.Editable e){}
            });
        }
        gallery143UpdateStatus();
    }
    private void fitDetailArtwork(ImageView poster,FrameLayout frame){''')
once('        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));','''        if(appTitleBar!=null)appTitleBar.setVisibility(View.GONE);
        gallery143InstallStatus(posterFrame);
        nativeFilmDetailLayer.addView(scroll, new FrameLayout.LayoutParams(-1, -1));''')
# Hide the redundant section header during the transition too; the legacy
# catalog rendering still controls its own header on return.
once('                if (appTitleBar != null) appTitleBar.setVisibility(View.VISIBLE);','                if (appTitleBar != null) appTitleBar.setVisibility(isNativeFilmDetailUrl(url)?View.GONE:View.VISIBLE);')
p.write_text(s,encoding="utf-8")
print("Gallery143 compact detail and Cassette 2 installed")
