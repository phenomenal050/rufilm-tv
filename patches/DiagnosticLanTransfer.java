package tv.rufilm.app;

import android.content.Context;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.LinkProperties;
import android.net.LinkAddress;
import android.os.SystemClock;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.security.SecureRandom;
import java.security.MessageDigest;
import java.util.Locale;

/** One opt-in, time-limited transfer of a fixed, redacted diagnostic snapshot. */
final class DiagnosticLanTransfer implements AutoCloseable {
    private static final long TTL=300000L;
    private final ServerSocket server;
    private final Inet4Address local;
    private final int prefix;
    private final byte[] snapshot;
    private final String pin;
    private final long deadline;
    private volatile boolean closed, delivered;
    private volatile Socket client;
    private boolean started;

    private DiagnosticLanTransfer(Inet4Address ip,int prefix,byte[] snapshot)throws IOException{
        this.local=ip;this.prefix=prefix;this.snapshot=snapshot;
        pin=String.format(Locale.US,"%08d",new SecureRandom().nextInt(100000000));
        server=new ServerSocket();
        try{
            server.bind(new InetSocketAddress(ip,0),2);
            server.setSoTimeout(1000);
        }catch(IOException e){server.close();throw e;}
        deadline=SystemClock.elapsedRealtime()+TTL;
    }
    static DiagnosticLanTransfer open(Context c)throws IOException{
        ConnectivityManager cm=(ConnectivityManager)c.getSystemService(Context.CONNECTIVITY_SERVICE);
        Network network=cm==null?null:cm.getActiveNetwork();
        NetworkCapabilities caps=network==null?null:cm.getNetworkCapabilities(network);
        LinkProperties props=network==null?null:cm.getLinkProperties(network);
        if(caps==null||props==null||caps.hasTransport(NetworkCapabilities.TRANSPORT_VPN)||
            !(caps.hasTransport(NetworkCapabilities.TRANSPORT_WIFI)||caps.hasTransport(NetworkCapabilities.TRANSPORT_ETHERNET)))
            throw new IOException("Trusted LAN required");
        for(LinkAddress link:props.getLinkAddresses()){
            InetAddress addr=link.getAddress();
            int bits=link.getPrefixLength();
            if(addr instanceof Inet4Address&&addr.isSiteLocalAddress()&&bits>=8&&bits<=30){
                byte[] bytes=RuFilmDiagnostics.snapshotForTransfer(c);
                if(bytes.length==0||bytes.length>256*1024)throw new IOException("Empty or invalid journal");
                return new DiagnosticLanTransfer((Inet4Address)addr,bits,bytes);
            }
        }
        throw new IOException("No LAN IPv4 address");
    }
    String code(){return pin;}
    String address(){return "http://"+local.getHostAddress()+":"+server.getLocalPort()+"/"+pin;}
    boolean downloaded(){return delivered;}
    synchronized void start(Runnable finished){
        if(started||closed)throw new IllegalStateException();
        started=true;
        Thread worker=new Thread(()->{
            int failures=0;
            try{
                while(!closed&&!delivered&&failures<5&&SystemClock.elapsedRealtime()<deadline){
                    try(Socket s=server.accept()){
                        client=s;
                        if(closed||!sameSubnet(s.getInetAddress()))continue;
                        s.setSoTimeout(1000);
                        s.setTcpNoDelay(true);
                        // Bound the entire connection, even if the peer stops reading.
                        Thread guard=new Thread(()->{
                            try{Thread.sleep(Math.max(1,Math.min(8000,deadline-SystemClock.elapsedRealtime())));}catch(InterruptedException ignored){return;}
                            try{s.close();}catch(IOException ignored){}
                        },"RF-LAN-timeout");
                        guard.setDaemon(true);guard.start();
                        try{
                            if(serve(s))delivered=true;else failures++;
                        }catch(IOException e){failures++;}
                        finally{guard.interrupt();}
                    }catch(SocketTimeoutException ignored){}
                    finally{client=null;}
                }
            }catch(IOException ignored){}
            finally{close();finished.run();}
        },"RF-Diagnostic-LAN");
        worker.setDaemon(true);worker.start();
    }
    private boolean sameSubnet(InetAddress other){
        if(!(other instanceof Inet4Address)||!other.isSiteLocalAddress())return false;
        byte[] a=local.getAddress(), b=other.getAddress();
        for(int i=0;i<4;i++){
            int bits=Math.max(0,Math.min(8,prefix-i*8));
            int mask=(0xff<<(8-bits))&0xff;
            if(((a[i]^b[i])&mask)!=0)return false;
        }
        return true;
    }
    private boolean serve(Socket socket)throws IOException{
        InputStream input=socket.getInputStream();
        ByteArrayOutputStream headers=new ByteArrayOutputStream();
        int tail=0;
        long until=Math.min(deadline,SystemClock.elapsedRealtime()+4000);
        while(headers.size()<4096&&SystemClock.elapsedRealtime()<until){
            int b=input.read();if(b<0)return false;
            headers.write(b);
            tail=(tail<<8)|b;
            if(tail==0x0d0a0d0a)break;
        }
        if(tail!=0x0d0a0d0a||closed||SystemClock.elapsedRealtime()>=deadline)return false;
        String raw=new String(headers.toByteArray(),StandardCharsets.US_ASCII);
        String first=raw.split("\r\n",2)[0];
        String[] words=first.split(" ");
        OutputStream out=socket.getOutputStream();
        boolean match=words.length==3&&"GET".equals(words[0])&&
            ("HTTP/1.1".equals(words[2])||"HTTP/1.0".equals(words[2]))&&
            MessageDigest.isEqual(words[1].getBytes(StandardCharsets.US_ASCII),("/"+pin).getBytes(StandardCharsets.US_ASCII));
        if(!match){
            byte[] denied="Not found".getBytes(StandardCharsets.US_ASCII);
            out.write(("HTTP/1.1 404 Not Found\r\nConnection: close\r\nCache-Control: no-store\r\nContent-Length: "+denied.length+"\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
            out.write(denied);out.flush();return false;
        }
        out.write(("HTTP/1.1 200 OK\r\nContent-Type: text/plain; charset=utf-8\r\n"+
            "Content-Disposition: attachment; filename=\"RuFilmTV-Diagnostics.txt\"\r\n"+
            "Cache-Control: no-store\r\nX-Content-Type-Options: nosniff\r\nReferrer-Policy: no-referrer\r\n"+
            "Connection: close\r\nContent-Length: "+snapshot.length+"\r\n\r\n").getBytes(StandardCharsets.US_ASCII));
        out.write(snapshot);out.flush();return true;
    }
    @Override public void close(){
        closed=true;
        try{server.close();}catch(IOException ignored){}
        Socket s=client;if(s!=null)try{s.close();}catch(IOException ignored){}
    }
}
