from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery148 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)
# Preserve the existing local artwork and provider implementations.
once('    private String galleryResolvedKey(MazeQuery q,boolean tall){', '''    private static final String ART_ORDER148="gallery_art_order148";
    private static final String ART_DEFAULT148="9,2,3,4,1";
    private int[] artOrder148(){
        int[] defaults={COVER_LAMPAC,COVER_KU,COVER_MAZE,COVER_PK,COVER_TMDB};
        String fallback=artOrderString148(defaults);
        String[] parts=prefs.getString(ART_ORDER148,fallback).split(",");
        if(parts.length!=defaults.length)return defaults;
        int[] result=new int[defaults.length];
        java.util.HashSet<Integer> allowed=new java.util.HashSet<>();
        for(int value:defaults)allowed.add(value);
        try{
            for(int i=0;i<parts.length;i++){
                result[i]=Integer.parseInt(parts[i]);
                if(!allowed.remove(result[i]))return defaults;
            }
        }catch(Exception invalid){return defaults;}
        return result;
    }
    private String artOrderString148(int[] order){
        StringBuilder b=new StringBuilder();
        for(int value:order){if(b.length()>0)b.append(",");b.append(value);}
        return b.toString();
    }
    private String artName148(int source){
        if(source==COVER_LAMPAC)return "Lampac KinoAPI";
        if(source==COVER_KU)return "Кинопоиск";
        if(source==COVER_MAZE)return "TVmaze";
        if(source==COVER_PK)return "ПоискКино";
        return "TMDB";
    }
    private void artOrderSettings148(){
        int[] order=artOrder148();
        String[] rows=new String[order.length];
        for(int i=0;i<order.length;i++)rows[i]=(i+1)+". "+artName148(order[i]);
        galleryDialog().setTitle("Порядок источников · наши постеры всегда первые")
            .setItems(rows,(d,i)->artMove148(i))
            .setNeutralButton("Сбросить",(d,w)->{
                prefs.edit().remove(ART_ORDER148).apply();artOrderChanged148();artOrderSettings148();
            }).setNegativeButton("Назад",null).show();
    }
    private void artMove148(int index){
        int[] order=artOrder148();
        galleryDialog().setTitle(artName148(order[index]))
            .setItems(new String[]{"Выше","Ниже"},(d,i)->{
                int target=index+(i==0?-1:1);
                if(target>=0&&target<order.length){
                    int tmp=order[index];order[index]=order[target];order[target]=tmp;
                    prefs.edit().putString(ART_ORDER148,artOrderString148(order)).apply();
                    artOrderChanged148();
                }
                artOrderSettings148();
            }).setNegativeButton("Назад",(d,w)->artOrderSettings148()).show();
    }
    private void artOrderChanged148(){
        artMemo111.evictAll();resetCoverTotals();saveGalleryOptions();
    }
    private String galleryResolvedKey(MazeQuery q,boolean tall){''')
once('return "resolved102|"+q.strictArtCacheId()', 'return "resolved148|"+artOrderString148(artOrder148())+"|"+lampacEnabled()+"|"+q.strictArtCacheId()')
# Keep cached winning images for the exact configured order only.
a=s.index('    private CoverResult resolveCoverOnce111(')
b=s.index('        String resolvedKey=galleryResolvedKey(q,tall);',a)
c=s.index('        // Commons has no reliable',b)
s=s[:b]+'''        String resolvedKey=galleryResolvedKey(q,tall);
        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);
        if(previous!=null)return previous;
        for(int source:artOrder148()){
            if(!mazeCurrent(scene)||Thread.currentThread().isInterrupted())return new CoverResult(null,COVER_NONE);
            CoverResult result;
            if(source==COVER_LAMPAC){
                if(!lampacEnabled())continue;
                String key="lampacPriority120|"+q.strictArtCacheId()+"|"+tall;
                result=galleryReadResolved(key,q,tall,scene);
                if(result==null||result.bitmap==null)
                    result=lampacFallback(key,q,tall,scene,new CoverResult(null,COVER_NONE));
            }else{
                result=galleryRemoteCover(q,tall,scene,source);
            }
            if(result.bitmap!=null)return gallerySaveResolved(resolvedKey,result,scene);
            if(result.source==COVER_ERROR)failed=true;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART148_NEXT name="+q.name+" source="+source+" result="+result.source);
        }
'''+s[c:]
once('if(!key.startsWith("lampacPriority120|"))return null;', 'if(!key.startsWith("lampacPriority120|")&&!key.startsWith("resolved148|"))return null;')
# Fast cache path must not bypass the configured order with a standalone Lampac hit.
a=s.index('    private CoverResult galleryFastCover119(')
b=s.index('        if(lampacEnabled()){',a)
c=s.index('        return null;',b)
s=s[:b]+s[c:]
once('"Как подбираются обложки"};', '"Порядок источников","Как подбираются обложки"};')
once('else if(i==9)lampacSettings();','else if(i==9)lampacSettings();\n            else if(i==10)artOrderSettings148();')
once('RuFilm Posters, Kino API Lampac, TMDB, Кинопоиск Unofficial, TVmaze, ПоискКино, Commons (где применимо).','Наши постеры всегда первые. Порядок остальных источников задаётся в настройках.')
p.write_text(s,encoding="utf-8")
