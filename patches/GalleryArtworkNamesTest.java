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
        clean("Дерзкая 1, 2 серия","Дерзкая");
        clean("Дерзкая 1 и 2 серии","Дерзкая");
        clean("Дерзкая 1, 2, 3 серии смотреть онлайн","Дерзкая");
        clean("Великолепная пятёрка 8-й сезон 90 серия","Великолепная пятёрка");
        clean("Любовь без границ серия 12","Любовь без границ");
        clean("5 минут тишины 6 сезон 1 серия","5 минут тишины");
        clean("60 минут 28.12.2026","60 минут");
        clean("ДНК новый выпуск от 28 декабря","ДНК");
        clean("Брат 2","Брат 2");
        clean("Три кота 5 серия","Три кота");
        clean("Дерзкая S01E02","Дерзкая");
        clean("Один за всех 1, 2 серия","Один за всех");
        clean("Изгой. Рубеж 3 сезон 1 серия","Изгой. Рубеж");
        clean("Изгой Боль 3 сезон все серии 2026","Изгой Боль");
        if(!"изгой".equals(GalleryArtworkNames.subtitleSearch("Изгой. Рубеж")))throw new AssertionError("subtitle with dot");
        if(!"изгой".equals(GalleryArtworkNames.subtitleSearch("Изгой Боль")))throw new AssertionError("subtitle without dot");
        if(!"".equals(GalleryArtworkNames.subtitleSearch("Изгой")))throw new AssertionError("no subtitle");
        if(!"".equals(GalleryArtworkNames.subtitleSearch("5 минут тишины")))throw new AssertionError("no numeric prefix");
        if(GalleryArtworkNames.searchTitleScore("Изгой Рубеж","Изгой. Рубеж",true)!=1000)throw new AssertionError("punctuation exact");
        if(GalleryArtworkNames.searchTitleScore("Изгой. Рубеж","Изгой",true)!=0)throw new AssertionError("base is not identity");
        if(GalleryArtworkNames.searchTitleScore("Изгой. Рубеж","Изгой. Боль",true)!=0)throw new AssertionError("other installment");
        if(GalleryArtworkNames.searchTitleScore("Один за всех","Один",true)!=0)throw new AssertionError("unrelated series");
        if(GalleryArtworkNames.searchTitleScore("Один за всех","Один за",true)!=0)throw new AssertionError("multiword prefix");
        if(GalleryArtworkNames.searchTitleScore("Один","Один за всех",true)!=0)throw new AssertionError("reverse prefix");
        if(GalleryArtworkNames.searchTitleScore(GalleryArtworkNames.searchTitle("Один за всех 1 серия"),"Один за всех",true)!=1000)throw new AssertionError("episode exact match");
        if(GalleryArtworkNames.searchTitleScore("Следопыт","Следопыт",true)!=1000)throw new AssertionError("exact single word");
        if(GalleryArtworkNames.searchTitleScore("Брат 2","Брат",true)!=0)throw new AssertionError("numbered sequel");
        if(GalleryArtworkNames.searchTitleScore("Дерзкая дополнительная подпись","Дерзкая",true)!=0)throw new AssertionError("prefix is not identity");
        if(GalleryArtworkNames.searchTitleScore("Дерзкая","Дерз",true)!=0)throw new AssertionError("partial word");
        if(GalleryArtworkNames.searchTitleScore("Брат 2","Брат",false)!=0)throw new AssertionError("numbered movie");
        if(GalleryArtworkNames.searchTitleScore("Великолепная пятерка","Великолепная пятерка",true)<=GalleryArtworkNames.searchTitleScore("Великолепная пятерка","Великолепная",true))throw new AssertionError("exact priority");
        if(!java.util.Arrays.asList(GalleryArtworkNames.searchTerms("Дерзкая дополнительные слова",true)).contains("Дерзкая"))throw new AssertionError("short query");
    }
    private static void clean(String query,String expected){
        if(!expected.equals(GalleryArtworkNames.searchTitle(query)))throw new AssertionError(query+" -> "+GalleryArtworkNames.searchTitle(query));
    }
    private static void check(Map<String,String> aliases,String query,String expected){
        if(!GalleryArtworkNames.normalize(expected).equals(GalleryArtworkNames.match(aliases,query)))
            throw new AssertionError(query);
    }
}
