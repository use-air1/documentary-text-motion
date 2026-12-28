import concurrent.futures,json,subprocess,os,html
from pathlib import Path
from render import render,PRESETS
BASE=Path(__file__).resolve().parent
OUT=Path(os.environ.get('TEXT_OUTPUT',str(BASE/'previews'))).resolve()
OUT.mkdir(parents=True,exist_ok=True)
pa=[dict(background='#192b24',color='#ede5d3',accent='#c6a364'),dict(background='#eae2d1',color='#202b27',accent='#914e3b'),dict(background='#18222d',color='#f4efdf',accent='#cfb478')]
def one(item):
 i,id=item;path=OUT/f'{i+1:02d}-{id}.mp4'
 opts=dict(pa[(i//4)%3]);opts['duration']=2.8;opts['width']=640;opts['height']=360
 if id=='lower-third-clean':opts['background']='#eae2d1';opts['accent']='#9a4d34'
 if id=='marker-reveal':opts['accent']='#b7a15c'
 render(id,path,demo=True,**opts);return path
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=3) as ex:
  for p in ex.map(one,enumerate(PRESETS)):print(p.name,flush=True)
 paths=sorted(OUT.glob('[0-9][0-9]-*.mp4'));assert len(paths)==len(PRESETS)
 (OUT/'concat.txt').write_text('\n'.join(f"file '{p.name}'" for p in paths))
 subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(OUT/'concat.txt'),'-c','copy',str(OUT/'Documentary-Text-Motion-74-Preview.mp4')],check=True)
 rows=[]
 for i,(id,e) in enumerate(PRESETS.items()):
  rows.append(f'<article><video controls preload="none" src="{paths[i].name}"></video><h2>{i+1:02d} · {html.escape(e["title"])}</h2><code>{id}</code><p>{html.escape(e["use"])}</p><small>Avoid: {html.escape(e["avoid"])}</small></article>')
 (OUT/'index.html').write_text('<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Documentary Text Motion</title><style>body{background:#192b24;color:#ede5d3;font:16px system-ui;padding:3vw}h1{font:48px Georgia}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px}article{border-top:1px solid #c6a364;padding:16px 0}video{width:100%;background:#111}h2{font:24px Georgia}code,small{color:#c6a364}input{padding:12px;width:90%;margin-bottom:24px}</style><h1>Documentary Text Motion</h1><p>74 rendered, restrained text effects. Click to play. Filter on ID, purpose or title.</p><input placeholder="Filter effects" oninput="document.querySelectorAll(\'article\').forEach(a=>a.hidden=!a.textContent.toLowerCase().includes(this.value.toLowerCase()))"><main>'+''.join(rows)+'</main>')
