    // The launcher icon owns the legacy colours only. Other layouts use their own surfaces.
    private int galleryInk=Color.WHITE;
    private static final int[] CONTROL_RADII={10,8,5,7,10,24,6,14,4,20};
    private int controlRadius(){return CONTROL_RADII[galleryStyle];}
    private static int mixGallery(int a,int b,float fraction){
        float left=1f-fraction;
        return Color.rgb(Math.round(Color.red(a)*left+Color.red(b)*fraction),
                Math.round(Color.green(a)*left+Color.green(b)*fraction),
                Math.round(Color.blue(a)*left+Color.blue(b)*fraction));
    }
    private void syncStyleColors(){
        boolean bright=galleryStyle==3;
        bg=galleryPaper(galleryStyle);
        accent=galleryTint(galleryStyle);
        galleryInk=bright?0xff211c1b:0xfff5f6f8;
        muted=mixGallery(bg,galleryInk,bright?.76f:.72f);
        panel=bright?0xfffaf9f5:mixGallery(bg,galleryInk,.07f);
        galleryMid=mixGallery(bg,panel,.45f);
        galleryEnd=mixGallery(bg,accent,bright?.035f:.065f);
        galleryEdge=mixGallery(panel,accent,bright?.33f:.26f);
        galleryLight=mixGallery(accent,galleryInk,.24f);
    }
    private GradientDrawable styleSurface(boolean focus,boolean current,int radius){
        GradientDrawable d=shape(mixGallery(panel,accent,focus?.20f:current?.12f:0),radius);
        d.setStroke(Math.max(1,dp(focus?3:1)),focus?accent:current?galleryLight:galleryEdge);
        return d;
    }
    private android.graphics.drawable.StateListDrawable styleControls(boolean selected){
        int radius=controlRadius();
        android.graphics.drawable.StateListDrawable out=new android.graphics.drawable.StateListDrawable();
        out.addState(new int[]{-android.R.attr.state_enabled},shape(galleryMid,radius));
        out.addState(new int[]{android.R.attr.state_pressed},styleSurface(true,true,radius));
        out.addState(new int[]{android.R.attr.state_focused},styleSurface(true,selected,radius));
        out.addState(new int[]{android.R.attr.state_selected},styleSurface(false,true,radius));
        out.addState(new int[]{},styleSurface(false,selected,radius));
        return out;
    }
    private void styleButtonInk(Button b){
        b.setTextColor(new android.content.res.ColorStateList(
            new int[][]{{-android.R.attr.state_enabled},{android.R.attr.state_selected},{}},
            new int[]{muted,galleryStyle==4?galleryInk:accent,galleryInk}));
    }
    // Keep D-pad movement within the catalogue even when the closest view is on the side rail.
    private View pageReturnCard;
    private boolean focusPageNumber(View card){
        if(sidebarPagination==null||!sidebarPagination.isShown()||sidebarPagination.getChildCount()==0)return false;
        View scroll=sidebarPagination.getChildAt(0);
        if(!(scroll instanceof HorizontalScrollView))return false;
        View strip=((HorizontalScrollView)scroll).getChildAt(0);
        if(!(strip instanceof LinearLayout))return false;
        LinearLayout row=(LinearLayout)strip;
        Button target=null;
        for(int i=0;i<row.getChildCount();i++){
            View child=row.getChildAt(i);
            if(!(child instanceof Button)||!child.isFocusable()||!child.isEnabled()||!child.isShown())continue;
            Button b=(Button)child;
            if(Boolean.TRUE.equals(galleryButtons.get(b))){target=b;break;}
            if(target==null)target=b;
        }
        if(target==null||!target.requestFocus())return false;
        pageReturnCard=card;
        return true;
    }
    private boolean catalogPageKey(View card,int key,KeyEvent event,int position,int columns,int count){
        if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
        if(key==KeyEvent.KEYCODE_PAGE_DOWN)return focusPageNumber(card);
        if(key!=KeyEvent.KEYCODE_DPAD_DOWN&&key!=KeyEvent.KEYCODE_DPAD_UP)return false;
        int next=position+(key==KeyEvent.KEYCODE_DPAD_DOWN?columns:-columns);
        if(next>=count)return focusPageNumber(card);
        if(next<0)return false;
        View dest=galleryStyle==4?nativeCatalogGrid.getChildAt(next):
            next<shelfCards.length?shelfCards[next]:null;
        return dest!=null&&dest.requestFocus();
    }
    private boolean pageButtonKey(LinearLayout row,View b,int key,KeyEvent event){
        if(event.getAction()!=KeyEvent.ACTION_DOWN)return false;
        if(key==KeyEvent.KEYCODE_DPAD_UP||key==KeyEvent.KEYCODE_PAGE_UP){
            View card=pageReturnCard;
            if(card==null||!card.isShown())card=galleryStyle==4?nativeCatalogGrid.getChildAt(0):lastSceneCard;
            if(card!=null&&card.isShown())return card.requestFocus();
        }
        if(key==KeyEvent.KEYCODE_DPAD_LEFT||key==KeyEvent.KEYCODE_DPAD_RIGHT){
            int step=key==KeyEvent.KEYCODE_DPAD_LEFT?-1:1;
            for(int i=row.indexOfChild(b)+step;i>=0&&i<row.getChildCount();i+=step){
                View next=row.getChildAt(i);
                if(next.isShown()&&next.isEnabled()&&next.requestFocus())return true;
            }
            return true;
        }
        if(key==KeyEvent.KEYCODE_DPAD_DOWN){
            if(galleryStyle==5&&event.getRepeatCount()==0&&menuItems!=null&&active>=0&&active<tabs.length)
                menuItems[active].requestFocus();
            return true;
        }
        return false;
    }
    private void stylePageStrip(){
        if(sidebarPagination==null)return;
        sidebarPagination.setBackgroundColor(galleryStyle==4?Color.TRANSPARENT:bg);
        if(sidebarPagination.getChildCount()==0)return;
        View scroll=sidebarPagination.getChildAt(0);
        if(!(scroll instanceof HorizontalScrollView))return;
        View strip=((HorizontalScrollView)scroll).getChildAt(0);
        if(!(strip instanceof LinearLayout))return;
        LinearLayout row=(LinearLayout)strip;
        int width=menuWidth>0?menuWidth:getResources().getDisplayMetrics().widthPixels;
        int height=menuHeight>0?menuHeight:getResources().getDisplayMetrics().heightPixels;
        int unit=Math.max(1,Math.min(width/80,height/45));
        int h=Math.round(2.3f*unit);
        int radius=galleryStyle==5||galleryStyle==9?h/2:Math.max(2,h*controlRadius()/40);
        scroll.setFocusable(false);
        ((HorizontalScrollView)scroll).setDescendantFocusability(ViewGroup.FOCUS_AFTER_DESCENDANTS);
        row.setGravity(Gravity.CENTER);
        int inset=Math.max(2,unit/4);
        row.setPadding(0,inset,0,inset);
        for(int i=0;i<row.getChildCount();i++){
            if(!(row.getChildAt(i) instanceof Button))continue;
            Button b=(Button)row.getChildAt(i);
            boolean current=Boolean.TRUE.equals(galleryButtons.get(b));
            String label=b.getText().toString();
            boolean arrow="‹".equals(label)||"›".equals(label);
            b.setContentDescription(arrow?("‹".equals(label)?"Предыдущая страница":"Следующая страница"):
                (current?"Текущая страница ":"Страница ")+label);
            LinearLayout.LayoutParams lp=(LinearLayout.LayoutParams)b.getLayoutParams();
            b.setOnKeyListener((v,key,event)->pageButtonKey(row,v,key,event));
            b.setIncludeFontPadding(false);b.setSingleLine(true);b.setGravity(Gravity.CENTER);
            b.setPadding(0,0,0,0);
            b.setTextSize(android.util.TypedValue.COMPLEX_UNIT_PX,unit*(arrow?1.65f:galleryType==2?1.24f:1.1f));
            b.setTypeface(Typeface.create(galleryStyle==8?"serif":"sans-serif-medium",Typeface.BOLD));
            b.setTextColor(current?bg:galleryInk);
            GradientDrawable off=shape(current?accent:panel,0);
            off.setCornerRadius(radius);
            if(!current)off.setStroke(Math.max(1,unit/15),galleryEdge);
            GradientDrawable on=shape(current?accent:mixGallery(panel,accent,.18f),0);
            on.setCornerRadius(radius);
            on.setStroke(Math.max(2,unit/5),current?galleryInk:accent);
            android.graphics.drawable.StateListDrawable states=new android.graphics.drawable.StateListDrawable();
            states.addState(new int[]{android.R.attr.state_focused},on);
            states.addState(new int[]{android.R.attr.state_pressed},on.getConstantState().newDrawable().mutate());
            states.addState(new int[]{},off);
            b.setBackground(states);
            lp.height=h;
            lp.width=Math.max(Math.round((current?3.5f:3f)*unit),(int)Math.ceil(b.getPaint().measureText(label))+unit);
            lp.setMargins(unit/4,0,unit/4,0);
            b.setLayoutParams(lp);
        }
    }
    // Public only to the other native screens in this package, never to WebView.
    int updateAccent(){return accent;}
    int updateInk(){return muted;}
    void styleUpdateButton(Button b){b.setBackground(galleryButtonBackground(false));styleButtonInk(b);}
    AlertDialog.Builder themedGalleryDialog(){return galleryDialog();}
    void styleGalleryProgress(android.app.ProgressDialog progress){
        if(progress.getWindow()==null)return;
        progress.getWindow().setBackgroundDrawable(styleSurface(false,false,14));
        View decor=progress.getWindow().getDecorView();
        decor.setPadding(dp(16),dp(10),dp(16),dp(10));
        decor.post(()->galleryStyleDialogViews(decor));
    }
    private void refreshDetailStyle(){
        if(nativeFilmDetailLayer==null)return;
        if(galleryOriginalHolder!=null)
            galleryOriginalHolder.setBackground(galleryRim(galleryOriginalHolder.hasFocus(),false,12));
        if(galleryPlayerStatus!=null)galleryPlayerStatus.setBackgroundColor(bg);
        if(galleryDetailPanel!=null)galleryDetailPanel.setBackground(shape(panel,controlRadius()));
        if(galleryDetailPoster!=null)galleryDetailPoster.setBackground(shape(panel,9));
        if(galleryDetailScroll!=null&&galleryDetailScroll.getParent()==nativeFilmDetailLayer){
            galleryDetailScroll.setBackground(null);
            if(galleryDetailPoster!=null&&galleryDetailPoster.getDrawable() instanceof android.graphics.drawable.BitmapDrawable)
                detailBackdrop(galleryDetailScroll,detailWide!=null?detailWide:((android.graphics.drawable.BitmapDrawable)galleryDetailPoster.getDrawable()).getBitmap());
        }
    }
    private LinearLayout galleryDetailPanel;
    private ImageView galleryDetailPoster;
    private ScrollView galleryDetailScroll;
    private final java.util.WeakHashMap<TextView,Boolean> styleLabels=new java.util.WeakHashMap<>();
    private TextView styleLabel(String label,int size,boolean secondary,boolean bold){
        TextView v=text(label,size,secondary?muted:galleryInk,bold);
        styleLabels.put(v,secondary);
        return v;
    }
    private void applyGallerySurfaces(){
        getWindow().setStatusBarColor(bg);
        getWindow().setNavigationBarColor(bg);
        if(galleryContent!=null)galleryContent.setBackground(galleryBackground());
        if(classicRail instanceof ScrollView&&((ScrollView)classicRail).getChildCount()>0)
            ((ScrollView)classicRail).getChildAt(0).setBackgroundColor(bg);
        if(pageTitle!=null)pageTitle.setTextColor(galleryInk);
        if(web!=null)web.setBackgroundColor(bg);
        for(java.util.Map.Entry<TextView,Boolean> e:new java.util.ArrayList<>(styleLabels.entrySet())){
            TextView v=e.getKey();
            if(v!=null)v.setTextColor(Boolean.TRUE.equals(e.getValue())?muted:galleryInk);
        }
        refreshDetailStyle();
        stylePageStrip();
    }
