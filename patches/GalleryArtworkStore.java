package tv.rufilm.app;
import android.content.Context;
import android.graphics.BitmapFactory;
import org.json.JSONObject;
import java.io.*;
import java.util.*;
import java.util.zip.*;
final class GalleryArtworkStore {
    private static final String PACK="personal-artwork/";
    private static final long LIMIT=600L*1024*1024;
    private static final int FILE_LIMIT=12*1024*1024;
    private static File root(Context c){return new File(c.getFilesDir(),"personal-artwork");}
    private static File idx(Context c){return new File(root(c),"index.json");}
    static long stamp(Context c){return idx(c).lastModified();}
    private static boolean idOk(String id){return id.matches("[a-z0-9-]{1,80}");}
    private static boolean imageOk(String path){return path.matches("images/[a-z0-9-]{1,80}/(?:poster|landscape|backdrop)\\.webp");}
    private static JSONObject json(InputStream in)throws Exception{
        try(InputStream stream=in; ByteArrayOutputStream out=new ByteArrayOutputStream()){
            copy(stream,out,524288);
            return new JSONObject(out.toString("UTF-8"));
        }
    }
    private static long copy(InputStream in,OutputStream out,long limit)throws IOException{
        byte[] b=new byte[65536];long total=0; int n;
        while((n=in.read(b))!=-1){total+=n;if(total>limit)throw new IOException("File too large");out.write(b,0,n);}
        return total;
    }
    private static void put(File file,InputStream in,long limit)throws IOException{
        File parent=file.getParentFile(); if(!parent.isDirectory()&&!parent.mkdirs())throw new IOException("mkdir");
        android.util.AtomicFile af=new android.util.AtomicFile(file);FileOutputStream out=null;
        try(InputStream src=in){out=af.startWrite();copy(src,out,limit);af.finishWrite(out);out=null;}
        finally{if(out!=null)af.failWrite(out);}
    }
    private static JSONObject readIndex(File file)throws Exception{return file.isFile()?json(new FileInputStream(file)):new JSONObject();}
    private static void merge(JSONObject dest,JSONObject source)throws Exception{
        Iterator<String> it=source.keys();while(it.hasNext()){String k=it.next(),id=source.getString(k);if(k.isEmpty()||k.length()>250||!idOk(id))throw new IOException("Invalid title index");if(!dest.has(k))dest.put(k,id);}
    }
    private static void saveIndex(Context c,JSONObject o)throws Exception{
        put(idx(c),new ByteArrayInputStream(o.toString().getBytes("UTF-8")),524288);
    }
    static synchronized void ensure(Context c)throws Exception{
        File base=root(c),marker=new File(base,"bundle-81");
        if(marker.isFile()&&idx(c).isFile())return;
        JSONObject incoming=json(c.getAssets().open(PACK+"index.json"));
        JSONObject combined=readIndex(idx(c));merge(combined,incoming);
        Set<String> ids=new HashSet<>();Iterator<String> it=incoming.keys();while(it.hasNext())ids.add(incoming.getString(it.next()));
        for(String id:ids)for(String role:new String[]{"poster","landscape","backdrop"}){
            if(!idOk(id))throw new IOException("Invalid artwork id");
            String path="images/"+id+"/"+role+".webp";File f=new File(base,path);
            if(!f.isFile())put(f,c.getAssets().open(PACK+path),FILE_LIMIT);
        }
        saveIndex(c,combined);
        put(marker,new ByteArrayInputStream(new byte[]{1}),1);
    }
    static synchronized InputStream index(Context c)throws Exception{
        try{ensure(c);return new FileInputStream(idx(c));}
        catch(Exception e){return c.getAssets().open(PACK+"index.json");}
    }
    static synchronized InputStream open(Context c,String id,String role)throws IOException{
        String path="images/"+id+"/"+role+".webp";if(!imageOk(path))throw new IOException("Invalid artwork path");
        File f=new File(root(c),path);if(f.isFile())return new FileInputStream(f);
        return c.getAssets().open(PACK+path);
    }
    private static void remove(File f){if(f.isDirectory()){File[] a=f.listFiles();if(a!=null)for(File child:a)remove(child);}f.delete();}
    static synchronized int importPack(Context c,InputStream stream)throws Exception{
        ensure(c);File temp=new File(c.getCacheDir(),"artwork-import-"+UUID.randomUUID());
        if(!temp.mkdirs())throw new IOException("Cannot create staging folder");
        try{
            long total=0;Set<String> seen=new HashSet<>();
            try(ZipInputStream z=new ZipInputStream(stream)){
                ZipEntry e;while((e=z.getNextEntry())!=null){
                    String path=e.getName();
                    if(e.isDirectory())continue;
                    if("catalog.json".equals(path))continue;
                    if(!"index.json".equals(path)&&!imageOk(path))throw new IOException("Invalid pack path");
                    if(!seen.add(path)||seen.size()>15001)throw new IOException("Duplicate or too many entries");
                    File f=new File(temp,path); File parent=f.getParentFile();if(!parent.isDirectory()&&!parent.mkdirs())throw new IOException("mkdir");
                    try(FileOutputStream out=new FileOutputStream(f)){total+=copy(z,out,"index.json".equals(path)?524288:FILE_LIMIT);}
                    if(total>LIMIT)throw new IOException("Pack too large");
                    if(imageOk(path)){
                        BitmapFactory.Options o=new BitmapFactory.Options();o.inJustDecodeBounds=true;BitmapFactory.decodeFile(f.getPath(),o);
                        if(o.outWidth<100||o.outHeight<100||o.outWidth>8192||o.outHeight>8192||!"image/webp".equals(o.outMimeType))throw new IOException("Invalid image");
                    }
                    z.closeEntry();
                }
            }
            if(!seen.contains("index.json"))throw new IOException("No index.json");
            JSONObject incoming=readIndex(new File(temp,"index.json"));if(incoming.length()==0)throw new IOException("Empty index");
            Set<String> ids=new HashSet<>();Iterator<String> it=incoming.keys();while(it.hasNext()){String k=it.next(),id=incoming.getString(k);if(k.isEmpty()||k.length()>250||!idOk(id))throw new IOException("Invalid title index");ids.add(id);}
            for(String id:ids)for(String role:new String[]{"poster","landscape","backdrop"})if(!seen.contains("images/"+id+"/"+role+".webp"))throw new IOException("Incomplete artwork: "+id);
            JSONObject combined=readIndex(idx(c));merge(combined,incoming);
            for(String id:ids)for(String role:new String[]{"poster","landscape","backdrop"}){
                String path="images/"+id+"/"+role+".webp";File dest=new File(root(c),path);if(!dest.isFile())put(dest,new FileInputStream(new File(temp,path)),FILE_LIMIT);
            }
            saveIndex(c,combined);return ids.size();
        }finally{remove(temp);}
    }
}
