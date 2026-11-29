#!/usr/bin/env python3
"""Add a persistent Media3 enable/disable switch, based on the Beta79 app flow."""
import pathlib
import sys

p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    if new in s:
        return
    if old not in s:
        raise SystemExit("Required Media3 toggle patch anchor missing: " + label)
    s = s.replace(old, new, 1)

# Persisted preference; default ON preserves Beta79 behavior for existing installs.
methods = r'''
    private boolean isMedia3Enabled() {
        return getSharedPreferences("rufilm_media3_settings", MODE_PRIVATE)
            .getBoolean("enabled", true);
    }

    private void showMedia3SettingsDialog() {
        LinearLayout content = new LinearLayout(this);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(22), dp(12), dp(22), dp(8));

        TextView description = new TextView(this);
        description.setText("Если Media3 выключен, RuFilmTV не перехватывает запуск видео: воспроизведение остаётся в оригинальном плеере сайта.");
        description.setTextSize(14);
        description.setTextColor(Color.LTGRAY);
        description.setPadding(0, 0, 0, dp(16));
        content.addView(description, new LinearLayout.LayoutParams(-1, -2));

        android.widget.Switch toggle = new android.widget.Switch(this);
        toggle.setText("Использовать встроенный плеер Media3");
        toggle.setTextSize(16);
        toggle.setMinHeight(dp(56));
        toggle.setFocusable(true);
        toggle.setFocusableInTouchMode(true);
        toggle.setChecked(isMedia3Enabled());
        toggle.setOnCheckedChangeListener((button, enabled) -> {
            getSharedPreferences("rufilm_media3_settings", MODE_PRIVATE)
                .edit().putBoolean("enabled", enabled).apply();
            if (!enabled) {
                mxPlayIntentUntil = 0L;
                mxOfferTriggered = false;
            }
            Toast.makeText(this,
                enabled ? "Media3 включён" : "Media3 выключен — используется плеер сайта",
                Toast.LENGTH_LONG).show();
        });
        content.addView(toggle, new LinearLayout.LayoutParams(-1, -2));

        AlertDialog dialog = new AlertDialog.Builder(this)
            .setTitle("Встроенный плеер")
            .setView(content)
            .setPositiveButton("Готово", null)
            .create();
        dialog.setOnShowListener(ignored -> toggle.requestFocus());
        dialog.show();
    }

'''
once("    private void showAppMenu() {", methods + "    private void showAppMenu() {", "settings dialog insertion")

once(
    'String[] items = {"Чистый", "Цвет", "Фильтры",\n                "Синхронизация звука", "Проверить обновления", "Обновить списки рекламы"};',
    'String[] items = {"Чистый", "Цвет", "Фильтры",\n                "Синхронизация звука", "Проверить обновления", "Обновить списки рекламы", "Плеер Media3"};',
    "app menu item"
)
once(
    '            else if (which == 5) updateFilterLists();',
    '            else if (which == 5) updateFilterLists();\n            else if (which == 6) showMedia3SettingsDialog();',
    "app menu action"
)

# Do not auto-handoff HTML5 fullscreen to Media3 while the switch is OFF.
once("                if (freshMediaCandidate) {\n                    startMedia3FromFullscreenButton();",
     "                if (freshMediaCandidate && isMedia3Enabled()) {\n                    startMedia3FromFullscreenButton();",
     "HTML5 fullscreen handoff gate")

# Also guard all automatic and bridge-triggered launch paths.
once("    private void offerMxPlayer(long positionMs) {\n        runOnUiThread(() -> {",
     "    private void offerMxPlayer(long positionMs) {\n        if (!isMedia3Enabled()) { mxOfferTriggered = false; return; }\n        runOnUiThread(() -> {",
     "automatic offer gate")
once('''            if (!"native".equals(playerMode) || nativePlayerLaunching ||
                    capturedMediaUrl == null || now - capturedMediaAt > 90000L) return false;''',
     '''            if (!isMedia3Enabled() || !"native".equals(playerMode) || nativePlayerLaunching ||
                    capturedMediaUrl == null || now - capturedMediaAt > 90000L) return false;''',
     "final launch gate")

# The top app fullscreen button remains useful: OFF means expand the site's own player.
once('''    private void startMedia3FromFullscreenButton() {
        if (nativePlayerLaunching) return;''',
     '''    private void startMedia3FromFullscreenButton() {
        if (!isMedia3Enabled()) {
            enterVideoFullscreenMode();
            return;
        }
        if (nativePlayerLaunching) return;''',
     "fullscreen button fallback")

p.write_text(s, encoding="utf-8")
print("Applied persistent Media3 on/off setting to", p)
