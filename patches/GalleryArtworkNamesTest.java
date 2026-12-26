package tv.rufilm.app;
import java.util.HashMap;
import java.util.Map;
public final class GalleryArtworkNamesTest {
    public static void main(String[] args) {
        Map<String,String> aliases=new HashMap<>();
        for(String name:new String[]{"60 минут","Подкаст.Лаб","Звёзды сошлись","Давай поженимся!","ЧП","Своя игра","Человек и закон","Закон и порядок","Синяя птица","Сатья","Квартирный вопрос","Живая еда","Самая полезная программа","Вести","Вести недели","Однажды","Однажды в России"})
            aliases.put(GalleryArtworkNames.normalize(name),GalleryArtworkNames.normalize(name));
        aliases.put(GalleryArtworkNames.normalize("60 ṃинẏƫ"),"60 минут");
        aliases.put(GalleryArtworkNames.normalize("Синяя_nтицa"),"синяя птица");
        check(aliases,"60 ṃинẏƫ 24.12.2026","60 минут");
        check(aliases,"Синяя_nтицa","Синяя птица");
        check(aliases,"Человек и закон","Человек и закон");
        check(aliases,"Закон и порядок","Закон и порядок");
        if(GalleryArtworkNames.match(aliases,"Человек и порядок")!=null)throw new AssertionError("ambiguous");
        check(aliases,"60 минут от 24.12.2026","60 минут");
        check(aliases,"Подкаст Лаб 24.12.2026","Подкаст.Лаб");
        check(aliases,"Звезды сошлись выпуск 2","Звёзды сошлись");
        check(aliases,"Давай поженимся!","Давай поженимся!");
        check(aliases,"ЧП — новый выпуск","ЧП");
        check(aliases,"Своя игра: 3 выпуск","Своя игра");
        check(aliases,"Своя игра 2026 новый выпуск другая тема","Своя игра");
        check(aliases,"Сатья. Нескучная психология 2026","Сатья");
        check(aliases,"Новый выпуск Квартирный вопрос 18.12.2026","Квартирный вопрос");
        check(aliases,"Живая еда с Сергеем Малозёмовым 2026","Живая еда");
        check(aliases,"Самая полезная программа выпуск 42","Самая полезная программа");
        check(aliases,"Вести недели 17 декабря","Вести недели");
        check(aliases,"Однажды в России 9 сезон","Однажды в России");
        if(GalleryArtworkNames.match(aliases,"Сатья и Квартирный вопрос")!=null)
            throw new AssertionError("Ambiguous titles must not match");
        if(GalleryArtworkNames.match(aliases,"Сатьянка")!=null)
            throw new AssertionError("Partial word must not match");
    }
    private static void check(Map<String,String> aliases,String query,String expected){
        if(!GalleryArtworkNames.normalize(expected).equals(GalleryArtworkNames.match(aliases,query)))
            throw new AssertionError(query);
    }
}
