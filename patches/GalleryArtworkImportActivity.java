package tv.rufilm.app;
import android.app.Activity;
import android.content.Intent;
import android.os.Bundle;
import android.widget.Toast;
public final class GalleryArtworkImportActivity extends Activity {
    @Override public void onCreate(Bundle state){
        super.onCreate(state);
        if(state==null){
            Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("application/zip");
            try{startActivityForResult(i,8101);}catch(Exception e){Toast.makeText(this,"Не найден файловый менеджер",Toast.LENGTH_LONG).show();finish();}
        }
    }
    @Override protected void onActivityResult(int req,int result,Intent data){
        super.onActivityResult(req,result,data);
        if(req!=8101||result!=RESULT_OK||data==null||data.getData()==null){finish();return;}
        android.net.Uri uri=data.getData();
        new Thread(()->{
            String status;
            try(java.io.InputStream in=getContentResolver().openInputStream(uri)){if(in==null)throw new java.io.IOException();status="Импортировано передач: "+GalleryArtworkStore.importPack(this,in);}
            catch(Exception e){status="Не удалось импортировать ZIP. Нужен пакет RuFilmTV с index.json и WebP.";}
            final String message=status;
            runOnUiThread(()->{Toast.makeText(this,message,Toast.LENGTH_LONG).show();finish();});
        },"artwork-import").start();
    }
}
