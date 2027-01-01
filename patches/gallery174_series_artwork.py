"""Gallery174: shared series artwork, More shortcut and accessible browser controls."""
from pathlib import Path
import sys,re
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery174 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)
# Add a shortcut without shifting the existing menu action indices.
a=s.index('    private void showAppMenu() {')
b=s.index('\n    private ',a+10)
part=s[a:b]
m=re.search(r'\.setTitle\("Ещё"\)\.setItems\((\w+),\s*\((\w+),\s*(\w+)\)\s*->\s*\{',part)
assert m,("Gallery174 More",part[:1400])
items,dialog,which=m.groups()
start=part.rfind('galleryDialog()',0,m.start())
assert start>=0
part=part[:start]+f'final String[] menu174=java.util.Arrays.copyOf({items},{items}.length+1);\n        menu174[{items}.length]="Резервный поиск и свой постер";\n        '+part[start:m.start()]+part[m.start():m.end()].replace('setItems('+items+',','setItems(menu174,',1)+f'\n            if({which}==menu174.length-1){{gallery170Catalog();return;}}\n'+part[m.end():]
s=s[:a]+part+s[b:]
# Stable scope for explicitly grouped artwork. Retain year suffixes unless
# they form a broadcast date; never merge across content categories.
a=s.index('    private String gallery170Path(String url){')
b=s.index('    private java.io.File gallery170File(',a)
part=s[a:b]
assert part.count('(?i)^/(films|serials|cartoon)/')==1,("Gallery174 manual path",part)
s=s[:a]+part.replace('(?i)^/(films|serials|cartoon)/','(?i)^/(films|serials|cartoon|tv-show)/',1)+s[b:]
once('    private boolean gallery170HasManual(String url){',r'''
    private String gallery174Group(String url){
        String path=gallery170Path(url);
        if(path.isEmpty()||path.startsWith("/films/"))return "";
        String[] parts=path.split("/");
        if(parts.length!=3)return "";
        String kind=parts[1],slug=parts[2].toLowerCase(java.util.Locale.ROOT)
            .replaceFirst("\\.html$","").replaceFirst("-smotret-onlajn$","");
        // Season/episode markers and dated release suffixes only.
        String base=slug.replaceFirst("-(?:\\d+-sezon|sezon-\\d+)(?:-.*)?$","")
            .replaceFirst("-(?:\\d+-)+\\d+-(?:seriya|serii|serij|vypusk|epizod)(?:-.*)?$","")
            .replaceFirst("-\\d+-(?:seriya|serii|serij|vypusk|epizod)(?:-.*)?$","")
            .replaceFirst("-(?:seriya|serii|vypusk|epizod)-\\d+(?:-.*)?$","")
            .replaceFirst("-\\d{1,2}-\\d{1,2}-(?:19|20)\\d{2}$","")
            .replaceFirst("-(?:vse-serii|novyj-vypusk|poslednij-vypusk)$","");
        // A cartoon film remains page-specific unless its URL has an
        // explicit episode/season marker.
        if("cartoon".equals(kind)&&base.equals(slug))return "";
        if(base.length()<2||base.matches("\\d+"))return "";
        return kind+"/"+base;
    }
    private java.io.File gallery174GroupFile(String url,boolean tall){
        String group=gallery174Group(url);
        if(group.isEmpty())return null;
        String id=java.util.UUID.nameUUIDFromBytes(group.getBytes(java.nio.charset.StandardCharsets.UTF_8)).toString();
        return new java.io.File(new java.io.File(getFilesDir(),"gallery-user-art174-series"),
            id+(tall?"-poster.jpg":"-landscape.jpg"));
    }
    private java.io.File gallery174EffectiveFile(String url,boolean tall){
        java.io.File exact=gallery170File(url,tall);
        if(exact!=null&&exact.isFile())return exact;
        java.io.File group=gallery174GroupFile(url,tall);
        return group!=null&&group.isFile()?group:exact;
    }
    private boolean gallery174Same(String source,String candidate,boolean whole){
        String path=gallery170Path(source);
        if(path.isEmpty())return false;
        if(path.equals(gallery170Path(candidate)))return true;
        String group=gallery174Group(source);
        return whole&&!group.isEmpty()&&group.equals(gallery174Group(candidate));
    }
    private boolean gallery170HasManual(String url){''')
once('java.io.File a=gallery170File(url,true),b=gallery170File(url,false);','java.io.File a=gallery174EffectiveFile(url,true),b=gallery174EffectiveFile(url,false);')
once('''        java.io.File file=gallery170File(url,tall);
        if(file==null||!file.isFile())return null;''','''        java.io.File file=gallery174EffectiveFile(url,tall);
        if(file==null||!file.isFile())return null;''')
once('java.io.File local170=gallery170File(q.manual165Url,tall);','java.io.File local170=gallery174EffectiveFile(q.manual165Url,tall);')
once('java.io.File imported171=gallery170File(target.url,tall);','java.io.File imported171=gallery174EffectiveFile(target.url,tall);')
# Scope choice in preview. Exact overrides remain intact except for the
# selected page when explicitly replacing it with the shared image.
once('''            final boolean[] saving={false};
            AlertDialog preview=galleryDialog()''',
'''            android.widget.CheckBox whole174=new android.widget.CheckBox(MainActivity.this);
            whole174.setText("Для всего сериала / передачи (все сезоны и серии)");
            whole174.setChecked(!gallery174Group(url).isEmpty());
            if(!gallery174Group(url).isEmpty())layout.addView(whole174,new LinearLayout.LayoutParams(-1,-2));
            final boolean[] saving={false};
            AlertDialog preview=galleryDialog()''')
once('''                    saving[0]=true;
                    gallery171Pool.execute(()->{''',
'''                    saving[0]=true;
                    final boolean whole=!gallery174Group(url).isEmpty()&&whole174.isChecked();
                    gallery171Pool.execute(()->{''')
once('try{gallery171Save(url,tall,pixels);}','try{gallery171Save(url,tall,pixels,whole);}')
once('gallery171Refresh(url,tall,false);\n                                }else Toast.makeText(MainActivity.this,','gallery174Refresh(url,tall,false,whole);\n                                }else Toast.makeText(MainActivity.this,')
once('''    private void gallery171Save(String url,boolean tall,Bitmap pixels)throws Exception{
        java.io.File target=gallery170File(url,tall);''',
'''    private void gallery171Save(String url,boolean tall,Bitmap pixels,boolean whole)throws Exception{
        java.io.File target=whole?gallery174GroupFile(url,tall):gallery170File(url,tall);''')
once('''            if(!tmp.renameTo(target))throw new java.io.IOException("Ошибка записи постера");
            android.util.Log.i("RuFilmTV-DIAG","GALLERY171_BROWSER_SAVED path="+gallery170Path(url)+" tall="+tall);''',
'''            if(!tmp.renameTo(target))throw new java.io.IOException("Ошибка записи постера");
            if(whole){
                java.io.File exact=gallery170File(url,tall);
                if(exact!=null&&exact.isFile()&&!exact.delete())
                    android.util.Log.w("RuFilmTV-DIAG","GALLERY174_EXACT_OVERRIDE_RETAINED");
            }
            android.util.Log.i("RuFilmTV-DIAG","GALLERY171_BROWSER_SAVED path="+gallery170Path(url)+" tall="+tall+" whole="+whole);''')
# Refresh each affected card from its own effective file (individual
# overrides must not be overwritten by another page's shared artwork).
once('''    private void gallery171Refresh(String url,boolean tall,boolean removed){
        if(isDestroyed()||isFinishing())return;''',
'''    private void gallery171Refresh(String url,boolean tall,boolean removed){
        gallery174Refresh(url,tall,removed,false);
    }
    private void gallery174Refresh(String url,boolean tall,boolean removed,boolean whole){
        if(isDestroyed()||isFinishing())return;''')
a=s.index('    private void gallery174Refresh(')
b=s.index('    private void gallery171Remove(',a)
part=s[a:b].replace('!path.equals(gallery170Path(art.url))','!gallery174Same(url,art.url,whole)')
part=part.replace('if(local!=null){\n                layer.setVisibility(View.VISIBLE);layer.setImageBitmap(local);','Bitmap card=gallery170LocalBitmap(art.url,tall);\n            if(card!=null){\n                layer.setVisibility(View.VISIBLE);layer.setImageBitmap(card);')
s=s[:a]+part+s[b:]
# Remove the exact override if present; shared artwork has a separate
# explicit confirmation so other seasons are never silently affected.
a=s.index('    private void gallery171Remove(')
b=s.index('    private void gallery170Copy(',a)
s=s[:a]+'''    private void gallery171Remove(org.json.JSONObject row,boolean tall){
        String url=row.optString("url");
        java.io.File exact=gallery170File(url,tall),group=gallery174GroupFile(url,tall);
        java.util.ArrayList<String> labels=new java.util.ArrayList<>();
        java.util.ArrayList<Boolean> scopes=new java.util.ArrayList<>();
        if(exact!=null&&exact.isFile()){labels.add("Только эта страница");scopes.add(false);}
        if(group!=null&&group.isFile()){labels.add("Весь сериал / передача");scopes.add(true);}
        if(labels.isEmpty()){Toast.makeText(this,"Свой постер не установлен",Toast.LENGTH_SHORT).show();return;}
        galleryDialog().setTitle("Удалить свой постер").setItems(labels.toArray(new String[0]),(d,i)->{
            boolean whole=scopes.get(i);
            java.io.File f=whole?group:exact;
            galleryDialog().setTitle("Удалить: "+labels.get(i)+"?")
                .setPositiveButton("Удалить",(x,k)->{
                    if(f!=null&&f.delete())gallery174Refresh(url,tall,true,whole);
                    else Toast.makeText(this,"Не удалось удалить файл",Toast.LENGTH_SHORT).show();
                }).setNegativeButton("Отмена",null).show();
        }).setNegativeButton("Назад",null).show();
    }
''' + s[b:]
# High-contrast focus styling, isolated to the six browser toolbar buttons.
once('''            b.setFocusable(true);b.setFocusableInTouchMode(true);b.setId(View.generateViewId());
            b.setOnClickListener(v->action.run());return b;''',
'''            b.setFocusable(true);b.setFocusableInTouchMode(true);b.setId(View.generateViewId());
            android.graphics.drawable.StateListDrawable bg=new android.graphics.drawable.StateListDrawable();
            android.graphics.drawable.GradientDrawable focused=new android.graphics.drawable.GradientDrawable();
            focused.setColor(0xff075fc5);focused.setCornerRadius(dp(6));focused.setStroke(dp(3),0xffffffff);
            android.graphics.drawable.GradientDrawable normal=new android.graphics.drawable.GradientDrawable();
            normal.setColor(0xff30343a);normal.setCornerRadius(dp(6));normal.setStroke(dp(1),0xff717780);
            bg.addState(new int[]{android.R.attr.state_focused},focused);
            bg.addState(new int[]{android.R.attr.state_pressed},focused);
            bg.addState(new int[]{},normal);b.setBackground(bg);b.setTextColor(Color.WHITE);
            b.setOnFocusChangeListener((v,f)->{
                b.setTypeface(android.graphics.Typeface.DEFAULT,f?android.graphics.Typeface.BOLD:android.graphics.Typeface.NORMAL);
            });
            b.setOnClickListener(v->action.run());return b;''')
once('''                tools.addView(b,new LinearLayout.LayoutParams(0,dp(47),i==1?1.5f:1f));''',
'''                LinearLayout.LayoutParams bp=new LinearLayout.LayoutParams(0,dp(47),i==1?1.5f:1f);
                bp.setMargins(dp(2),dp(2),dp(2),dp(2));tools.addView(b,bp);''')
# Kino-Teatr search is a regular user-initiated form submission, not an
# undocumented API. Fill the site's real search form once after navigation.
once('''        boolean hardwareMouse172;
        int document172;''',
'''        boolean hardwareMouse172;
        boolean kinoSearch174;
        int document172;''')
once('if(provider==3){','if(provider==0||provider==3){')
once('''                @Override public void onPageFinished(WebView v,String address){updateInfo("");}''',
'''                @Override public void onPageFinished(WebView v,String address){
                    updateInfo("");
                    if(kinoSearch174&&source==0){kinoSearch174=false;kinoSearch174(address);}
                }''')
once('''            if(source==0){
                gallery170Copy(query);
                Toast.makeText(MainActivity.this,"Запрос скопирован. Вставьте в поиск сайта или измените его.",Toast.LENGTH_LONG).show();
            }
            view.loadUrl(gallery171Address(source,query));view.requestFocus();''',
'''            kinoSearch174=source==0;
            view.loadUrl(gallery171Address(source,query));view.requestFocus();''')
once('''        void sourceMenu(){''',r'''        void kinoSearch174(String address){
            if(closed||view==null||address==null)return;
            String host=Uri.parse(address).getHost();
            if(!"kino-teatr.ru".equalsIgnoreCase(host)&&!"www.kino-teatr.ru".equalsIgnoreCase(host))return;
            final int doc=document172;
            String js="(function(q){try{var list=document.querySelectorAll('input[type=search],input[name=q],input[name=search],input[name=s],input[name=text],input[name=query],input[type=text]');"+
                "var best=null,score=-1;for(var i=0;i<list.length;i++){var e=list[i],f=e.form,r=e.getBoundingClientRect();"+
                "if(!f||e.disabled||e.readOnly||r.width<20||r.height<10)continue;"+
                "var action=new URL(f.action||location.href,location.href);if(action.origin!==location.origin)continue;"+
                "var hint=[e.name,e.id,e.placeholder,f.id,f.className,action.pathname].join(' ');"+
                "var n=(e.type==='search'?6:0)+(/search|poisk|поиск|искать/i.test(hint)?5:0)+(/^(q|s|text|query)$/i.test(e.name)?3:0);"+
                "if(n>score&&n>=3){best=e;score=n;}}if(!best)return 'missing';"+
                "best.focus();best.value=q;best.dispatchEvent(new Event('input',{bubbles:true}));best.dispatchEvent(new Event('change',{bubbles:true}));"+
                "var f=best.form;if(typeof f.requestSubmit==='function')f.requestSubmit();else{var b=f.querySelector('button[type=submit],input[type=submit],button:not([type])');if(b)b.click();else return 'filled';}"+
                "return 'submitted';}catch(e){return 'missing'}})("+org.json.JSONObject.quote(query)+")";
            view.evaluateJavascript(js,raw->{
                if(closed||doc!=document172)return;
                if("\"submitted\"".equals(raw))return;
                if("\"filled\"".equals(raw)){
                    Toast.makeText(MainActivity.this,"Название уже введено, нажмите поиск на сайте",Toast.LENGTH_LONG).show();return;
                }
                // If the website changed its form, open ordinary site-specific
                // search results rather than guessing private parameters.
                view.loadUrl("https://www.google.com/search?q="+Uri.encode("site:kino-teatr.ru "+query));
                Toast.makeText(MainActivity.this,"Поиск Кино-Театр.Ру через Google",Toast.LENGTH_SHORT).show();
            });
        }
        void sourceMenu(){''')

# TV shows are supported by the same manual catalogue and per-title scope.
# Keep their query descriptive, and distinguish a bare episode range from
# a release year. Do not change automatic provider matching.
once('''        String type="series".equals(q.kind)?"сериал":"cartoon".equals(q.kind)?"мультфильм":"фильм";''',
'''        String type="series".equals(q.kind)?"сериал":"show".equals(q.kind)?"телепередача":"cartoon".equals(q.kind)?"мультфильм":"фильм";''')
once('''        // A cartoon film remains page-specific unless its URL has an''',r'''        if("series".equals(kind))
            base=base.replaceFirst("-\\d{1,3}-\\d{1,3}$","");
        // A cartoon film remains page-specific unless its URL has an''')
once('''Откройте каталог фильмов, сериалов или мультфильмов''',
     '''Откройте каталог фильмов, сериалов, мультфильмов или ТВ-передач''')

p.write_text(s,encoding="utf-8")
print("Gallery174: shared series artwork, More shortcut, stronger focus and user-initiated Kino-Teatr search")
