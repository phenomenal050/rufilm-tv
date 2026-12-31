"""Gallery162: BACK from embedded playback to the current site's episode chooser."""
from pathlib import Path
import sys
p=Path(sys.argv[1]);s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    assert s.count(a)==1,("Gallery162 anchor",a[:140],s.count(a))
    s=s.replace(a,b,1)

# The Gallery100 BACK handler already consumes the key before the provider
# WebView receives it. Gallery121 added provider-specific episode buttons.
# Gallery160 has a separate page-level selector, even with one provider.
once('    private View galleryFrameReturnTarget(){',r'''    private View gallery162SiteEpisodeTarget(){
        Button chooser=gallery160Button;
        if(chooser==null||gallery160Busy||gallery160Items==null||
            gallery160Items.length()<2||!chooser.isAttachedToWindow()||
            !chooser.isShown()||!chooser.isEnabled()||!chooser.isFocusable()||
            chooser.getParent()!=gallery160Container||
            !gallery160Valid(gallery160Container,web,gallery160Page))return null;
        return chooser;
    }
    private void gallery162LinkEpisodeFrame(WebView player){
        View chooser=gallery162SiteEpisodeTarget();
        if(chooser==null||player==null||player!=galleryOriginal)return;
        // In a one-source detail there is no focusable provider badge.
        if(gallerySourceButtons==null||gallerySourceButtons.getChildCount()<2){
            player.setNextFocusDownId(chooser.getId());
            chooser.setNextFocusUpId(player.getId());
        }
    }
    private View galleryFrameReturnTarget(){
        if(galleryOriginal!=null){
            View chooser=gallery162SiteEpisodeTarget();
            if(chooser!=null)return chooser;
        }''')
# Preserve the selected playback and its WebView. Move only focus, and
# retain the existing guard against deferred reveal callbacks stealing it.
once('        galleryBackReleasedFrame=galleryOriginal;',r'''        galleryBackReleasedFrame=galleryOriginal;
        if(target==gallery160Button){
            gallery162LinkEpisodeFrame(galleryOriginal);
            android.util.Log.i("RuFilmTV-DIAG","GALLERY162_BACK_TO_SITE_EPISODES provider="+galleryCurrentProvider);
        }''')
# Link the independent player to the page-level button when opening it.
once('        player.setId(View.generateViewId());\n        player.setOnFocusChangeListener((v,focused)->{',r'''        player.setId(View.generateViewId());
        gallery162LinkEpisodeFrame(player);
        player.setOnFocusChangeListener((v,focused)->{''')
# A reused chooser may predate the current player, or be installed after it.
once('        gallery160Button=chooser;',r'''        gallery160Button=chooser;
        gallery162LinkEpisodeFrame(galleryOriginal);''')
# Guard the direct Rutube reveal, which previously requested focus even after BACK.
a=s.index('    private void galleryRevealDirectRutube(WebView player){')
b=s.index('    private void galleryLocateOriginalFrame(',a)
part=s[a:b]
old='if(!player.isInTouchMode())player.requestFocus();'
if old in part:
    assert part.count(old)==1
    part=part.replace(old,'if(!player.isInTouchMode()&&galleryBackReleasedFrame!=player)player.requestFocus();',1)
s=s[:a]+part+s[b:]
p.write_text(s,encoding="utf-8")
