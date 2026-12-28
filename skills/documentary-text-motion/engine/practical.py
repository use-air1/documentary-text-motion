"""New evidence-oriented typography styles; no generated facts."""
import math,re
from PIL import Image,ImageDraw
IDS=set('chapter-index timeline-pin timeline-span quote-rule quote-context citation-tag footnote-link source-banner map-location annotation-leader metric-unit metric-context before-after delta-display percentage-bar rank-card scorecard range-display definition-card section-rule key-phrase-inset word-cumulative grapheme-cumulative keyword-rule keyword-block label-chip'.split())
def draw(e,f,t):
 c=e.c;id=e.id;W,H,k=e.w,e.h,e.k;size=e.font.size;x=e.cx;y=e.cy;a,d=e.font.getmetrics();base=y+(a-d)/2;p=e.progress(t);q=e.progress(t,.18);r=e.progress(t,.32);acc=e.acc;fg=e.fg;line=e.lines[0];alt=c['alternate'];cap=c['secondary'];unit=c['units'];small=e.small;bold=e.bold
 dr=ImageDraw.Draw(f)
 def mark(x1,y1,x2,y2,c=acc,sw=2):dr.line((round(x1),round(y1),round(x2),round(y2)),fill=c,width=max(1,round(sw*k)))
 def put(s,xx,yy,**kw):e.put(f,s,xx,yy,align='center',**kw)
 def block(xx,yy,x1,y1,fill=None,outline=None):dr.rounded_rectangle((round(xx),round(yy),round(x1),round(y1)),radius=max(2,round(5*k)),fill=fill,outline=outline,width=max(1,round(k*2)))
 def whole(**kw):
  b=base-(len(e.lines)-1)*e.lineh/2
  for i,l in enumerate(e.lines):put(l,x,b+i*e.lineh,**kw)
 def pair(s1,s2,sub1='',sub2=''):
  dx=min(W*.21,max(size*1.9,W*.17))
  put(s1,x-dx,base,p=p,font=bold)
  put(s2,x+dx,base,p=q,font=bold,color=acc)
  put(sub1,x-dx,base+size*.76,p=p,font=small)
  put(sub2,x+dx,base+size*.76,p=q,font=small)
  mark(x,base-size*.9,x,base+size*.5,acc)
 if id=='chapter-index':
  put(cap,x,base-size*1.10,p=p,font=small,color=acc)
  mark(x-size*.9,base-size*.79,x-size*.9+size*1.8*p,base-size*.79)
  whole(p=q)
 elif id=='timeline-pin':
  yy=base+size*.62;mark(x-W*.22,yy,x-W*.22+W*.44*p,yy)
  rr=max(3,round(k*5));dr.ellipse((x-rr,yy-rr,x+rr,yy+rr),fill=acc)
  put(cap,x,base-size*.85,p=p,font=small,color=acc);whole(p=q)
 elif id=='timeline-span':
  dx=W*.22;yy=base+size*.45
  mark(x-dx,yy,x-dx+2*dx*p,yy);mark(x-dx,yy-size*.13,x-dx,yy+size*.13)
  if p>=.99:mark(x+dx,yy-size*.13,x+dx,yy+size*.13)
  put(line,x-dx,base,p=p);put(alt,x+dx,base,p=q,color=acc)
  put(cap,x,base+size*.95,p=r,font=small)
 elif id in ('quote-rule','quote-context'):
  top=base-(len(e.lines)-1)*e.lineh/2-size*.9
  l=x-max(e.font.getlength(l) for l in e.lines)/2-size*.45
  if id=='quote-rule':mark(l,top,l,top+(len(e.lines)*e.lineh+size*.4)*p)
  else:put(c['alternate'],x,top-size*.12,p=p,font=small,color=acc)
  whole(p=q)
  put(cap,x,base+(len(e.lines)-1)*e.lineh/2+size*.8,p=r,font=small,color=acc)
 elif id=='citation-tag':
  width=max(e.font.getlength(line),small.getlength(cap))+size*.65
  block(x-width/2,base-size*.9,x+width/2,base+size*.83,outline=acc)
  put(line,x,base,p=p,font=bold);put(cap,x,base+size*.58,p=q,font=small,color=acc)
 elif id=='footnote-link':
  width=e.font.getlength(line);e.put(f,line,x-width/2,base,p=p)
  e.put(f,cap,x+width/2+size*.12,base-size*.5,p=q,font=small,color=acc)
 elif id=='source-banner':
  yy=H*.83 if c['y']==.5 else y
  width=max(e.font.getlength(line),small.getlength(cap))+size*.85
  block(x-width/2,yy-size*.8,x+width/2,yy+size*.7,fill=(17,27,25,232))
  put(line,x,yy,p=p,color=(246,238,220,255));put(cap,x,yy+size*.46,p=q,font=small,color=(216,185,118,255))
 elif id in ('map-location','annotation-leader'):
  px,py=c['point'][0]*W,c['point'][1]*H;rr=max(3,round(k*5))
  dr.ellipse((px-rr,py-rr,px+rr,py+rr),outline=acc,width=max(1,round(k*2)))
  end=(x,base+size*.2)
  if id=='map-location':end=(x,base+size*.27)
  mark(px,py,px+(end[0]-px)*p,py+(end[1]-py)*p)
  if id=='map-location':
   width=max(e.bold.getlength(line),small.getlength(cap))+size*.6
   block(x-width/2,base-size*1.17,x+width/2,base+size*.23,fill=(17,27,25,230))
   put(line,x,base,p=q,font=bold,color=(246,238,220,255));put(cap,x,base-size*.72,p=q,font=small,color=(216,185,118,255))
  else:put(line,x,base,p=q)
 elif id=='metric-unit':
  n=e.font.getlength(line);u=small.getlength(unit);start=x-(n+u+size*.20)/2
  e.put(f,line,start,base,p=p,font=bold);e.put(f,unit,start+n+size*.20,base,p=q,font=small,color=acc)
 elif id=='metric-context':
  put(line,x,base,p=p,font=bold);put(cap,x,base+size*.75,p=q,font=small,color=acc)
 elif id=='before-after':pair(line,alt,c['label_before'],c['label_after'])
 elif id=='delta-display':
  put(line+unit,x,base,p=p,font=bold,color=acc)
  put(cap,x,base+size*.75,p=q,font=small)
 elif id=='percentage-bar':
  put(line,x,base,p=p,font=bold)
  xx=x-W*.23;yy=base+size*.35;ww=W*.46;hh=max(5,size*.14)
  block(xx,yy,xx+ww,yy+hh,outline=acc)
  if p*c['percent']>0:dr.rectangle((round(xx),round(yy),round(xx+ww*c['percent']/100*p),round(yy+hh)),fill=acc)
  put(cap,x,base+size*.86,p=q,font=small)
 elif id=='rank-card':
  put(line,x,base-size*.18,p=p,font=bold,color=acc)
  put(cap,x,base+size*.64,p=q,font=small)
  mark(x-size*.45,base+size*.87,x-size*.45+size*.9*p,base+size*.87)
 elif id=='scorecard':
  xx=x-W*.28;yy=base-size*1.12;ww=W*.56;hh=size*2.35
  block(xx,yy,xx+ww,yy+hh,fill=(17,27,25,232),outline=acc)
  mark(xx+size*.20,yy+hh/2,xx+ww-size*.20,yy+hh/2)
  for j,(label,val,pp) in enumerate(((c['label_before'],line,p),(c['label_after'],alt,q))):
   by=yy+hh*(.37+.50*j)
   e.put(f,label,xx+size*.24,by,font=small,p=pp,color=(246,238,220,255))
   put(val,xx+ww-size*.5,by,p=pp,font=bold,color=(246,238,220,255))

 elif id=='range-display':
  dx=W*.21;yy=base+size*.42
  mark(x-dx,yy,x-dx+2*dx*p,yy)
  for X in [x-dx,x+dx]:
   dr.ellipse((X-3*k,yy-3*k,X+3*k,yy+3*k),fill=acc)
  put(line,x-dx,base,p=p);put(alt,x+dx,base,p=q)
  put(unit,x,base+size*.84,p=r,font=small,color=acc)
 elif id=='definition-card':
  put(line,x,base-size*.48,p=p,font=bold)
  mark(x-size*.8,base-size*.20,x-size*.8+size*1.6*p,base-size*.20)
  put(cap,x,base+size*.47,p=q,font=small)
 elif id=='section-rule':
  whole(p=q);mark(x-W*.25,base-size*.97,x-W*.25+W*.5*p,base-size*.97)
 elif id=='key-phrase-inset':
  width=e.font.getlength(line)+size*.72
  block(x-width/2,base-size*.95,x+width/2,base+size*.33,outline=acc)
  whole(p=p)
 elif id in ('word-cumulative','grapheme-cumulative'):
  from render import clusters
  b=base-(len(e.lines)-1)*e.lineh/2
  for i,l in enumerate(e.lines):
   tok=re.findall(r'\S+\s*|\s+',l) if id=='word-cumulative' else clusters(l)
   s=e.progress(t,min(i*.10,.2))
   vis=''.join(tok[:math.floor(s*len(tok)+1e-8)])
   e.put(f,vis,x-e.font.getlength(l)/2,b+i*e.lineh)
 elif id in ('keyword-rule','keyword-block'):
  words=list(re.finditer(r'\S+',line));ki=max(0,min(len(words)-1,c['keyword']))
  if words:
   m=words[ki];l=x-e.font.getlength(line)/2+e.font.getlength(line[:m.start()]);ww=e.font.getlength(m.group())
   if id=='keyword-block' and p>0:
    overlay=Image.new('RGBA',f.size);od=ImageDraw.Draw(overlay);od.rectangle((round(l-size*.06),round(base-size*.78),round(l+ww*p+size*.06),round(base+size*.25)),fill=(*acc[:3],round(68*p)));f.alpha_composite(overlay)
   if id=='keyword-rule':mark(l,base+size*.21,l+ww*p,base+size*.21)
  whole()
 elif id=='label-chip':
  width=e.font.getlength(line)+size*.62
  block(x-width/2,base-size*.82,x+width/2,base+size*.22,fill=(17,27,25,235),outline=acc)
  put(line,x,base,p=p,color=(245,238,220,255))
 else:raise ValueError(id)
