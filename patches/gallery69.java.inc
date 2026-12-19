    // Native detail controls must remain opaque over any visible backing WebView.
    // Copy the already composed window backdrop at its *window coordinates*, not
    // a new crop from the poster. This also keeps the menu/detail seam invisible.
    private android.graphics.drawable.Drawable detailWebShield;
    private long detailShieldAnimationEnd;
    private void syncDetailWebShield(){
        if(nativeFilmDetailLayer==null)return;
        boolean needed=web!=null&&web.getVisibility()==View.VISIBLE&&nativeFilmDetailLayer.getVisibility()==View.VISIBLE;
        if(!needed){
            if(detailWebShield!=null&&nativeFilmDetailLayer.getBackground()==detailWebShield){
                nativeFilmDetailLayer.setBackground(null);
                android.util.Log.i("RuFilmTV-DIAG","GALLERY_DETAIL_WEB_SHIELD active=false");
            }
            return;
        }
        if(detailWebShield==null){
            detailWebShield=new android.graphics.drawable.Drawable(){
                final int[] shellLocation=new int[2],detailLocation=new int[2];
                @Override public void draw(android.graphics.Canvas canvas){
                    int saved=canvas.save();
                    canvas.clipRect(getBounds());
                    canvas.drawColor(bg|0xff000000);
                    android.graphics.drawable.Drawable backdrop=galleryShell==null?null:galleryShell.getBackground();
                    if(backdrop!=null&&galleryShell.getWidth()>0&&galleryShell.getHeight()>0){
                        galleryShell.getLocationInWindow(shellLocation);
                        nativeFilmDetailLayer.getLocationInWindow(detailLocation);
                        canvas.translate(shellLocation[0]-detailLocation[0],shellLocation[1]-detailLocation[1]);
                        backdrop.draw(canvas);
                    }
                    canvas.restoreToCount(saved);
                    if(android.os.SystemClock.uptimeMillis()<detailShieldAnimationEnd)
                        nativeFilmDetailLayer.postInvalidateOnAnimation();
                }
                @Override public int getOpacity(){return android.graphics.PixelFormat.OPAQUE;}
                @Override public void setAlpha(int alpha){}
                @Override public void setColorFilter(android.graphics.ColorFilter filter){}
            };
        }
        if(nativeFilmDetailLayer.getBackground()!=detailWebShield){
            nativeFilmDetailLayer.setBackground(detailWebShield);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY_DETAIL_WEB_SHIELD active=true");
        }
        nativeFilmDetailLayer.invalidate();
    }
    // Values are reference pixels for an 820 x 435 catalogue, not fixed physical pixels.
    // Each theme has its own title scale and available card-width constraint.
    private static final float[] CARD_TITLE_BASE={11.5f,11f,9f,12f,11f,11.5f,9f,12f,10.5f,9f};
    private static final float[] HERO_TITLE_BASE={27f,23f,25f,22f,20f,29f,18f,23f,18f,25f};
    private static int themeCardTitlePixels(int style,float scale,int availableWidth,int availableHeight,boolean vertical){
        int index=Math.max(0,Math.min(CARD_TITLE_BASE.length-1,style));
        // On dense poster grids allow roughly eleven glyphs per line, with
        // one-line captions; on horizontal cards keep two lines within the art.
        int widthCap=Math.max(1,availableWidth/(vertical?8:10));
        int heightCap=Math.max(1,Math.round(availableHeight*(vertical?.55f:.20f)));
        return Math.max(1,Math.min(Math.round(CARD_TITLE_BASE[index]*scale),Math.min(widthCap,heightCap)));
    }
    private static int themeHeroTitlePixels(int style,float scale,int room){
        int index=Math.max(0,Math.min(HERO_TITLE_BASE.length-1,style));
        return Math.max(1,Math.min(Math.round(HERO_TITLE_BASE[index]*scale),Math.max(1,room/5)));
    }
