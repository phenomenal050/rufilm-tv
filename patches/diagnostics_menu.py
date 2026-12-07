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
            "О журнале","Передать журнал на ПК","Тест Media3 · H.264 / AAC"};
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
                        .setMessage("Записываются только выбранные события воспроизведения: состояния Media3, параметры дорожек, декодеры, первый кадр, позиция и коды ошибок. URL, заголовки запросов, cookies, токены и системный Logcat не записываются. Журнал хранится на устройстве, не отправляется автоматически. Максимум 256 КБ. После воспроизведения ошибки остановите запись и сохраните или отправьте TXT.")
                        .setPositiveButton("Закрыть",null).show();
                }else if(which==5)showDiagnosticLanTransfer();
                else if(which==6)showLocalCodecTest();
            }).setNegativeButton("Закрыть",null).show();
    }

    private void showLocalCodecTest(){
        galleryDialog().setTitle("Локальный тест Media3")
            .setMessage("Синтетическое видео 1080p, H.264 High, AAC Mono 48 кГц. 20 секунд, движущаяся тестовая таблица и тихий тон. Интернет не требуется. Проверьте изображение, звук и перемотку. Для журнала предварительно начните запись диагностики.")
            .setPositiveButton("Запустить",(d,w)->startActivity(new android.content.Intent(this,LocalCodecTestActivity.class)))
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
        Toast.makeText(this,success?"Запись начата. Воспроизведите ошибку и вернитесь в диагностику.":"Не удалось начать запись",Toast.LENGTH_LONG).show();
    }

'''
once('    private AlertDialog.Builder galleryDialog(){',methods+'    private AlertDialog.Builder galleryDialog(){')
p.write_text(s,encoding="utf-8")
print("Opt-in diagnostics menu installed.")
