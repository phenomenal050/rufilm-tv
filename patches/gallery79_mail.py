#!/usr/bin/env python3
"""Gallery 79: official My.Mail.ru embed and explicit public DASH playback only."""
import sys
from pathlib import Path

main_path=Path(sys.argv[1])
native_path=main_path.with_name("NativePlayerActivity.java")
main=main_path.read_text()
native=native_path.read_text()

def once(s, old, new):
    assert s.count(old)==1, f"expected one anchor: {old[:100]!r}, got {s.count(old)}"
    return s.replace(old,new,1)

main=once(main, "var p=(h==='rutube.ru'||h==='www.rutube.ru')", "var p=(h==='my.mail.ru'&&z.protocol==='https:'&&/^(?:[/]video[/]embed[/][0-9]+|[/]v[/][A-Za-z0-9_.-]+[/]video[/]embed[/][A-Za-z0-9_.-]+[/][0-9]+)[/]?$/.test(z.pathname))?'Мой Мир':(h==='rutube.ru'||h==='www.rutube.ru')")
main=once(main, 'if ("RUTUBE".equals(provider)) {', '''if ("Мой Мир".equals(provider)) {
                            galleryOpenMailChoice(frameSource);
                            return;
                        }
                        if ("RUTUBE".equals(provider)) {''')
main=once(main, 'String[] priority={"Alloha","OK.ru","VK","PeerTube","RUTUBE"};', 'String[] priority={"Alloha","OK.ru","VK","Мой Мир","PeerTube","RUTUBE"};')
main=once(main, '    private void galleryOpenOfficialProvider(String source,boolean vk) {', '''    private boolean galleryMailEmbed(String source){
        try{
            java.net.URI u=new java.net.URI(source);
            return "https".equalsIgnoreCase(u.getScheme())&&"my.mail.ru".equalsIgnoreCase(u.getHost())&&
                u.getRawUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&
                u.getPath()!=null&&u.getPath().matches("(?:/video/embed/[0-9]+|/v/[A-Za-z0-9_.-]+/video/embed/[A-Za-z0-9_.-]+/[0-9]+)/?");
        }catch(Exception ignored){return false;}
    }
    private void galleryOpenMailChoice(String source){
        if(!galleryMailEmbed(source)||isFinishing()||isDestroyed()||galleryOfficialDialog!=null)return;
        gallery141OpenMail(source);
    }
    private void galleryMailPublicDashDialog(){
        android.widget.EditText input=new android.widget.EditText(this);
        input.setSingleLine(true);
        input.setInputType(android.text.InputType.TYPE_CLASS_TEXT|android.text.InputType.TYPE_TEXT_VARIATION_URI);
        input.setHint("https://…/manifest.mpd");
        android.app.AlertDialog dialog=new android.app.AlertDialog.Builder(this)
            .setTitle("Media3 — публичный DASH")
            .setMessage("Введите HTTPS-ссылку на манифест, разрешённый для внешнего воспроизведения.")
            .setView(input).setNegativeButton("Отмена",null).setPositiveButton("Смотреть",null).create();
        dialog.setOnShowListener(d->dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{
            String media=input.getText().toString().trim();
            if(!NativePlayerActivity.isMailPublicDash(media)){
                input.setError("Нужна публичная HTTPS-ссылка .mpd без токенов");return;
            }
            if(nativePlayerLaunching)return;
            android.content.Intent intent=new android.content.Intent(this,NativePlayerActivity.class);
            intent.putExtra(NativePlayerActivity.EXTRA_MAIL_PUBLIC_DASH,true);
            intent.putExtra(NativePlayerActivity.EXTRA_URL,media);
            intent.putExtra(NativePlayerActivity.EXTRA_MIME_TYPE,"application/dash+xml");
            dialog.dismiss();
            startActivity(intent);
        }));
        dialog.show();
        input.requestFocus();
    }
    private void galleryOpenOfficialProvider(String source,boolean vk) {
        final boolean mail=!vk&&galleryMailEmbed(source);''')
main=once(main, '!(rutube||original||(galleryOfficialNavigationAllowed(source,vk)&&', '!(mail||rutube||original||(galleryOfficialNavigationAllowed(source,vk)&&')
main=once(main, 'return rutube?galleryRutubeNavigationAllowed(target):galleryOfficialNavigationAllowed(target,vk)||(original&&isGalleryOriginalTvPage(target));', 'return mail?galleryMailEmbed(target):rutube?galleryRutubeNavigationAllowed(target):galleryOfficialNavigationAllowed(target,vk)||(original&&isGalleryOriginalTvPage(target));')
main=once(main, 'rutube?"GALLERY_RUTUBE_OFFICIAL_OPEN":vk?', 'mail?"GALLERY_MAIL_OFFICIAL_OPEN":rutube?"GALLERY_RUTUBE_OFFICIAL_OPEN":vk?')
native=once(native, '    public static final String EXTRA_URL = "media_url";', '''    public static final String EXTRA_MAIL_PUBLIC_DASH="rf_mail_public_dash";
    private boolean mailPublicDash;
    public static boolean isMailPublicDash(String value){
        try{
            java.net.URI u=new java.net.URI(value);
            return "https".equalsIgnoreCase(u.getScheme())&&u.getHost()!=null&&
                u.getRawUserInfo()==null&&u.getRawQuery()==null&&u.getRawFragment()==null&&
                (u.getPort()==-1||u.getPort()==443)&&u.getPath()!=null&&
                u.getPath().toLowerCase(java.util.Locale.ROOT).endsWith(".mpd");
        }catch(Exception ignored){return false;}
    }
    public static final String EXTRA_URL = "media_url";''')
native=once(native, '        currentMediaUrl = rawUrl;', '''        mailPublicDash=getIntent().getBooleanExtra(EXTRA_MAIL_PUBLIC_DASH,false);
        if(mailPublicDash&&!isMailPublicDash(rawUrl)){
            Toast.makeText(this,"Мой Мир: публичный DASH не подтверждён",Toast.LENGTH_LONG).show();
            finish();return;
        }
        currentMediaUrl = rawUrl;''')
# Public DASH mode must not copy credentials, extra audio URLs, or use existing proxies.
native=native.replace('(renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic)', '(mailPublicDash||renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic)')
native=native.replace('!renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic', '!mailPublicDash && !renPublicMp4 && !peerTubePublic && !firstChannelPublic && !rutubePublic')
# Keep the Mail.ru direct source and the independently validated VK progressive MP4.
native=once(native, 'String playbackUrl = (mailPublicDash||renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);', 'String playbackUrl = (mailPublicDash||vkPublicMp4||renPublicMp4||peerTubePublic||firstChannelPublic||rutubePublic) ? rawUrl : createPlaybackUrl(rawUrl, headers, adaptiveManifest && !vkManifest);')
native=once(native, 'String explicitMime = getIntent().getStringExtra(EXTRA_MIME_TYPE);', 'String explicitMime = mailPublicDash ? MimeTypes.APPLICATION_MPD : getIntent().getStringExtra(EXTRA_MIME_TYPE);')

main_path.write_text(main)
native_path.write_text(native)
print("Gallery 79 My.Mail.ru: official embed and explicit public DASH")
