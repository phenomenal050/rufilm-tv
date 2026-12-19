"""Gallery.68: unobtrusive power controls, list artwork, cache and strict image fallback."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text()
def once(a,b):
 global s
 if s.count(a)!=1:raise ValueError(f'Gallery.68 anchor {s.count(a)}: {a[:140]}')
 s=s.replace(a,b,1)
def section(a,b,new):
 global s
 i=s.index(a);j=s.index(b,i+1);s=s[:i]+new+s[j:]
once('    private void buildShowcase(){',Path(__file__).with_name('gallery68.java.inc').read_text()+'\n    private void buildShowcase(){')
# All new layouts use the same genuine power icon. Classic keeps the original Button listener.
section('            if(menuActions[i]==exitButton){','            ImageView icon=new ImageView(this);','')
once('button*(menuActions.length-tabs.length-1)-w/15','button*(menuActions.length-tabs.length)')
once('            sidebarMenuButton(action,actionLabels[i],actionIcons[i]);','''            sidebarMenuButton(action,actionLabels[i],actionIcons[i]);
            if(action==exitButton){
                action.setText("");action.setGravity(Gravity.CENTER);action.setPadding(0,0,0,0);
                android.graphics.drawable.Drawable power=getDrawable(R.drawable.rf_nav_exit);
                if(power!=null){power=power.mutate();power.setBounds(0,0,dp(19),dp(19));}
                action.setCompoundDrawables(null,power,null,null);
                action.setCompoundDrawablePadding(0);action.setContentDescription("Выход");
                action.setPadding(0,dp(8),0,0);
            }''')
# Rounded clipping uses the outer outline, not the stroke's LayerDrawable.
once('        galleryOriginalHolder.setBackground(galleryRim(false,false,12));','''        galleryOriginalHolder.setBackground(galleryRim(false,false,12));
        galleryOriginalHolder.setOutlineProvider(new android.view.ViewOutlineProvider(){
            @Override public void getOutline(View v,android.graphics.Outline outline){
                outline.setRoundRect(0,0,v.getWidth(),v.getHeight(),dp(12));
            }
        });
        galleryOriginalHolder.setClipToOutline(true);
        galleryOriginalHolder.setClipChildren(true);galleryOriginalHolder.setClipToPadding(true);''')
# List preview uses separate landscape artwork without overlaying the text.
once('        sceneTitle=sceneKind=sceneMeta=sceneNumber=null;','        sceneTitle=sceneKind=sceneMeta=sceneNumber=null;galleryListPreview=null;')
once('        int ty=Math.max(0,journal?heroHeight-total-2*u:(heroHeight-total)/2);','        int ty=Math.max(0,journal?heroHeight-total-2*u:(heroHeight-total)/2);\n        if(journal)addListPreview(hero,tx,tw,ty,u);')
once('            int tx=duet?pad:pad+gap,ty=duet?hh-total-pad:premiere?(h-total)/2:(room-total)/2;','            int tx=duet?pad:pad+gap,ty=duet?hh-total-pad:premiere?(h-total)/2:(room-total)/2;\n            if(duet)addListPreview(hero,tx,textW,ty,u);')
once('            if(!galleryDynamic)return;\n            pendingPreview=()->{','            if(!galleryDynamic&&!journal)return;\n            if(journal&&galleryListPreview!=null)galleryListPreview.setImageDrawable(null);\n            pendingPreview=()->{')
once('                if(vertical)requestPreviewWide(title,url,meta);','                if(vertical||journal)requestPreviewWide(title,url,meta);')
once('        if(!galleryDynamic||source!=chosenPoster||nativeCatalogLayer==null||!nativeCatalogLayer.isShown())return;\n        Bitmap image=sceneWide(previewPath);','''        if(source!=chosenPoster||nativeCatalogLayer==null||!nativeCatalogLayer.isShown())return;
        Bitmap image=sceneWide(previewPath);
        Bitmap landscape=image!=null?image:sceneCover(previewPath);
        if(landscape!=null&&landscape.getWidth()<=landscape.getHeight())landscape=null;
        updateListPreview(landscape,source);
        if(!galleryDynamic)return;''')
# Record click focus, preserve it for both layout families.
once('        card.setOnClickListener(v->{\n            selectedNativeFilmPoster=imageUrl==null?"":imageUrl;','        card.setOnClickListener(v->{\n            rememberCatalogFocus(target);\n            selectedNativeFilmPoster=imageUrl==null?"":imageUrl;')
# Restoring a snapshot doesn't rebuild when the underlying page completes.
once('                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_START",url);','''                nativeCatalogGeneration++;restoredCatalogUrl="";
                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_START",url);''')
once('                    showNativeCatalogLoading();\n                } else if (isNativeFilmDetailUrl(url)) {','                    if(!restoreCatalogOnStart(view,url))showNativeCatalogLoading();\n                } else if (isNativeFilmDetailUrl(url)) {')
once('                        loadNativeFilmsFromPage(view);\n                    } else if (isNativeFilmDetailUrl(url)) {','''                        if(!java.util.Objects.equals(url,view.getUrl()))return;
                        if(url.equals(restoredCatalogUrl)){
                            restoredCatalogUrl="";prefetchCatalog(view,url,nativeCatalogGeneration);
                        }else loadNativeFilmsFromPage(view);
                    } else if (isNativeFilmDetailUrl(url)) {''')
once('    private void loadNativeFilmsFromPage(WebView view,int requestedGalleryPage) {\n        if (view == null || nativeCatalogLayer == null) return;\n        final int generation = ++nativeCatalogGeneration;','''    private void loadNativeFilmsFromPage(WebView view,int requestedGalleryPage) {
        loadNativeFilmsFromPage(view,requestedGalleryPage,false);
    }
    private void loadNativeFilmsFromPage(WebView view,int requestedGalleryPage,boolean prefetch) {
        if (view == null || nativeCatalogLayer == null) return;
        final int generation = prefetch?nativeCatalogGeneration:++nativeCatalogGeneration;''')
once('        final String requestedCatalogUrl = view.getUrl();\n        final String js =','''        final String requestedCatalogUrl = view.getUrl();
        if(prefetch&&!nativeCatalogLayer.isShown())return;
        CatalogSnapshot hit=catalogHit(requestedCatalogUrl,requestedStyle,requestedGalleryPage);
        if(hit!=null){
            if(!prefetch){
                boolean backwards=inlinePageLoading&&inlinePageBackward;
                inlinePageLoading=false;inlinePageBackward=false;
                hit.position=backwards&&listPageStyle(galleryStyle)?hit.items.length()-1:0;
                renderCatalogSnapshot(view,requestedCatalogUrl,requestedGalleryPage,hit,generation,true);
                prefetchCatalog(view,requestedCatalogUrl,generation);
            }
            return;
        }
        final String js =''')
once('                            loadNativeFilmsFromPage(view,requestedGalleryPage);','                            loadNativeFilmsFromPage(view,requestedGalleryPage,prefetch);')
once('                boolean goBack=inlinePageLoading&&inlinePageBackward;','''                if(prefetch){
                    if(items.length()>0&&!payload.optBoolean("loadError")&&actualPage==requestedGalleryPage){
                        for(int i=0;i<items.length();i++){
                            org.json.JSONObject item=items.optJSONObject(i);
                            if(item!=null)item.put("meta",formatGalleryMeta(item.optString("meta")));
                        }
                        catalogSnapshots.put(catalogKey(requestedCatalogUrl,requestedStyle,actualPage),new CatalogSnapshot(items,pages,0));
                    }
                    return;
                }
                boolean goBack=inlinePageLoading&&inlinePageBackward;''')
once('                galleryData=items;\n                galleryDataGeneration=generation;','''                visibleCatalogKey=catalogKey(requestedCatalogUrl,requestedStyle,actualPage);
                if(items.length()>0&&!payload.optBoolean("loadError"))
                    catalogSnapshots.put(visibleCatalogKey,new CatalogSnapshot(items,pages,0));
                galleryData=items;
                galleryDataGeneration=generation;''')
once('                if(!showingNewLayout())focusClassicPage();\n            } catch (Exception e) {','''                if(!showingNewLayout())focusClassicPage();
                prefetchCatalog(view,requestedCatalogUrl,generation);
            } catch (Exception e) {
                if(prefetch)return;''')
# User refresh bypasses snapshots; switching tabs may reuse the snapshot but explicit refresh will not.
once('refreshButton.setOnClickListener(v->{ if(web!=null){ web.reload(); web.requestFocus(); } });','refreshButton.setOnClickListener(v->{ if(web!=null){ catalogSnapshots.evictAll();forceCatalogRefresh=true;web.reload(); web.requestFocus(); } });')
once('galleryResumeFirstChannelCatalog();galleryCatalogPages.clear();navigate(menuIndex);','galleryResumeFirstChannelCatalog();navigate(menuIndex);')
once('if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}','if(focusActiveCatalogTab())return;if(web!=null&&web.canGoBack())web.goBack();else super.onBackPressed();}')
# Shared image cache, bounded downloads and RAM.
once('Math.min(20L*1024*1024,Runtime.getRuntime().maxMemory()/12L)','Math.min(48L*1024*1024,Runtime.getRuntime().maxMemory()/8L)')
section('    private int mazeWrites;\n    private void mazeSave','    private byte[] mazeRead','''    private void mazeSave(java.io.File file,byte[] bytes){
        synchronized(galleryCacheLock){
            try{
                java.io.File temp=java.io.File.createTempFile("art",".tmp",file.getParentFile());
                try{
                    try(java.io.FileOutputStream out=new java.io.FileOutputStream(temp)){out.write(bytes);}
                    if(!temp.renameTo(file))return;
                }finally{temp.delete();}
                trimArtCache(false);
            }catch(Exception ignored){}
        }
    }
''')
once('                try {\n                    connection = (java.net.HttpURLConnection) new URL(imageUrl).openConnection();','''                try {
                    java.io.File file=mazeFile("site68|"+imageUrl);
                    byte[] data=mazeRead(file,8*1024*1024,30L*86400000,-1);
                    if(data!=null)bitmap=decodeSiteArt(data);
                    if(bitmap==null){
                    connection = (java.net.HttpURLConnection) new URL(imageUrl).openConnection();''')
once('                        bitmap = BitmapFactory.decodeStream(in);\n                    }\n                } catch (Exception e) {\n                    android.util.Log.w("RuFilmTV", "Poster load failed: " + imageUrl, e);','''                        byte[] dataNew=mazeBytes(in,8*1024*1024,-1);
                        bitmap=decodeSiteArt(dataNew);
                        if(bitmap!=null)mazeSave(file,dataNew);
                    }
                    }
                } catch (Exception e) {
                    android.util.Log.w("RuFilmTV", "Poster load failed", e);''')
once('"Обновить списки рекламы","Диагностика"};','"Обновить списки рекламы","Диагностика","Производительность и кэш"};')
once('                case 5:showLocalDiagnostics();break;','                case 5:showLocalDiagnostics();break;\n                case 6:galleryCacheDialog();break;')
# Landscape prefers TMDB after local images. Strict shape/minimum sizes for remote artwork.
once('for(int source:new int[]{COVER_PACK,COVER_MAZE,COVER_TMDB,COVER_BD,COVER_KU,COVER_PK})','for(int source:(tall?new int[]{COVER_PACK,COVER_MAZE,COVER_TMDB,COVER_BD,COVER_KU,COVER_PK}:new int[]{COVER_PACK,COVER_TMDB,COVER_MAZE,COVER_BD,COVER_KU,COVER_PK}))')
once('        int max=5*1024*1024;\n        byte[] bytes=mazeRead(file,max,30L*86400000,scene);','        int max=(source==COVER_TMDB?12:8)*1024*1024;\n        byte[] bytes=mazeRead(file,max,30L*86400000,scene);')
once('        if(w<100||h<100||w>8192||h>8192||(tall?w>=h:w<=h))return null;','        if(!suitableArt(w,h,tall))return null;')
once('while(w/options.inSampleSize>(tall?768:1280)||h/options.inSampleSize>(tall?1152:800))options.inSampleSize*=2;','while((w/options.inSampleSize>(tall?1200:1920)||h/options.inSampleSize>(tall?1800:1080))&&w/(options.inSampleSize*2)>=(tall?600:1280)&&h/(options.inSampleSize*2)>=(tall?900:720))options.inSampleSize*=2;')
once('        if(!q.normalized.isEmpty()&&!q.kind.isEmpty()&&q.name.length()<=220){','        if(!q.normalized.isEmpty()&&!q.kind.isEmpty()&&q.name.length()<=220){')
once('                }catch(Exception unavailable){failed=true;}\n            }\n        }\n        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);','''                    if(source==COVER_TMDB){
                        String alternate=tmdbAlternative(info,q,tall,scene);
                        if(!alternate.isEmpty()){
                            Bitmap pixels=coverBitmap(alternate,tall,COVER_TMDB,scene);
                            if(pixels!=null)return new CoverResult(pixels,source);
                        }
                    }
                }catch(Exception unavailable){failed=true;}
            }
            if(wikiEnabled()&&mazeCurrent(scene))try{
                Bitmap online=wikiCover(q,tall,scene);
                if(online!=null)return new CoverResult(online,COVER_WIKI);
            }catch(Exception unavailable){failed=true;}
        }
        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);''')
once('(w342|w780|w1280|w500)','(w342|w780|w1280|w500|original)')
once('java.io.File file=mazeFile("tmdb65|"+q.cacheId());','java.io.File file=mazeFile("tmdb68|"+q.cacheId());')
once('        org.json.JSONObject match=null;\n        try{\n            String key=tmdbRead();','        org.json.JSONObject match=null;boolean matchMovie=false;\n        try{\n            String key=tmdbRead();')
once('                if(match!=null)break;\n            }\n            tmdbMessage="";','                if(match!=null){matchMovie=movie;break;}\n            }\n            tmdbMessage="";')
once('            String poster=match.optString("poster_path"),background=match.optString("backdrop_path");','            info.put("id",match.optInt("id")).put("type",matchMovie?"movie":"tv");\n            String poster=match.optString("poster_path"),background=match.optString("backdrop_path");')
once('COVER_TMDB=7,COVER_COUNT=8','COVER_TMDB=7,COVER_WIKI=8,COVER_COUNT=9')
once('    private boolean coversEnabled(){return packEnabled()||mazeEnabled||tmdbEnabled()||bdEnabled()||kuEnabled()||pkEnabled();}','''    private boolean wikiEnabled(){return prefs.getBoolean("gallery_wiki_search",true);}
    private boolean coversEnabled(){return packEnabled()||mazeEnabled||tmdbEnabled()||bdEnabled()||kuEnabled()||pkEnabled()||wikiEnabled();}''')
once('+(pkEnabled()?1:0);','+(pkEnabled()?1:0)+(wikiEnabled()?1:0);')
once('!kuEnabled()&&!bdEnabled()){','!kuEnabled()&&!bdEnabled()&&!wikiEnabled()){')
once('"ПоискКино · "+(pkEnabled()?"подключён":"подключить"),"Как подбираются обложки"};','"ПоискКино · "+(pkEnabled()?"подключён":"подключить"),"Поиск Commons · "+(wikiEnabled()?"вкл":"выкл"),"Как подбираются обложки"};')
once('            else if(i==7)poiskSettings();','''            else if(i==7)poiskSettings();
            else if(i==8){
                prefs.edit().putBoolean("gallery_wiki_search",!wikiEnabled()).apply();
                resetCoverTotals();saveGalleryOptions();
            }''')
once('Сначала проверяем RuFilm Posters для ТВ и TVmaze для передач и сериалов. Затем TMDB, KinoBD, Кинопоиск Unofficial и ПоискКино. Если ничего не подошло, остаётся обложка сайта.','Для широкого фона: RuFilm Posters, TMDB, TVmaze, KinoBD, Кинопоиск Unofficial и ПоискКино. Для вертикальных постеров TVmaze проверяется перед TMDB. Поиск Commons применяется только если подходящего изображения нет; используются точные совпадения и CC0 или public domain. При включении названия передаются Wikimedia Commons. Если ничего не подошло, остаётся обложка сайта.')
once('"\\nКП Unofficial — "+counts[COVER_KU]+"    ПоискКино — "+counts[COVER_PK]+','"\\nКП Unofficial — "+counts[COVER_KU]+"    ПоискКино — "+counts[COVER_PK]+"    Commons — "+counts[COVER_WIKI]+')
p.write_text(s)
