"""Build399: install a browser-owned HTML5 video controller, after Build397 patches."""
import pathlib, re, sys
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")
def once(old,new):
    global s
    if s.count(old)!=1: raise SystemExit("Luna399 anchor: "+old[:100])
    s=s.replace(old,new,1)
anchor='    private void showAppMenu() {'
methods="""    private LunaVideoAssistant luna399;

    private void initLuna399() {
        if (luna399 != null || web == null) return;
        luna399 = new LunaVideoAssistant(this, web, new LunaVideoAssistant.Host() {
            public boolean full() { return customView != null || videoFullscreenMode; }
            public void collapse() {
                if (customView != null) hideCustomView();
                else if (videoFullscreenMode) exitVideoFullscreenMode();
            }
        });
    }

    private void openLuna399() {
        if (web == null || nativePlayerLaunching) return;
        initLuna399();
        if (luna399 == null || !luna399.enable()) return;
        if (customView == null && !videoFullscreenMode) enterVideoFullscreenMode();
    }

"""
once(anchor,methods+anchor)
once('if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");','initLuna399();\n        if (state == null || web.restoreState(state) == null) web.loadUrl(BASE + "/");')
once('"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы"};', '"Синхронизация звука", "Проверить обновления", "Обновить списки рекламы", "Видеоассистент Luna (тест)"};')
once('else if (which == 5) updateFilterLists();','else if (which == 5) updateFilterLists();\n            else if (which == 6) openLuna399();')
once('videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());','videoFullscreenButton.setOnClickListener(v->startMedia3FromFullscreenButton());\n        videoFullscreenButton.setOnLongClickListener(v->{openLuna399();return true;});')
m=re.search(r'(@Override\s+public\s+boolean\s+dispatchKeyEvent\s*\(\s*(?:android\.view\.)?KeyEvent\s+(\w+)\s*\)\s*\{)',s)
if m:
    s=s[:m.end()]+"\n        if (luna399 != null && luna399.handleKey("+m.group(2)+")) return true;"+s[m.end():]
else:
    once("    @Override public void onBackPressed()", """    @Override public boolean dispatchKeyEvent(android.view.KeyEvent event) {
        if (luna399 != null && luna399.handleKey(event)) return true;
        return super.dispatchKeyEvent(event);
    }

    @Override public void onBackPressed()""")
m=re.search(r'((?:public|protected)\s+void\s+onPause\s*\(\s*\)\s*\{)',s)
if not m: raise SystemExit("Missing onPause")
s=s[:m.end()]+"\n        if (luna399 != null) luna399.disable();"+s[m.end():]
# Clear stale frame reports on main-frame navigation.
m=re.search(r'(@Override\s+public\s+void\s+onPageStarted\s*\([^)]*\)\s*\{)',s)
if not m: raise SystemExit("Missing main-frame onPageStarted")
s=s[:m.end()]+"\n                if (luna399 != null) luna399.pageChanged();"+s[m.end():]
# Existing app fullscreen fallback must roll back when no unique visible player is found.
once("web.evaluateJavascript(js, null);\n            web.requestFocus();", """web.evaluateJavascript(js, result -> {
                if (videoFullscreenMode && !"true".equals(result)) {
                    exitVideoFullscreenMode();
                    Toast.makeText(this, "Откройте полный экран кнопкой оригинального плеера.", Toast.LENGTH_LONG).show();
                }
            });
            web.requestFocus();""")
p.write_text(s,encoding="utf-8")
