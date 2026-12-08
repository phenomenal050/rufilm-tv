#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p app/src/main/assets
ffmpeg -hide_banner -loglevel error -y -f lavfi -i 'testsrc2=size=320x180:rate=15:duration=10' -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=10' -af 'volume=0.25' -c:v libx264 -profile:v baseline -pix_fmt yuv420p -crf 28 -c:a aac -b:a 64k -movflags +faststart -shortest "$tmp/av.mp4"
ffprobe -v error -show_entries stream=codec_name,codec_type,channels,sample_rate -of json "$tmp/av.mp4" > "$tmp/probe.json"
python3 - "$tmp" <<'PY'
import json, pathlib, base64, sys
p=pathlib.Path(sys.argv[1])
probe=json.loads((p/'probe.json').read_text())
assert any(s['codec_type']=='video' and s['codec_name']=='h264' for s in probe['streams'])
assert any(s['codec_type']=='audio' and s['codec_name']=='aac' for s in probe['streams'])
print(json.dumps(probe))
data=base64.b64encode((p/'av.mp4').read_bytes()).decode()
html="""<!doctype html><html lang="ru"><meta name="viewport" content="width=device-width,initial-scale=1"><body style="background:#111;color:white;font:18px sans-serif"><h2>Локальный H.264 + AAC</h2><p>10 секунд цветных движущихся фигур и негромкого тона. Начните с комфортной громкости.</p><video id="v" controls playsinline width="100%" preload="metadata" src="data:video/mp4;base64,DATA"></video><p id="status">Нажмите Play</p><script>
const v=document.getElementById('v'),s=document.getElementById('status');
let advanced=false;
function log(e){console.log('local_av_'+e);}
function volume(){log(v.muted?'muted':'unmuted');log(v.volume===0?'volume_zero':'volume_nonzero');}
v.addEventListener('playing',()=>{s.textContent='Воспроизведение';log('playing');volume();});
v.addEventListener('pause',()=>{if(!v.ended){s.textContent='Пауза';log('paused');}});
v.addEventListener('ended',()=>{s.textContent='Тест завершён';log('ended');});
v.addEventListener('error',()=>{s.textContent='Ошибка контрольного видео';log('error');});
v.addEventListener('volumechange',volume);
v.addEventListener('timeupdate',()=>{if(v.currentTime>1&&!advanced){advanced=true;log('advancing');}});
</script></body></html>"""
pathlib.Path('app/src/main/assets/av-control.html').write_text(html.replace('DATA',data),encoding='utf-8')
PY
