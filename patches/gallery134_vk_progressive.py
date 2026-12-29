#!/usr/bin/env python3
"""Gallery 134: isolated VK full-file MP4 detection and independent public validation."""
from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding="utf-8")
def once(a,b):
    global s
    if s.count(a)!=1:
        raise SystemExit("Gallery134 anchor missing/ambiguous: "+a[:120]+" count="+str(s.count(a)))
    s=s.replace(a,b,1)

# Delay only the split-source offer, allowing an independently validated full file to win.
once('        if (System.currentTimeMillis() > mxPlayIntentUntil || mxOfferTriggered) return;\n        synchronized (mediaCaptureLock) {',
'''        if (System.currentTimeMillis() > mxPlayIntentUntil || mxOfferTriggered) return;
        synchronized (mediaCaptureLock) {
            if("VK".equalsIgnoreCase(nativeSelectedProvider)&&capturedOkId!=null&&
                capturedOkVideoUrl!=null&&capturedOkAudioUrl!=null&&nativeVkMetadataUrl.isEmpty()&&
                gallery135WaitForFullFile())return;''')

# Existing chunk recognizer intentionally requires bytes. A complete MP4 is not a chunk.
once('        if(vkRequest && !okChunk && considerGallery137PublicDash(request))return;',
'''        if(vkRequest && gallery134IsFullMp4Shape(url)){
            if("GET".equalsIgnoreCase(request.getMethod()))considerGallery134FullMp4(url,requestReferer);
            return;
        }
        if(vkRequest && !okChunk && considerGallery137PublicDash(request))return;''')

anchor='    private boolean isNativeVkPublicMediaUrl(String value) {'
methods=r'''    // Guarded by mediaCaptureLock. Each isolated selection has its own bounded grace period.
    private String gallery135Selection="";
    private long gallery135GraceUntil=0L;
    private long gallery135ProbeUntil=0L;
    private int gallery135Pending=0;
    private void gallery135ResetIfNeeded(String token){
        if(!token.equals(gallery135Selection)){
            gallery135Selection=token;
            gallery135GraceUntil=0L;
            gallery135ProbeUntil=0L;
            gallery135Pending=0;
        }
    }
    private boolean gallery135WaitForFullFile(){
        final String token=nativeVkSelectionToken;
        if(token.isEmpty()||!nativeVkFrameIsolated)return false;
        gallery135ResetIfNeeded(token);
        long now=android.os.SystemClock.elapsedRealtime();
        if(gallery135GraceUntil==0L){
            gallery135GraceUntil=now+4000L;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY135_VK_FULL_FILE_GRACE");
            new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
                if(token.equals(nativeVkSelectionToken))maybeOfferMxPlayer(0L);
            },4100L);
        }
        return now<gallery135GraceUntil||(gallery135Pending>0&&now<gallery135ProbeUntil);
    }

    private boolean gallery134IsFullMp4Shape(String value){
        if(value==null||value.isEmpty())return false;
        try{
            Uri u=Uri.parse(value);
            String h=u.getHost()==null?"":u.getHost().toLowerCase(java.util.Locale.ROOT);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getUserInfo()==null&&
                (u.getPort()==-1||u.getPort()==443)&&(h.matches("vkvd[0-9]+[.]okcdn[.]ru")||
                    h.matches("vk[0-9]+-[0-9]+[.]vkuser[.]net"))&&
                "/".equals(u.getPath())&&u.getFragment()==null&&
                "4".equals(u.getQueryParameter("type"))&&u.getQueryParameter("bytes")==null&&
                u.getQueryParameter("range")==null&&u.getQueryParameter("id")!=null&&
                !u.getQueryParameter("id").isEmpty();
        }catch(Exception ignored){return false;}
    }

    // Only consider a complete file advertised during an explicitly selected, isolated
    // embed session. Never construct a new URL or reuse a URL from a diagnostic file.
    private void considerGallery134FullMp4(String url,String referer){
        final String selection=nativeVkSelectionToken,embed=nativeVkSelectedEmbed,page=nativeVkSelectionPage;
        if(!nativeVkConnectionOpen()||selection.isEmpty()||nativeVkHandoffStarted||!nativeVkFrameIsolated||
                !java.util.Objects.equals(page,cachedWebViewUrl)||!isNativeVkEmbed(embed)||referer==null||
                System.currentTimeMillis()>mxPlayIntentUntil||!isNativeVkPublicMediaUrl(url))return;
        try{
            Uri a=Uri.parse(embed),b=Uri.parse(referer);
            if(!"https".equalsIgnoreCase(b.getScheme())||b.getUserInfo()!=null||
                (b.getPort()!=-1&&b.getPort()!=443)||!java.util.Objects.equals(a.getHost(),b.getHost()))return;
            String path=b.getPath();
            boolean originOnly=(path==null||path.isEmpty()||"/".equals(path))&&
                b.getEncodedQuery()==null&&b.getFragment()==null;
            boolean fullMatch=isNativeVkEmbed(referer)&&
                java.util.Objects.equals(a.getQueryParameter("oid"),b.getQueryParameter("oid"))&&
                java.util.Objects.equals(a.getQueryParameter("id"),b.getQueryParameter("id"));
            if(!originOnly&&!fullMatch)return;
        }catch(Exception ignored){return;}
        synchronized(nativeVkPublicChecks){
            if(!selection.equals(nativeVkSelectionToken)||nativeVkPublicChecks.size()>=3||
                !nativeVkPublicChecks.add(url))return;
        }
        final long generation=mediaCaptureGeneration;
        synchronized(mediaCaptureLock){
            if(!selection.equals(nativeVkSelectionToken))return;
            gallery135ResetIfNeeded(selection);
            gallery135Pending++;
            if(gallery135ProbeUntil==0L)gallery135ProbeUntil=android.os.SystemClock.elapsedRealtime()+12000L;
        }
        new android.os.Handler(android.os.Looper.getMainLooper()).postDelayed(()->{
            if(selection.equals(nativeVkSelectionToken))maybeOfferMxPlayer(0L);
        },12100L);
        android.util.Log.i("RuFilmTV-DIAG","GALLERY134_VK_FULL_MP4_CANDIDATE type=4");
        android.util.Log.i("RuFilmTV-DIAG","GALLERY146_VK_TYPE4_CANDIDATE host="+Uri.parse(url).getHost());
        new Thread(()->{
            final boolean valid=gallery134ValidateFullMp4(url);
            // A type=4 hint alone is not a media format. Preserve the validated
            // DASH path for a newly recognized CDN if MP4 validation fails.
            final boolean dash=!valid&&selection.equals(nativeVkSelectionToken)&&
                generation==mediaCaptureGeneration&&nativeVkConnectionOpen()&&
                Uri.parse(url).getHost().toLowerCase(java.util.Locale.ROOT).matches("vk[0-9]+-[0-9]+[.]vkuser[.]net")&&
                validateNativeVkDash(url,null,true);
            runOnUiThread(()->{
                synchronized(mediaCaptureLock){
                    if(selection.equals(gallery135Selection)&&gallery135Pending>0)gallery135Pending--;
                }
                if(!valid&&!dash){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY135_VK_FULL_FILE_NOT_VALIDATED");
                    if(selection.equals(nativeVkSelectionToken))maybeOfferMxPlayer(0L);
                    return;
                }
                if(web==null||isFinishing()||isDestroyed()||nativePlayerLaunching||
                    nativeVkHandoffStarted||!nativeVkConnectionOpen()||!nativeVkFrameIsolated||
                    !selection.equals(nativeVkSelectionToken)||generation!=mediaCaptureGeneration||
                    !"VK".equalsIgnoreCase(nativeSelectedProvider)||
                    !java.util.Objects.equals(page,web.getUrl())||!nativeVkMetadataUrl.isEmpty())return;
                if(dash){
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY146_VK_TYPE4_DASH_VALIDATED");
                    publishNativeVkSource(new NativeVkSource(url,"application/dash+xml"),embed,page,null);
                }else{
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY135_VK_PUBLIC_FULL_FILE_PREFERRED");
                    android.util.Log.i("RuFilmTV-DIAG","GALLERY134_VK_FULL_MP4_READY");
                    publishNativeVkSource(new NativeVkSource(url,"video/mp4"),embed,page,null);
                }
            });
        },"RuFilmTV-VKFullMp4").start();
    }

    // Independent public check: no cookies, authorization, copied browser headers,
    // URL rewrites or redirects. Accept only a genuine, bounded MP4 byte-range.
    private boolean gallery134ValidateFullMp4(String url){
        javax.net.ssl.HttpsURLConnection c=null;
        try{
            if(!gallery134IsFullMp4Shape(url)||java.net.CookieHandler.getDefault()!=null)return false;
            c=(javax.net.ssl.HttpsURLConnection)new java.net.URL(url).openConnection();
            c.setInstanceFollowRedirects(false);
            c.setUseCaches(false);
            c.setRequestProperty("User-Agent","RuFilmTV/4.3.151");
            c.setConnectTimeout(8000);
            c.setReadTimeout(8000);
            c.setRequestProperty("Accept","video/mp4");
            c.setRequestProperty("Accept-Encoding","identity");
            c.setRequestProperty("Range","bytes=0-4095");
            int code=c.getResponseCode();
            String type=c.getContentType(),cache=c.getHeaderField("Cache-Control"),
                range=c.getHeaderField("Content-Range");
            String policy=cache==null?"":cache.toLowerCase(java.util.Locale.ROOT);
            boolean publicResponse=java.util.Arrays.asList(policy.replace(" ","").split(",")).contains("public")&&
                !policy.contains("private")&&!policy.contains("no-store")&&c.getHeaderField("Set-Cookie")==null;
            boolean mp4=type!=null&&"video/mp4".equalsIgnoreCase(type.split(";",2)[0].trim());
            android.util.Log.i("RuFilmTV-DIAG","GALLERY134_VK_FULL_MP4_RESPONSE status="+code+
                " mp4="+mp4+" public="+publicResponse+" rangePresent="+(range!=null));
            // Cache policy describes caching, not whether the anonymous request succeeded.
            // Require a successful bounded response and no authentication challenge.
            if(code!=206||!mp4||range==null||
                c.getHeaderField("WWW-Authenticate")!=null||
                c.getHeaderField("Proxy-Authenticate")!=null)return false;
            android.util.Log.i("RuFilmTV-DIAG","GALLERY145_MP4_ANONYMOUS_RANGE accepted=true cachePublic="+publicResponse);
            java.util.regex.Matcher m=java.util.regex.Pattern.compile("(?i)^bytes 0-([0-9]+)/([0-9]+)$").matcher(range.trim());
            if(!m.matches())return false;
            long end=Long.parseLong(m.group(1)),total=Long.parseLong(m.group(2));
            if(end<11||end>4095||total<=end)return false;
            byte[] prefix=new byte[12];
            int offset=0;
            try(java.io.InputStream in=c.getInputStream()){
                while(offset<prefix.length){
                    int n=in.read(prefix,offset,prefix.length-offset);
                    if(n<=0)return false;
                    offset+=n;
                }
            }
            boolean ftyp=prefix[4]=='f'&&prefix[5]=='t'&&prefix[6]=='y'&&prefix[7]=='p';
            android.util.Log.i("RuFilmTV-DIAG","GALLERY134_VK_FULL_MP4_VALIDATED ftyp="+ftyp+" totalBytes="+total);
            return ftyp;
        }catch(Exception e){
            android.util.Log.i("RuFilmTV-DIAG","GALLERY134_VK_FULL_MP4_REJECT "+e.getClass().getSimpleName());
            return false;
        }finally{if(c!=null)c.disconnect();}
    }

'''
once(anchor,methods+anchor)
p.write_text(s,encoding="utf-8")
print("Gallery134: validated public full-file VK MP4 path added.")
