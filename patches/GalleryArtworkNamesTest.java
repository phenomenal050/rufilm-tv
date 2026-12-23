package tv.rufilm.app;
import java.util.HashMap;
import java.util.Map;
public final class GalleryArtworkNamesTest {
    public static void main(String[] args) {
        Map<String,String> aliases=new HashMap<>();
        for(String name:new String[]{"60 минут","Подкаст.Лаб","Звёзды сошлись","Давай поженимся!","ЧП","Своя игра"})
            aliases.put(GalleryArtworkNames.normalize(name),GalleryArtworkNames.normalize(name));
        check(aliases,"60 минут от 24.12.2026","60 минут");
        check(aliases,"Подкаст Лаб 24.12.2026","Подкаст.Лаб");
        check(aliases,"Звезды сошлись выпуск 2","Звёзды сошлись");
        check(aliases,"Давай поженимся!","Давай поженимся!");
        check(aliases,"ЧП — новый выпуск","ЧП");
        check(aliases,"Своя игра: 3 выпуск","Своя игра");
        if(GalleryArtworkNames.match(aliases,"Своя игра другая программа")!=null)
            throw new AssertionError("Unexpected prefix match");
    }
    private static void check(Map<String,String> aliases,String query,String expected){
        if(!GalleryArtworkNames.normalize(expected).equals(GalleryArtworkNames.match(aliases,query)))
            throw new AssertionError(query);
    }
}
