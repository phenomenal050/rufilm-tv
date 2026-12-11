#!/usr/bin/env python3
"""Build430: trace VK signed-track HTTP responses and distinguish player disconnects."""
from pathlib import Path

p = Path("rufilm-tv-2.9/app/src/main/java/tv/rufilm/app/LocalStreamProxy.java")
s = p.read_text(encoding="utf-8")

def once(old, new, label):
    global s
    count = s.count(old)
    if count != 1:
        raise SystemExit(f"{label}: expected one anchor, found {count}")
    s = s.replace(old, new, 1)

once(
'''        HttpURLConnection current=null; boolean sent=false;
        try{
            long askEnd=end>=0?end:start+OK_CHUNK_SIZE-1L;
            current=openOkChunk(target,start,askEnd); int code=current.getResponseCode();
            long[] win=parseOkContentRange(current.getHeaderField("Content-Range"));
            if(code<200||code>=300||win==null||win[0]!=start){current.disconnect();return false;}''',
'''        HttpURLConnection current=null; boolean sent=false;
        String trackType = Uri.parse(target).getQueryParameter("type");
        String trackHost = Uri.parse(target).getHost();
        Log.i(TAG, "VKCDN request trackType=" + trackType + " host=" + trackHost +
            " range=" + (range == null ? "full" : range));
        try{
            long askEnd=end>=0?end:start+OK_CHUNK_SIZE-1L;
            current=openOkChunk(target,start,askEnd); int code=current.getResponseCode();
            String firstContentRange = current.getHeaderField("Content-Range");
            String firstContentType = current.getContentType();
            String firstLength = current.getHeaderField("Content-Length");
            Log.i(TAG, "VKCDN response trackType=" + trackType + " HTTP=" + code +
                " contentType=" + firstContentType + " contentRange=" + firstContentRange +
                " contentLength=" + firstLength + " effectiveHost=" +
                (current.getURL() == null ? "unknown" : current.getURL().getHost()));
            long[] win=parseOkContentRange(firstContentRange);
            if(code<200||code>=300||win==null||win[0]!=start){
                Log.w(TAG, "VKCDN range response unusable trackType=" + trackType +
                    " HTTP=" + code + " contentRange=" + firstContentRange);
                current.disconnect();return false;
            }''',
"initial VK CDN response diagnostics")

once(
'''                current=openOkChunk(target,cursor,nextEnd);int nextCode=current.getResponseCode();
                win=parseOkContentRange(current.getHeaderField("Content-Range"));
                if(nextCode<200||nextCode>=300||win==null||win[0]!=cursor)
                    throw new IOException("OK CDN rejected continuation at byte "+cursor+" HTTP "+nextCode);''',
'''                current=openOkChunk(target,cursor,nextEnd);int nextCode=current.getResponseCode();
                String nextContentRange = current.getHeaderField("Content-Range");
                Log.i(TAG, "VKCDN continuation trackType=" + trackType + " HTTP=" + nextCode +
                    " contentRange=" + nextContentRange + " contentLength=" +
                    current.getHeaderField("Content-Length"));
                win=parseOkContentRange(nextContentRange);
                if(nextCode<200||nextCode>=300||win==null||win[0]!=cursor)
                    throw new IOException("VK CDN rejected continuation at byte "+cursor+" HTTP "+nextCode+
                        " Content-Range="+nextContentRange);''',
"continuation VK CDN response diagnostics")

once(
'''        }catch(Exception e){
            if(sent){Log.w(TAG,"OK CDN range continuation failed",e);try{output.flush();}catch(Exception ignored){}return true;}''',
'''        }catch(Exception e){
            if(sent){
                boolean downstreamClosed = false;
                for (StackTraceElement frame : e.getStackTrace()) {
                    if ("java.net.SocketOutputStream".equals(frame.getClassName()) &&
                        (frame.getMethodName().contains("socketWrite") || frame.getMethodName().equals("write"))) {
                        downstreamClosed = true;
                        break;
                    }
                }
                if (downstreamClosed) {
                    Log.i(TAG, "Media3 closed local proxy socket; stop forwarding trackType=" + trackType +
                        " error=" + e.getClass().getSimpleName());
                } else {
                    Log.w(TAG, "VK CDN upstream read/continuation failed trackType=" + trackType, e);
                }
                try{output.flush();}catch(Exception ignored){}
                return true;
            }''',
"distinguish downstream close from upstream failure")

p.write_text(s, encoding="utf-8")
print("Build430 VK CDN response diagnostics applied.")
