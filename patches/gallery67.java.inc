    // Pages are sized to the actual grid, not to the upstream site's page size.
    private static int galleryPageSize(int style){
        switch(style){
            case 0:case 5:return 5;
            case 1:return 8;
            case 2:return 9;
            case 6:return 14;
            case 8:return 12;
            default:return 16;
        }
    }
    private static boolean arrowPageStyle(int style){return style==0||style==2||style==5;}
    private static boolean listPageStyle(int style){return style==3||style==7;}
    private static boolean inlinePageStyle(int style){return arrowPageStyle(style)||listPageStyle(style);}
    private org.json.JSONArray galleryPages;
    private int currentGalleryPage=1,galleryLoadedStyle=-1;
    private boolean inlinePageLoading,inlinePageBackward;
    private Button inlinePrev,inlineNext;

    private int adjacentPage(boolean next){
        if(galleryPages==null)return 0;
        String marker=next?"›":"‹";
        for(int i=0;i<galleryPages.length();i++){
            org.json.JSONObject p=galleryPages.optJSONObject(i);
            if(p!=null&&marker.equals(p.optString("label")))return p.optInt("galleryPage",0);
        }
        return 0;
    }
    private GradientDrawable softNavSurface(int tint,int alpha,int radiusPx,boolean focused,boolean outlined){
        GradientDrawable d=new GradientDrawable();
        d.setColor((tint&0xffffff)|(alpha<<24));
        d.setCornerRadius(radiusPx);
        if(focused||outlined)d.setStroke(Math.max(1,radiusPx/7),(tint&0xffffff)|((focused?0xd0:0x78)<<24));
        return d;
    }
    private android.graphics.drawable.StateListDrawable softNavStates(int tint,int radius,boolean exit){
        android.graphics.drawable.StateListDrawable states=new android.graphics.drawable.StateListDrawable();
        states.addState(new int[]{android.R.attr.state_pressed},softNavSurface(tint,54,radius,true,true));
        states.addState(new int[]{android.R.attr.state_focused},softNavSurface(tint,35,radius,true,true));
        states.addState(new int[]{android.R.attr.state_activated},softNavSurface(tint,23,radius,false,true));
        states.addState(new int[]{},softNavSurface(tint,exit?15:0,radius,false,exit));
        return states;
    }
    private void openInlinePage(boolean next){
        if(inlinePageLoading||web==null||!nativeCatalogLayer.isShown())return;
        int target=adjacentPage(next);
        if(target<=0)return;
        inlinePageLoading=true;inlinePageBackward=!next;
        // Leave the old shelf visible while the next source page is being fetched.
        loadNativeFilmsFromPage(web,target);
    }
    private boolean focusInlinePage(View card,boolean next){
        Button target=next?inlineNext:inlinePrev;
        if(target==null||!target.isShown())return false;
        pageReturnCard=card;
        return target.requestFocus();
    }
    private boolean returnFromInline(boolean first){
        if(shelfCards.length==0)return false;
        View v=pageReturnCard;
        if(v==null||!v.isShown())v=shelfCards[first?0:shelfCards.length-1];
        return v!=null&&v.requestFocus();
    }
    private Button inlinePageButton(boolean next,boolean list,int height){
        Button b=new Button(this);
        b.setAllCaps(false);b.setSingleLine(true);
        b.setMinHeight(0);b.setMinimumHeight(0);b.setMinWidth(0);b.setMinimumWidth(0);
        b.setPadding(0,0,0,0);b.setGravity(Gravity.CENTER);
        b.setStateListAnimator(null);b.setBackgroundTintList(null);
        b.setTypeface(onest(600));b.setIncludeFontPadding(false);
        b.setText(list?(next?"Следующие  ↓":"↑  Предыдущие"):(next?"›":"‹"));
        b.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,height*(list?.36f:.72f));
        b.setTextColor(galleryInk);
        b.setBackground(softNavStates(sceneColor(),Math.max(2,height/5),true));
        b.setContentDescription(next?"Следующая страница":"Предыдущая страница");
        b.setFocusable(true);b.setFocusableInTouchMode(true);
        b.setOnClickListener(v->openInlinePage(next));
        b.setOnKeyListener((v,key,event)->{
            if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
            if(key==KeyEvent.KEYCODE_DPAD_LEFT&&!list)return returnFromInline(false);
            if(list){
                if((next&&key==KeyEvent.KEYCODE_DPAD_UP)||(!next&&key==KeyEvent.KEYCODE_DPAD_DOWN))return returnFromInline(!next);
            }else{
                if(key==KeyEvent.KEYCODE_DPAD_UP&&next&&inlinePrev!=null)return inlinePrev.requestFocus();
                if(key==KeyEvent.KEYCODE_DPAD_DOWN&&!next&&inlineNext!=null)return inlineNext.requestFocus();
                if(key==KeyEvent.KEYCODE_DPAD_DOWN&&galleryStyle==5&&menuItems!=null)return menuItems[active].requestFocus();
            }
            return false;
        });
        if(next)inlineNext=b;else inlinePrev=b;
        return b;
    }
    private void inlineArrows(int x,int y,int height,int gap){
        int unit=Math.max(1,Math.min(showcase.getWidth()/80,showcase.getHeight()/42));
        int width=Math.max(1,5*unit),bh=Math.max(1,Math.min(height/2-gap,4*unit));
        LinearLayout column=new LinearLayout(this);
        column.setOrientation(LinearLayout.VERTICAL);column.setGravity(Gravity.CENTER);
        if(adjacentPage(false)>0)column.addView(inlinePageButton(false,false,bh),new LinearLayout.LayoutParams(-1,bh));
        if(adjacentPage(true)>0){
            LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(-1,bh);
            if(column.getChildCount()>0)lp.topMargin=gap;
            column.addView(inlinePageButton(true,false,bh),lp);
        }
        if(column.getChildCount()>0)showcase.addView(column,sceneBox(x+gap,y,width,height));
    }
    private void addListPageButton(LinearLayout stack,boolean next,int width,int height,int gap){
        if(adjacentPage(next)<=0)return;
        int bh=Math.max(1,Math.min(height/2,Math.round(height*.38f)));
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,bh);
        lp.setMargins(gap,gap,gap,gap);
        stack.addView(inlinePageButton(next,true,bh),lp);
    }
    private Button galleryExitControl(int width,int height,int ink){
        Button exit=new Button(this);
        exit.setText("Выход");exit.setContentDescription("Выход");
        exit.setAllCaps(false);exit.setSingleLine(true);
        exit.setMinWidth(0);exit.setMinimumWidth(0);exit.setMinHeight(0);exit.setMinimumHeight(0);
        exit.setPadding(0,0,0,0);exit.setGravity(Gravity.CENTER);
        exit.setTypeface(onest(600));exit.setIncludeFontPadding(false);
        exit.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,Math.max(1,Math.min(width/4.5f,height*.33f)));
        exit.setTextColor(ink);exit.setBackgroundTintList(null);exit.setStateListAnimator(null);
        return exit;
    }
