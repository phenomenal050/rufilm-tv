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
once('        if(galleryDetailPanel!=null)galleryDetailPanel.setBackground(shape(panel,controlRadius()));','''        if(galleryDetailPanel!=null){
            galleryDetailPanel.setBackground(galleryDescriptionSurface());
            galleryDetailPanel.setPadding(dp(12),dp(8),dp(12),dp(8));
        }''')
p.write_text(s,encoding="utf-8")
