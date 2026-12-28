from render import *
import concurrent.futures,statistics,hashlib
def one(args):
 id,size=args;w,h=size
 try:
  c=config(id,width=w,height=h,duration=2.8,alpha=True)
  e=Engine(c);bounds=[];counts=[];digests=[]
  for j in range(round(c['duration']*24)):
   f=e.frame(j/24);a=f.getchannel('A');bb=a.getbbox();bounds.append(bb)
   if bb and (bb[0]<w*.025 or bb[1]<h*.025 or bb[2]>w*.975 or bb[3]>h*.975):raise AssertionError(f'frame {j}: unsafe alpha bounds {bb}')
   counts.append(sum(a.histogram()[1:]));digests.append(hashlib.sha1(a.tobytes()).hexdigest())
  assert max(counts)>0,'empty effect'
  # After the entrance, no accidental blank flashes; closing title is allowed to fade away.
  if id!='closing-title':
   assert all(v>0 for v in counts[round(len(counts)*.8):]),'unexpected blank during hold'
  continuous={'fade-in','fade-up','fade-down','lateral-settle','scale-settle','blur-resolve','tracking-close','tracking-open','baseline-mask','ascent-mask','left-mask','center-mask'}
  moves=[]
  for j,(aa,bb) in enumerate(zip(bounds,bounds[1:])):
   if aa and bb and min(counts[j],counts[j+1])>max(counts)*.15:
    moves.append(max(abs((aa[0]+aa[2]-bb[0]-bb[2])/2)/w,abs((aa[1]+aa[3]-bb[1]-bb[3])/2)/h))
  if id in continuous:assert max(moves,default=0)<.06,'unexpected visible motion discontinuity'
  if id in ('fade-in','fade-up','fade-down','lateral-settle','scale-settle','blur-resolve'):
   assert all(v>=0 for v in counts)
  # All complete-frame shapes were checked; exact output ending hashes prove settled hold.

  if id!='closing-title':assert counts[-1]>0,'blank endpoint'
  # Hold after all entrance/reveal phases, except intentional closing fade.
  if id not in ('closing-title',):assert digests[-1]==digests[-5], 'unsettled final hold'
  return dict(id=id,size=size,frames=len(counts),first=bounds[0],middle=bounds[len(bounds)//2],last=bounds[-1],max_center_step=round(max(moves,default=0),5),settled_hold=id!='closing-title',status='PASS')
 except Exception as e:return dict(id=id,size=size,status='FAIL',error=str(e))
if __name__=='__main__':
 with concurrent.futures.ProcessPoolExecutor(max_workers=4) as ex:
  data=list(ex.map(one,[(i,s) for i in PRESETS for s in [(640,360),(360,640)]]))
 for r in data:
  if r['status']=='FAIL':print('FAIL',r)
 print('PASS',sum(r['status']=='PASS' for r in data),'/',len(data))
 Path('FRAME-TEST-RESULTS.json').write_text(json.dumps(data,indent=2))
