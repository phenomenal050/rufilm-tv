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
    // One title parser for all artwork sources and both aspect ratios.
    private static final String NUMBER="\\d{1,4}(?:\\s*[-–—]?\\s*(?:я|й|ая|ый|ой|е|ые|х))?";
    private static final String NUMBERS=NUMBER+"(?:\\s*(?:[,;/+&–—-]|и)\\s*"+NUMBER+")*";
    private static final String UNIT="(?:сезон(?:а|ов|ы)?|сери(?:я|и|й|ю|ями)|выпуск(?:а|ов|и)?|эпизод(?:а|ов|ы)?)";
    static String searchTitle(String raw){
        if(raw==null)return "";
        String title=Normalizer.normalize(raw,Normalizer.Form.NFKC).trim();
        String boundary="[\\s.,:;!?(\\[«–—-]+", end="(?=$|[^\\p{L}\\p{Nd}])";
        title=title.replaceFirst("(?iu)"+boundary+NUMBERS+"\\s*"+UNIT+end+".*$","");
        title=title.replaceFirst("(?iu)"+boundary+UNIT+"\\s*№?\\s*"+NUMBERS+end+".*$","");
        title=title.replaceFirst("(?iu)"+boundary+"s\\s*\\d+\\s*e\\s*\\d+"+end+".*$","");
        title=title.replaceFirst("(?iu)"+boundary+"(?:(?:выпуск|эфир)\\s+)?(?:от\\s+)?\\d{1,2}[./-]\\d{1,2}[./-](?:19|20)\\d{2}"+end+".*$","");
        title=title.replaceFirst("(?iu)"+boundary+"(?:от\\s+)?\\d{1,2}\\s+(?:января|февраля|марта|апреля|мая|июня|июля|августа|сентября|октября|ноября|декабря)"+end+".*$","");
        title=title.replaceFirst("(?iu)"+boundary+"(?:все\\s+серии|нов(?:ый\\s+выпуск|ая\\s+серия)|последн(?:ий\\s+выпуск|яя\\s+серия)|смотреть\\s+онлайн|смотрите\\s+онлайн|в\\s+хорошем\\s+качестве)"+end+".*$","");
        title=title.replaceFirst("(?iu)\\s+(?:Full\\s*HD|HD|1080p|720p|4K)\\s*$","");
        title=title.replaceFirst("[\\s:;–—-]+$","").trim();
        return title.isEmpty()?raw.trim():title;
    }
    static int searchTitleScore(String heading,String candidate,boolean episodic){
        String title=normalize(heading), c=normalize(candidate);
        if(title.isEmpty()||c.isEmpty())return 0;
        // Search terms may be abbreviated, but accepting artwork requires
        // equality of the complete normalized title or a provider-supplied alias.
        return title.equals(c)?1000:0;
    }
    // Short query for candidate retrieval only; never for title scoring.
    static String subtitleSearch(String cleaned){
        String name=cleaned==null?"":cleaned.trim();
        String full=normalize(name);
        if(full.indexOf(' ')<0)return "";
        String[] parts=name.split("\\.\\s+|\\s*:\\s*|\\s+[–—-]\\s+",2);
        String base=parts.length==2?normalize(parts[0]):full.substring(0,full.indexOf(' '));
        return base.length()>=4&&base.matches("[\\p{L} ]+")&&!base.equals(full)?base:"";
    }
    static String[] searchTerms(String cleaned,boolean episodic){
        String name=cleaned==null?"":cleaned.trim();
        LinkedHashSet<String> terms=new LinkedHashSet<>();
        if(name.isEmpty())return new String[0];
        terms.add(name);
        String shortName=name.replaceFirst("\\s*[:;]\\s*.+$|\\s+[–—-]\\s+.+$","").trim();
        if(!shortName.equals(name)&&shortName.length()>=3)terms.add(shortName);
        if(episodic){
            String noNumbers=name.replaceFirst("\\s+\\d+(?:\\s*[,–—-]\\s*\\d+)*$","").trim();
            if(noNumbers.length()>=3)terms.add(noNumbers);
        }
        String[] words=name.split("\\s+");
        if(words.length>2&&terms.size()<3){
            String prefix=String.join(" ",Arrays.copyOf(words,Math.min(3,words.length-1)));
            if(prefix.length()>=5)terms.add(prefix);
        }
        if(terms.size()<3&&words.length>1&&words[0].length()>=3&&(episodic||!words[1].matches("\\d+")))terms.add(words[0]);
        return terms.toArray(new String[0]);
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
        String direct=index.get(original);if(direct!=null)return new Match(direct,original,"exact");
        String cleaned=normalize(searchTitle(title));
        String cleanId=index.get(cleaned);if(cleanId!=null)return new Match(cleanId,cleaned,"episode_suffix");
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
