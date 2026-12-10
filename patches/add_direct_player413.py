from pathlib import Path
import re
import xml.etree.ElementTree as ET
root=Path("rufilm-tv-2.9/app/src/main")
p=root/"java/tv/rufilm/app/MainActivity.java"
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once('"Media3 HLS в основном окне"};', '"Media3 HLS в основном окне", "Открыть ссылку в Media3"};')
once('else if (which == 8) showSharedHls410();',
     'else if (which == 8) showSharedHls410();\n            else if (which == 9) showDirectMedia413();')
# Preserve old browser navigation for all requests except explicit user-selected direct
# main-frame media links. No network subresource, iframe, or redirect capture.
pat=r'(public\s+boolean\s+shouldOverrideUrlLoading\s*\(\s*WebView\s+(\w+)\s*,\s*(?:android\.webkit\.)?WebResourceRequest\s+(\w+)\s*\)\s*\{)'
m=re.search(pat,s)
if m:
    s=s[:m.end()]+"\n                if (directNavigation413("+m.group(2)+", "+m.group(3)+")) return true;"+s[m.end():]
else:
    anchor="web.setWebViewClient(new WebViewClient(){"
    if anchor not in s: anchor="web.setWebViewClient(new WebViewClient() {"
    once(anchor,anchor+'''
            @Override public boolean shouldOverrideUrlLoading(WebView view, android.webkit.WebResourceRequest request) {
                if (directNavigation413(view, request)) return true;
                return super.shouldOverrideUrlLoading(view, request);
            }''')
once('applyAudioSyncOffset(getAudioSyncOffsetMs());startSharedPlayer407();}',
     'applyAudioSyncOffset(getAudioSyncOffsetMs());startSharedPlayer407();restoreWebPage413();}')
once("    private void showAppMenu() {",'''    private String nativeReturnPage413;
    private boolean directNavigation413(WebView view, android.webkit.WebResourceRequest request) {
        if (request == null || !request.isForMainFrame() || !request.hasGesture()
            || !"GET".equals(request.getMethod()) || !DirectMediaPlayer413.isDirectLink(request.getUrl())) return false;
        final android.net.Uri uri = request.getUrl();
        view.post(() -> launchDirectMedia413(uri));
        return true;
    }
    private void showDirectMedia413() {
        final android.widget.EditText input = new android.widget.EditText(this);
        input.setSingleLine(true);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT | android.text.InputType.TYPE_TEXT_VARIATION_URI);
        input.setHint("https://.../video.m3u8");
        final android.app.AlertDialog dialog = new android.app.AlertDialog.Builder(this)
            .setTitle("Открыть видео в Media3")
            .setMessage("Прямая HTTPS-ссылка MP4, HLS или DASH, доступная внешнему плееру. Без логинов и токенов.")
            .setView(input).setNegativeButton("Отмена", null).setPositiveButton("Открыть", null).create();
        dialog.setOnShowListener(d -> dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener(v -> {
            android.net.Uri uri = android.net.Uri.parse(input.getText().toString().trim());
            if (!DirectMediaPlayer413.isDirectLink(uri)) {
                input.setError("Нужна прямая HTTPS-ссылка без параметров");
                return;
            }
            dialog.dismiss();
            launchDirectMedia413(uri);
        }));
        dialog.show();
    }
    private void launchDirectMedia413(android.net.Uri uri) {
        if (!DirectMediaPlayer413.isDirectLink(uri) || web == null || nativeReturnPage413 != null) return;
        String current = web.getUrl();
        if (current == null || !current.startsWith("https://")) {
            android.widget.Toast.makeText(this, "Сначала откройте страницу приложения", android.widget.Toast.LENGTH_SHORT).show();
            return;
        }
        closeSharedHls411("native_direct_open");
        nativeReturnPage413 = current;
        if (videoFullscreenMode) exitVideoFullscreenMode();
        if (customView != null) hideCustomView();
        web.stopLoading();
        web.loadUrl("about:blank");
        android.util.Log.i("RuFilmTV-Media413", "WebView unloading for native playback");
        try {
            startActivity(new Intent(this, DirectMediaPlayer413.class).setData(uri));
        } catch (RuntimeException e) {
            restoreWebPage413();
            android.widget.Toast.makeText(this, "Не удалось открыть Media3", android.widget.Toast.LENGTH_SHORT).show();
        }
    }
    private void restoreWebPage413() {
        if (nativeReturnPage413 == null || web == null) return;
        String page = nativeReturnPage413;
        nativeReturnPage413 = null;
        web.loadUrl(page);
        web.requestFocus();
        android.util.Log.i("RuFilmTV-Media413", "Original page reloaded");
    }

    private void showAppMenu() {''')
# Restore page after Activity recreation as well; never persist the media link here.
once("    @Override protected void onSaveInstanceState(Bundle out){",
     '''    @Override protected void onSaveInstanceState(Bundle out){
        if (nativeReturnPage413 != null) out.putString("nativeReturnPage413", nativeReturnPage413);''')
once('if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");',
     '''if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");
        if (state != null) nativeReturnPage413 = state.getString("nativeReturnPage413");''')
p.write_text(s,encoding="utf-8")
a="{http://schemas.android.com/apk/res/android}"
ET.register_namespace("android",a[1:-1])
manifest=root/"AndroidManifest.xml"
tree=ET.parse(manifest)
ET.SubElement(tree.getroot().find("application"),"activity",{a+"name":".DirectMediaPlayer413",a+"exported":"false",a+"screenOrientation":"sensorLandscape",a+"configChanges":"keyboard|keyboardHidden|orientation|screenSize"})
tree.write(manifest,encoding="utf-8",xml_declaration=True)
