"""Deterministic frame-driven documentary typography. Pillow + FFmpeg. No network."""
import argparse, json, math, os, re, subprocess, sys, unicodedata
from pathlib import Path
from functools import lru_cache
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor, ImageChops
from catalog import PRESETS
from practical import IDS as NEW_IDS, draw as practical_draw
ROOT=Path(__file__).resolve().parent
FONTS={'serif':ROOT/'fonts/Playfair-Regular.ttf','italic':ROOT/'fonts/Playfair-Italic.ttf','sans':ROOT/'fonts/Inter-Regular.ttf','bold':ROOT/'fonts/Inter-Bold.ttf'}
def clamp(x):return max(0,min(1,x))
def ease(x,kind):
 x=clamp(x)
 return {'linear':x,'smooth':x*x*(3-2*x),'out':1-(1-x)**3,'in-out':(4*x**3 if x<.5 else 1-(-2*x+2)**3/2)}[kind]
def rgba(c):return ImageColor.getcolor(c,'RGBA')
def color_mix(a,b,p):return tuple(round(x+(y-x)*p) for x,y in zip(a,b))
def mask_alpha(im,k):
 if k>=.999:return im
 c=im.copy();c.putalpha(c.getchannel('A').point(lambda x:round(x*k)));return c
@lru_cache(maxsize=32)
def cmap(path):
 with TTFont(path,fontNumber=0,lazy=True) as font:return frozenset((font.getBestCmap() or {}).keys())
def check_glyphs(text,path):
 missing=sorted({ord(ch) for ch in text if not ch.isspace() and ord(ch) not in cmap(str(path)) and unicodedata.category(ch) not in ('Cf',)})
 if missing:raise ValueError('Font lacks glyphs: '+', '.join(f'U+{v:04X}' for v in missing[:12])+'. Select a font that covers the text.')
def clusters(text):
 out=[]
 for ch in text:
  if out and (unicodedata.combining(ch) or ch in ("\ufe0f","\ufe0e","\u200d") or out[-1].endswith("\u200d")):out[-1]+=ch
  else:out.append(ch)
 return out
def box_img(text,font,color,tracking=0):
 a,d=font.getmetrics();pad=max(9,round(font.size*.24));glyphs=clusters(text)
 if tracking:
  ext=sum(font.getlength(ch) for ch in glyphs)+max(0,len(glyphs)-1)*tracking
 else:ext=font.getlength(text)
 bbox=font.getbbox(text,anchor='ls');left=min(0,bbox[0]);right=max(ext,bbox[2])
 im=Image.new('RGBA',(max(1,math.ceil(right-left+2*pad)),a+d+2*pad))
 dr=ImageDraw.Draw(im);origin=pad-left
 if tracking==0:dr.text((origin,pad+a),text,font=font,fill=color,anchor='ls')
 else:
  x=origin
  for ch in glyphs:
   dr.text((round(x),pad+a),ch,font=font,fill=color,anchor='ls');x+=font.getlength(ch)+tracking
 return im,origin,a
class Engine:
 def __init__(self,c):
  self.c=c;self.id=c['id'];self.w=c['width'];self.h=c['height'];self.k=min(self.w/960,self.h/540)
  self.fg=rgba(c['color']);self.acc=rgba(c['accent']);self.bg=rgba(c['background']);self.fontpath=str(FONTS.get(c['font'],c['font']))
  self.font=ImageFont.truetype(self.fontpath,max(10,round(c['size']*self.k)))
  self.smallpath=str(FONTS.get(c['secondary_font'],c['secondary_font']))
  self.boldpath=str(FONTS.get(c['emphasis_font'],c['emphasis_font']))
  self.small=ImageFont.truetype(self.smallpath,max(10,round(19*self.k)))
  self.bold=ImageFont.truetype(self.boldpath,self.font.size)
  self.text=c['text'];self.cache={};self.cx=c['x']*self.w;self.cy=c['y']*self.h
  # Styles with intentionally different secondary structures cannot silently discard lines.
  multiline=set('fade-in fade-up fade-down lateral-settle scale-settle blur-resolve tracking-close tracking-open baseline-mask ascent-mask left-mask center-mask word-fade word-rise word-mask char-fade char-rise char-track line-fade line-rise line-mask quote-reveal quote-line closing-title quote-rule quote-context section-rule word-cumulative grapheme-cumulative'.split())
  if self.id not in multiline and len(self.text.splitlines())>1:raise ValueError('This effect accepts one line only; choose a multiline effect or split into cards.')
  if any('\n' in c[z] or '\r' in c[z] for z in ('secondary','alternate','units','label_before','label_after')):raise ValueError('Secondary fields must be single-line')
  if self.id.startswith(('char-','tracking-','word-','keyword-')) or self.id in ('grapheme-cumulative','caption-focus'):
   if any(ord(ch)>0x024f and not (0x2000<=ord(ch)<=0x206f) and not unicodedata.combining(ch) for ch in self.text):raise ValueError('Token-level and tracking effects support Latin text and common punctuation only. Use whole-line effects for complex scripts.')
  raw=self.text.splitlines() or [''];maxw=self.w*.77
  if c['x']!=.5:maxw=min(maxw,2*min(self.cx-self.w*.06,self.w*.94-self.cx)-self.w*.035)
  if self.id.startswith('lower-third') or self.id=='source-credit':maxw=self.w*.75 if c['x']==.5 else self.w*.93-self.cx
  if maxw<self.w*.12:raise ValueError('Position leaves insufficient safe width.')
  pair=self.id in ('timeline-span','range-display','before-after','scorecard')
  if pair:maxw=min(maxw,self.w*.32)
  if self.id=='footnote-link':maxw*=.8
  if self.id in ('quote-rule','quote-reveal','quote-line'):maxw*=.85
  alt_ids={'strike-replace','type-crossfade','type-match','type-slide','type-focus-swap','date-roll','number-roll','number-crossfade','timeline-span','before-after','range-display','scorecard'}
  def length(f,l):return max(f.getlength(l),f.getbbox(l,anchor='ls')[2])
  while True:
   self.lines=[]
   for l in raw:
    if self.id in multiline and length(self.font,l)>maxw:
     parts=re.findall(r'\S+\s*|\s+',l);cur=''
     for part in parts:
      candidate=cur+part
      if cur and length(self.font,candidate.rstrip())>maxw:self.lines.append(cur.rstrip());cur=part.lstrip()
      else:cur=candidate
     self.lines.append(cur.rstrip())
    else:self.lines.append(l)
   track_pad=max((len(clusters(l))*self.k*4*c['intensity'] for l in self.lines),default=0) if self.id in ('tracking-close','tracking-open','char-track') else 0
   widths=[max(length(self.font,l),length(self.bold,l))+track_pad for l in self.lines]
   if self.id in alt_ids:widths.append(max(length(self.font,c['alternate']),length(self.bold,c['alternate'])))
   if self.id=='type-match':widths.append(2*length(self.font,c['alternate'])-length(self.font,self.lines[0]))
   if self.id in ('number-crossfade','delta-display','metric-unit'):widths.extend([self.font.getlength(l+c['units']) for l in self.lines])
   if self.id=='count-up':widths.extend(self.font.getlength(f'{v:,}'+c['units']) for v in (c['start'],c['end']))
   if self.id in ('date-roll','number-roll'):widths.append(len(self.lines[0])*max(self.font.getlength(str(i)) for i in range(10)))
   if self.id in ('keyword-weight',):widths.append(self.bold.getlength(self.lines[0]))
   if max(widths,default=0)<=maxw and len(self.lines)*self.font.size*1.30<=self.h*.43:break
   if self.font.size<=max(10,round(16*self.k)):raise ValueError('Text too long for safe layout; shorten or split into cards.')
   self.font=ImageFont.truetype(self.fontpath,self.font.size-1);self.bold=ImageFont.truetype(self.boldpath,self.font.size)
  secfields=[]
  if self.id in set('chapter-kicker date-place quote-reveal quote-line lower-third lower-third-clean chapter-index timeline-pin timeline-span quote-rule quote-context citation-tag footnote-link source-banner map-location metric-context delta-display percentage-bar rank-card definition-card'.split()):secfields.append(c['secondary'].upper() if self.id in ('chapter-kicker','date-place') else c['secondary'])
  if self.id=='quote-context':secfields.append(c['alternate'])
  if self.id in ('metric-unit','range-display'):secfields.append(c['units'])
  if self.id in ('before-after','scorecard'):secfields.extend([c['label_before'],c['label_after']])
  small_limit=self.w*(.30 if pair else .72)
  while max((self.small.getlength(v) for v in secfields),default=0)>small_limit and self.small.size>max(9,round(12*self.k)):
   self.small=ImageFont.truetype(self.smallpath,self.small.size-1)
  if max((self.small.getlength(v) for v in secfields),default=0)>small_limit:raise ValueError('Secondary label too long; shorten it.')
  self.lineh=round(self.font.size*1.30);self.move=18*self.k*c['intensity']
 def raster(self,text,color=None,font=None,tracking=0):
  font=font or self.font;color=color or self.fg
  key=(text,color,font.path,font.size,round(tracking,1))
  if key not in self.cache:
   check_glyphs(text,font.path);self.cache[key]=box_img(text,font,color,round(tracking,1))
  return self.cache[key]
 def put(self,frame,text,x,baseline,*,p=1,dx=0,dy=0,blur=0,scale=1,mask=None,tracking=0,color=None,font=None,align='left'):
  if not text or p<=0:return
  im,pad,asc=self.raster(text,color,font,tracking)
  xx=x-pad if align=='left' else x-im.width/2
  yy=baseline-asc-pad
  if mask:
   typ,val=mask;val=clamp(val)
   if val<=0:return
   m=Image.new('L',im.size);d=ImageDraw.Draw(m);w,h=im.size
   if typ=='bottom':d.rectangle((0,round(h*(1-val)),w,h),fill=255)
   elif typ=='top':d.rectangle((0,0,w,round(h*val)),fill=255)
   elif typ=='left':d.rectangle((0,0,round(w*val),h),fill=255)
   elif typ=='center':d.rectangle((round(w*(1-val)/2),0,round(w*(1+val)/2),h),fill=255)
   im=im.copy();im.putalpha(ImageChops.multiply(im.getchannel('A'),m))
  if scale!=1:
   old=im.size;im=im.resize((max(1,round(old[0]*scale)),max(1,round(old[1]*scale))),Image.Resampling.LANCZOS);xx+=(old[0]-im.width)/2;yy+=(old[1]-im.height)/2
  if blur>.15:im=im.filter(ImageFilter.GaussianBlur(blur))
  im=mask_alpha(im,clamp(p));ox,oy=round(xx+dx),round(yy+dy)
  bbox=im.getchannel('A').getbbox()
  if bbox:
   left,top,right,bottom=bbox
   # Fail visibly rather than silently losing letters; callers preflight all frames before export.
   if ox+left<self.w*.025 or oy+top<self.h*.025 or ox+right>self.w*.975 or oy+bottom>self.h*.975:
    raise ValueError(f'{self.id}: text would leave safe canvas; shorten text or move position inward')
  frame.alpha_composite(im,(ox,oy))
 def progress(self,t,delay=0,span=None):
  limit=self.c['duration']*.78;delay=min(delay,limit*.38);span=min(span or self.c['in_time'],max(.001,limit-delay))
  return ease((t-delay)/span,self.c['easing'])
 def frame(self,t):
  c=self.c;id=self.id;W,H,k=self.w,self.h,self.k;m=self.move
  f=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(f)
  p=self.progress(t);q=ease((t-c['duration']*.40)/(c['duration']*.23),c['easing'])
  a=self.font.getmetrics()[0];base=self.cy+(a-self.font.getmetrics()[1])/2-(len(self.lines)-1)*self.lineh/2
  text=self.text; line=self.lines[0];alt=c['alternate']; size=self.font.size
  L=self.cx-self.font.getlength(line)/2
  def whole(**kw):
   for i,l in enumerate(self.lines):self.put(f,l,self.cx,base+i*self.lineh,align='center',**kw)
  def mark(x1,y1,x2,y2,col,width=2):
   ImageDraw.Draw(f).line((round(x1),round(y1),round(x2),round(y2)),fill=col,width=max(1,round(width*k)))
  if id in NEW_IDS:practical_draw(self,f,t)
  elif id=='fade-in':whole(p=p)
  elif id=='fade-up':whole(p=p,dy=m*(1-p))
  elif id=='fade-down':whole(p=p,dy=-m*(1-p))
  elif id=='lateral-settle':whole(p=p,dx=-m*1.4*(1-p))
  elif id=='scale-settle':whole(p=p,scale=1-.035*c['intensity']*(1-p))
  elif id=='blur-resolve':whole(p=p,blur=4*k*c['intensity']*(1-p))
  elif id in ('tracking-close','tracking-open'):whole(p=p,tracking=(4*(1-p) if id=='tracking-close' else -1.4*(1-p)+1.6*p)*k*c['intensity'])
  elif id in ('baseline-mask','ascent-mask','left-mask','center-mask'):
   typ={'baseline-mask':'bottom','ascent-mask':'top','left-mask':'left','center-mask':'center'}[id];whole(mask=(typ,p),dy=(m*.6*(1-p) if typ=='bottom' else -m*.5*(1-p) if typ=='top' else 0))
  elif id.startswith(('word-','char-','line-')):
   # At completion draw whole lines with original font shaping and kerning.
   last_delay=(len(self.lines)-1)*.10 if id.startswith('line-') else .35
   if t>=min(c['duration']*.78,c['in_time']+last_delay):whole();return self.finish(f)
   if id.startswith('line-'):
    for i,l in enumerate(self.lines):
     s=self.progress(t,i*.10,span=c['in_time']*.78)
     self.put(f,l,self.cx,base+i*self.lineh,align='center',p=s if id!='line-mask' else 1,dy=m*(1-s) if id!='line-fade' else 0,mask=('bottom',s) if id=='line-mask' else None)
   else:
    for li,l in enumerate(self.lines):
     tokens=re.findall(r'\S+\s*|\s+',l) if id.startswith('word-') else clusters(l)
     left=self.cx-self.font.getlength(l)/2
     for i,token in enumerate(tokens):
      delay=min(.35,i*.045 if id.startswith('char-') else i*.11)
      s=self.progress(t,delay,c['in_time']*.70)
      self.put(f,token,left,base+li*self.lineh,p=s if id!='word-mask' else 1,dy=m*.65*(1-s) if id in ('word-rise','word-mask','char-rise') else 0,dx=(i-(len(tokens)-1)/2)*1.7*k*(1-s)*c['intensity'] if id=='char-track' else 0,mask=('bottom',s) if id=='word-mask' else None)
      left=self.cx-self.font.getlength(l)/2+self.font.getlength(''.join(tokens[:i+1]))
  elif id.startswith('keyword-') or id=='caption-focus':
   if id=='caption-focus' and c['y']==.5:base=H*.84
   words=re.findall(r'\S+\s*|\s+',line);ki=max(0,min(len(words)-1,c['keyword']));widths=[max(self.font.getlength(w),self.bold.getlength(w)) if id=='keyword-weight' and i==ki else self.font.getlength(w) for i,w in enumerate(words)];x=self.cx-sum(widths)/2
   for i,word in enumerate(words):
    col=color_mix(self.fg,self.acc,p) if i==ki and id in ('keyword-color','caption-focus') else self.fg
    if id=='keyword-weight' and i==ki:
     self.put(f,word,x,base,p=1-p);self.put(f,word,x,base,p=p,font=self.bold)
    else:self.put(f,word,x,base,p=1 if i==ki or id!='keyword-focus' else 1-p*.28,blur=.55*k*p if id=='keyword-focus' and i!=ki else 0,color=col)
    x+=widths[i]
  elif id in ('underline-draw','underline-sweep','marker-reveal','bracket-reveal'):
   width=self.font.getlength(line);yy=base+size*.18
   if id=='marker-reveal':
    overlay=Image.new('RGBA',f.size); ImageDraw.Draw(overlay).line((round(L),round(base-size*.25),round(L+width*p),round(base-size*.25)),fill=(*self.acc[:3],65),width=max(1,round(size*.50))); f.alpha_composite(overlay)
   whole()
   if id=='underline-draw':mark(L,yy,L+width*p,yy,self.acc)
   elif id=='underline-sweep':mark(self.cx-width*p/2,yy,self.cx+width*p/2,yy,self.acc)
   elif id=='bracket-reveal':
    b=16*k;top=base-size*.85;bot=base+size*.2
    for x,s in ((L-b,-1),(L+width+b,1)):
     mark(x,top,x,top+(bot-top)*p,self.acc);mark(x,top,x-s*8*k*p,top,self.acc);mark(x,bot,x-s*8*k*p,bot,self.acc)
  elif id=='strike-replace':
   self.put(f,line,self.cx,base-12*k*q,align='center',p=1-.68*q)
   mark(L,base-size*.30,L+self.font.getlength(line)*p,base-size*.30,self.acc)
   self.put(f,alt,self.cx,base+size*.95,align='center',p=q,dy=8*k*(1-q),color=self.acc)
  elif id in ('type-crossfade','type-match','type-slide','type-focus-swap'):
   # True clipped vertical slide, or clean optical fade-through. Never overprint two phrases.
   if id=='type-slide':
    step=max(self.lineh,self.font.getmetrics()[0]+self.font.getmetrics()[1])+2*k
    layer=Image.new('RGBA',f.size)
    self.put(layer,line,self.cx,base,align='center',dy=-step*q)
    self.put(layer,alt,self.cx,base,align='center',dy=step*(1-q))
    window=Image.new('L',f.size);ImageDraw.Draw(window).rectangle((0,round(base-self.font.getmetrics()[0]),W,round(base+self.font.getmetrics()[1])),fill=255)
    layer.putalpha(ImageChops.multiply(layer.getchannel('A'),window));f.alpha_composite(layer)
   else:
    old=q<.5;weight=.20+.80*(1-2*q if old else 2*q-1)
    blurv=2.2*k*(1-weight) if id=='type-focus-swap' else 0
    if id=='type-match':
     first=line.split(' ');second=alt.split(' ');common=[]
     for aa,bb in zip(first,second):
      if aa!=bb:break
      common.append(aa)
     prefix=(' '.join(common)+' ') if common and len(common)<min(len(first),len(second)) else ''
     if prefix:
      self.put(f,prefix,L,base)
      self.put(f,(line if old else alt)[len(prefix):],L+self.font.getlength(prefix),base,p=weight)
     else:self.put(f,line if old else alt,L,base,p=weight)
    else:self.put(f,line if old else alt,self.cx,base,align='center',p=weight,blur=blurv)
  elif id in ('date-roll','number-roll'):
   start=line;end=alt
   if not (start.isdigit() and end.isdigit() and len(start)==len(end)):raise ValueError('Roll needs two equal-length strings of digits.')
   dw=max(self.font.getlength(str(x)) for x in range(10));x=self.cx-len(start)*dw/2
   for i,(a_,b_) in enumerate(zip(start,end)):
    if a_==b_:self.put(f,a_,x,base)
    else:
     s=self.progress(t,min(i*.05,.2),span=c['in_time'])
     self.put(f,a_,x,base,dy=-size*.6*s,mask=('top',1-s));self.put(f,b_,x,base,dy=size*.6*(1-s),mask=('bottom',s))
    x+=dw
  elif id=='count-up':
   val=round(c['start']+(c['end']-c['start'])*p);self.put(f,f'{val:,}'+c['units'],self.cx,base,align='center')
  elif id=='number-crossfade':
   old=q<.5;weight=.22+.78*(1-2*q if old else 2*q-1)
   self.put(f,(line if old else alt)+c['units'],self.cx,base,align='center',p=weight)
  elif id=='fraction-reveal':
   parts=line.split('/')
   if len(parts)!=2:raise ValueError('Fraction needs numerator / denominator.')
   self.put(f,parts[0].strip(),self.cx,base-size*.60,align='center',mask=('bottom',p))
   mark(self.cx-46*k,base-size*.28,self.cx-46*k+92*k*p,base-size*.28,self.acc)
   self.put(f,parts[1].strip(),self.cx,base+size*.52,align='center',p=self.progress(t,.18))
  elif id in ('chapter-kicker','date-place','quote-reveal','quote-line'):
   cap=c['secondary'];top=base-size*.85
   if id in ('chapter-kicker','date-place'):
    self.put(f,cap.upper(),L,top,p=self.progress(t,0,c['in_time']*.55),font=self.small,color=self.acc)
    mark(L,top+6*k,L+42*k*p,top+6*k,self.acc)
    whole(p=self.progress(t,.17),dy=m*.4*(1-p))
   else:
    self.put(f,'“',self.cx-max(self.font.getlength(l) for l in self.lines)/2-24*k,base-(len(self.lines)-1)*self.lineh/2,align='center',p=p,color=self.acc)
    for i,l in enumerate(self.lines):self.put(f,l,self.cx,base+i*self.lineh,align='center',p=self.progress(t,i*.10,c['in_time']*.8))
    self.put(f,cap,self.cx,base+(len(self.lines)-1)*self.lineh+size*.75,align='center',p=self.progress(t,.34),font=self.small,color=self.acc)
  elif id in ('lower-third','lower-third-clean'):
   x=c['x']*W if c['x']!=.5 else W*.105;by=c['y']*H if c['y']!=.5 else H*.78
   width=max(self.font.getlength(line),self.small.getlength(c['secondary']))
   if id=='lower-third-clean':
    ImageDraw.Draw(f).rectangle((x-10*k,by-size*.95,x-10*k+(width+20*k)*p,by+28*k),fill=(22,29,25,220))
   mark(x,by+7*k,x+width*p,by+7*k,self.acc)
   self.put(f,line,x,by,p=p,dy=m*.5*(1-p),color=rgba('#f8f0dc') if id=='lower-third-clean' else self.fg)
   self.put(f,c['secondary'],x,by+26*k,font=self.small,p=self.progress(t,.18),color=self.acc if id=='lower-third' else rgba('#f5ebd9'))
  elif id=='source-credit':
   self.put(f,line,W*.10 if c['x']==.5 else self.cx,H*.89 if c['y']==.5 else self.cy,p=p,font=self.small)
  elif id=='caption-line':
   self.put(f,line,self.cx,H*.84 if c['y']==.5 else self.cy,align='center',p=p,dy=m*.23*(1-p))
  elif id=='closing-title':whole(p=p*(1-ease((t-c['duration']*.81)/(c['duration']*.19),c['easing'])))
  else:raise ValueError(id)
  return self.finish(f)
 def finish(self,f):
  bb=f.getchannel('A').getbbox()
  if bb and (bb[0]<self.w*.025 or bb[1]<self.h*.025 or bb[2]>self.w*.975 or bb[3]>self.h*.975):
   raise ValueError(f'{self.id}: graphic would leave safe canvas; shorten text or move position inward')
  if self.c['alpha']:return f
  bg=Image.new('RGBA',f.size,self.bg);bg.alpha_composite(f);return bg
def config(id,**over):
 e=PRESETS[id];c=dict(id=id,text=e['sample'],alternate='A different outcome',secondary='CHAPTER 02',width=960,height=540,duration=3.2,in_time=.8,easing='smooth',intensity=1.,font='serif',secondary_font='sans',emphasis_font='bold',size=49,color='#ede5d3',accent='#c6a364',background='#192b24',alpha=False,x=.5,y=.50,start=0,end=128,units='',keyword=1,point=[.28,.62],percent=62,label_before='BEFORE',label_after='AFTER')
 if id in ('date-roll','number-roll','number-crossfade'):c.update(alternate={'date-roll':'2024','number-roll':'258','number-crossfade':'56'}[id],font='sans',size=90)
 if id=='count-up':c.update(size=96,font='sans')
 if id.startswith('lower-third'):c.update(font='bold',size=34,secondary='Interview • illustrative identity')
 if id=='date-place':c.update(secondary='MARCH 1998 · ILLUSTRATIVE')
 if id.startswith('quote-'):c.update(secondary='ORIGINAL SAMPLE — NOT A REAL QUOTATION',font='italic',size=42)
 if id.startswith('caption-'):c.update(font='sans',size=28)
 if id=='source-credit':c.update(font='sans',size=25)
 if id=='strike-replace':c.update(alternate='The revised plan')
 if id=='type-match':c.update(alternate='A rising pressure')
 if id=='keyword-weight':c.update(font='sans')
 if id in NEW_IDS:
  c.update(font='sans',size=43,secondary='ILLUSTRATIVE CONTEXT',alternate='18')
  if id in ('chapter-index','timeline-pin','timeline-span'):c.update(font='serif',secondary={'chapter-index':'CHAPTER 03','timeline-pin':'1998 · ILLUSTRATIVE','timeline-span':'ILLUSTRATIVE PERIOD'}[id],alternate='2024')
  if id in ('quote-rule','quote-context'):c.update(font='italic',size=39,secondary='ORIGINAL SAMPLE — NOT A REAL QUOTATION',alternate='ILLUSTRATIVE CONTEXT')
  if id=='footnote-link':c.update(secondary='[1]')
  if id=='metric-unit':c.update(units='units',size=68)
  if id in ('metric-context','delta-display','percentage-bar','rank-card'):c.update(size=65,secondary={'metric-context':'ILLUSTRATIVE QUANTITY','delta-display':'ILLUSTRATIVE CHANGE','percentage-bar':'ILLUSTRATIVE SHARE','rank-card':'ILLUSTRATIVE RANK'}[id])
  if id=='scorecard':c.update(alternate='4',label_before='PLAYER A',label_after='PLAYER B')
  if id=='range-display':c.update(alternate='28',units='ILLUSTRATIVE RANGE')
  if id=='definition-card':c.update(secondary='A decisive opportunity in play')
  if id=='map-location':c.update(secondary='ILLUSTRATIVE MAP')
  if id in ('map-location','annotation-leader'):c.update(y=.34,point=[.28,.66],size=32)
 c.update(over)
 if id=='percentage-bar':
  if not 0<=float(c['percent'])<=100:raise ValueError('percent must be 0..100')
  c['text']=f"{float(c['percent']):g}%"
 if len(c['point'])!=2 or not all(isinstance(v,(float,int)) and math.isfinite(v) and .05<=v<=.95 for v in c['point']):raise ValueError('point must be normalized within 5–95% canvas')
 if not all(isinstance(c[z],(int,float)) and math.isfinite(c[z]) for z in ('width','height','duration','in_time','size','intensity','x','y')):raise ValueError('Numeric parameters must be finite')
 if c['width']<160 or c['height']<160 or c['size']<12:raise ValueError('Invalid dimensions or size')
 if not isinstance(c['text'],str) or not c['text'].strip():raise ValueError('Text must not be empty')
 if c['duration']<=0 or c['in_time']<=0 or not 0<=c['intensity']<=2 or not 0<=c['x']<=1 or not 0<=c['y']<=1:raise ValueError('Invalid duration, intensity or position')
 return c
def render(id,output,fps=24,demo=False,**over):
 c=config(id,**over);e=Engine(c);w,h=c['width'],c['height'];alpha=c['alpha']
 if fps<1 or fps>120 or round(c['duration']*fps)<2:raise ValueError('Use 1–120 fps and at least two output frames.')
 if w%2 or h%2:raise ValueError('Use even width and height.')
 out=Path(output).resolve();out.parent.mkdir(parents=True,exist_ok=True)
 if alpha and out.suffix.lower()!='.mov':raise ValueError('Alpha output requires .mov (PNG codec).')
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba' if alpha else 'rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an']
 cmd+=['-c:v','png','-pix_fmt','rgba','-threads','2'] if alpha else ['-c:v','libx264','-pix_fmt','yuv420p','-crf','20','-preset','veryfast','-threads','2','-movflags','+faststart']
 tmp=out.with_name(out.stem+'.partial'+out.suffix)
 p=subprocess.Popen(cmd+[str(tmp)],stdin=subprocess.PIPE)
 try:
  for i in range(round(c['duration']*fps)):
   f=e.frame(i/fps)
   if demo:
    d=ImageDraw.Draw(f);k=h/540
    font=ImageFont.truetype(str(FONTS['sans']),round(18*k));small=ImageFont.truetype(str(FONTS['sans']),round(16*k))
    num=list(PRESETS).index(id)+1
    d.text((round(w*.06),round(h*.06)),f'{num:02d}  /  {PRESETS[id]["family"].upper()}',font=font,fill=e.acc)
    d.text((round(w*.06),round(h*.944)),PRESETS[id]['title'],font=small,fill=e.fg)
   p.stdin.write((f if alpha else f.convert('RGB')).tobytes())
 except BaseException:
  p.stdin.close();p.wait();tmp.unlink(missing_ok=True);raise
 else:p.stdin.close();p.wait()
 if p.returncode:tmp.unlink(missing_ok=True);raise RuntimeError(f'FFmpeg exited {p.returncode}')
 tmp.replace(out)
 return out
def cli():
 ap=argparse.ArgumentParser();sub=ap.add_subparsers(dest='cmd',required=True)
 sub.add_parser('list');inf=sub.add_parser('info');inf.add_argument('id',choices=PRESETS)
 r=sub.add_parser('render');r.add_argument('id',choices=PRESETS);r.add_argument('--output',required=True);r.add_argument('--fps',type=int,default=24);r.add_argument('--params',default='{}');r.add_argument('--alpha',action='store_true')
 a=ap.parse_args()
 if a.cmd=='list':print('\n'.join(f'{k:24s} {v["family"]:12s} {v["title"]}' for k,v in PRESETS.items()))
 elif a.cmd=='info':print(json.dumps({**PRESETS[a.id],'defaults':config(a.id)},indent=2))
 else:
  opts=json.loads(a.params)
  if a.alpha:opts['alpha']=True
  print(render(a.id,a.output,a.fps,**opts))
if __name__=='__main__':cli()
