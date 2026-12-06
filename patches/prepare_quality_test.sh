#!/usr/bin/env bash
set -euo pipefail
out="${1:-rufilm-tv-2.9/app/src/main/assets/rf-quality-test}"
mkdir -p "$out/dash" "$out/hls"
# Generated pattern and quiet tone; no external media.
ffmpeg -hide_banner -loglevel error -y -f lavfi -i 'testsrc2=size=1920x1080:rate=24' -f lavfi -i 'sine=frequency=440:sample_rate=48000' -t 12 -filter_complex_threads 2 -filter_complex '[0:v]split=3[v0][v1][v2];[v0]scale=640:360[a];[v1]scale=1280:720[b];[v2]null[c]' -map '[a]' -map '[b]' -map '[c]' -map 1:a -c:v libx264 -preset veryfast -crf 30 -pix_fmt yuv420p -threads:v 2 -g 48 -keyint_min 48 -sc_threshold 0 -c:a aac -ac 2 -b:a 64k -af volume=0.15 -f dash -seg_duration 2 -use_template 1 -use_timeline 1 -adaptation_sets 'id=0,streams=v id=1,streams=a' "$out/dash/test.mpd"
for i in 0 1 2; do
  v="$out/hls/video${i}.mp4"; a="$out/hls/audio${i}.mp4"
  cat "$out/dash/init-stream${i}.m4s" "$out/dash/chunk-stream${i}-"*.m4s > "$v"
  cat "$out/dash/init-stream3.m4s" "$out/dash/chunk-stream3-"*.m4s > "$a"
  ffmpeg -hide_banner -loglevel error -y -i "$v" -i "$a" -map 0:v -map 1:a -c copy -f hls -hls_time 2 -hls_playlist_type vod -hls_segment_filename "$out/hls/v${i}-%03d.ts" "$out/hls/v${i}.m3u8"
  rm "$v" "$a"
done
python3 - "$out" <<'PY'
import json, pathlib, subprocess, sys, xml.etree.ElementTree as ET
out=pathlib.Path(sys.argv[1]); ns={'d':'urn:mpeg:dash:schema:mpd:2011'}
root=ET.parse(out/'dash/test.mpd').getroot()
reps=[r.attrib for r in root.findall('.//d:Representation',ns)]
assert sorted(int(r['height']) for r in reps if 'height' in r)==[360,720,1080], reps
assert any(r.get('codecs','').startswith('mp4a') for r in reps), reps
master=['#EXTM3U','#EXT-X-VERSION:3','#EXT-X-INDEPENDENT-SEGMENTS']
for i,(w,h) in enumerate([(640,360),(1280,720),(1920,1080)]):
    playlist=out/'hls'/f'v{i}.m3u8'
    streams=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,codec_name,width,height','-of','json',str(playlist)]))['streams']
    assert any(s.get('codec_name')=='h264' and s.get('width')==w and s.get('height')==h for s in streams), streams
    assert any(s.get('codec_name')=='aac' for s in streams), streams
    rep=next(r for r in reps if r.get('height')==str(h))
    peak=max((p.stat().st_size*8+1)//2 for p in (out/'hls').glob(f'v{i}-*.ts'))
    master += [f'#EXT-X-STREAM-INF:BANDWIDTH={max(peak,int(rep["bandwidth"])+64000)},RESOLUTION={w}x{h}',f'v{i}.m3u8']
(out/'hls/master.m3u8').write_text('\n'.join(master)+'\n',encoding='utf-8')
print('Verified generated DASH and HLS: 360p, 720p, 1080p, H.264 + AAC')
PY
