package tv.rufilm.app;

import java.text.Normalizer;
import java.util.Locale;
import java.util.Map;

final class GalleryArtworkNames {
    private GalleryArtworkNames() {}
    static String normalize(String title) {
        if (title == null) return "";
        return Normalizer.normalize(title, Normalizer.Form.NFKC)
            .toLowerCase(Locale.ROOT).replace('ё','е')
            .replaceAll("[^\\p{L}\\p{Nd}]+", " ").trim();
    }
    static String match(Map<String,String> index, String title) {
        String key = normalize(title);
        String found = index.get(key);
        if (found != null) return found;
        // Only remove explicitly recognized episode/date endings. No fuzzy prefix matching.
        String stripped = key.replaceFirst(" (?:от |выпуск |эфир |выпуск от |эфир от )?\\d{1,2} \\d{1,2} (?:19|20)\\d{2}(?: .*)?$", "")
            .replaceFirst(" (?:новый выпуск|последний выпуск|сегодня)$", "")
            .replaceFirst(" (?:(?:выпуск|серия|эпизод|сезон) \\d+|\\d+ (?:выпуск|серия|эпизод|сезон))$", "");
        return index.get(stripped);
    }
}
