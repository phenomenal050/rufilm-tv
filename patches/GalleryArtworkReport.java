package tv.rufilm.app;
import android.content.Context;
import android.content.SharedPreferences;
import org.json.JSONObject;
import java.io.*;
import java.util.*;
final class GalleryArtworkReport {
    private static final String PREF="gallery_artwork_report_82";
    private static final String[] ROLES={"poster","landscape","backdrop"};
    private static SharedPreferences prefs(Context c){return c.getSharedPreferences(PREF,Context.MODE_PRIVATE);}
    private static String clean(String s){return s==null?"":s.replaceAll("[\\r\\n\\t]+"," ").trim();}
    private static String limited(String s){s=clean(s);return s.length()>300?s.substring(0,300):s;}
    private static String key(String title,String id){
        return id==null?"title:"+GalleryArtworkNames.normalize(title):"id:"+id;
    }
    private static JSONObject row(Context c,String title,String raw,String id,String mode){
        JSONObject o;
        try{o=new JSONObject(prefs(c).getString(key(title,id),"{}"));}
        catch(Exception e){o=new JSONObject();}
        try{
            o.put("title",limited(title));o.put("raw",limited(raw));
            o.put("id",id==null?"":id);o.put("match",mode);
        }catch(Exception ignored){}
        return o;
    }
    static synchronized void inspect(Context c,String title,String raw,String id,String mode,String[] availability){
        try{
            if(GalleryArtworkNames.normalize(title).isEmpty())return;
            JSONObject o=row(c,title,raw,id,mode);
            for(int i=0;i<ROLES.length;i++)o.put(ROLES[i],availability[i]);
            prefs(c).edit().putString(key(title,id),o.toString()).apply();
        }catch(Exception ignored){}
    }
    static synchronized void loaded(Context c,String title,String raw,String id,String mode,String role,String state){
        try{
            if(GalleryArtworkNames.normalize(title).isEmpty())return;
            JSONObject o=row(c,title,raw,id,mode);
            o.put(role+"_load",state);
            if("decoded".equals(state)||"cache".equals(state))o.put(role,"available");
            prefs(c).edit().putString(key(title,id),o.toString()).apply();
        }catch(Exception ignored){}
    }
    static final class Snapshot{
        int total,matched,missing,ambiguous,incomplete,posters,landscapes,backdrops,loaded,failed;
        final List<JSONObject> rows=new ArrayList<>();
        String summary(){
            return "Проверено названий: "+total+"\nНайдено в коллекции: "+matched+"\nБез локального комплекта: "+missing+"\nНеоднозначных: "+ambiguous+"\nНеполных комплектов: "+incomplete+
                "\nПостеры: "+posters+"\nКарточки: "+landscapes+"\nФоны: "+backdrops+
                "\nУспешных загрузок (типы): "+loaded+"\nОшибок загрузки (типы): "+failed;
        }
    }
    static synchronized Snapshot snapshot(Context c){
        Snapshot s=new Snapshot();
        for(Object v:prefs(c).getAll().values()){
            if(!(v instanceof String))continue;
            try{s.rows.add(new JSONObject((String)v));}catch(Exception ignored){}
        }
        s.rows.sort(Comparator.comparing(o->o.optString("title"),String.CASE_INSENSITIVE_ORDER));
        for(JSONObject o:s.rows){
            s.total++;
            if(o.optString("id").isEmpty()){
                if("ambiguous".equals(o.optString("match")))s.ambiguous++;else s.missing++;
                continue;
            }
            s.matched++;
            int n=0,checked=0;
            for(int i=0;i<ROLES.length;i++){
                String role=ROLES[i],status=o.optString(role),load=o.optString(role+"_load");
                if(!status.isEmpty())checked++;
                if("available".equals(status)){n++;if(i==0)s.posters++;else if(i==1)s.landscapes++;else s.backdrops++;}
                if("decoded".equals(load)||"cache".equals(load))s.loaded++;
                else if(!load.isEmpty()&&!"cancelled".equals(load))s.failed++;
            }
            if(checked==3&&n<3)s.incomplete++;
        }
        return s;
    }
    static synchronized File export(Context c)throws IOException{
        Snapshot s=snapshot(c);
        File folder=c.getExternalFilesDir(null);if(folder==null)folder=c.getFilesDir();
        if(!folder.isDirectory()&&!folder.mkdirs())throw new IOException("Cannot create report directory");
        File f=new File(folder,"RuFilmTV-Gallery-Artwork-Report.txt");
        try(Writer w=new OutputStreamWriter(new FileOutputStream(f),"UTF-8")){
            w.write("RuFilmTV Gallery.82 — локальная коллекция изображений\n"+s.summary()+"\n\n");
            w.write("=== НЕТ ЛОКАЛЬНОГО КОМПЛЕКТА — подготовить изображения ===\n");
            for(JSONObject o:s.rows)if(o.optString("id").isEmpty()&&!"ambiguous".equals(o.optString("match")))w.write("- "+o.optString("title")+"\n");
            w.write("\n=== НЕОДНОЗНАЧНОЕ НАЗВАНИЕ — проверить сопоставление ===\n");
            for(JSONObject o:s.rows)if("ambiguous".equals(o.optString("match")))w.write("- "+o.optString("title")+" | "+o.optString("raw")+"\n");
            w.write("\n=== КОМПЛЕКТЫ С ОШИБКАМИ ИЛИ НЕПОЛНЫМИ ФАЙЛАМИ ===\n");
            for(JSONObject o:s.rows)if(!o.optString("id").isEmpty()){
                StringBuilder problems=new StringBuilder();
                for(String role:ROLES){
                    String status=o.optString(role),load=o.optString(role+"_load");
                    if(!status.isEmpty()&&!"available".equals(status))problems.append(role).append(": ").append(status).append("; ");
                    if(!load.isEmpty()&&!"decoded".equals(load)&&!"cache".equals(load)&&!"cancelled".equals(load))problems.append(role).append(" load: ").append(load).append("; ");
                }
                if(problems.length()>0)w.write("- "+o.optString("title")+" | "+problems+"\n");
            }
            w.write("\n=== ВСЕ ПРОВЕРЕННЫЕ НАЗВАНИЯ ===\n");
            w.write("Название | Исходный заголовок | ID | Метод | poster | landscape | backdrop | Загрузка poster | Загрузка landscape | Загрузка backdrop\n");
            for(JSONObject o:s.rows){
                StringBuilder b=new StringBuilder();
                for(String k:new String[]{"title","raw","id","match","poster","landscape","backdrop","poster_load","landscape_load","backdrop_load"}){
                    if(b.length()>0)b.append(" | ");b.append(o.optString(k,"—"));
                }
                w.write(b+"\n");
            }
        }
        return f;
    }
    static synchronized void reset(Context c){prefs(c).edit().clear().apply();}
}
