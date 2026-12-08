from pathlib import Path
import sys
root=Path(sys.argv[1])
def edit(path,old,new):
    p=root/path
    s=p.read_text(encoding="utf-8")
    assert s.count(old)==1,(path,old,s.count(old))
    p.write_text(s.replace(old,new),encoding="utf-8")
base="app/src/main/java/info/plateaukao/einkbro/"
edit(base+"preference/ConfigManager.kt",'var favoriteUrl by StringPreference(sp, K_FAVORITE_URL, Constants.DEFAULT_HOME_URL)','var favoriteUrl by StringPreference(sp, K_FAVORITE_URL, "https://rufilmtv.tv/")')
p=root/(base+"view/viewControllers/ComposeToolbarViewController.kt")
s=p.read_text(encoding="utf-8")
old="    private val isAudioOnlyMode: () -> Boolean = { false },"
assert s.count(old)==1
s=s.replace(old,old+"""
    private val rufilmNavigate: (String) -> Unit,
    private val rufilmSearch: () -> Unit,
    private val rufilmBack: () -> Unit,
    private val rufilmRefresh: () -> Unit,
    private val rufilmMenu: () -> Unit,
""")
start=s.index("        composeView.setContent {")
end=s.index("\n        // The vertical toolbar",start)
s=s[:start]+"""        composeView.setContent {
            MyTheme {
                info.plateaukao.einkbro.view.compose.RuFilmToolbar(title, rufilmNavigate, rufilmSearch, rufilmBack, rufilmRefresh, rufilmMenu)
            }
        }
"""+s[end:]
p.write_text(s,encoding="utf-8")
p=root/(base+"activity/BrowserActivity.kt")
s=p.read_text(encoding="utf-8")
old="            isAudioOnlyMode = { if (browserState.isWebViewInitialized) ebWebView.isAudioOnlyMode else false },"
assert s.count(old)==1
s=s.replace(old,old+"""
            rufilmNavigate = { url -> rufilmNavigateTo(url) },
            rufilmSearch = { rufilmSearchDialog() },
            rufilmBack = { handleBackKey() },
            rufilmRefresh = { if (browserState.isWebViewInitialized) ebWebView.reload() },
            rufilmMenu = { showMenuDialog() },
""")
old="        binding = MainActivityLayout.create(this)"
assert s.count(old)==1
s=s.replace(old,old+"""
        config.ui.toolbarPosition = info.plateaukao.einkbro.preference.ToolbarPosition.Top
        config.ui.shouldHideToolbar = false
""")
old="    private fun initDownloadReceiver() {"
assert s.count(old)==1
s=s.replace(old,"""    private fun rufilmNavigateTo(url: String) {
        if (browserState.isWebViewInitialized) ebWebView.loadUrl(url)
        else addNewTab(url)
    }

    private fun rufilmSearchDialog() {
        val field = android.widget.EditText(this).apply {
            hint = "Название фильма или сериала"
            setSingleLine(true)
        }
        android.app.AlertDialog.Builder(this)
            .setTitle("Поиск RuFilmTV")
            .setView(field)
            .setNegativeButton("Отмена", null)
            .setPositiveButton("Поиск") { _, _ ->
                val query = field.text.toString().trim()
                if (query.isNotEmpty()) {
                    val url = android.net.Uri.parse("https://rufilmtv.tv/index.php").buildUpon()
                        .appendQueryParameter("do", "search")
                        .appendQueryParameter("subaction", "search")
                        .appendQueryParameter("story", query)
                        .build().toString()
                    rufilmNavigateTo(url)
                }
            }.show()
    }

"""+old)
p.write_text(s,encoding="utf-8")
edit("app/src/main/AndroidManifest.xml",'<category android:name="android.intent.category.LAUNCHER" />','<category android:name="android.intent.category.LAUNCHER" />\n                <category android:name="android.intent.category.LEANBACK_LAUNCHER" />')
p=root/"app/src/main/AndroidManifest.xml"
s=p.read_text(encoding="utf-8")
old='    <application\n'
assert s.count(old)==1
s=s.replace(old,'    <uses-feature android:name="android.hardware.touchscreen" android:required="false" />\n    <uses-feature android:name="android.software.leanback" android:required="false" />\n\n'+old)
s=s.replace('android:label="@string/rufilm_experiment_name"\n        android:largeHeap','android:label="@string/rufilm_experiment_name"\n        android:banner="@drawable/rufilm_tv_banner"\n        android:largeHeap',1)
p.write_text(s,encoding="utf-8")
(root/"app/src/main/res/drawable/rufilm_tv_banner.xml").write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="320dp" android:height="180dp" android:viewportWidth="320" android:viewportHeight="180">
<path android:fillColor="#171719" android:pathData="M0,0H320V180H0Z"/>
<path android:fillColor="#D9293E" android:pathData="M15,15H305V165H15Z"/>
<path android:fillColor="#171719" android:pathData="M20,20H300V160H20Z"/>
<path android:fillColor="#FFFFFF" android:pathData="M125,48H161C184,48 195,60 195,80C195,95 186,104 174,107L198,138H177L155,109H144V138H125Z M144,64V94H160C170,94 176,89 176,79C176,69 170,64 160,64Z"/>
</vector>''',encoding="utf-8")
(root/(base+"view/compose/RuFilmToolbar.kt")).write_text(Path(__file__).with_name("RuFilmToolbar.kt").read_text(encoding="utf-8"),encoding="utf-8")
print("Build386 native navigation chrome applied. Browser engine and playback classes unchanged.")
