from pathlib import Path
p=Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/MainActivity.java")
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Missing or ambiguous anchor: "+a)
    s=s.replace(a,b,1)
once('videoFullscreenButton.setOnClickListener(v->enterVideoFullscreenMode());',
     'videoFullscreenButton.setOnClickListener(v->openFullscreenMedia3414());')
once('videoFullscreenButton.setContentDescription("Открыть видео на весь экран");',
     'videoFullscreenButton.setContentDescription("Открыть видео на весь экран в Media3");')
once('"Открыть ссылку в Media3"};', '"Открыть ссылку в Media3", "Оригинальный плеер на весь экран"};')
once('else if (which == 9) showDirectMedia413();',
     'else if (which == 9) showDirectMedia413();\n            else if (which == 10) enterVideoFullscreenMode();')
once('    private void showDirectMedia413() {','''    private void openFullscreenMedia3414() {
        if (web != null && web.getUrl() != null) {
            android.net.Uri current = android.net.Uri.parse(web.getUrl());
            if (DirectMediaPlayer413.isDirectLink(current)) {
                android.util.Log.i("RuFilmTV-Media414", "Fullscreen button: direct media");
                launchDirectMedia413(current);
                return;
            }
        }
        android.util.Log.i("RuFilmTV-Media414", "Fullscreen button: direct link required");
        showDirectMedia413();
    }
    private void showDirectMedia413() {''')
once('.setMessage("Прямая HTTPS-ссылка MP4, HLS или DASH, доступная внешнему плееру. Без логинов и токенов.")',
     '.setMessage("Для Media3 нужна прямая HTTPS-ссылка MP4, HLS или DASH. Встроенное видео можно открыть в оригинальном плеере.")')
once('.setView(input).setNegativeButton("Отмена", null).setPositiveButton("Открыть", null).create();',
     '.setView(input).setNegativeButton("Отмена", null).setNeutralButton("Оригинальный", (d, which) -> enterVideoFullscreenMode()).setPositiveButton("Открыть Media3", null).create();')
p.write_text(s,encoding="utf-8")
