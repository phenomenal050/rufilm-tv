package tv.rufilm.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.app.ProgressDialog;
import android.content.Intent;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.content.pm.Signature;
import android.net.Uri;
import android.os.Build;
import android.provider.Settings;
import android.widget.Toast;

import androidx.core.content.FileProvider;

import org.json.JSONArray;
import org.json.JSONObject;

import java.io.BufferedReader;
import java.io.File;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.net.HttpURLConnection;
import java.net.URL;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashSet;
import java.util.Locale;
import java.util.Set;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public final class AppUpdateManager {
    private static final String GALLERY_RELEASE_API =
        "https://api.github.com/repos/phenomenal050/rufilm-tv-updates/releases/tags/";
    private static final String USER_AGENT = "RuFilmTV-Gallery-Updater";
    private static final int REQUEST_UNKNOWN_SOURCES = 7421;
    private static final int REQUEST_INSTALL = 7422;
    private static final long MAX_APK_BYTES = 250L * 1024L * 1024L;
    private static final ExecutorService EXECUTOR = Executors.newSingleThreadExecutor();
    private static File pendingInstallFile;

    private AppUpdateManager() { }

    private static final class NoReleaseException extends Exception { }
    private static final class NoUpdateException extends Exception {
        NoUpdateException(String message) { super(message); }
    }
    private static final class SignatureMismatchException extends Exception {
        SignatureMismatchException() {
            super("Сертификат подписи APK не совпадает с установленным приложением. Установка остановлена, чтобы не повредить текущую установку.");
        }
    }
    private static final class AssetInfo {
        String name;
        String url;
        String digest;
        long size;
        long versionCode;
        String versionName;
    }
    private static final class ReleaseInfo {
        String name;
        String tag;
        String body;
        AssetInfo apk;
        boolean prerelease;
    }

    private static int dp(Activity a,int n){return Math.round(n*a.getResources().getDisplayMetrics().density);}
    private static int appearance(Activity a){return a.getSharedPreferences("rufilm_tv_settings",Activity.MODE_PRIVATE).getInt("launcher_appearance",0);}
    private static int accent(Activity a){switch(appearance(a)){case 1:return 0xffdcb866;case 2:return 0xffc5cdd8;case 3:return 0xffee3658;default:return 0xff12d6cb;}}
    private static android.graphics.drawable.GradientDrawable surface(Activity a,boolean focus){
        int panel=0xff122a2c;
        switch(appearance(a)){case 1:panel=0xff29251e;break;case 2:panel=0xff272e35;break;case 3:panel=0xff301923;break;}
        android.graphics.drawable.GradientDrawable d=new android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,new int[]{panel,0xff101418});
        d.setCornerRadius(dp(a,12));d.setStroke(dp(a,focus?2:1),focus?accent(a):0xff526068);return d;
    }
    private static android.widget.Button channelButton(Activity a,String title){
        android.widget.Button b=new android.widget.Button(a);b.setText(title);b.setTextSize(16);b.setAllCaps(false);
        b.setTextColor(android.graphics.Color.WHITE);b.setBackgroundTintList(null);
        android.graphics.drawable.StateListDrawable d=new android.graphics.drawable.StateListDrawable();
        d.addState(new int[]{android.R.attr.state_focused},surface(a,true));d.addState(new int[]{android.R.attr.state_pressed},surface(a,true));d.addState(new int[]{},surface(a,false));
        b.setBackground(d);b.setFocusable(true);b.setFocusableInTouchMode(true);return b;
    }
    public static void check(Activity activity) {
        if(!isAlive(activity)||!"tv.rufilm.gallery.test".equals(activity.getPackageName()))return;
        android.widget.LinearLayout root=new android.widget.LinearLayout(activity);root.setOrientation(1);root.setPadding(dp(activity,22),dp(activity,18),dp(activity,22),dp(activity,16));
        android.widget.TextView heading=new android.widget.TextView(activity);
        heading.setText("RUFILM TV · GALLERY");heading.setTextColor(accent(activity));heading.setTextSize(20);root.addView(heading);
        android.widget.TextView sub=new android.widget.TextView(activity);String current="";
        try{current=getInstalledPackage(activity).versionName;}catch(Exception ignored){}
        sub.setText("Обновления\nУстановлено: "+current);sub.setTextColor(0xffd3d7dc);sub.setTextSize(15);sub.setPadding(0,dp(activity,12),0,dp(activity,12));root.addView(sub);
        android.widget.Button stable=channelButton(activity,"Стабильные обновления"),test=channelButton(activity,"Тестовые сборки");
        android.widget.LinearLayout row=new android.widget.LinearLayout(activity);
        for(android.widget.Button button:new android.widget.Button[]{stable,test}){
            android.widget.LinearLayout.LayoutParams lp=new android.widget.LinearLayout.LayoutParams(0,dp(activity,64),1);
            lp.setMargins(dp(activity,4),dp(activity,4),dp(activity,4),dp(activity,4));row.addView(button,lp);
        }
        root.addView(row);
        AlertDialog d=new AlertDialog.Builder(activity,android.R.style.Theme_Material_Dialog_Alert).setView(root).setNegativeButton("Закрыть",null).create();
        stable.setOnClickListener(v->{d.dismiss();checkGallery(activity,false);});test.setOnClickListener(v->{d.dismiss();checkGallery(activity,true);});
        d.show();if(d.getWindow()!=null)d.getWindow().setBackgroundDrawable(surface(activity,false));d.getButton(AlertDialog.BUTTON_NEGATIVE).setTextColor(accent(activity));stable.requestFocus();
    }

    private static void checkGallery(Activity activity,boolean test) {
        if (!isAlive(activity)) return;
        ProgressDialog progress = new ProgressDialog(activity);
        progress.setTitle("RuFilmTV Gallery");
        progress.setMessage(test?"Проверяем тестовые сборки Gallery…":"Проверяем стабильные обновления Gallery…");
        progress.setIndeterminate(true);
        progress.setCancelable(false);
        progress.show();
        EXECUTOR.execute(() -> {
            try {
                ReleaseInfo release=fetchGalleryRelease(test);
                PackageInfo installed=getInstalledPackage(activity);
                activity.runOnUiThread(() -> {
                    if (!isAlive(activity)) return;
                    progress.dismiss();
                    if(release.apk.versionCode<=versionCode(installed)){
                        new AlertDialog.Builder(activity,android.R.style.Theme_Material_Dialog_Alert).setTitle("Обновлений нет")
                            .setMessage("Установлена актуальная Gallery: "+installed.versionName)
                            .setPositiveButton("OK",null).show();
                    }else showReleaseDialog(activity,release,installed);
                });
            } catch(Exception e) {
                activity.runOnUiThread(()->{
                    if(!isAlive(activity))return;
                    progress.dismiss();
                    showError(activity,"Не удалось проверить Gallery",readableError(e));
                });
            }
        });
    }

    private static ReleaseInfo fetchGalleryRelease(boolean test) throws Exception {
        String channel=test?"gallery-test":"gallery-stable";
        HttpURLConnection c=openGalleryConnection(GALLERY_RELEASE_API+channel,"application/vnd.github+json");
        try{
            int status=c.getResponseCode();
            if(status==404)throw new java.io.IOException("В выбранном канале Gallery пока нет опубликованных сборок.");
            if(status!=200)throw new java.io.IOException("GitHub HTTP "+status);
            JSONObject json=new JSONObject(readText(c.getInputStream(),2*1024*1024));
            if(!channel.equals(json.optString("tag_name"))||json.optBoolean("prerelease")!=test||json.optBoolean("draft"))
                throw new java.io.IOException("Это не канал Gallery.");
            ReleaseInfo release=new ReleaseInfo();
            release.prerelease=test;
            release.body=json.optString("body","").trim();
            JSONArray assets=json.optJSONArray("assets");
            if(assets==null)throw new java.io.IOException("Нет списка APK Gallery.");
            for(int i=0;i<assets.length();i++){
                JSONObject item=assets.optJSONObject(i);
                if(item==null)continue;
                String name=item.optString("name","");
                java.util.regex.Matcher match=java.util.regex.Pattern.compile("^RuFilmTV-Gallery-([0-9]+\\.[0-9]+\\.[0-9]+-gallery\\.([0-9]+))\\.apk$").matcher(name);
                if(!match.matches())continue;
                long code=Long.parseLong(match.group(2));
                String url=item.optString("browser_download_url","");
                long size=item.optLong("size",0L);
                String digest=item.optString("digest","");
                if(!url.equals("https://github.com/phenomenal050/rufilm-tv-updates/releases/download/"+channel+"/"+name)||
                   size<=0||size>MAX_APK_BYTES||!digest.matches("(?i)sha256:[0-9a-f]{64}")||
                   !"uploaded".equals(item.optString("state")))continue;
                if(release.apk!=null&&code<=release.apk.versionCode)continue;
                AssetInfo asset=new AssetInfo();
                asset.name=name;asset.versionName=match.group(1);asset.versionCode=code;
                asset.url=url;asset.size=size;asset.digest=digest.substring(7);
                release.apk=asset;
            }
            if(release.apk==null)throw new java.io.IOException("В канале нет проверяемых APK Gallery.");
            release.tag=release.apk.versionName;
            release.name="Gallery."+release.apk.versionCode;
            return release;
        }finally{c.disconnect();}
    }

    // Public HTTPS with restricted redirect destinations.
    private static HttpURLConnection openGalleryConnection(String address,String accept) throws Exception {
        URL url=new URL(address);
        for(int redirects=0;redirects<6;redirects++){
            String host=url.getHost(),path=url.getPath();
            boolean api="api.github.com".equalsIgnoreCase(host)&&
                path.startsWith("/repos/phenomenal050/rufilm-tv-updates/releases/tags/");
            boolean download="github.com".equalsIgnoreCase(host)&&path.startsWith("/phenomenal050/rufilm-tv-updates/releases/download/");
            boolean cdn="release-assets.githubusercontent.com".equalsIgnoreCase(host)||
                "objects.githubusercontent.com".equalsIgnoreCase(host)||
                "github-releases.githubusercontent.com".equalsIgnoreCase(host);
            if(!"https".equalsIgnoreCase(url.getProtocol())||url.getUserInfo()!=null||
                (url.getPort()!=-1&&url.getPort()!=443)||(!api&&!download&&!cdn))
                throw new java.io.IOException("Недопустимый адрес обновления.");
            HttpURLConnection c=(HttpURLConnection)url.openConnection();
            c.setInstanceFollowRedirects(false);
            c.setConnectTimeout(15000);c.setReadTimeout(30000);
            c.setRequestProperty("User-Agent",USER_AGENT);
            c.setRequestProperty("Accept",accept);
            c.setRequestProperty("Cache-Control","no-cache");
            int status=c.getResponseCode();
            if(status==301||status==302||status==303||status==307||status==308){
                String location=c.getHeaderField("Location");c.disconnect();
                if(location==null)throw new java.io.IOException("Пустое перенаправление GitHub.");
                url=new URL(url,location);
            }else return c;
        }
        throw new java.io.IOException("Слишком много перенаправлений GitHub.");
    }

    private static String readText(InputStream input, int limit) throws Exception {
        StringBuilder result = new StringBuilder();
        try (InputStream in = input;
             BufferedReader reader = new BufferedReader(new InputStreamReader(in, "UTF-8"))) {
            char[] buffer = new char[4096];
            int total = 0;
            int count;
            while ((count = reader.read(buffer)) != -1) {
                total += count;
                if (total > limit) throw new java.io.IOException("Ответ GitHub слишком большой.");
                result.append(buffer, 0, count);
            }
        }
        return result.toString();
    }

    private static void showReleaseDialog(Activity activity, ReleaseInfo release, PackageInfo installed) {
        String currentName = installed.versionName == null ? "—" : installed.versionName;
        String releaseTitle = !release.name.isEmpty() ? release.name : release.tag;
        String notes = release.body.isEmpty() ? "Разработчик не добавил описание изменений." : release.body;
        String message = "Установлено: " + currentName + " (versionCode " + versionCode(installed) + ")\n" +
            "Последний релиз: " + release.tag + "\n" +
            "APK: " + release.apk.name + "\n\n" +
            notes + "\n\n" +
            "После загрузки приложение проверит applicationId, versionCode/versionName, SHA-256 и сертификат подписи. Затем откроется штатный установщик Android с подтверждением.";
        String dialogTitle = release.prerelease ? "Тестовая сборка: " + releaseTitle : releaseTitle;
        new AlertDialog.Builder(activity,android.R.style.Theme_Material_Dialog_Alert)
            .setTitle(dialogTitle.isEmpty() ? "Доступен GitHub Release" : dialogTitle)
            .setMessage(message)
            .setPositiveButton("Скачать и установить", (dialog, which) ->
                downloadVerifyAndInstall(activity, release))
            .setNegativeButton("Позже", null)
            .show();
    }

    private static void downloadVerifyAndInstall(Activity activity, ReleaseInfo release) {
        if (!isAlive(activity)) return;
        ProgressDialog progress = new ProgressDialog(activity);
        progress.setTitle("RuFilmTV Gallery");
        progress.setMessage("Скачиваем APK…");
        progress.setProgressStyle(ProgressDialog.STYLE_HORIZONTAL);
        progress.setIndeterminate(false);
        progress.setMax(100);
        progress.setProgress(0);
        progress.setCancelable(false);
        progress.show();

        EXECUTOR.execute(() -> {
            File apk = null;
            try {
                File folder = new File(activity.getCacheDir(), "updates");
                if (!folder.exists() && !folder.mkdirs())
                    throw new java.io.IOException("Не удалось создать каталог для обновления.");
                apk = new File(folder, "rufilm-update.apk");
                downloadAsset(release.apk, apk, progress, activity);
                String actualDigest = sha256(apk);
                if (!actualDigest.equalsIgnoreCase(release.apk.digest))
                    throw new java.io.IOException("SHA-256 не совпал. APK удалён, установка запрещена.");

                PackageInfo candidate = getArchivePackage(activity, apk);
                if (candidate == null) throw new java.io.IOException("Android не распознал скачанный APK.");
                if (!activity.getPackageName().equals(candidate.packageName))
                    throw new java.io.IOException("applicationId APK не совпадает с установленным приложением.");
                PackageInfo installed = getInstalledPackage(activity);
                long candidateCode = versionCode(candidate);
                long installedCode = versionCode(installed);
                if(candidateCode!=release.apk.versionCode||!release.apk.versionName.equals(candidate.versionName))
                    throw new java.io.IOException("Версия APK не совпадает с метаданными канала Gallery.");
                if (candidateCode <= installedCode) {
                    String candidateName = candidate.versionName == null ? "—" : candidate.versionName;
                    throw new NoUpdateException("Установлена версия " + installed.versionName +
                        " (code " + installedCode + "). В Release находится " + candidateName +
                        " (code " + candidateCode + "); более новой версии нет.");
                }
                if (!sameSigningCertificates(installed, candidate))
                    throw new SignatureMismatchException();

                File verifiedApk = apk;
                String installedName = installed.versionName == null ? "—" : installed.versionName;
                String candidateName = candidate.versionName == null ? "—" : candidate.versionName;
                activity.runOnUiThread(() -> {
                    if (!isAlive(activity)) return;
                    progress.dismiss();
                    showVerifiedUpdateDialog(activity, verifiedApk,
                        installedName, installedCode, candidateName, candidateCode);
                });
            } catch (Exception e) {
                if (apk != null && apk.exists()) apk.delete();
                activity.runOnUiThread(() -> {
                    if (!isAlive(activity)) return;
                    progress.dismiss();
                    showError(activity, e instanceof NoUpdateException ? "Обновлений нет" : "Обновление не установлено", readableError(e));
                });
            }
        });
    }

    private static void downloadAsset(AssetInfo asset, File destination,
                                      ProgressDialog progress, Activity activity) throws Exception {
        HttpURLConnection connection = openGalleryConnection(asset.url,"application/octet-stream");
        try {
            int status = connection.getResponseCode();
            if (status != 200) throw new java.io.IOException("Не удалось скачать APK: HTTP " + status);
            long expected = connection.getContentLength();
            if(expected>MAX_APK_BYTES||(expected>0&&expected!=asset.size))throw new java.io.IOException("Размер APK не совпадает с метаданными.");
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            try (InputStream input = connection.getInputStream();
                 FileOutputStream output = new FileOutputStream(destination)) {
                byte[] buffer = new byte[32768];
                long total = 0L;
                int count;
                while ((count = input.read(buffer)) != -1) {
                    total += count;
                    if (total > MAX_APK_BYTES) throw new java.io.IOException("Загрузка превысила 250 МБ.");
                    output.write(buffer, 0, count);
                    digest.update(buffer, 0, count);
                    if (expected > 0L) {
                        int value = (int)Math.min(100L, total * 100L / expected);
                        activity.runOnUiThread(() -> {
                            if (isAlive(activity)) progress.setProgress(value);
                        });
                    }
                }
                output.flush();
                if(total!=asset.size)throw new java.io.IOException("Загружен неполный APK.");
            }
            String actual = toHex(digest.digest());
            if (!actual.equalsIgnoreCase(asset.digest))
                throw new java.io.IOException("SHA-256 не совпал. Загрузка будет удалена.");
        } finally {
            connection.disconnect();
        }
    }

    private static String sha256(File file) throws Exception {
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        try (InputStream input = new java.io.FileInputStream(file)) {
            byte[] buffer = new byte[32768];
            int count;
            while ((count = input.read(buffer)) != -1) digest.update(buffer, 0, count);
        }
        return toHex(digest.digest());
    }

    private static String toHex(byte[] bytes) {
        StringBuilder result = new StringBuilder(bytes.length * 2);
        for (byte value : bytes) result.append(String.format(Locale.ROOT, "%02x", value & 0xff));
        return result.toString();
    }

    private static PackageInfo getInstalledPackage(Activity activity) throws Exception {
        return activity.getPackageManager().getPackageInfo(activity.getPackageName(), packageInfoFlags());
    }

    private static PackageInfo getArchivePackage(Activity activity, File apk) {
        return activity.getPackageManager().getPackageArchiveInfo(apk.getAbsolutePath(), packageInfoFlags());
    }

    private static int packageInfoFlags() {
        return Build.VERSION.SDK_INT >= 28
            ? PackageManager.GET_SIGNING_CERTIFICATES
            : PackageManager.GET_SIGNATURES;
    }

    private static long versionCode(PackageInfo info) {
        return Build.VERSION.SDK_INT >= 28 ? info.getLongVersionCode() : info.versionCode;
    }

    private static Set<String> signingFingerprints(PackageInfo info) throws Exception {
        Signature[] signatures = null;
        if (Build.VERSION.SDK_INT >= 28 && info.signingInfo != null)
            signatures = info.signingInfo.getApkContentsSigners();
        if (signatures == null || signatures.length == 0)
            signatures = info.signatures;
        if (signatures == null || signatures.length == 0)
            throw new java.io.IOException("Не удалось прочитать сертификат подписи APK.");
        Set<String> result = new HashSet<>();
        MessageDigest digest = MessageDigest.getInstance("SHA-256");
        for (Signature signature : signatures) {
            digest.reset();
            result.add(toHex(digest.digest(signature.toByteArray())));
        }
        return result;
    }

    private static boolean sameSigningCertificates(PackageInfo installed, PackageInfo candidate) throws Exception {
        return signingFingerprints(installed).equals(signingFingerprints(candidate));
    }

    private static void showVerifiedUpdateDialog(Activity activity, File apk,
                                                  String installedName, long installedCode,
                                                  String candidateName, long candidateCode) {
        String comparison = installedName.equals(candidateName)
            ? "versionName не изменился, но versionCode увеличился."
            : "versionName изменился.";
        String message = "Текущая версия: " + installedName + " (versionCode " + installedCode + ")\n" +
            "Новая версия: " + candidateName + " (versionCode " + candidateCode + ")\n\n" +
            "SHA-256 APK проверен. applicationId и сертификат подписи совпадают. " + comparison + "\n\n" +
            "Далее откроется штатный установщик Android, который отдельно запросит подтверждение.";
        new AlertDialog.Builder(activity,android.R.style.Theme_Material_Dialog_Alert)
            .setTitle("Обновление проверено")
            .setMessage(message)
            .setPositiveButton("Открыть установщик", (dialog, which) -> {
                pendingInstallFile = apk;
                requestInstallPermissionOrLaunch(activity);
            })
            .setNegativeButton("Отмена", (dialog, which) -> apk.delete())
            .show();
    }

    private static void requestInstallPermissionOrLaunch(Activity activity) {
        if (pendingInstallFile == null || !pendingInstallFile.isFile()) {
            showError(activity, "Обновление", "Проверенный APK не найден в кэше.");
            return;
        }
        if (Build.VERSION.SDK_INT >= 26 && !activity.getPackageManager().canRequestPackageInstalls()) {
            try {
                Intent settings = new Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES,
                    Uri.parse("package:" + activity.getPackageName()));
                activity.startActivityForResult(settings, REQUEST_UNKNOWN_SOURCES);
            } catch (Exception e) {
                showError(activity, "Разрешение на установку", "Откройте системные настройки и разрешите этому приложению установку неизвестных приложений.");
            }
            return;
        }
        launchPackageInstaller(activity);
    }

    private static void launchPackageInstaller(Activity activity) {
        try {
            Uri uri = FileProvider.getUriForFile(activity,
                activity.getPackageName() + ".fileprovider", pendingInstallFile);
            Intent install = new Intent(Intent.ACTION_INSTALL_PACKAGE);
            install.setDataAndType(uri, "application/vnd.android.package-archive");
            install.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            install.putExtra(Intent.EXTRA_RETURN_RESULT, true);
            activity.startActivityForResult(install, REQUEST_INSTALL);
        } catch (Exception e) {
            showError(activity, "Не удалось открыть установщик", readableError(e));
        }
    }

    public static void onActivityResult(Activity activity, int requestCode, int resultCode) {
        if (requestCode == REQUEST_UNKNOWN_SOURCES) {
            if (Build.VERSION.SDK_INT < 26 || activity.getPackageManager().canRequestPackageInstalls())
                launchPackageInstaller(activity);
            else
                Toast.makeText(activity, "Разрешение на установку не предоставлено.", Toast.LENGTH_LONG).show();
        } else if (requestCode == REQUEST_INSTALL) {
            if (resultCode == Activity.RESULT_OK) {
                Toast.makeText(activity, "Установщик Android завершил обновление.", Toast.LENGTH_LONG).show();
                if (pendingInstallFile != null) pendingInstallFile.delete();
                pendingInstallFile = null;
            } else {
                Toast.makeText(activity, "Установка отменена или не завершена.", Toast.LENGTH_LONG).show();
            }
        }
    }

    private static void showError(Activity activity, String title, String message) {
        new AlertDialog.Builder(activity,android.R.style.Theme_Material_Dialog_Alert)
            .setTitle(title)
            .setMessage(message)
            .setPositiveButton("Закрыть", null)
            .show();
    }

    private static String readableError(Exception error) {
        String message = error.getMessage();
        return message == null || message.trim().isEmpty()
            ? error.getClass().getSimpleName()
            : message;
    }

    private static boolean isAlive(Activity activity) {
        return activity != null && !activity.isFinishing() &&
            (Build.VERSION.SDK_INT < 17 || !activity.isDestroyed());
    }
}
