#!/usr/bin/env bash
set -euo pipefail
out="rufilm-tv-2.9/app/src/main/assets/rf-codec-test"
mkdir -p "$out"
if ! command -v ffmpeg >/dev/null; then
  sudo apt-get update
  sudo apt-get install -y ffmpeg
fi
ffmpeg -hide_banner -loglevel error -y \
  -f lavfi -i 'testsrc2=size=320x180:rate=24' \
  -f lavfi -i 'sine=frequency=440:sample_rate=48000' \
  -t 12 -map 0:v -map 1:a -c:v libaom-av1 -cpu-used 8 -crf 35 -b:v 0 -g 48 \
  -c:a libopus -ac 2 -b:a 48k -af volume=0.25 \
  -f dash -dash_segment_type mp4 -seg_duration 2 -use_template 1 -use_timeline 1 \
  -adaptation_sets 'id=0,streams=v id=1,streams=a' "$out/test.mpd"
# Probe the generated initialization and first media fragments directly.
# The DASH demuxer in the CI runner cannot reopen the relative fragment paths.
python3 - "$out" <<'PY'
import json, pathlib, subprocess, sys, tempfile, xml.etree.ElementTree as ET
out=pathlib.Path(sys.argv[1]).resolve()
root=ET.parse(out/'test.mpd').getroot()
ns={'d':'urn:mpeg:dash:schema:mpd:2011'}
assert len(root.findall('.//d:AdaptationSet',ns))==2
with tempfile.TemporaryDirectory() as tmp:
    streams=[]
    for i in (0,1):
        init=out/f'init-stream{i}.m4s'
        chunks=sorted(out.glob(f'chunk-stream{i}-*.m4s'))
        assert init.is_file() and len(chunks)>=2, f'Missing DASH fragments for stream {i}'
        probe=pathlib.Path(tmp)/f'stream{i}.mp4'
        probe.write_bytes(init.read_bytes()+chunks[0].read_bytes())
        result=subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,channels,sample_rate','-of','json',str(probe)])
        streams.extend(json.loads(result)['streams'])
    assert any(t.get('codec_name')=='av1' and t.get('codec_type')=='video' for t in streams)
    assert any(t.get('codec_name')=='opus' and t.get('codec_type')=='audio' and t.get('sample_rate')=='48000' and t.get('channels')==2 for t in streams)
    print('Verified offline AV1 + Opus 48 kHz stereo DASH test fixture')
PY
