"""A listening page: takes side by side, Listen, Choose, Copy answer, and "hear them together with the music".
python3 make.py picker.json [picker.html]      one self-contained HTML file, the sounds inside it

picker.json
  title, intro           texts at the top
  labels                 optional button words, see LABELS below
  groups                 [{id, name, kind: "voice" | "music", takes: [{id, name, note, file, cuts: {line: [from, to]}}]}]
  together               [[voice group id, line, pause after in seconds], ...]  the talk, in film order
  music                  optional {gain: 0.2, start: {take id: second to start at}}
Files are read next to the JSON. The first take of a group is the fallback when another take has no cut for a line."""
import base64, html, json, shutil, subprocess, sys, wave, array
from pathlib import Path

LABELS = dict(listen='Listen', choose='Choose', copy='Copy answer', copied='Copied', together='Hear them together with the music',
              stop='Stop', notes='Notes', none='Nothing chosen yet', first='Pick one in every part first')
MIME = {'.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.m4a': 'audio/mp4', '.ogg': 'audio/ogg'}


def wave_picture(path, colour, bars=140):
    """the shape of a take as a small SVG: two takes can be told apart by eye"""
    if path.suffix == '.wav':
        with wave.open(str(path)) as w:
            s = array.array('h', w.readframes(w.getnframes()))[::w.getnchannels()]
    elif shutil.which('ffmpeg'):
        s = array.array('h', subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-ac', '1', '-ar', '8000', '-f', 's16le', '-'],
                                            capture_output=True, check=True).stdout)
    else:
        return ''
    n = max(1, len(s) // bars)
    peaks = [max(map(abs, s[i:i + n])) for i in range(0, len(s) - n + 1, n)][:bars]
    top = max(peaks) or 1
    d = ''.join(f'M{i * 5 + 2} {27 - 25 * p / top:.1f}V{27 + 25 * p / top:.1f}' for i, p in enumerate(peaks))
    return f'<svg viewBox="0 0 {bars * 5} 54" preserveAspectRatio="none" aria-hidden="true"><path d="{d}" stroke="{colour}" stroke-width="3"/></svg>'


def build(spec_path, out):
    spec_path = Path(spec_path)
    spec = json.loads(spec_path.read_text())
    L = {**LABELS, **spec.get('labels', {})}
    e = html.escape
    audio, cuts, kinds, sections = {}, {}, {}, []
    for n, group in enumerate(spec['groups'], 1):
        kinds[group['id']] = group.get('kind', 'voice')
        cards = []
        for take in group['takes']:
            key = f"{group['id']}/{take['id']}"
            f = spec_path.parent / take['file']
            audio[key] = f'data:{MIME[f.suffix]};base64,' + base64.b64encode(f.read_bytes()).decode()
            cuts[key] = take.get('cuts', {})
            colour = '#ffc94d' if kinds[group['id']] == 'music' else '#7fd6b0'
            cards.append(f'<article class="o" data-g="{e(group["id"])}" data-k="{e(key)}" data-copy="{e(group["name"])}: {e(take["name"])}">'
                         f'<h3>{e(take["name"])}</h3><p>{e(take.get("note", ""))}</p>{wave_picture(f, colour)}<div class="b">'
                         f'<button type="button" class="p">{e(L["listen"])}</button><button type="button" class="c" data-action="choose">{e(L["choose"])}</button>'
                         f'<button type="button" class="y" data-action="copy">{e(L["copy"])}</button></div></article>')
        sections.append(f'<section><h2>{n}. {e(group["name"])}</h2>{"".join(cards)}</section>')
    data = dict(audio=audio, cuts=cuts, kinds=kinds, fallback={g['id']: f"{g['id']}/{g['takes'][0]['id']}" for g in spec['groups']},
                order=[g['id'] for g in spec['groups']], together=spec.get('together', []), music=spec.get('music', {}), L=L)
    page = PAGE
    for mark, value in (('@TITLE', e(spec['title'])), ('@INTRO', e(spec.get('intro', ''))), ('@SECTIONS', ''.join(sections)),
                        ('@TOGETHER', e(L['together'])), ('@STOP', e(L['stop'])), ('@NOTES', e(L['notes'])), ('@NONE', e(L['none'])),
                        ('@COPY', e(L['copy'])), ('@DATA', json.dumps(data).replace('</', '<\\/'))):
        page = page.replace(mark, value)
    Path(out).write_text(page)
    print(out, len(page) // 1024, 'KB', len(audio), 'takes')


PAGE = '''<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>@TITLE</title><style>
*{box-sizing:border-box}body{margin:0;background:#111316;color:#f4f1ea;font:17px/1.5 system-ui,sans-serif}main{max-width:720px;margin:auto;padding:28px 16px 200px}h1{font-size:28px;line-height:1.2;margin:0 0 8px}h2{font-size:23px;margin:34px 0 10px}h3{font-size:18px;margin:0}
p{margin:2px 0 10px;color:#cfcbc1}.o{background:#1a1d21;border:2px solid #2b2f35;border-radius:14px;padding:14px;margin:0 0 12px}.o.on{border-color:#c6f135}.o svg{width:100%;height:54px;display:block;margin:0 0 10px}.b{display:flex;flex-wrap:wrap;gap:8px}
button{font:600 16px system-ui;min-height:46px;padding:0 16px;border-radius:10px;border:0;background:#2f343b;color:#fff;cursor:pointer}.on .c,.go{background:#c6f135;color:#111316}
textarea{width:100%;min-height:80px;border-radius:10px;border:1px solid #444a52;background:#1a1d21;color:#fff;font:16px system-ui;padding:12px}.bar{position:fixed;left:0;right:0;bottom:0;background:#1a1d21;border-top:1px solid #34383e;padding:10px 16px}.bar div{max-width:688px;margin:auto;display:flex;gap:8px;flex-wrap:wrap}#s{width:100%;font-size:15px}
</style></head><body><main><h1>@TITLE</h1><p>@INTRO</p>@SECTIONS<h2>@NOTES</h2><textarea id="n" aria-label="@NOTES"></textarea></main>
<div class="bar"><div><span id="s" role="status">@NONE</span><button type="button" class="go" id="duo">@TOGETHER</button><button type="button" id="stop">@STOP</button><button type="button" id="all" data-action="copy-all">@COPY</button></div></div>
<script>const D=@DATA,pick=new Map(),buf=new Map();let ctx,live=[],run=0;const $=i=>document.getElementById(i),O=[...document.querySelectorAll('.o')],byKey=new Map(O.map(e=>[e.dataset.k,e]));
async function load(k){ctx=ctx||new (window.AudioContext||window.webkitAudioContext)();await ctx.resume();if(!buf.has(k)){const s=atob(D.audio[k].split(',')[1]),u=new Uint8Array(s.length);for(let i=0;i<s.length;i++)u[i]=s.charCodeAt(i);buf.set(k,await ctx.decodeAudioData(u.buffer))}return buf.get(k)}
function stop(){run++;for(const s of live){try{s.stop()}catch(e){}}live=[]}
function play(b,t,offset,len,vol){const s=ctx.createBufferSource(),g=ctx.createGain();g.gain.value=vol??1;s.buffer=b;s.connect(g);g.connect(ctx.destination);len?s.start(t,offset,len):s.start(t,offset||0);live.push(s)}
const text=()=>D.order.filter(g=>pick.has(g)).map(g=>byKey.get(pick.get(g)).dataset.copy).join('. '),missing=()=>D.order.some(g=>!pick.has(g));
function choose(e){pick.set(e.dataset.g,e.dataset.k);for(const x of O)if(x.dataset.g==e.dataset.g)x.classList.toggle('on',x==e);$('s').textContent=text()}
async function copy(t,b){const n=$('n').value.trim();if(n)t+=(t?'. ':'')+D.L.notes+': '+n;try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()}b.textContent=D.L.copied;setTimeout(()=>b.textContent=D.L.copy,1500)}
for(const e of O){e.querySelector('.p').onclick=async()=>{stop();const r=run,b=await load(e.dataset.k);if(r==run)play(b,ctx.currentTime+.05)};e.querySelector('.c').onclick=()=>choose(e);e.querySelector('.y').onclick=v=>{choose(e);copy(e.dataset.copy,v.target)}}
$('stop').onclick=stop;$('all').onclick=v=>{if(missing()&&!$('n').value.trim()){$('s').textContent=D.L.first;return}copy(text(),v.target)};
$('duo').onclick=async()=>{if(missing()){$('s').textContent=D.L.first;return}stop();const r=run;
const keys=new Set();for(const g of D.order)keys.add(pick.get(g));for(const [g] of D.together)keys.add(D.fallback[g]);
const B=new Map();for(const k of keys)B.set(k,await load(k));if(r!=run)return;let t=ctx.currentTime+.15;
for(const g of D.order)if(D.kinds[g]=='music'){const k=pick.get(g);play(B.get(k),t,(D.music.start||{})[k.split('/')[1]]||0,0,D.music.gain??.2)}
for(const [g,line,pause] of D.together){let k=pick.get(g);if(!D.cuts[k][line])k=D.fallback[g];const c=D.cuts[k][line];if(!c)continue;const from=Math.max(0,c[0]-.03),len=c[1]-from+.06;play(B.get(k),t,from,len);t+=len+pause}};
</script></body></html>'''

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    build(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'picker.html')
