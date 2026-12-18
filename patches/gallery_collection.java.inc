    // Each new layout has its own measured shelf and preview bounds. All coordinates are in window pixels.
    private static final class CollectionPlan {
        final int columns,rows,cw,ch,x,y,sw,sh;
        CollectionPlan(int style,int w,int h,int u,int gap){
            int pad=2*u;
            columns=style==5?5:style==6?7:style==7?1:style==8?4:3;
            rows=style==6?2:style==7?4:style==8?3:1;
            boolean wall=style==6||style==8;
            int room=style==7?w*39/100:style==9?w*58/100:w-pad*2;
            int available=wall?h-9*u:style==7?h-7*u:style==9?h-12*u:h/3;
            float ratio=style==6||style==9?1.66f:9f/16f; // 2:3 artwork plus a caption
            int cellWidth=room/columns-2*gap;
            int cellHeight=available/rows-2*gap;
            if(style==7){
                cw=cellWidth;ch=cellHeight;
            }else{
                cw=Math.max(1,Math.min(cellWidth,(int)(cellHeight/ratio)));
                ch=Math.max(1,Math.round(cw*ratio));
            }
            sw=columns*(cw+2*gap);sh=rows*(ch+2*gap);
            x=style==7?pad:style==9?w-pad-sw:(w-sw)/2;
            y=style==5?h-sh-u:style==9?(h-sh)/2+u:style==7?5*u:7*u+(h-9*u-sh)/2;
        }
    }
    private int galleryPaper(int style){
        switch(style){
            case 3:return 0xffeeede8;
            case 5:return 0xff081621;
            case 6:return 0xff101c1c;
            case 7:return 0xff20141b;
            case 8:return 0xff211c18;
            case 9:return 0xff19152a;
            default:return 0xff0a0d12;
        }
    }
    private int galleryTint(int style){
        switch(style){
            case 1:return 0xffffbe54;
            case 2:return 0xffd8f88c;
            case 3:return 0xffa23a1f;
            case 5:return 0xff77d7ff;
            case 6:return 0xff9ee4be;
            case 7:return 0xffff9eaa;
            case 8:return 0xffffca87;
            case 9:return 0xffcfafff;
            default:return 0xff89edd9;
        }
    }
    private void buildCollection(int w,int h,int u,int gap,float type){
        int style=galleryStyle,pad=2*u,paper=galleryPaper(style);
        CollectionPlan plan=new CollectionPlan(style,w,h,u,gap);
        boolean wall=style==6||style==8,duet=style==7,premiere=style==9;
        showcase.setBackgroundColor(paper);
        String section=galleryHome?"Последние добавления":pageTitle.getText().toString();
        int numberW=10*u;
        if(wall){
            // A small live heading leaves room for all complete rows on a TV.
            int ruleX=w/5;
            sceneKind=sceneText("",Math.min(3*u,Math.round(15*type)),sceneColor(),true,1);
            sceneTitle=sceneText("",Math.min(4*u,Math.round(23*type)),Color.WHITE,true,1);
            sceneTitle.setTypeface(Typeface.create(style==8?"serif":"sans-serif-medium",Typeface.BOLD));
            sceneMeta=sceneText("",1,0,false,1);
            showcase.addView(sceneKind,sceneBox(pad,0,ruleX-pad-u,7*u));
            View rule=new View(this);rule.setBackgroundColor(sceneColor());
            showcase.addView(rule,sceneBox(ruleX,2*u,Math.max(2,u/5),3*u));
            showcase.addView(sceneTitle,sceneBox(ruleX+2*u,0,w-ruleX-5*u-numberW,7*u));
        }else{
            int x=duet?plan.x+plan.sw+2*u:0,y=duet?2*u:0;
            int hw=duet?w-x-pad:w,hh=h-2*y;
            FrameLayout hero=new FrameLayout(this);
            if(duet){hero.setBackground(shape(0xff361f2c,16));hero.setClipToOutline(true);}
            showcase.addView(hero,sceneBox(x,y,hw,hh));
            sceneBack=sceneImage(hero);sceneFront=sceneImage(hero);
            GradientDrawable shade=new GradientDrawable(duet?GradientDrawable.Orientation.TOP_BOTTOM:GradientDrawable.Orientation.LEFT_RIGHT,
                duet?new int[]{0x0020141b,0x3020141b,0xfb160b12}:
                premiere?new int[]{0xfb19152a,0xc019152a,0xe319152a}:
                    new int[]{0xef081621,0x70081621,0x08081621});
            View wash=new View(this);wash.setBackground(shade);
            hero.addView(wash,new FrameLayout.LayoutParams(-1,-1));
            if(!duet)sceneShade(hero,true);
            int textW=duet?hw-4*u:premiere?plan.x-4*u:w*64/100;
            int room=duet?hh*2/3:premiere?h-8*u:plan.y-5*u;
            int heading=Math.min(Math.round(type*(premiere?31:duet?28:37)),room/5);
            int small=Math.min(Math.round(type*13),room/10);
            int sub=Math.min(Math.round(type*15),room/9);
            int labelH=small*2,titleH=Math.round(heading*2.5f),metaH=Math.round(sub*2.5f);
            int total=labelH+titleH+metaH;
            int tx=duet?pad:pad+gap,ty=duet?hh-total-pad:premiere?(h-total)/2:(room-total)/2;
            sceneKind=sceneText("",small,sceneColor(),true,1);
            sceneKind.setLetterSpacing(.12f);
            sceneTitle=sceneText("",heading,Color.WHITE,true,2);
            sceneTitle.setTypeface(Typeface.create(premiere?"serif":duet?"sans-serif-medium":"sans-serif",Typeface.BOLD));
            sceneMeta=sceneText("",sub,0xffe4e6ed,false,2);
            hero.addView(sceneKind,sceneBox(tx,ty,textW,labelH));
            hero.addView(sceneTitle,sceneBox(tx,ty+labelH,textW,titleH));
            hero.addView(sceneMeta,sceneBox(tx,ty+labelH+titleH,textW,metaH));
            TextView title=sceneText(section,Math.min(3*u,Math.round(16*type)),Color.WHITE,true,1);
            showcase.addView(title,sceneBox(plan.x+gap,plan.y-4*u,plan.sw-numberW-2*gap,4*u));
        }
        sceneNumber=sceneText("",Math.min(3*u,Math.round(14*type)),sceneColor(),true,1);
        sceneNumber.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);
        showcase.addView(sceneNumber,sceneBox((wall?w-pad:plan.x+plan.sw-gap)-numberW,
            wall?0:plan.y-4*u,numberW,wall?7*u:4*u));
        buildShelf(!wall&&!duet,wall,plan.columns,plan.x,plan.y,plan.sw,plan.sh,plan.cw,plan.ch,gap,type);
    }
