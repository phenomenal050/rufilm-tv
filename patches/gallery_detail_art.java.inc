    // Poster and landscape have different lifetimes. Never blow up a portrait into a full screen crop.
    private Bitmap detailWide;
    private boolean detailFound;
    private static final class DetailSize{
        final int width,height;
        DetailSize(int iw,int ih,int room,int viewport,int border){
            int available=Math.max(1,room-border);
            int limit=Math.max(1,Math.round(viewport*(iw<ih?.42f:.34f))-border);
            float scale=Math.min(available/(float)Math.max(1,iw),limit/(float)Math.max(1,ih));
            width=Math.max(1,Math.round(iw*scale))+border;
            height=Math.max(1,Math.round(ih*scale))+border;
        }
    }
    private void fitDetailArtwork(ImageView poster,FrameLayout frame){
        android.graphics.drawable.Drawable art=poster.getDrawable();
        if(art==null||!(frame.getParent() instanceof LinearLayout))return;
        LinearLayout panelView=(LinearLayout)frame.getParent();
        int available=panelView.getWidth()-panelView.getPaddingLeft()-panelView.getPaddingRight();
        int height=nativeFilmDetailLayer.getHeight();
        if(height<=0||available<=0||art.getIntrinsicWidth()<=0||art.getIntrinsicHeight()<=0)return;
        DetailSize size=new DetailSize(art.getIntrinsicWidth(),art.getIntrinsicHeight(),available,height,
            frame.getPaddingLeft()+frame.getPaddingRight());
        LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)frame.getLayoutParams();
        if(lp.width!=size.width||lp.height!=size.height){
            lp.width=size.width;lp.height=size.height;lp.gravity=Gravity.CENTER_HORIZONTAL;frame.setLayoutParams(lp);
        }
    }
    private void applyDetailArt(ScrollView scroll,ImageView poster,Bitmap image,boolean provider){
        if(scroll.getParent()!=nativeFilmDetailLayer||image==null||(!provider&&detailFound))return;
        if(provider)detailFound=true;
        boolean wide=image.getWidth()>image.getHeight();
        if(provider&&wide)detailWide=image;
        if(!(wide&&provider&&poster.getDrawable()!=null&&poster.getDrawable().getIntrinsicHeight()>poster.getDrawable().getIntrinsicWidth())){
            poster.setScaleType(ImageView.ScaleType.FIT_CENTER);
            poster.setImageBitmap(image);
            fitDetailArtwork(poster,(FrameLayout)poster.getParent());
        }
        detailBackdrop(scroll,detailWide!=null?detailWide:image);
    }
    private void requestDetailWide(ScrollView scroll,ImageView poster,String path,String title,String meta){
        if(!galleryDynamic||path.isEmpty()||!coversEnabled())return;
        String name=title,info=meta;
        if(galleryData!=null)for(int i=0;i<galleryData.length();i++){
            org.json.JSONObject item=galleryData.optJSONObject(i);
            if(item!=null&&path.equals(coverPath(item.optString("url")))){
                name=item.optString("title");info=item.optString("meta");break;
            }
        }
        MazeQuery q=new MazeQuery(name,path,info);
        int scene=mazeScene;
        mazePool.execute(()->{
            if(!mazeCurrent(scene))return;
            CoverResult result=resolveCover(q,false,scene);
            if(result.bitmap==null)return;
            runOnUiThread(()->{
                if(isDestroyed()||!mazeCurrent(scene)||galleryDetailScroll!=scroll||
                    !path.equals(poster.getTag())||!nativeFilmDetailLayer.isShown())return;
                detailWide=result.bitmap;
                detailBackdrop(scroll,detailWide);
            });
        });
    }
