    // Keep the original actions as the single source of routing and player lifecycle events.
    private LinearLayout galleryShell, galleryContent, galleryHeader, styleMenu;
    private View classicRail, classicNav, lastSceneCard;
    private Button[] menuActions;
    private int[] menuIcons;
    private View[] menuItems;
    private int menuStyle=-1,menuWidth,menuHeight;

    private void installGalleryMenu(LinearLayout shell,LinearLayout root,LinearLayout header,
                                    View rail,int[] categories,Button filter,Button search){
        galleryShell=shell;galleryContent=root;galleryHeader=header;
        classicRail=rail;classicNav=bottomNav;
        Button[] tools={filter,search,refreshButton,moreButton,exitButton};
        int[] icons={R.drawable.rf_nav_filter,R.drawable.rf_nav_search,R.drawable.rf_nav_refresh,R.drawable.rf_nav_more,R.drawable.rf_nav_exit};
        menuActions=java.util.Arrays.copyOf(tabs,tabs.length+tools.length);
        menuIcons=java.util.Arrays.copyOf(categories,tabs.length+tools.length);
        System.arraycopy(tools,0,menuActions,tabs.length,tools.length);
        System.arraycopy(icons,0,menuIcons,tabs.length,icons.length);
        updateGalleryMenu();
        shell.addOnLayoutChangeListener((v,l,t,r,b,ol,ot,or,ob)->{
            if(galleryStyle!=4 && (r-l!=menuWidth || b-t!=menuHeight) && r>l && b>t)
                v.post(this::updateGalleryMenu);
        });
    }
    private int compactRailWidth(int width,int height){
        return Math.max(1,Math.min(width/16,height/9));
    }
    private boolean sideMenuStyle(){return galleryStyle==1||galleryStyle==6||galleryStyle==8;}
    private void updateGalleryMenu(){
        if(galleryShell==null)return;
        android.util.DisplayMetrics dm=getResources().getDisplayMetrics();
        int w=galleryShell.getWidth()>0?galleryShell.getWidth():dm.widthPixels;
        int h=galleryShell.getHeight()>0?galleryShell.getHeight():dm.heightPixels;
        if(menuStyle==galleryStyle && w==menuWidth && h==menuHeight)return;
        int restore=-1;
        if(menuItems!=null)for(int i=0;i<menuItems.length;i++)if(menuItems[i].hasFocus())restore=i;
        if(styleMenu!=null)galleryShell.removeView(styleMenu);
        menuStyle=galleryStyle;menuWidth=w;menuHeight=h;
        styleMenu=null;menuItems=null;
        boolean classic=galleryStyle==4,top=!classic && !sideMenuStyle();
        galleryShell.setOrientation(top?LinearLayout.VERTICAL:LinearLayout.HORIZONTAL);
        galleryContent.setLayoutParams(new LinearLayout.LayoutParams(top?-1:0,top?0:-1,1f));
        classicRail.setVisibility(classic?View.VISIBLE:View.GONE);
        classicRail.setLayoutParams(new LinearLayout.LayoutParams(sidebarWidth(),-1));
        galleryHeader.setPadding(dp(18),classic?dp(8):0,dp(14),classic?dp(8):0);
        if(classic){
            bottomNav=classicNav;
            if(restore>=0)menuActions[restore].requestFocus();
            return;
        }
        int paper=galleryPaper(galleryStyle);
        int ink=galleryStyle==3?0xff191c20:0xfff5f6f8;
        int tint=sceneColor();
        styleMenu=new LinearLayout(this);
        styleMenu.setBackgroundColor(paper);
        styleMenu.setOrientation(top?LinearLayout.HORIZONTAL:LinearLayout.VERTICAL);
        styleMenu.setGravity(Gravity.CENTER);
        styleMenu.setBaselineAligned(false);
        menuItems=new View[menuActions.length];
        int rail=compactRailWidth(w,h);
        int bar=Math.max(1,Math.min(h/7,w/13));
        int button=top?Math.min(w/26,bar*3/4):Math.min(rail*3/4,h/15);
        int inset=top?w/29:0;
        styleMenu.setPadding(inset,top?0:h/65,inset,top?0:h/65);
        int markSize=top?Math.min(w/43,bar/2):rail*2/5;
        View mark=new View(this){
            final android.graphics.Paint brush=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            final android.graphics.Path arrow=new android.graphics.Path();
            @Override protected void onSizeChanged(int width,int height,int oldW,int oldH){
                arrow.reset();arrow.moveTo(0,0);arrow.lineTo(width,height*.5f);arrow.lineTo(0,height);
                arrow.lineTo(0,height*.68f);arrow.lineTo(width*.36f,height*.5f);arrow.lineTo(0,height*.32f);arrow.close();
                brush.setColor(tint);brush.setStrokeJoin(android.graphics.Paint.Join.ROUND);
            }
            @Override protected void onDraw(android.graphics.Canvas c){c.drawPath(arrow,brush);}
        };
        styleMenu.addView(mark,new LinearLayout.LayoutParams(markSize,markSize));
        int[] widths=new int[tabs.length];
        if(top){
            int nameW=w/8,clockW=w/13;
            TextView brand=sceneText("",Math.min(w/49,bar/2),ink,true,1);
            android.text.SpannableString name=new android.text.SpannableString("RuFilmTV");
            name.setSpan(new android.text.style.ForegroundColorSpan(tint),6,8,0);
            brand.setText(name);brand.setPadding(w/160,0,0,0);
            styleMenu.addView(brand,new LinearLayout.LayoutParams(nameW,-1));
            // Reserve the clock and every utility button before measuring the six Russian labels.
            int available=w-2*inset-markSize-nameW-clockW-button*(menuActions.length-tabs.length-1)-w/15;
            android.graphics.Paint metrics=new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
            metrics.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
            metrics.setTextSize(100f);
            float sum=0;
            for(String label:labels)sum+=metrics.measureText(label);
            int size=Math.max(1,Math.min(Math.min(w/67,button/2),(int)((available-tabs.length*w/85)*100f/sum)));
            metrics.setTextSize(size);
            int slack=available;
            for(int i=0;i<tabs.length;i++){
                widths[i]=(int)Math.ceil(metrics.measureText(labels[i]));
                slack-=widths[i];
            }
            int gap=Math.min(w/40,slack/tabs.length);
            for(int i=0;i<tabs.length;i++){
                TextView tab=sceneText(labels[i],size,ink,true,1);
                tab.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
                tab.setGravity(Gravity.CENTER);
                tab.setTextColor(menuColors(ink,tint,paper));
                addGalleryAction(tab,i,true,widths[i]+gap,button);
            }
        }else{
            mark.setContentDescription("RuFilmTV");
            styleMenu.addView(new View(this),new LinearLayout.LayoutParams(1,0,1f));
        }
        for(int i=top?tabs.length:0;i<menuActions.length;i++){
            if(i==tabs.length)styleMenu.addView(new View(this),new LinearLayout.LayoutParams(top?0:1,top?1:0,1f));
            if(top&&menuActions[i]==exitButton){
                TextView exit=sceneText("Выход",Math.min(w/72,button/2),ink,true,1);
                exit.setGravity(Gravity.CENTER);
                exit.setTextColor(menuColors(ink,tint,paper));
                addGalleryAction(exit,i,true,w/15,button);
                continue;
            }
            ImageView icon=new ImageView(this);
            icon.setImageResource(menuIcons[i]);
            icon.setScaleType(ImageView.ScaleType.FIT_CENTER);
            icon.setImageTintList(menuColors(ink,tint,paper));
            addGalleryAction(icon,i,top,button,button);
            int p=button/4;icon.setPadding(p,p,p,p);
        }
        if(top){
            android.widget.TextClock clock=new android.widget.TextClock(this);
            clock.setFormat12Hour("HH:mm");clock.setFormat24Hour("HH:mm");
            clock.setSingleLine(true);clock.setGravity(Gravity.END|Gravity.CENTER_VERTICAL);
            clock.setTextColor(ink);clock.setTypeface(android.graphics.Typeface.DEFAULT_BOLD);
            clock.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,Math.min(w/59,bar/2));
            clock.setFocusable(false);
            styleMenu.addView(clock,new LinearLayout.LayoutParams(w/13,-1));
        }
        bottomNav=styleMenu;
        if(videoFullscreenMode)styleMenu.setVisibility(View.GONE);
        galleryShell.addView(styleMenu,(galleryStyle==5||galleryStyle==8)?galleryShell.getChildCount():0,new LinearLayout.LayoutParams(top?-1:rail,top?bar:-1));
        selectGalleryTab();
        if(restore>=0)menuItems[restore].requestFocus();
    }
    private android.content.res.ColorStateList menuColors(int ink,int tint,int paper){
        return new android.content.res.ColorStateList(new int[][]{
            {android.R.attr.state_pressed},{android.R.attr.state_focused},{android.R.attr.state_activated},{}},
            new int[]{paper,paper,tint,ink});
    }
    private void addGalleryAction(View view,int i,boolean top,int width,int height){
        Button action=menuActions[i];
        view.setContentDescription(action.getContentDescription());
        if(android.os.Build.VERSION.SDK_INT>=26 && !top)view.setTooltipText(action.getContentDescription());
        view.setFocusable(true);
        view.setOnClickListener(v->action.performClick());
        view.setOnKeyListener((v,key,e)->e.getAction()==KeyEvent.ACTION_DOWN &&
                key==(galleryStyle==5?KeyEvent.KEYCODE_DPAD_UP:galleryStyle==8?KeyEvent.KEYCODE_DPAD_LEFT:
                      top?KeyEvent.KEYCODE_DPAD_DOWN:KeyEvent.KEYCODE_DPAD_RIGHT) &&
                lastSceneCard!=null && lastSceneCard.isShown() &&
                nativeFilmDetailLayer.getVisibility()!=View.VISIBLE && lastSceneCard.requestFocus());
        int tint=sceneColor();
        android.graphics.drawable.StateListDrawable bg=new android.graphics.drawable.StateListDrawable();
        GradientDrawable hot=new GradientDrawable();
        hot.setColor(tint);hot.setCornerRadius(height*.23f);
        bg.addState(new int[]{android.R.attr.state_focused},hot);
        GradientDrawable pressed=new GradientDrawable();
        pressed.setColor(tint);pressed.setCornerRadius(height*.23f);
        bg.addState(new int[]{android.R.attr.state_pressed},pressed);
        GradientDrawable selected=new GradientDrawable();
        selected.setColor(top?tint:(tint&0xffffff)|0x26000000);
        selected.setCornerRadius(height*.22f);
        bg.addState(new int[]{android.R.attr.state_activated},top?
                new android.graphics.drawable.InsetDrawable(selected,width/4,height-Math.max(2,height/15),width/4,0):selected);
        bg.addState(new int[]{},new android.graphics.drawable.ColorDrawable(Color.TRANSPARENT));
        view.setBackground(bg);
        // InsetDrawable can contribute padding to a state list. Keep text centered.
        if(view instanceof TextView)view.setPadding(0,0,0,0);
        menuItems[i]=view;
        LinearLayout.LayoutParams lp=new LinearLayout.LayoutParams(width,height);
        if(!top)lp.setMargins(0,height/16,0,height/16);
        styleMenu.addView(view,lp);
    }
    private void selectGalleryTab(){
        if(menuItems!=null)for(int i=0;i<tabs.length;i++)menuItems[i].setActivated(i==active);
    }
    private boolean moveToGalleryMenu(int position,int key,KeyEvent event){
        if(event.getAction()!=KeyEvent.ACTION_DOWN || menuItems==null || !styleMenu.isShown())return false;
        boolean edge;
        switch(galleryStyle){
            case 1: case 6:edge=key==KeyEvent.KEYCODE_DPAD_LEFT && position%(galleryStyle==6?7:4)==0;break;
            case 8:edge=key==KeyEvent.KEYCODE_DPAD_RIGHT && (position%4==3 || position==galleryData.length()-1);break;
            // Down goes through pagination first. Up is a shortcut from the single row.
            case 5:edge=key==KeyEvent.KEYCODE_DPAD_UP;break;
            default:edge=key==KeyEvent.KEYCODE_DPAD_UP && ((galleryStyle!=3&&galleryStyle!=7)||position==0);
        }
        return edge && menuItems[Math.max(0,Math.min(active,tabs.length-1))].requestFocus();
    }

