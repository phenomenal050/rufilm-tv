from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
 global s
 assert s.count(a)==1,("Gallery158 logo anchor",a[:120],s.count(a))
 s=s.replace(a,b,1)

# Preserve the existing vector mark and TextView exactly; only group them for drawing.
once('        styleMenu.addView(mark,new LinearLayout.LayoutParams(markSize,markSize));','''        if(!top){
            logo158Menu=new LogoEffects158();
            logo158Menu.addView(mark,new LinearLayout.LayoutParams(markSize,markSize));
            styleMenu.addView(logo158Menu,new LinearLayout.LayoutParams(markSize,markSize));
        }''')
once('            styleMenu.addView(brand,new LinearLayout.LayoutParams(nameW,-1));','''            logo158Menu=new LogoEffects158();
            logo158Menu.addView(mark,new LinearLayout.LayoutParams(markSize,markSize));
            logo158Menu.addView(brand,new LinearLayout.LayoutParams(nameW,-1));
            styleMenu.addView(logo158Menu,new LinearLayout.LayoutParams(markSize+nameW,-1));''')
once('        side.addView(sidebarLogo,new LinearLayout.LayoutParams(-1,dp(56)));','''        logo158Classic=new LogoEffects158();
        logo158Classic.addView(sidebarLogo,new LinearLayout.LayoutParams(-1,-1));
        side.addView(logo158Classic,new LinearLayout.LayoutParams(-1,dp(56)));''')
once('"Оформление приложения","Смена цвета"};', '"Оформление приложения","Смена цвета","Анимация логотипа · "+logo158Names[logo158Mode()]};')
once('            else if(which==7)galleryColor151();','''            else if(which==7)galleryColor151();
            else if(which==8)showLogo158Options();''')
once('    private void showGalleryOptions(){','''    private static final String[] logo158Names={
        "Без анимации","Плавное появление","Серебристый блик","Пульсация значка",
        "Кинолента","Градиентная волна","Неоновое сияние","Перелив и частицы",
        "Кинохлопушка","Сканирующая линия","Световая орбита"
    };
    private LogoEffects158 logo158Menu,logo158Classic;
    private int logo158Mode(){
        return prefs==null?0:Math.max(0,Math.min(10,prefs.getInt("gallery_logo_effect158",0)));
    }
    private void showLogo158Options(){
        galleryDialog().setTitle("Анимация логотипа")
            .setSingleChoiceItems(logo158Names,logo158Mode(),(d,which)->{
                prefs.edit().putInt("gallery_logo_effect158",which).apply();
                if(logo158Menu!=null)logo158Menu.restart158();
                if(logo158Classic!=null)logo158Classic.restart158();
                d.dismiss();
            }).setNegativeButton("Закрыть",null).show();
    }
    // Native vector/TextView rendering remains sharp, including at 4K.
    // No bitmap, GIF, layout resize, player interaction or permanent frame loop.
    private final class LogoEffects158 extends LinearLayout {
        private final android.graphics.Paint effect=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.PorterDuffXfermode maskMode=
            new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.SRC_ATOP);
        private long start=android.os.SystemClock.uptimeMillis();
        private int runningMode=0;
        private float progress=0f;
        LogoEffects158(){
            super(MainActivity.this);
            setOrientation(LinearLayout.HORIZONTAL);
            setGravity(Gravity.CENTER_VERTICAL);
            setBaselineAligned(false);
            setFocusable(false);
        }
        void restart158(){start=android.os.SystemClock.uptimeMillis();invalidate();}
        @Override protected void onAttachedToWindow(){super.onAttachedToWindow();restart158();}
        @Override protected void onVisibilityChanged(View changed,int visibility){
            super.onVisibilityChanged(changed,visibility);
            if(visibility==View.VISIBLE)invalidate();
        }
        @Override protected void onWindowVisibilityChanged(int visibility){
            super.onWindowVisibilityChanged(visibility);
            if(visibility==View.VISIBLE)invalidate();
        }
        @Override public void onWindowFocusChanged(boolean focused){
            super.onWindowFocusChanged(focused);
            if(focused)restart158();
        }
        private float wave(float t){return (float)Math.sin(Math.PI*t);}
        private int glow(int color,float alpha){
            return (color&0xffffff)|(Math.max(0,Math.min(255,Math.round(alpha*255f)))<<24);
        }
        @Override protected boolean drawChild(android.graphics.Canvas c,View child,long time){
            if(runningMode!=3||child!=getChildAt(0))return super.drawChild(c,child,time);
            int save=c.save();
            float x=(child.getLeft()+child.getRight())*.5f,y=(child.getTop()+child.getBottom())*.5f;
            float scale=1f+.075f*wave(progress);
            c.scale(scale,scale,x,y);
            boolean result=super.drawChild(c,child,time);c.restoreToCount(save);return result;
        }
        @Override protected void dispatchDraw(android.graphics.Canvas c){
            final int mode=logo158Mode();
            final float w=getWidth(),h=getHeight();
            if(mode==0||w<2||h<2||!isShown()||getWindowVisibility()!=View.VISIBLE||!hasWindowFocus()){
                runningMode=0;super.dispatchDraw(c);return;
            }
            final long duration=mode==7?2000L:1600L,period=6500L;
            final long elapsed=Math.max(0,android.os.SystemClock.uptimeMillis()-start)%period;
            if(elapsed>=duration){
                runningMode=0;super.dispatchDraw(c);
                postInvalidateDelayed(Math.max(16L,period-elapsed));return;
            }
            final float t=elapsed/(float)duration,env=wave(t);
            progress=t;runningMode=mode;
            if(mode==1){
                int layer=c.saveLayerAlpha(0,0,w,h,Math.round(255f*(1f-.55f*env)));
                super.dispatchDraw(c);c.restoreToCount(layer);
            }else if(mode==3){
                super.dispatchDraw(c);
            }else{
                // Composite moving light only onto the original glyph and mark pixels.
                int layer=c.saveLayer(0,0,w,h,null);
                super.dispatchDraw(c);
                final float sweep=w*(1.35f*t-.17f);
                float span=Math.max(h*.22f,w*.16f);
                int light=mode==2?0xffffffff:mode==5?0xffa6b2ff:0xff62c6ff;
                effect.setXfermode(maskMode);
                effect.setStyle(android.graphics.Paint.Style.FILL);
                effect.setAlpha(255);
                if(mode==9){
                    float y=h*(.2f+.6f*t);
                    effect.setShader(new android.graphics.LinearGradient(0,y-h*.1f,0,y+h*.1f,
                        new int[]{0,glow(0xffb7eaff,.85f*env),0},null,android.graphics.Shader.TileMode.CLAMP));
                }else if(mode==6){
                    effect.setShader(null);effect.setColor(glow(0xff77d9ff,.65f*env));
                }else{
                    effect.setShader(new android.graphics.LinearGradient(sweep-span,0,sweep+span,h*.18f,
                        new int[]{0,glow(light,.85f*env),glow(0xffffffff,.95f*env),0},
                        new float[]{0,.35f,.55f,1},android.graphics.Shader.TileMode.CLAMP));
                }
                c.drawRect(0,0,w,h,effect);
                effect.setShader(null);effect.setXfermode(null);
                c.restoreToCount(layer);
                // Accents stay within the original logo allocation, on transparent background.
                final float mark=Math.min(h*.52f,w*.24f),cx=Math.min(w*.16f,mark*.5f),cy=h*.5f;
                if(mode==7){
                    for(int i=0;i<15;i++){
                        float life=(t*1.3f+i*.137f)%1f;
                        float angle=(float)(i*2.39996323);
                        float x=cx+(float)Math.cos(angle)*mark*(.15f+.8f*life);
                        float y=cy+(float)Math.sin(angle)*mark*(.25f+.6f*life);
                        if(x<1||x>w-1||y<1||y>h-1)continue;
                        float a=env*(1f-life)*(.35f+.65f*(i%4)/3f);
                        float radius=Math.max(1f,mark*(.025f+.019f*(i%3)));
                        effect.setColor(glow(0xff168bff,a*.28f));
                        c.drawCircle(x,y,radius*2.2f,effect);
                        effect.setColor(glow(i%3==0?0xffe9f9ff:0xff68cfff,a));
                        c.drawCircle(x,y,radius,effect);
                    }
                }else if(mode==4){
                    float y=h*.82f,unit=Math.max(2f,h*.055f);
                    effect.setColor(glow(0xffb3e1ff,.50f*env));
                    for(int i=0;i<12;i++){
                        float x=w*(i+.25f+t)/12f;
                        if(x+unit<w)c.drawRoundRect(x,y,x+unit*1.5f,y+unit*.55f,unit*.1f,unit*.1f,effect);
                    }
                }else if(mode==5){
                    effect.setColor(glow(0xff9d83ff,.55f*env));
                    float x=w*t;
                    c.drawRoundRect(Math.max(0,x-w*.11f),h*.78f,Math.min(w,x+w*.11f),h*.80f,h*.01f,h*.01f,effect);
                }else if(mode==8){
                    effect.setColor(glow(0xffd4f1ff,.70f*env));
                    effect.setStrokeWidth(Math.max(1f,h*.024f));effect.setStrokeCap(android.graphics.Paint.Cap.ROUND);
                    float x0=cx-mark*.33f,y0=cy-mark*.61f;
                    c.drawLine(x0,y0,x0+mark*.63f,y0-mark*.24f*(1f-t),effect);
                    for(int i=0;i<3;i++){
                        float x=x0+mark*(.10f+i*.19f);
                        c.drawLine(x,y0-mark*.06f,x+mark*.06f,y0-mark*.17f,effect);
                    }
                }else if(mode==10){
                    effect.setStyle(android.graphics.Paint.Style.STROKE);
                    effect.setStrokeWidth(Math.max(1f,h*.018f));effect.setColor(glow(0xff85d3ff,.62f*env));
                    float r=mark*.49f;
                    c.drawArc(Math.max(0,cx-r),cy-r,cx+r,cy+r,t*360f,115f,false,effect);
                    effect.setStyle(android.graphics.Paint.Style.FILL);
                }
            }
            runningMode=0;
            postInvalidateDelayed(33L);
        }
    }
    private void showGalleryOptions(){''')
p.write_text(s,encoding="utf-8")
