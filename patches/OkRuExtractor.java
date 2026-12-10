package tv.rufilm.app;

import android.net.Uri;
import android.text.TextUtils;
import android.util.Log;
import android.webkit.CookieManager;
import org.json.JSONArray;
import org.json.JSONObject;
import org.json.JSONTokener;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.Map;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Focused Android port of yt-dlp's OdnoklassnikiIE page/metadata extraction flow. */
public final class OkRuExtractor {
    private static final String TAG = "RuFilmTV-OKExtractor";
    private static final int MAX_BYTES = 4 * 1024 * 1024;
    public static final class Result {
        public final String url, mimeType, title, provider;
        public final int formatCount;
        Result(String u, String m, String t, String p, int n) {
            url=u; mimeType=m; title=t; provider=p; formatCount=n;
        }
    }
    private OkRuExtractor() {}

    public static Result extract(String suppliedUrl, Map<String,String> headers) {
        try {
            String pageUrl = normalize(suppliedUrl);
            if (pageUrl == null) return null;
            String html = request(pageUrl, "GET", null, headers, headers == null ? null : headers.get("Referer"));
            if (TextUtils.isEmpty(html)) return null;
            JSONObject player = findPlayer(html);
            if (player == null) { Log.w(TAG, "No parseable data-options"); return null; }
            JSONObject flash = asObject(player.opt("flashvars"));
            if (flash == null) { Log.w(TAG, "No flashvars"); return null; }
            JSONObject metadata = asObject(flash.opt("metadata"));
            if (metadata == null) {
                String metadataUrl = flash.optString("metadataUrl", "");
                if (metadataUrl.isEmpty()) return null;
                metadataUrl = Uri.decode(metadataUrl);
                metadataUrl = new URL(new URL(pageUrl), metadataUrl).toExternalForm();
                String location = flash.optString("location", "");
                String body = location.isEmpty() ? "" : "st.location=" + URLEncoder.encode(location, "UTF-8");
                String json = request(metadataUrl, "POST", body, headers, pageUrl);
                if (TextUtils.isEmpty(json)) return null;
                metadata = asObject(new JSONTokener(json).nextValue());
            }
            if (metadata == null) return null;
            JSONObject movie = metadata.optJSONObject("movie");
            String title = movie == null ? "" : movie.optString("title", "");
            String provider = metadata.optString("provider", "");
            JSONArray videos = metadata.optJSONArray("videos");
            int count = videos == null ? 0 : videos.length();

            // Prefer a muxed MP4 to avoid the separate signed A/V chunk pairing.
            String mp4 = null; int best = Integer.MIN_VALUE;
            if (videos != null) for (int i=0; i<videos.length(); i++) {
                JSONObject f = videos.optJSONObject(i);
                if (f == null) continue;
                String u = f.optString("url", "");
                if (!http(u)) continue;
                int score = quality(f.optString("name", ""), u);
                if (mp4 == null || score > best) { mp4=u; best=score; }
            }
            if (mp4 != null) return chosen(mp4, "video/mp4", title, provider, count);

            String hls = first(metadata.optString("hlsManifestUrl", ""), metadata.optString("ondemandHls", ""));
            if (http(hls)) return chosen(hls, "application/x-mpegURL", title, provider, count);
            String dash = metadata.optString("ondemandDash", "");
            if (http(dash)) return chosen(dash, "application/dash+xml", title, provider, count);
            String webm = metadata.optString("metadataWebmUrl", "");
            if (http(webm)) return chosen(webm, "video/webm", title, provider, count);
            Log.w(TAG, "No external format; embedded DASH=" + !TextUtils.isEmpty(metadata.optString("metadataEmbedded", "")));
            return null;
        } catch (Exception e) {
            Log.w(TAG, "Extraction failed: " + e.getClass().getSimpleName() + ": " + e.getMessage());
            return null;
        }
    }

    private static Result chosen(String url, String mime, String title, String provider, int count) {
        Log.i(TAG, "Selected " + mime + " host=" + Uri.parse(url).getHost() + " directFormats=" + count);
        return new Result(url, mime, title, provider, count);
    }
    private static JSONObject findPlayer(String html) {
        Matcher m = Pattern.compile("data-options\\s*=\\s*([\"'])(.*?)\\1", Pattern.CASE_INSENSITIVE|Pattern.DOTALL).matcher(html);
        while (m.find()) try {
            JSONObject o = new JSONObject(unescape(m.group(2)));
            if (o.has("flashvars") || o.has("isExternalPlayer")) return o;
        } catch (Exception ignored) {}
        return null;
    }
    private static JSONObject asObject(Object o) {
        if (o instanceof JSONObject) return (JSONObject)o;
        if (o instanceof String) try { return new JSONObject((String)o); } catch (Exception ignored) {}
        return null;
    }
    private static String request(String address, String method, String body, Map<String,String> headers, String referer) throws Exception {
        HttpURLConnection c=(HttpURLConnection)new URL(address).openConnection();
        try {
            c.setInstanceFollowRedirects(true); c.setConnectTimeout(15000); c.setReadTimeout(20000);
            c.setUseCaches(false); c.setRequestMethod(method);
            c.setRequestProperty("Accept","application/json,text/html,*/*");
            c.setRequestProperty("Accept-Encoding","identity");
            if(headers!=null) for(Map.Entry<String,String> h:headers.entrySet()) {
                if(h.getKey()==null||h.getValue()==null) continue;
                String k=h.getKey().toLowerCase(Locale.ROOT);
                if(k.equals("host")||k.equals("content-length")||k.equals("connection")||k.equals("accept-encoding")) continue;
                c.setRequestProperty(h.getKey(),h.getValue());
            }
            try {
                String scopedCookie = CookieManager.getInstance().getCookie(address);
                if (scopedCookie != null && !scopedCookie.isEmpty()) c.setRequestProperty("Cookie", scopedCookie);
            } catch (Exception ignored) { }
            if(!TextUtils.isEmpty(referer)) {
                c.setRequestProperty("Referer",referer);
                Uri r=Uri.parse(referer);
                if(r.getScheme()!=null&&r.getAuthority()!=null)c.setRequestProperty("Origin",r.getScheme()+"://"+r.getAuthority());
            }
            if("POST".equals(method)) {
                byte[] data=(body==null?"":body).getBytes(StandardCharsets.UTF_8);
                c.setDoOutput(true); c.setRequestProperty("Content-Type","application/x-www-form-urlencoded; charset=UTF-8");
                c.setFixedLengthStreamingMode(data.length);
                try(OutputStream out=c.getOutputStream()){out.write(data);}
            }
            int status=c.getResponseCode();
            InputStream in=status>=200&&status<400?c.getInputStream():c.getErrorStream();
            if(in==null){Log.w(TAG,"HTTP "+status+" host="+Uri.parse(address).getHost());return null;}
            try(InputStream stream=in;ByteArrayOutputStream out=new ByteArrayOutputStream()) {
                byte[] b=new byte[16384];int total=0,n;
                while((n=stream.read(b))!=-1){total+=n;if(total>MAX_BYTES)throw new IllegalStateException("response too large");out.write(b,0,n);}
                if(status<200||status>=300){Log.w(TAG,"HTTP "+status+" host="+Uri.parse(address).getHost());return null;}
                return new String(out.toByteArray(),StandardCharsets.UTF_8);
            }
        } finally { c.disconnect(); }
    }
    private static String normalize(String value) {
        if(!http(value))return null;
        Uri u=Uri.parse(value);String h=u.getHost(),p=u.getPath();
        String host = h == null ? "" : h.toLowerCase(Locale.ROOT);
        if(!(host.equals("ok.ru")||host.endsWith(".ok.ru")||host.equals("odnoklassniki.ru")||host.endsWith(".odnoklassniki.ru")))return null;
        return p!=null&&p.matches("(?i).*/video(?:embed)?/[0-9-]+/?")?value:null;
    }
    private static boolean http(String s){return s!=null&&(s.startsWith("https://")||s.startsWith("http://"));}
    private static String unescape(String s) {
        String v=s;
        for(int i=0;i<2;i++)v=v.replace("&quot;","\"").replace("&#34;","\"").replace("&#x22;","\"")
            .replace("&apos;","'").replace("&#39;","'").replace("&lt;","<").replace("&gt;",">").replace("&#x2F;","/").replace("&amp;","&");
        return v;
    }
    private static int quality(String name, String url) {
        int score = 0;
        Matcher resolution = Pattern.compile("(\\d{3,4})").matcher(name == null ? "" : name);
        while (resolution.find()) try { score = Math.max(score, Integer.parseInt(resolution.group(1))); } catch (Exception ignored) { }
        String combined = (name == null ? "" : name) + " " + (url == null ? "" : url);
        Matcher type = Pattern.compile("(?:type[/=])(\\d)").matcher(combined);
        if (type.find()) {
            String[] order = {"4", "0", "1", "2", "3", "5", "6", "7"};
            for (int i = 0; i < order.length; i++) if (order[i].equals(type.group(1))) score = Math.max(score, 10000 + i);
        }
        return score;
    }
    private static String first(String a,String b){return !TextUtils.isEmpty(a)?a:b;}
}
