"""Add opt-in Smart TV UI after all existing Build397 patches."""
import pathlib, re, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
def once(old, new):
    global s
    if s.count(old) != 1:
        raise SystemExit("Smart398 unexpected anchor: " + old[:100])
    s = s.replace(old, new, 1)
anchor = "    private void showAppMenu() {"
methods = """    private SmartTvController smart398;

    private void openSmart398() {
        if (web == null || nativePlayerLaunching) return;
        if (smart398 == null) smart398 = new SmartTvController(this, new SmartTvController.Host() {
            public android.webkit.WebView web() { return web; }
            public View target() { return customView != null ? customView : web; }
            public boolean full() { return customView != null || videoFullscreenMode; }
            public void expand() { enterVideoFullscreenMode(); }
            public void collapse() {
                if (customView != null) hideCustomView();
                else if (videoFullscreenMode) exitVideoFullscreenMode();
            }
        });
        smart398.open();
    }

"""
once(anchor, methods + anchor)
once('"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы"};', '"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы", "Smart Player (тест)"};')
once('else if (which == 5) updateFilterLists();', 'else if (which == 5) updateFilterLists();\n            else if (which == 6) openSmart398();')
once('videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());', 'videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());\n        videoFullscreenButton.setOnLongClickListener(v->{openSmart398();return true;});')
m = re.search(r'(@Override\s+public\s+boolean\s+dispatchKeyEvent\s*\(\s*(?:android\.view\.)?KeyEvent\s+(\w+)\s*\)\s*\{)', s)
if m:
    s = s[:m.end()] + "\n        if (smart398 != null && smart398.handleKey(" + m.group(2) + ")) return true;" + s[m.end():]
else:
    once("    @Override public void onBackPressed()", """    @Override public boolean dispatchKeyEvent(android.view.KeyEvent event) {
        if (smart398 != null && smart398.handleKey(event)) return true;
        return super.dispatchKeyEvent(event);
    }

    @Override public void onBackPressed()""")
m = re.search(r'((?:public|protected)\s+void\s+onPause\s*\(\s*\)\s*\{)', s)
if not m: raise SystemExit("Missing onPause")
s = s[:m.end()] + "\n        if (smart398 != null) smart398.close();" + s[m.end():]
# Keep fallback expansion reversible if the existing iframe selection fails.
old = "web.evaluateJavascript(js, null);\n            web.requestFocus();"
once(old, """web.evaluateJavascript(js, result -> {
                if (videoFullscreenMode && !"true".equals(result)) {
                    exitVideoFullscreenMode();
                    Toast.makeText(this, "Не удалось выбрать один плеер. Используйте его кнопку полного экрана.", Toast.LENGTH_LONG).show();
                }
            });
            web.requestFocus();""")
p.write_text(s, encoding="utf-8")
