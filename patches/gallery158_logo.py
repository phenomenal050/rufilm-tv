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
        "Без анимации","RGB-перелив","Кинобобина","Кляксы краски",
        "Снег","Новогодняя шапка","Попкорн","Перелив и частицы",
        "Неоновая радуга","Цветной сканер","Конфетти"
    };
    private LogoEffects158 logo158Menu,logo158Classic;
    private int logo158Mode(){
        return prefs==null?0:Math.max(0,Math.min(10,prefs.getInt("gallery_logo_effect159",0)));
    }
    private void showLogo158Options(){
        galleryDialog().setTitle("Анимация логотипа")
            .setSingleChoiceItems(logo158Names,logo158Mode(),(d,which)->{
                prefs.edit().putInt("gallery_logo_effect159",which).apply();
                if(logo158Menu!=null)logo158Menu.restart158();
                if(logo158Classic!=null)logo158Classic.restart158();
                d.dismiss();
            }).setNegativeButton("Закрыть",null).show();
    }
    private final class LogoEffects158 extends LinearLayout {
        private final android.graphics.Paint fx=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        private final android.graphics.Path path159=new android.graphics.Path();
        private final android.graphics.PorterDuffXfermode mask159=
            new android.graphics.PorterDuffXfermode(android.graphics.PorterDuff.Mode.SRC_ATOP);
        private final int[] palette={0xffff427e,0xffffa63d,0xffffe366,0xff64e8a1,0xff49d8ff,0xffaa7bff};
        private final int[] spectrum={0xffff477e,0xffffbf50,0xff65ed96,0xff45d9ff,0xffb87bff,0xffff477e};
        private long start=android.os.SystemClock.uptimeMillis();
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
        private float clamp159(float x){return Math.max(0f,Math.min(1f,x));}
        private float smooth159(float x){x=clamp159(x);return x*x*(3f-2f*x);}
        private float wave159(float t){return (float)Math.sin(Math.PI*t);}
        private float cycle159(float x){return x-(float)Math.floor(x);}
        private float rand159(int n){return ((n*73+31)%101)/100f;}
        private int alpha159(int color,float a){return (color&0xffffff)|(Math.round(255f*clamp159(a))<<24);}
        private void fill159(int color,float a){
            fx.setShader(null);fx.setXfermode(null);fx.setStyle(android.graphics.Paint.Style.FILL);
            fx.setColor(alpha159(color,a));
        }
        private void line159(android.graphics.Canvas c,float x,float y,float xx,float yy,float stroke,int color,float a){
            fill159(color,a);fx.setStrokeWidth(stroke);fx.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            c.drawLine(x,y,xx,yy,fx);
        }
        private void circle159(android.graphics.Canvas c,float x,float y,float r,int color,float a){
            fill159(color,a);c.drawCircle(x,y,Math.max(.5f,r),fx);
        }
        private void rainbow159(android.graphics.Canvas c,float w,float h,float t,float opacity){
            final int layer=c.saveLayer(0,0,w,h,null);
            super.dispatchDraw(c);
            int[] colors=new int[spectrum.length];
            for(int i=0;i<colors.length;i++)colors[i]=alpha159(spectrum[i],opacity);
            fx.setStyle(android.graphics.Paint.Style.FILL);
            fx.setAlpha(255);fx.setXfermode(mask159);
            float shift=w*t;
            fx.setShader(new android.graphics.LinearGradient(-shift,0,w-shift,h*.20f,colors,null,android.graphics.Shader.TileMode.REPEAT));
            c.drawRect(0,0,w,h,fx);
            fx.setShader(null);fx.setXfermode(null);
            c.restoreToCount(layer);
        }
        private void film159(android.graphics.Canvas c,float w,float h,float t){
            // Logo contracts into a rotating reel; film unfurls, then original mark and text return.
            float morph=smooth159(t/.24f)*smooth159((1f-t)/.25f);
            if(morph<.006f){super.dispatchDraw(c);return;}
            float r=Math.min(h*.32f,w*.16f);
            float cx=w*.5f,cy=h*.5f;
            int base=c.saveLayerAlpha(0,0,w,h,Math.round(255f*(1f-morph)));
            c.scale(1f-.68f*morph,1f-.68f*morph,cx,cy);
            super.dispatchDraw(c);c.restoreToCount(base);
            float a=morph;
            if(a<.015f)return;
            // Curving strip of film and gold perforations, kept inside the logo bounds.
            float tail=Math.min(w*.39f,r*3.4f)*a;
            int strip=c.save();
            c.translate(cx,cy);c.rotate(-8f+12f*wave159(t));
            float fw=r*.68f;
            fill159(0xff39283d,a);
            c.drawRoundRect(0,-fw/2,tail,fw/2,fw*.14f,fw*.14f,fx);
            for(int i=0;i<6;i++){
                float x=tail*(i+.5f)/6f,slot=tail/6f*.82f;
                fill159(i%2==0?0xffd6a75a:0xffb16e48,a);
                c.drawRoundRect(x-slot*.5f,-fw*.27f,x+slot*.5f,fw*.27f,fw*.05f,fw*.05f,fx);
                fill159(0xffffe9af,a);
                c.drawRoundRect(x-slot*.24f,-fw*.47f,x+slot*.24f,-fw*.36f,1,1,fx);
                c.drawRoundRect(x-slot*.24f,fw*.36f,x+slot*.24f,fw*.47f,1,1,fx);
            }
            c.restoreToCount(strip);
            int rotor=c.save();
            c.translate(cx,cy);c.rotate(t*540f);
            circle159(c,0,0,r,0xff342636,a);
            circle159(c,0,0,r*.92f,0xfff0b46b,a);
            circle159(c,0,0,r*.79f,0xffb9794a,a);
            for(int i=0;i<5;i++){
                double angle=i*Math.PI*2/5;
                float x=(float)Math.cos(angle)*r*.51f,y=(float)Math.sin(angle)*r*.51f;
                circle159(c,x,y,r*.23f,0xff493348,a);
                circle159(c,x-r*.035f,y-r*.035f,r*.15f,0xff75536b,a);
            }
            circle159(c,0,0,r*.19f,0xffffe3a4,a);
            c.restoreToCount(rotor);
        }
        private void paint159(android.graphics.Canvas c,float w,float h,float t){
            super.dispatchDraw(c);
            for(int i=0;i<5;i++){
                float age=(t-i*.075f)/.58f;
                if(age<=0||age>=1)continue;
                float appear=smooth159(age/.16f),fade=1f-smooth159((age-.62f)/.38f);
                float a=appear*fade*.94f;
                float x=w*(.12f+i*.19f),y=h*(.36f+.27f*rand159(i+8));
                float r=Math.min(h*.23f,w*.14f)*(.4f+.6f*appear);
                int col=palette[i%palette.length];
                circle159(c,x,y,r,col,a);
                for(int k=0;k<7;k++){
                    double ang=k*2.399963+i;
                    float rr=r*(.65f+.33f*rand159(k+i*7));
                    circle159(c,x+(float)Math.cos(ang)*rr,y+(float)Math.sin(ang)*rr,r*(.28f+.23f*rand159(k+12)),col,a);
                }
                for(int k=0;k<3;k++){
                    float xx=x+r*(k-1)*.44f,yy=y+r*.65f;
                    fill159(col,a);
                    c.drawRoundRect(xx-r*.09f,yy,xx+r*.09f,Math.min(h-1,yy+r*(.3f+age)),r*.09f,r*.09f,fx);
                }
                circle159(c,x-r*.28f,y-r*.32f,r*.10f,0xffffffff,a*.63f);
            }
        }
        private void snow159(android.graphics.Canvas c,float w,float h,float t){
            super.dispatchDraw(c);
            for(int i=0;i<18;i++){
                float life=cycle159(t*1.25f+rand159(i+2)),x=w*(.035f+.93f*rand159(i*3+9));
                x+=(float)Math.sin(life*6.28f+i)*h*.065f;
                float y=h*(.04f+.90f*life);
                float r=h*(.014f+.013f*rand159(i+17)),a=.9f*smooth159(life/.12f)*smooth159((1f-life)/.12f);
                circle159(c,x,y,r*1.8f,0xffa0dfff,a*.17f);
                if(i%4==0){
                    for(int k=0;k<3;k++){
                        double ang=k*Math.PI/3;
                        float dx=(float)Math.cos(ang)*r*2,dy=(float)Math.sin(ang)*r*2;
                        line159(c,x-dx,y-dy,x+dx,y+dy,Math.max(1,h*.009f),0xfff2fbff,a);
                    }
                }else circle159(c,x,y,r,0xfff9fcff,a);
            }
        }
        private void hat159(android.graphics.Canvas c,float w,float h,float t){
            super.dispatchDraw(c);
            View mark=getChildCount()>0?getChildAt(0):null;
            if(mark==null)return;
            // Use the actual original icon's measured bounds, not a replacement icon.
            float mw=mark.getWidth(),mh=mark.getHeight();
            float size=Math.min(mw,mh);
            if(getChildCount()==1&&mw>mh*1.7f)size=mh*.60f;
            float x=mark.getLeft()+size*.43f,y=Math.max(h*.16f,mark.getTop()+size*.12f);
            if(getChildCount()==1&&mw>mh*1.7f)y=h*.24f;
            float r=size*.46f;
            int save=c.save();
            c.rotate(-13f+3f*wave159(t),x,y);
            path159.reset();path159.moveTo(x-r,y);
            path159.cubicTo(x-r*.70f,y-r*.77f,x-r*.15f,y-r*1.13f,x+r*.34f,y-r*.94f);
            path159.quadTo(x+r*1.18f,y-r*.78f,x+r*.84f,y-r*.14f);
            path159.quadTo(x+r*.51f,y-r*.57f,x+r*.40f,y-r*.32f);
            path159.lineTo(x+r*.48f,y);path159.close();
            fx.setXfermode(null);fx.setStyle(android.graphics.Paint.Style.FILL);fx.setAlpha(255);
            fx.setShader(new android.graphics.LinearGradient(x-r,y-r,x+r,y,new int[]{0xffff746b,0xffe52142,0xff9a1634},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawPath(path159,fx);fx.setShader(null);
            fill159(0xffe7edf6,1f);
            c.drawRoundRect(x-r*1.04f,y-r*.12f,x+r*.54f,y+r*.22f,r*.18f,r*.18f,fx);
            fill159(0xffffffff,1f);
            c.drawRoundRect(x-r,y-r*.12f,x+r*.49f,y+r*.10f,r*.12f,r*.12f,fx);
            circle159(c,x+r*.85f,y-r*.12f,r*.25f,0xffeaf2fc,1);
            circle159(c,x+r*.82f,y-r*.17f,r*.17f,0xffffffff,1);
            c.restoreToCount(save);
        }
        private void corn159(android.graphics.Canvas c,float w,float h,float t){
            super.dispatchDraw(c);
            for(int i=0;i<12;i++){
                float life=cycle159(t*1.18f+rand159(i+34));
                float x=w*(.06f+.88f*rand159(i*4+7))+(float)Math.sin(life*8+i)*h*.055f;
                float y=h*(-.10f+life*1.04f);
                if(life>.81f)y-=h*.11f*(float)Math.sin((life-.81f)/.19f*Math.PI);
                float r=h*(.035f+.025f*rand159(i+18));
                float a=smooth159(life/.10f)*smooth159((1f-life)/.13f);
                int save=c.save();c.translate(x,y);c.rotate(i*43+life*210);
                circle159(c,0,0,r*.89f,0xffd79235,a);
                circle159(c,-r*.47f,-r*.24f,r*.72f,0xffffdc83,a);
                circle159(c,r*.28f,-r*.52f,r*.76f,0xfffff0c5,a);
                circle159(c,r*.53f,r*.19f,r*.72f,0xffffe29c,a);
                circle159(c,-r*.22f,r*.42f,r*.65f,0xffffefbe,a);
                circle159(c,-r*.13f,-r*.19f,r*.53f,0xfffff7df,a);
                c.restoreToCount(save);
            }
        }
        private void particles159(android.graphics.Canvas c,float w,float h,float t,boolean confetti){
            float e=wave159(t);
            rainbow159(c,w,h,t,confetti?.46f*e:.84f*e);
            for(int i=0;i<18;i++){
                float life=cycle159(t*1.25f+i*.073f);
                float a=e*smooth159(life/.12f)*(1f-life);
                float center=confetti?w*(.15f+.70f*rand159(i+4)):w*.11f;
                double angle=i*2.39996323;
                float x=center+(float)Math.cos(angle)*h*(.12f+life*.56f);
                float y=h*.50f+(float)Math.sin(angle)*h*(.12f+life*.44f);
                int col=palette[i%palette.length];
                float r=h*(.017f+.012f*rand159(i+19));
                if(confetti){
                    int save=c.save();c.translate(x,y);c.rotate(i*37+life*180);
                    fill159(col,a);c.drawRoundRect(-r,-r*1.75f,r,r*1.75f,r*.4f,r*.4f,fx);c.restoreToCount(save);
                }else{
                    circle159(c,x,y,r*2.3f,col,a*.24f);
                    circle159(c,x,y,r,col,a);
                    circle159(c,x,y,r*.36f,0xffffffff,a*.9f);
                }
            }
        }
        private void neon159(android.graphics.Canvas c,float w,float h,float t){
            float e=wave159(t);
            // A real colored halo drawn from the original logo, then sharp glyphs on top.
            int layer=c.saveLayer(0,0,w,h,null);
            super.dispatchDraw(c);
            fx.setStyle(android.graphics.Paint.Style.FILL);fx.setAlpha(255);fx.setXfermode(mask159);
            fx.setShader(new android.graphics.LinearGradient(-w*t,0,w*(1-t),0,spectrum,null,android.graphics.Shader.TileMode.REPEAT));
            c.drawRect(0,0,w,h,fx);fx.setShader(null);fx.setXfermode(null);
            c.restoreToCount(layer);
            if(e>.02f){
                float y=h*.77f,span=w*.17f,x=w*t;
                fill159(palette[(int)(t*5.99f)],e*.75f);
                c.drawRoundRect(Math.max(0,x-span),y,Math.min(w,x+span),y+h*.027f,h*.02f,h*.02f,fx);
            }
        }
        private void scan159(android.graphics.Canvas c,float w,float h,float t){
            float x=w*(1.22f*t-.11f),e=wave159(t),span=Math.max(h*.22f,w*.14f);
            int layer=c.saveLayer(0,0,w,h,null);super.dispatchDraw(c);
            fx.setStyle(android.graphics.Paint.Style.FILL);fx.setAlpha(255);fx.setXfermode(mask159);
            fx.setShader(new android.graphics.LinearGradient(x-span,0,x+span,0,
                new int[]{0,0xffb46bff,0xff32e1ff,0xffffef7a,0xfffa518e,0},null,android.graphics.Shader.TileMode.CLAMP));
            c.drawRect(0,0,w,h,fx);fx.setShader(null);fx.setXfermode(null);c.restoreToCount(layer);
            if(x>0&&x<w){
                float top=h*.24f,bottom=h*.76f;
                line159(c,x,top,x,bottom,Math.max(2f,h*.058f),0xff29e9ff,e*.27f);
                line159(c,x,top,x,bottom,Math.max(1.5f,h*.023f),0xffffed9b,e);
            }
        }
        @Override protected void dispatchDraw(android.graphics.Canvas c){
            final int mode=logo158Mode();
            final float w=getWidth(),h=getHeight();
            if(mode==0||w<2||h<2||!isShown()||getWindowVisibility()!=View.VISIBLE||!hasWindowFocus()){
                super.dispatchDraw(c);return;
            }
            final boolean seasonal=mode==4||mode==5||mode==6;
            final long duration=mode==2?3300L:mode==3?3100L:seasonal?5500L:2600L;
            final long period=seasonal?duration:duration+1800L;
            final long elapsed=Math.max(0,android.os.SystemClock.uptimeMillis()-start)%period;
            if(elapsed>=duration){
                super.dispatchDraw(c);postInvalidateDelayed(Math.max(16L,period-elapsed));return;
            }
            final float t=elapsed/(float)duration;
            switch(mode){
                case 1:rainbow159(c,w,h,t,.97f);break;
                case 2:film159(c,w,h,t);break;
                case 3:paint159(c,w,h,t);break;
                case 4:snow159(c,w,h,t);break;
                case 5:hat159(c,w,h,t);break;
                case 6:corn159(c,w,h,t);break;
                case 7:particles159(c,w,h,t,false);break;
                case 8:neon159(c,w,h,t);break;
                case 9:scan159(c,w,h,t);break;
                case 10:particles159(c,w,h,t,true);break;
                default:super.dispatchDraw(c);
            }
            postInvalidateDelayed(mode==5?80L:40L);
        }
    }
    private void showGalleryOptions(){''')
p.write_text(s,encoding="utf-8")
