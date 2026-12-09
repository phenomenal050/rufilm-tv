package tv.rufilm.clean;
import java.util.Collections;
public final class DisplayAdFilterTest {
    private static void check(boolean result) { if (!result) throw new AssertionError(); }
    public static void main(String[] args) {
        check(DisplayAdFilter.matches("PAGEAD2.GOOGLESYNDICATION.COM."));
        check(DisplayAdFilter.matches("sub.popads.net"));
        check(!DisplayAdFilter.matches("notpopads.net"));
        check(!DisplayAdFilter.matches("popads.net.example.org"));
        check(!DisplayAdFilter.matches("example.org"));
        check(!DisplayAdFilter.matches(null));
        check(DisplayAdFilter.isMedia("/video.M3U8", Collections.emptyMap()));
        check(DisplayAdFilter.isMedia("/resource", Collections.singletonMap("Range", "bytes=0-")));
        check(DisplayAdFilter.isMedia("/resource", Collections.singletonMap("Accept", "video/mp4")));
        check(!DisplayAdFilter.isMedia("/banner.js", Collections.emptyMap()));
    }
}
