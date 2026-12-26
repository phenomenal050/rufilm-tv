package tv.rufilm.app;
import java.text.Normalizer;
import java.util.Locale;
import java.util.Map;
final class GalleryArtworkNames {
    private GalleryArtworkNames(){}
    static String normalize(String title) {
        if(title==null)return "";
        return Normalizer.normalize(title,Normalizer.Form.NFKC).toLowerCase(Locale.ROOT).replace('ё','е')
            .replaceAll("[^\\p{L}\\p{Nd}]+"," ").trim();
    }
    static String match(Map<String,String> index,String title) {
        String key=normalize(title);
        for(int i=0;i<5;i++){
            String found=index.get(key); if(found!=null)return found;
            String next=key.replaceFirst(" (?:от |выпуск |эфир |выпуск от |эфир от )?\\d{1,2} \\d{1,2} (?:19|20)\\d{2}(?: .*)?$","")
                .replaceFirst(" (?:новый выпуск|последний выпуск|сегодня)$","")
                .replaceFirst(" (?:(?:выпуск|серия|эпизод|сезон) \\d+(?: \\d+)*|\\d+ (?:выпуск|серия|эпизод|сезон))$","");
            if(next.equals(key))break;key=next;
        }
        return index.get(key);
    }
}
