    // Only truncated titles on the focused card are animated. The unfocused
    // two-line/one-line layout and remote-focus listeners remain unchanged.
    private final class CardTitleMarquee implements View.OnAttachStateChangeListener, View.OnLayoutChangeListener {
        private final View card;
        private final TextView label;
        private final int normalLines,normalGravity,normalMinHeight;
        private final android.text.TextUtils.TruncateAt normalEllipsize;
        private boolean scrolling;
        private final Runnable startMarquee=this::startIfTruncated;
        CardTitleMarquee(View card,TextView label){
            this.card=card;this.label=label;
            normalLines=Math.max(1,label.getMaxLines());
            normalGravity=label.getGravity();
            normalMinHeight=Math.max(0,label.getMinHeight());
            normalEllipsize=label.getEllipsize();
        }
        void install(){
            final View.OnFocusChangeListener previous=card.getOnFocusChangeListener();
            card.setOnFocusChangeListener((v,focused)->{
                if(previous!=null)previous.onFocusChange(v,focused);
                if(focused)schedule();else stop();
            });
            label.addOnAttachStateChangeListener(this);
            label.addOnLayoutChangeListener(this);
            if(card.hasFocus())schedule();
        }
        private void schedule(){
            label.removeCallbacks(startMarquee);
            if(!scrolling&&card.hasFocus())label.postDelayed(startMarquee,240L);
        }
        private boolean hasTruncatedTitle(){
            android.text.Layout layout=label.getLayout();
            if(layout==null||layout.getLineCount()==0)return false;
            int width=label.getWidth()-label.getCompoundPaddingLeft()-label.getCompoundPaddingRight();
            int height=label.getHeight()-label.getCompoundPaddingTop()-label.getCompoundPaddingBottom();
            if(width<=0||height<=0)return false;
            int last=layout.getLineCount()-1;
            boolean truncated=layout.getLineEnd(last)<label.length()||layout.getHeight()>height;
            for(int line=0;line<=last&&!truncated;line++)
                truncated=layout.getEllipsisCount(line)>0;
            return truncated&&android.text.Layout.getDesiredWidth(label.getText(),label.getPaint())>width;
        }
        private void startIfTruncated(){
            if(scrolling||!card.hasFocus()||!card.isShown()||!label.isAttachedToWindow()||!hasTruncatedTitle())return;
            scrolling=true;
            // Reserve the same height so the card and its background don't jump
            // when a two-line title changes into a scrolling single line.
            label.setMinHeight(Math.max(normalMinHeight,label.getHeight()));
            label.setSingleLine(true);
            label.setHorizontallyScrolling(true);
            label.setGravity((normalGravity&Gravity.VERTICAL_GRAVITY_MASK)|Gravity.START);
            label.setEllipsize(android.text.TextUtils.TruncateAt.MARQUEE);
            label.setMarqueeRepeatLimit(-1);
            label.setSelected(true);
        }
        private void stop(){
            label.removeCallbacks(startMarquee);
            if(!scrolling)return;
            scrolling=false;
            label.setSelected(false);
            label.setEllipsize(normalEllipsize);
            label.setSingleLine(false);
            label.setHorizontallyScrolling(false);
            label.setMaxLines(normalLines);
            label.setMinHeight(normalMinHeight);
            label.setGravity(normalGravity);
        }
        @Override public void onViewAttachedToWindow(View v){
            if(card.hasFocus())schedule();
        }
        @Override public void onViewDetachedFromWindow(View v){stop();}
        @Override public void onLayoutChange(View v,int l,int t,int r,int b,int oldL,int oldT,int oldR,int oldB){
            // A new viewport width may make a previously long title fit.
            if(scrolling&&r-l!=oldR-oldL)stop();
            if(!scrolling&&card.hasFocus())schedule();
        }
    }
    private void attachCardTitleMarquee(View card,TextView label){
        label.setFocusable(false);
        new CardTitleMarquee(card,label).install();
    }
