#!/usr/bin/env python3
"""Add opt-in local diagnostics UI after the existing Gallery Luxe patch."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1: raise SystemExit("Diagnostics anchor missing or ambiguous: "+a[:100])
    s=s.replace(a,b,1)
once('"Во весь экран Media3", "Оформление приложения"};', '"Во весь экран Media3", "Оформление приложения", "Диагностика"};')
once('            else if (which == 7) showLauncherAppearance();','            else if (which == 7) showLauncherAppearance();\n            else if (which == 8) showLocalDiagnostics();')
once('        AppUpdateManager.onActivityResult(this, requestCode, resultCode);','        if (RuFilmDiagnostics.handleExportResult(this, requestCode, resultCode, data)) return;\n        AppUpdateManager.onActivityResult(this, requestCode, resultCode);')
methods=r'''
    private void showLocalDiagnostics() {
        boolean active=RuFilmDiagnostics.isRecording(this);
        long bytes=RuFilmDiagnostics.size(this);
        String[] actions={active?"Остановить запись":"Начать новую запись",
            "Сохранить журнал в TXT","Поделиться журналом TXT","Очистить журнал",
            "О журнале","Передать журнал на ПК","Проверка HTTPS","Стандартный User-Agent (тест)","Чистый WebView (тест)","Контрольный HLS (тест)","Локальная сеть · контроль 372"};
        galleryDialog().setTitle("Диагностика · "+(active?"идёт запись":"остановлена")+" · "+((bytes+1023)/1024)+" КБ")
            .setItems(actions,(dialog,which)->{
                if(which==0){
                    if(active){
                        RuFilmDiagnostics.stop(this);
                        Toast.makeText(this,"Запись остановлена",Toast.LENGTH_SHORT).show();
                    } else if(bytes>0) {
                        galleryDialog().setTitle("Начать новую запись?")
                            .setMessage("Предыдущий журнал будет заменён. Сначала сохраните его, если он нужен.")
                            .setPositiveButton("Начать",(d,w)->startLocalDiagnostics())
                            .setNegativeButton("Отмена",null).show();
                    } else startLocalDiagnostics();
                }else if(which==1)RuFilmDiagnostics.requestExport(this);
                else if(which==2)RuFilmDiagnostics.share(this);
                else if(which==3){
                    galleryDialog().setTitle("Очистить журнал?")
                        .setMessage("Запись будет остановлена, локальный журнал удалён.")
                        .setPositiveButton("Очистить",(d,w)->{
                            RuFilmDiagnostics.clear(this);
                            Toast.makeText(this,"Журнал очищен",Toast.LENGTH_SHORT).show();
                        }).setNegativeButton("Отмена",null).show();
                }else if(which==4){
                    galleryDialog().setTitle("О журнале")
                        .setMessage("Записываются этапы запуска, категории ошибок WebView и Media3: состояния, параметры дорожек, декодеры, первый кадр, позиция и коды ошибок. URL, заголовки запросов, cookies, токены и системный Logcat не записываются. Журнал хранится на устройстве, не отправляется автоматически. Максимум 256 КБ. После воспроизведения ошибки остановите запись и сохраните или отправьте TXT.")
                        .setPositiveButton("Закрыть",null).show();
                }else if(which==5)showDiagnosticLanTransfer();
                else if(which==6)showHttpsProbe();
                else if(which==7)showStandardWebViewAgentTest();
                else if(which==8)showCleanWebViewTest();
                else if(which==9)showHlsControl();
                else if(which==10)LocalNetworkProbe.show(this,web==null?null:web.getSettings().getUserAgentString());
            }).setNegativeButton("Закрыть",null).show();
    }

    private void showCleanWebViewTest(){
        if(isFinishing() || isDestroyed()) return;
        if(!RuFilmDiagnostics.isRecording(this)){
            Toast.makeText(this,"Сначала начните запись диагностики",Toast.LENGTH_LONG).show();
            return;
        }
        final android.widget.EditText address=new android.widget.EditText(this);
        address.setSingleLine(true);
        address.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_URI);
        address.setHint("https://...");
        galleryDialog().setTitle("Чистый WebView")
            .setMessage("Контрольный ролик MDN или разрешённая HTTPS-страница. Отдельный WebView без перехвата ресурсов, пользовательских скриптов и передачи в Media3. Общие cookies и кэш приложения сохраняются. Запустите видео вручную.")
            .setView(address)
            .setPositiveButton("Открыть страницу",(di,w)->{
                String value=address.getText().toString().trim();
                android.net.Uri uri=android.net.Uri.parse(value);
                if(!"https".equalsIgnoreCase(uri.getScheme())||uri.getHost()==null||uri.getUserInfo()!=null){
                    Toast.makeText(this,"Нужна HTTPS-страница без учётных данных в адресе",Toast.LENGTH_LONG).show();
                    return;
                }
                openCleanWebViewTest(value);
            })
            .setNeutralButton("Контрольный MP4",(di,w)->openCleanWebViewTest(null))
            .setNegativeButton("Отмена",null).show();
    }

    private static final String HLS_CONTROL_URL="https://devstreaming-cdn.apple.com/videos/streaming/examples/bipbop_16x9/bipbop_16x9_variant.m3u8";

    private void showHlsControl(){
        if(!RuFilmDiagnostics.isRecording(this)){
            Toast.makeText(this,"Сначала начните запись диагностики",Toast.LENGTH_LONG).show();
            return;
        }
        galleryDialog().setTitle("Контрольный HLS · Apple Bip Bop")
            .setItems(new String[]{"WebView · HTML5 video","Media3 · стандартный HLS"},(dialog,which)->{
                if(which==0)openCleanWebViewTest(null,true);
                else if(which==1)openHlsMedia3Control();
            }).setNegativeButton("Отмена",null).show();
    }

    @androidx.media3.common.util.UnstableApi
    private void openHlsMedia3Control(){
        if(isFinishing()||isDestroyed())return;
        final android.app.Dialog panel=new android.app.Dialog(this,android.R.style.Theme_Material_NoActionBar);
        android.widget.LinearLayout content=new android.widget.LinearLayout(this);
        content.setOrientation(android.widget.LinearLayout.VERTICAL);
        android.widget.Button close=new android.widget.Button(this);
        close.setText("Закрыть HLS-тест");
        close.setOnClickListener(v->panel.dismiss());
        content.addView(close,new android.widget.LinearLayout.LayoutParams(-1,-2));
        final androidx.media3.ui.PlayerView view=new androidx.media3.ui.PlayerView(this);
        view.setUseController(true);
        content.addView(view,new android.widget.LinearLayout.LayoutParams(-1,0,1));
        final androidx.media3.exoplayer.ExoPlayer player=new androidx.media3.exoplayer.ExoPlayer.Builder(this)
            .setMediaSourceFactory(new androidx.media3.exoplayer.source.DefaultMediaSourceFactory(this)
                .setLoadErrorHandlingPolicy(new androidx.media3.exoplayer.upstream.DefaultLoadErrorHandlingPolicy(){
                    @Override public long getRetryDelayMsFor(androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy.LoadErrorInfo info){
                        return androidx.media3.common.C.TIME_UNSET;
                    }
                    @Override public androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy.FallbackSelection getFallbackSelectionFor(
                        androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy.FallbackOptions options,
                        androidx.media3.exoplayer.upstream.LoadErrorHandlingPolicy.LoadErrorInfo info){
                        return null;
                    }
                })).build();
        RuFilmDiagnostics.playStage(this,"HLS_MEDIA3_CONTROL_OPEN",null);
        final RuFilmDiagnostics.Session session=RuFilmDiagnostics.attach(this,player);
        player.addListener(new androidx.media3.common.Player.Listener(){
            @Override public void onPlayerError(androidx.media3.common.PlaybackException error){
                Throwable cause=error;
                for(int depth=0;cause!=null&&depth<8;depth++,cause=cause.getCause()){
                    if(cause instanceof androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException){
                        RuFilmDiagnostics.webEvent(MainActivity.this,"HLS_MEDIA3_HTTP_ERROR",((androidx.media3.datasource.HttpDataSource.InvalidResponseCodeException)cause).responseCode,false);
                        break;
                    }
                }
            }
        });
        view.setPlayer(player);
        panel.setContentView(content);
        panel.setOnDismissListener(di->{
            if(session!=null)session.close();
            view.setPlayer(null);
            player.release();
            RuFilmDiagnostics.playStage(MainActivity.this,"HLS_MEDIA3_CONTROL_CLOSE",null);
        });
        panel.show();
        player.setMediaItem(new androidx.media3.common.MediaItem.Builder().setUri(HLS_CONTROL_URL)
            .setMimeType(androidx.media3.common.MimeTypes.APPLICATION_M3U8).build());
        player.prepare();
        player.play();
        view.requestFocus();
    }

    private void openCleanWebViewTest(String address){
        openCleanWebViewTest(address,false);
    }

    private void openCleanWebViewTest(String address,boolean hlsControl){
        if(isFinishing()||isDestroyed())return;
        final android.webkit.WebView probe=new android.webkit.WebView(this);
        android.webkit.WebSettings settings=probe.getSettings();
        settings.setJavaScriptEnabled(true);
        settings.setDomStorageEnabled(true);
        settings.setAllowFileAccess(false);
        settings.setAllowContentAccess(false);
        settings.setMixedContentMode(android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        settings.setMediaPlaybackRequiresUserGesture(true);
        probe.setFocusable(true);
        probe.setFocusableInTouchMode(true);
        final android.app.Dialog panel=new android.app.Dialog(this,android.R.style.Theme_Material_NoActionBar);
        android.widget.LinearLayout content=new android.widget.LinearLayout(this);
        content.setOrientation(android.widget.LinearLayout.VERTICAL);
        android.widget.Button close=new android.widget.Button(this);
        close.setText("Закрыть тест");
        close.setOnClickListener(v->panel.dismiss());
        content.addView(close,new android.widget.LinearLayout.LayoutParams(-1,-2));
        content.addView(probe,new android.widget.LinearLayout.LayoutParams(-1,0,1));
        panel.setContentView(content);
        probe.setWebViewClient(new android.webkit.WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(android.webkit.WebView view,android.webkit.WebResourceRequest request){
                return !"https".equalsIgnoreCase(request.getUrl().getScheme());
            }
            @Override public boolean shouldOverrideUrlLoading(android.webkit.WebView view,String url){
                return !"https".equalsIgnoreCase(android.net.Uri.parse(url).getScheme());
            }
            @Override public void onPageStarted(android.webkit.WebView view,String url,android.graphics.Bitmap icon){
                RuFilmDiagnostics.pageEvent(MainActivity.this,"CLEAN_WEBVIEW_PAGE_START",url);
            }
            @Override public void onPageFinished(android.webkit.WebView view,String url){
                RuFilmDiagnostics.pageEvent(MainActivity.this,"CLEAN_WEBVIEW_PAGE_FINISH",url);
            }
            @Override public void onReceivedHttpError(android.webkit.WebView view,android.webkit.WebResourceRequest request,android.webkit.WebResourceResponse response){
                RuFilmDiagnostics.webEvent(MainActivity.this,"CLEAN_WEBVIEW_HTTP_ERROR",response.getStatusCode(),request.isForMainFrame());
                super.onReceivedHttpError(view,request,response);
            }
            @Override public void onReceivedError(android.webkit.WebView view,android.webkit.WebResourceRequest request,android.webkit.WebResourceError error){
                RuFilmDiagnostics.webEvent(MainActivity.this,"CLEAN_WEBVIEW_RESOURCE_ERROR",error.getErrorCode(),request.isForMainFrame());
                super.onReceivedError(view,request,error);
            }
            @Override public void onReceivedSslError(android.webkit.WebView view,android.webkit.SslErrorHandler handler,android.net.http.SslError error){
                RuFilmDiagnostics.webEvent(MainActivity.this,"CLEAN_WEBVIEW_SSL_ERROR",error.getPrimaryError(),false);
                handler.cancel();
            }
        });
        probe.setWebChromeClient(new android.webkit.WebChromeClient(){
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage message){
                if(hlsControl && message!=null){
                    String value=message.message();
                    if("HLS_TEST_SUPPORTED".equals(value)||"HLS_TEST_UNSUPPORTED".equals(value)||
                        "HLS_TEST_PLAYING".equals(value)||"HLS_TEST_ADVANCING".equals(value)||
                        "HLS_TEST_ERROR".equals(value)){
                        RuFilmDiagnostics.playStage(MainActivity.this,value,null);
                    }
                }
                RuFilmDiagnostics.cleanConsoleEvent(MainActivity.this,message);
                return true;
            }
        });
        panel.setOnDismissListener(di->{
            probe.stopLoading();
            probe.onPause();
            content.removeView(probe);
            probe.destroy();
            RuFilmDiagnostics.playStage(MainActivity.this,"CLEAN_WEBVIEW_CLOSE",null);
        });
        panel.show();
        RuFilmDiagnostics.playStage(this,hlsControl?"HLS_WEBVIEW_CONTROL_OPEN":address==null?"CLEAN_WEBVIEW_CONTROL_OPEN":"CLEAN_WEBVIEW_PAGE_OPEN",null);
        if(hlsControl){
            probe.loadDataWithBaseURL(null,"<!doctype html><html><meta name='viewport' content='width=device-width,initial-scale=1'><body style='background:#151515;color:white;font-family:sans-serif'><h2>Apple Bip Bop HLS</h2><p>Нажмите Play. Штатная поддержка HLS в HTML5 video.</p><video id='test' controls playsinline preload='none' style='width:95%;max-height:70vh'></video><p id='state'></p><script>var v=document.getElementById('test'),s=document.getElementById('state'),done=false;function report(x){s.textContent=x;console.log(x)}report(v.canPlayType('application/vnd.apple.mpegurl')?'HLS_TEST_SUPPORTED':'HLS_TEST_UNSUPPORTED');v.addEventListener('playing',function(){report('HLS_TEST_PLAYING')});v.addEventListener('timeupdate',function(){if(!done&&v.currentTime>2){done=true;report('HLS_TEST_ADVANCING')}});v.addEventListener('error',function(){report('HLS_TEST_ERROR')});v.src='"+HLS_CONTROL_URL+"';</script></body></html>","text/html","UTF-8",null);
        }else if(address==null){
            probe.loadDataWithBaseURL(null,"<!doctype html><html><meta name='viewport' content='width=device-width,initial-scale=1'><body style='background:#151515;color:white;font-family:sans-serif'><h2>MDN MP4</h2><p>Нажмите Play. Контрольный ролик.</p><video controls playsinline preload='metadata' style='width:95%;max-height:70vh' src='https://mdn.github.io/shared-assets/videos/flower.mp4'></video></body></html>","text/html","UTF-8",null);
        }else probe.loadUrl(address);
        probe.requestFocus();
    }

    private void showStandardWebViewAgentTest(){
        if(web==null || nativePlayerLaunching || isFinishing() || isDestroyed()) return;
        galleryDialog().setTitle("Стандартный User-Agent WebView")
            .setMessage("На текущий сеанс вернуть штатный User-Agent Android WebView и обновить страницу. Другие настройки, проверка сертификатов, cookies и фильтры не меняются. После полного перезапуска приложения тест завершается.")
            .setPositiveButton("Проверить",(dialog,which)->{
                if(web==null || nativePlayerLaunching || isFinishing() || isDestroyed()) return;
                try{
                    web.getSettings().setUserAgentString(null);
                    cachedWebViewUserAgent=web.getSettings().getUserAgentString();
                    RuFilmDiagnostics.playStage(MainActivity.this,"WEBVIEW_STANDARD_UA_APPLIED",null);
                    android.util.Log.i("RuFilmTV-DIAG","WEBVIEW_STANDARD_UA_APPLIED");
                    Toast.makeText(this,"Стандартный User-Agent установлен. Откройте страницу заново.",Toast.LENGTH_LONG).show();
                }catch(Exception e){
                    RuFilmDiagnostics.playStage(MainActivity.this,"WEBVIEW_STANDARD_UA_FAILED",null);
                    Toast.makeText(this,"Не удалось применить стандартный User-Agent",Toast.LENGTH_LONG).show();
                }
            }).setNegativeButton("Отмена",null).show();
    }

    private void showHttpsProbe(){
        if(!RuFilmDiagnostics.isRecording(this)){
            Toast.makeText(this,"Сначала начните запись диагностики",Toast.LENGTH_LONG).show();
            return;
        }
        galleryDialog().setTitle("Проверка HTTPS")
            .setMessage("Проверка главной страницы ren.tv стандартным HTTPS-клиентом Android и отдельным WebView, контрольный HTTPS-запрос к example.com. Видео не запускается. Проверка сертификатов не отключается. Результаты сохраняются в локальный журнал.")
            .setPositiveButton("Проверить",(d,w)->HttpsDiagnosticProbe.show(this))
            .setNegativeButton("Отмена",null).show();
    }

    private void showDiagnosticLanTransfer(){
        if(RuFilmDiagnostics.isRecording(this)){
            Toast.makeText(this,"Сначала остановите запись журнала",Toast.LENGTH_LONG).show();
            return;
        }
        if(RuFilmDiagnostics.size(this)==0){
            Toast.makeText(this,"Журнал пуст",Toast.LENGTH_SHORT).show();
            return;
        }
        DiagnosticLanTransfer transfer=null;
        try{
            transfer=DiagnosticLanTransfer.open(this);
            final DiagnosticLanTransfer session=transfer;
            AlertDialog dialog=galleryDialog().setTitle("Передача журнала на ПК")
                .setMessage("Подключите ПК и приставку к одной доверенной локальной сети. Откройте адрес целиком в браузере ПК:\n\n"+session.address()+"\n\nКод: "+session.code()+"\n\nСсылка действует 5 минут или до первого скачивания. Соединение HTTP не зашифровано. Не используйте в публичной сети. Не закрывайте это окно до скачивания.")
                .setNegativeButton("Остановить передачу",null).show();
            dialog.setOnDismissListener(d->session.close());
            session.start(()->runOnUiThread(()->{
                if(dialog.isShowing())dialog.dismiss();
                Toast.makeText(this,session.downloaded()?"Журнал передан":"Передача завершена",Toast.LENGTH_SHORT).show();
            }));
        }catch(Exception e){
            if(transfer!=null)transfer.close();
            Toast.makeText(this,"Не удалось начать передачу. Проверьте Wi-Fi или Ethernet и наличие локального IPv4.",Toast.LENGTH_LONG).show();
        }
    }

    private void startLocalDiagnostics(){
        boolean success=RuFilmDiagnostics.start(this);
        if(success && web!=null){
            try{
                boolean standard=android.webkit.WebSettings.getDefaultUserAgent(this).equals(web.getSettings().getUserAgentString());
                RuFilmDiagnostics.playStage(this,standard?"WEBVIEW_UA_STANDARD":"WEBVIEW_UA_CUSTOM",null);
            }catch(Exception ignored){}
        }
        Toast.makeText(this,success?"Запись начата. Воспроизведите ошибку и вернитесь в диагностику.":"Не удалось начать запись",Toast.LENGTH_LONG).show();
    }

'''
once('    private AlertDialog.Builder galleryDialog(){',methods+'    private AlertDialog.Builder galleryDialog(){')

# Record only numeric status codes and lifecycle; never URLs, request headers or content.
once('            @Override public void onPageStarted(WebView view,String url,Bitmap icon){',
     '            @Override public void onPageStarted(WebView view,String url,Bitmap icon){\n                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_START",url);')
once('            @Override public void onPageFinished(WebView view,String url){',
     '            @Override public void onPageFinished(WebView view,String url){\n                RuFilmDiagnostics.pageEvent(MainActivity.this,"WEB_PAGE_FINISH",url);')
import re
# The explicit REN official embed has its own diagnostic callbacks. Leave
# them alone and preserve the hooks on the existing application's WebView.
def original_client_matches(pattern):
    start=s.find("    private boolean isRenOfficialEmbed(String value) {")
    end=s.find("    private void startNativeFrameSource(int frameIndex, String provider) {")
    clean_start=s.find("    private void openCleanWebViewTest(String address,boolean hlsControl){")
    clean_end=s.find("    private void showStandardWebViewAgentTest(){")
    if not (0<=clean_start<clean_end): raise SystemExit("Clean WebView diagnostic scope missing")
    return [m for m in re.finditer(pattern,s)
            if not (0<=start<end and start<=m.start()<end)
            and not (clean_start<=m.start()<clean_end)]

# Prefer augmenting existing overrides, otherwise install standard callbacks in the main client.
# Match qualified or imported argument types and capture the parameter names, not their values.
for method, types, event, detail, fallback in [
    ("onReceivedSslError", ("WebView", "SslErrorHandler", "SslError"), "WEB_SSL_ERROR",
     "{2}.getPrimaryError(),false",
     '                handler.cancel();'),
    ("onReceivedError", ("WebView", "WebResourceRequest", "WebResourceError"), "WEB_RESOURCE_ERROR",
     "{2}.getErrorCode(),{1}.isForMainFrame()",
     '                super.onReceivedError(view,request,error);'),
    ("onReceivedHttpError", ("WebView", "WebResourceRequest", "WebResourceResponse"), "WEB_HTTP_ERROR",
     "{2}.getStatusCode(),{1}.isForMainFrame()",
     '                super.onReceivedHttpError(view,request,error);'),
]:
    pat=r'(\bvoid\s+'+method+r'\s*\(\s*'+r'\s*,\s*'.join(r'(?:[\w.]+\.)?'+t+r'\s+(\w+)' for t in types)+r'\s*\)\s*\{)'
    matches=original_client_matches(pat)
    if matches:
        for hit in reversed(matches):
            args=hit.groups()[1:]
            line='\n                RuFilmDiagnostics.webEvent(MainActivity.this,"'+event+'",'+detail.format(*args)+');'
            s=s[:hit.end()]+line+s[hit.end():]
    else:
        # The SSL default explicitly cancels, never proceeds on invalid certificates.
        signatures={
            "onReceivedSslError":"android.webkit.WebView view,android.webkit.SslErrorHandler handler,android.net.http.SslError error",
            "onReceivedError":"android.webkit.WebView view,android.webkit.WebResourceRequest request,android.webkit.WebResourceError error",
            "onReceivedHttpError":"android.webkit.WebView view,android.webkit.WebResourceRequest request,android.webkit.WebResourceResponse error",
        }
        addition='            @Override public void '+method+'('+signatures[method]+'){\n'
        addition+='                RuFilmDiagnostics.webEvent(MainActivity.this,"'+event+'",'+detail.format("view","handler" if method=="onReceivedSslError" else "request","error")+');\n'+fallback+'\n            }\n'
        anchor='            @Override public void onPageStarted(WebView view,String url,Bitmap icon){'
        once(anchor,addition+anchor)

# Replace the SSL diagnostic call with certificate metadata (no URL, no subject, no serial).
s,n=re.subn(r'RuFilmDiagnostics\.webEvent\(MainActivity\.this,"WEB_SSL_ERROR",(\w+)\.getPrimaryError\(\),false\);',
            r'RuFilmDiagnostics.sslEvent(MainActivity.this,\1);',s)
if n<1: raise SystemExit("SSL diagnostics hook not found")
# Observe existing playback UI entry points, without modifying their decisions.
for anchor, event in [
    ("    private void startNativeFilmSource(int elementIndex) {", "PLAY_FILM_SOURCE"),
    ("    private void startNativeFrameSource(int frameIndex, String provider) {", "PLAY_FRAME_SOURCE"),
    ("    private void offerMxPlayer(long positionMs) {", "PLAY_NATIVE_OFFER"),
    ("    private boolean launchCapturedMedia() {", "PLAY_NATIVE_ATTEMPT"),
]:
    if s.count(anchor)==1:
        detail = "provider" if event=="PLAY_FRAME_SOURCE" else "null"
        once(anchor,anchor+'\n        RuFilmDiagnostics.playStage(MainActivity.this,"'+event+'",'+detail+');')
    else:
        raise SystemExit("Playback diagnostics anchor missing or ambiguous: "+event)

# Record only severity and a fixed error category, never console text or source ID.
console_pat=r'(\bboolean\s+onConsoleMessage\s*\(\s*(?:android\.webkit\.)?ConsoleMessage\s+(\w+)\s*\)\s*\{)'
console_matches=original_client_matches(console_pat)
if console_matches:
    for hit in reversed(console_matches):
        s=s[:hit.end()]+'\n                RuFilmDiagnostics.consoleEvent(MainActivity.this,'+hit.group(2)+');'+s[hit.end():]
else:
    chrome_matches=original_client_matches(r'new\s+(?:android\.webkit\.)?WebChromeClient\s*\(\s*\)\s*\{')
    if len(chrome_matches)==1:
        hit=chrome_matches[0]
        s=s[:hit.end()]+'''
            @Override public boolean onConsoleMessage(android.webkit.ConsoleMessage message){
                RuFilmDiagnostics.consoleEvent(MainActivity.this,message);
                return super.onConsoleMessage(message);
            }
'''+s[hit.end():]
    else:
        print("Console callback not installed: WebChromeClient anchor unavailable or ambiguous")

# Regression check: the shared main WebView page-state helper must not
# touch the WebView instance from a resource callback.
helper=re.search(r'private void resetCapturedMediaForPageIfNeeded\s*\(\s*\)\s*\{(.*?)(?=\n    private )',s,re.S)
if helper is None or re.search(r'\bweb\s*\.\s*(?:getUrl|getSettings)\s*\(',helper.group(1)):
    raise SystemExit("WebView page-state helper thread regression")
if "String page = cachedWebViewUrl;" not in helper.group(1):
    raise SystemExit("Expected UI-thread page snapshot missing")
# Do not mix main-window diagnostic records into the separate test view.
clean_start=s.index("    private void openCleanWebViewTest(String address,boolean hlsControl){")
clean_end=s.index("    private void showStandardWebViewAgentTest(){")
clean=s[clean_start:clean_end]
if any(x in clean for x in ['"WEB_HTTP_ERROR"', '"WEB_RESOURCE_ERROR"', 'RuFilmDiagnostics.consoleEvent(', 'RuFilmDiagnostics.sslEvent(']):
    raise SystemExit("Duplicate main WebView diagnostic hooks in control view")

# Build368: standard WebView lifecycle and storage/rendering configuration.
# Keep network requests, TLS, access policies, cookies, UA and Media3 unchanged.
init_anchor = 'web=new WebView(this);web.setBackgroundColor(bg);'
if s.count(init_anchor) != 1:
    raise SystemExit("Build368 main WebView initialization anchor missing/ambiguous")
s = s.replace(init_anchor, init_anchor + r"""
        web.getSettings().setDatabaseEnabled(true);
        if (android.os.Build.VERSION.SDK_INT >= 26) {
            web.setRendererPriorityPolicy(android.webkit.WebView.RENDERER_PRIORITY_IMPORTANT, true);
        }
        web.addOnAttachStateChangeListener(new android.view.View.OnAttachStateChangeListener() {
            @Override public void onViewAttachedToWindow(android.view.View v) {
                final android.webkit.WebView attached = (android.webkit.WebView) v;
                attached.post(() -> {
                    if (!attached.isAttachedToWindow()) return;
                    android.util.Log.i("RuFilmTV-DIAG", "WEBVIEW368_ATTACHED hardware="
                        + attached.isHardwareAccelerated() + " layer=" + attached.getLayerType()
                        + " database=" + attached.getSettings().getDatabaseEnabled()
                        + " domStorage=" + attached.getSettings().getDomStorageEnabled());
                });
            }
            @Override public void onViewDetachedFromWindow(android.view.View v) {
                android.util.Log.i("RuFilmTV-DIAG", "WEBVIEW368_DETACHED");
            }
        });
""", 1)
pause_anchor = 'if (nativePlayerLaunching && web != null) web.onPause();'
if s.count(pause_anchor) != 1:
    raise SystemExit("Build368 main WebView pause anchor missing/ambiguous")
s = s.replace(pause_anchor, 'if (web != null) web.onPause();', 1)
if 'if (web != null) web.onResume();' not in s:
    raise SystemExit("Build368 paired WebView resume missing")

# Build371: explicit foreground/focus transitions and no implicit player resume
# following a terminal server rejection. No request identity or policy changes.
import re
resume=re.search(r'((?:public|protected)\s+void\s+onResume\s*\(\s*\)\s*\{)',s)
pause=re.search(r'((?:public|protected)\s+void\s+onPause\s*\(\s*\)\s*\{)',s)
if not resume or not pause: raise SystemExit("Build371 lifecycle anchor missing")
once('    private boolean nativeServerRejectedOnReturn = false;', '''    private boolean nativeServerRejectedOnReturn = false;
    private boolean nativeUiForeground = false;
    private boolean nativeRestoreWebFocus = false;
    private int nativeLifecycleEpoch = 0;''')
resume=re.search(r'((?:public|protected)\s+void\s+onResume\s*\(\s*\)\s*\{)',s)
s=s[:resume.end()]+'''
        nativeUiForeground = true;
        nativeLifecycleEpoch++;
        final int nativeResumeEpoch = nativeLifecycleEpoch;
        final boolean nativeResumeDenied = nativeServerRejectedOnReturn;
        if (nativeRestoreWebFocus && web != null && web.isShown()) web.requestFocus();
        nativeRestoreWebFocus = false;
        android.util.Log.i("RuFilmTV-DIAG", "WEBVIEW371_FOREGROUND denied="+nativeResumeDenied);
'''+s[resume.end():]
pause=re.search(r'((?:public|protected)\s+void\s+onPause\s*\(\s*\)\s*\{)',s)
s=s[:pause.end()]+'''
        nativeUiForeground = false;
        nativeLifecycleEpoch++;
        nativeRestoreWebFocus = web != null && web.hasFocus();
        if (nativeRestoreWebFocus) web.clearFocus();
        android.util.Log.i("RuFilmTV-DIAG", "WEBVIEW371_BACKGROUND");
'''+s[pause.end():]
once('        syncOriginalPlayback(0L, false);\n        applyAudioSyncOffset(getAudioSyncOffsetMs());','''        if (!nativeResumeDenied) syncOriginalPlayback(0L, false);
        else android.util.Log.i("RuFilmTV-DIAG", "MAIN_SERVER_DENIAL automaticResume=false");
        nativeServerRejectedOnReturn = false;
        applyAudioSyncOffset(getAudioSyncOffsetMs());''')
once('''        if (returningFromNativePlayer && web != null && !"VK".equalsIgnoreCase(nativeSelectedProvider)) {
            web.postDelayed(() -> syncOriginalPlayback(0L, false), 350L);
            web.postDelayed(() -> syncOriginalPlayback(0L, false), 1100L);
        }''','''        if (!nativeResumeDenied && returningFromNativePlayer && web != null && !"VK".equalsIgnoreCase(nativeSelectedProvider)) {
            web.postDelayed(() -> {
                if (nativeUiForeground && nativeLifecycleEpoch == nativeResumeEpoch && !nativePlayerLaunching)
                    syncOriginalPlayback(0L, false);
            }, 350L);
            web.postDelayed(() -> {
                if (nativeUiForeground && nativeLifecycleEpoch == nativeResumeEpoch && !nativePlayerLaunching)
                    syncOriginalPlayback(0L, false);
            }, 1100L);
        }''')
p.write_text(s,encoding="utf-8")
print("Opt-in diagnostics menu installed; thread and diagnostic-scope guards passed.")
