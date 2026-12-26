package tv.rufilm.app;
import java.text.Normalizer;
import java.util.*;
final class GalleryArtworkNames {
    private GalleryArtworkNames(){}
    static String normalize(String title){
        if(title==null)return "";
        return Normalizer.normalize(title,Normalizer.Form.NFKC).toLowerCase(Locale.ROOT).replace('ё','е')
            .replaceAll("[^\\p{L}\\p{Nd}]+"," ").trim();
    }
    static final class Match {
        final String id,key,mode;
        Match(String id,String key,String mode){this.id=id;this.key=key;this.mode=mode;}
    }
    private static final class Candidate{
        final String id,key;final int start,end;
        Candidate(String id,String key,int start){this.id=id;this.key=key;this.start=start;this.end=start+key.length();}
    }
    static Match detect(Map<String,String> index,String title){
        String key=normalize(title);
        if(key.isEmpty())return new Match(null,"","empty");
        String original=key;
        for(int i=0;i<5;i++){
            String found=index.get(key);if(found!=null)return new Match(found,key,key.equals(original)?"exact":"episode_suffix");
            String next=key.replaceFirst(" (?:от |выпуск |эфир |выпуск от |эфир от )?\\d{1,2} \\d{1,2} (?:19|20)\\d{2}(?: .*)?$","")
                .replaceFirst(" (?:новый выпуск|последний выпуск|сегодня)$","")
                .replaceFirst(" (?:(?:выпуск|серия|эпизод|сезон) \\d+(?: \\d+)*|\\d+ (?:выпуск|серия|эпизод|сезон))$","");
            if(next.equals(key))break;key=next;
        }
        // Only complete words; prefer a longer title containing a shorter one.
        // Unrelated equally plausible titles are intentionally not guessed.
        String haystack=" "+original+" ";
        List<Candidate> candidates=new ArrayList<>();
        for(Map.Entry<String,String> entry:index.entrySet()){
            String phrase=entry.getKey();
            if(phrase.isEmpty())continue;
            String needle=" "+phrase+" ";
            for(int off=0;(off=haystack.indexOf(needle,off))>=0;off++){
                candidates.add(new Candidate(entry.getValue(),phrase,off));
            }
        }
        List<Candidate> maximal=new ArrayList<>();
        for(Candidate a:candidates){
            boolean contained=false;
            for(Candidate b:candidates)if(a!=b&&b.start<=a.start&&b.end>=a.end&&b.key.length()>a.key.length()){contained=true;break;}
            if(!contained)maximal.add(a);
        }
        Candidate best=null;
        for(Candidate c:maximal){
            if(best!=null&&!best.id.equals(c.id))return new Match(null,"","ambiguous");
            if(best==null||c.key.length()>best.key.length())best=c;
        }
        return best==null?new Match(null,"","no_match"):new Match(best.id,best.key,"title_phrase");
    }
    static String match(Map<String,String> index,String title){return detect(index,title).id;}
}
