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

# Media3 is controlled directly from the top toolbar, not from the Ещё menu.


# Do not auto-handoff HTML5 fullscreen to Media3 while the switch is OFF.
once("                if (freshMediaCandidate) {\n                    startMedia3FromFullscreenButton();",
     "                if (false && freshMediaCandidate && isMedia3Enabled()) {\n                    startMedia3FromFullscreenButton();",
     "HTML5 fullscreen handoff gate")

# Also guard all automatic and bridge-triggered launch paths.
once("    private void offerMxPlayer(long positionMs) {\n        runOnUiThread(() -> {",
     "    private void offerMxPlayer(long positionMs) {\n        if (!isMedia3Enabled()) { mxOfferTriggered = false; return; }\n        runOnUiThread(() -> {",
     "automatic offer gate")
once('''            if (!"native".equals(playerMode) || nativePlayerLaunching ||
                    capturedMediaUrl == null || now - capturedMediaAt > 90000L) return false;''',
     '''            if (!isMedia3Enabled() || mxPlayIntentUntil <= now || !"native".equals(playerMode) || nativePlayerLaunching ||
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


# Add a direct ON/OFF control beside Search and Refresh in the top toolbar.
once(
    "private Button cleanButton, filterButton, playerButton, moreButton, refreshButton;",
    "private Button cleanButton, filterButton, playerButton, moreButton, refreshButton, media3ToggleButton;",
    "Media3 toolbar button field"
)
once(
    '        Button search=button("⌕",true);',
    '        Button search=button("⌕",true);\n        media3ToggleButton=button(isMedia3Enabled()?"M3 ✓":"M3 ×",false);\n        media3ToggleButton.setTextSize(12);\n        media3ToggleButton.setContentDescription("Переключить встроенный плеер Media3");\n        media3ToggleButton.setOnClickListener(v->{\n            boolean enabled=!isMedia3Enabled();\n            getSharedPreferences("rufilm_media3_settings", MODE_PRIVATE).edit().putBoolean("enabled",enabled).apply();\n            if(!enabled){mxPlayIntentUntil=0L;mxOfferTriggered=false;}\n            media3ToggleButton.setText(enabled?"M3 ✓":"M3 ×");\n            media3ToggleButton.setBackground(shape(enabled?0xff236b48:panel,13));\n            Toast.makeText(this,enabled?"Media3 включён":"Media3 выключен — используется плеер сайта",Toast.LENGTH_SHORT).show();\n        });\n        LinearLayout.LayoutParams m3p=new LinearLayout.LayoutParams(dp(58),dp(42));m3p.leftMargin=dp(5);header.addView(media3ToggleButton,m3p);\n        media3ToggleButton.setBackground(shape(isMedia3Enabled()?0xff236b48:panel,13));',
    "Media3 toolbar control"
)

p.write_text(s, encoding="utf-8")
print("Applied persistent Media3 on/off setting to", p)
