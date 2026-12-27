from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery102 anchor",a[:150],s.count(a))
    s=s.replace(a,b,1)

# A measured one-line title is centered. Wrapped titles keep start alignment.
# No changes to artwork lookup, player layout, provider selection or playback.
once("    private void fitDetailArtwork(ImageView poster,FrameLayout frame){",'''    private boolean galleryDetailFitsOneLine(TextView label){
        int width=label.getWidth()-label.getCompoundPaddingLeft()-label.getCompoundPaddingRight();
        CharSequence value=label.getText();
        if(width<=0||value==null||value.length()==0)return false;
        android.text.Layout layout=label.getLayout();
        return layout!=null&&layout.getLineCount()==1&&layout.getEllipsisCount(0)==0
            &&android.text.Layout.getDesiredWidth(value,label.getPaint())<=width;
    }
    private void galleryDetailAlignText(TextView label,boolean center){
        int gravity=(label.getGravity()&~Gravity.RELATIVE_HORIZONTAL_GRAVITY_MASK)
            |(center?Gravity.CENTER_HORIZONTAL:Gravity.START);
        if(label.getTextAlignment()!=View.TEXT_ALIGNMENT_GRAVITY)
            label.setTextAlignment(View.TEXT_ALIGNMENT_GRAVITY);
        if(label.getGravity()!=gravity)label.setGravity(gravity);
    }
    private android.graphics.drawable.GradientDrawable galleryDescriptionSurface(){
        int alpha=galleryStyle==3?0xcc:0x55;
        android.graphics.drawable.GradientDrawable d=shape((panel&0xffffff)|(alpha<<24),controlRadius());
        d.setStroke(Math.max(1,dp(1)),(galleryInk&0xffffff)|0x40<<24);
        return d;
    }
    private void fitDetailArtwork(ImageView poster,FrameLayout frame){''')
once('                TextView episodeInfo=styleLabel(episodeLabel,13,true,false);','''                TextView episodeInfo=styleLabel(episodeLabel,13,true,false);
                episodeInfo.setTag("gallery-detail-episode-line");''')
once('        detailHeading.setSingleLine(false);\n        LinearLayout.LayoutParams infoParams=','''        detailHeading.setSingleLine(false);
        detailHeading.setMaxLines(Integer.MAX_VALUE);
        detailHeading.setHorizontallyScrolling(false);
        detailHeading.setEllipsize(null);
        galleryDetailAlignText(detailHeading,false);
        final Runnable alignDetailHeading=()->{
            if(detailHeading.getWidth()<=0||detailHeading.getLayout()==null)return;
            boolean center=galleryDetailFitsOneLine(detailHeading);
            galleryDetailAlignText(detailHeading,center);
            View episode=info.findViewWithTag("gallery-detail-episode-line");
            if(episode instanceof TextView){
                TextView line=(TextView)episode;
                galleryDetailAlignText(line,center&&galleryDetailFitsOneLine(line));
            }
        };
        detailHeading.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->alignDetailHeading.run());
        info.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->alignDetailHeading.run());
        info.post(alignDetailHeading);
        LinearLayout.LayoutParams infoParams=''')
# Description title and body share the same left inset; outer box matches
# the poster width. Keep the existing scroll/focus and dynamic height rules.
once('        descriptionBlock.setPadding(dp(12),dp(8),dp(12),dp(8));\n        descriptionBlock.setBackground(shape((panel&0xffffff)|0x22000000,controlRadius()));','''        descriptionBlock.setBackground(galleryDescriptionSurface());
        descriptionBlock.setPadding(dp(12),dp(8),dp(12),dp(8));''')
once('            synopsis.setPadding(dp(5),dp(8),dp(8),dp(8));','            synopsis.setPadding(0,dp(2),dp(8),dp(4));')
once('        TextView synopsisHeading=styleLabel("Описание",15,false,true);','''        TextView synopsisHeading=styleLabel("Описание",15,false,true);
        synopsisHeading.setPadding(0,0,0,0);
        galleryDetailAlignText(synopsisHeading,false);''')
once('        if(galleryDetailPanel!=null)galleryDetailPanel.setBackground(shape((panel&0xffffff)|0x22000000,controlRadius()));','''        if(galleryDetailPanel!=null){
            galleryDetailPanel.setBackground(galleryDescriptionSurface());
            galleryDetailPanel.setPadding(dp(12),dp(8),dp(12),dp(8));
        }''')

# Reuse the actual winning image URL, not merely individual provider responses.
# All metadata lives alongside the existing artwork files and obeys the
# current cache size, eviction and explicit clear. No settings are changed.
once('''        final Bitmap bitmap;
        final int source;
        CoverResult(Bitmap bitmap,int source){this.bitmap=bitmap;this.source=source;}''','''        final Bitmap bitmap;
        final int source;
        final String link;
        CoverResult(Bitmap bitmap,int source){this(bitmap,source,"");}
        CoverResult(Bitmap bitmap,int source,String link){this.bitmap=bitmap;this.source=source;this.link=link;}''')
once('''                    Bitmap pixels=coverBitmap(link,tall,source,scene);
                    if(pixels!=null)return new CoverResult(pixels,source);''','''                    Bitmap pixels=coverBitmap(link,tall,source,scene);
                    if(pixels!=null)return new CoverResult(pixels,source,link);''')
once('''                    Bitmap pixels=coverBitmap(alternate,tall,source,scene);
                    if(pixels!=null)return new CoverResult(pixels,source);''','''                    Bitmap pixels=coverBitmap(alternate,tall,source,scene);
                    if(pixels!=null)return new CoverResult(pixels,source,alternate);''')
once('    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){','''    private String galleryResolvedKey(MazeQuery q,boolean tall){
        int providers=(tmdbEnabled()?1:0)|(kuEnabled()?2:0)|(mazeEnabled?4:0)|(pkEnabled()&&(tall||pkWide())?8:0)|(wikiEnabled()?16:0);
        return "resolved102|"+q.cacheId()+"|"+tall+"|"+providers;
    }
    private CoverResult galleryReadResolved(String key,MazeQuery q,boolean tall,int scene){
        try{
            java.io.File file=mazeFile(key);
            byte[] bytes=mazeRead(file,8192,7L*86400000,scene);
            if(bytes==null||!mazeCurrent(scene))return null;
            org.json.JSONObject row=new org.json.JSONObject(new String(bytes,"UTF-8"));
            int source=row.optInt("source",-1);
            long age=System.currentTimeMillis()-file.lastModified();
            if(source==COVER_NONE||source==COVER_ERROR){
                long ttl=source==COVER_NONE?6L*3600000:5L*60000;
                return age>=0&&age<ttl?new CoverResult(null,source):null;
            }
            String link=row.optString("link");
            Bitmap image=null;
            if(source==COVER_WIKI&&wikiEnabled()&&!q.domesticSeries()){
                // Read the already resolved Commons URL; avoid repeating the search.
                if(!wikiArtUrl(link))return null;
                String imageKey="commons|"+link;
                image=posterMemory.get(imageKey);
                if(image==null){
                    java.io.File imageFile=mazeFile(imageKey);
                    byte[] data=mazeRead(imageFile,8*1024*1024,30L*86400000,scene);
                    boolean cold=data==null;
                    if(cold)data=wikiGet(link,8*1024*1024,scene);
                    image=decodeCover(imageKey,data,tall,scene,cold,imageFile);
                }
            }else if((source==COVER_TMDB||source==COVER_KU||source==COVER_MAZE||source==COVER_PK)&&!link.isEmpty()){
                // coverBitmap uses the existing RAM/disk image cache. If its
                // bytes were evicted, download only the known image URL.
                image=coverBitmap(link,tall,source,scene);
            }else return null;
            if(!mazeCurrent(scene))return new CoverResult(null,COVER_NONE);
            if(image==null){file.delete();return null;}
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_ART102_REUSED source="+source+" tall="+tall);
            return new CoverResult(image,source,link);
        }catch(Exception unavailable){
            return mazeCurrent(scene)?new CoverResult(null,COVER_ERROR):null;
        }
    }
    private CoverResult gallerySaveResolved(String key,CoverResult result,int scene){
        if(mazeCurrent(scene)&&!Thread.currentThread().isInterrupted()&&
            (result.bitmap==null||!result.link.isEmpty()))try{
            org.json.JSONObject row=new org.json.JSONObject();
            row.put("source",result.source).put("link",result.link);
            mazeSave(mazeFile(key),row.toString().getBytes("UTF-8"));
        }catch(Exception ignored){}
        return result;
    }
    private CoverResult resolveCover(MazeQuery q,boolean tall,int scene){''')
once('''        }catch(Exception unavailable){failed=true;}
        int[] order={COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};''','''        }catch(Exception unavailable){failed=true;}
        String resolvedKey=galleryResolvedKey(q,tall);
        CoverResult previous=galleryReadResolved(resolvedKey,q,tall,scene);
        if(previous!=null)return previous;
        int[] order={COVER_TMDB,COVER_KU,COVER_MAZE,COVER_PK};''')
once('                    if(result.bitmap!=null&&mazeCurrent(scene))return result;','                    if(result.bitmap!=null&&mazeCurrent(scene))return gallerySaveResolved(resolvedKey,result,scene);')
once('''            if(online!=null)return new CoverResult(online,COVER_WIKI);
        }catch(Exception unavailable){failed=true;}
        return new CoverResult(null,failed?COVER_ERROR:COVER_NONE);
    }
    private void mazeCover(''','''            if(online!=null){
                byte[] saved=mazeRead(mazeFile("commons100|"+q.cacheId()+"|"+tall),8192,7L*86400000,scene);
                String link=saved==null?"":new String(saved,"UTF-8");
                return gallerySaveResolved(resolvedKey,new CoverResult(online,COVER_WIKI,wikiArtUrl(link)?link:""),scene);
            }
        }catch(Exception unavailable){failed=true;}
        return gallerySaveResolved(resolvedKey,new CoverResult(null,failed?COVER_ERROR:COVER_NONE),scene);
    }
    private void mazeCover(''')

p.write_text(s,encoding="utf-8")
