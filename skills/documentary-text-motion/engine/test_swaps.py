"""Regression for mid-swap overprinting: exactly one actual phrase per optical frame."""
from render import *
for id in ('type-crossfade','type-focus-swap','number-crossfade'):
 e=Engine(config(id,width=640,height=360,duration=2.8,alpha=True));c=e.c
 for j in range(round(c['duration']*24)):
  t=j/24;q=ease((t-c['duration']*.40)/(c['duration']*.23),c['easing']);old=q<.5
  ref=Image.new('RGBA',(e.w,e.h));a,d=e.font.getmetrics();base=e.cy+(a-d)/2
  line=e.lines[0] if old else c['alternate']
  if id=='number-crossfade':line+=c['units'];p=.22+.78*(1-2*q if old else 2*q-1);b=0
  else:p=.20+.80*(1-2*q if old else 2*q-1);b=2.2*e.k*(1-p) if id=='type-focus-swap' else 0
  e.put(ref,line,e.cx,base,align='center',p=p,blur=b)
  assert e.frame(t).tobytes()==ref.tobytes(),(id,j)
print('PASS all optical-swap frames render only one phrase; no double overprinting')
