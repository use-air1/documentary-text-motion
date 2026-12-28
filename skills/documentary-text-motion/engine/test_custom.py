"""Custom text, long and multiline, geometry, alpha codec, no partial-output regression."""
from render import *
from PIL import ImageChops
import tempfile,concurrent.futures,hashlib
def test():
 result=[]
 tests=[
 ('fade-up',dict(text='A long documentary title with exact words — evidence, context, and consequences.',font='serif',size=66)),
 ('line-rise',dict(text='Montréal — 1998.\nA second line: café, déjà vu.\nNo lost punctuation.',size=52)),
 ('word-cumulative',dict(text='The record changed — again.\nA verified second line.')),
 ('grapheme-cumulative',dict(text='Café déjà vu — 1998!')),
 ('word-mask',dict(text='Exact words: café, context & evidence.')),
 ('char-track',dict(text='Café — 1998!')),
 ('tracking-open',dict(text='A FALL & RETURN!')),
 ('lower-third',dict(text='Dr. Alexandra Reed',secondary='Illustrative research lead',font='bold')),
 ('lower-third-clean',dict(text='A. O’Connor',secondary='Original sample — no real identity')),
 ('quote-rule',dict(text='“Evidence first.”\n“Context matters.”',secondary='ILLUSTRATIVE — ORIGINAL WORDS')),
 ('before-after',dict(text='124',alternate='258',label_before='BEFORE',label_after='AFTER')),
 ('scorecard',dict(text='6',alternate='4',label_before='PLAYER ONE',label_after='PLAYER TWO')),
 ('timeline-span',dict(text='1913',alternate='1924',secondary='ILLUSTRATIVE PERIOD')),
 ('metric-unit',dict(text='42',units='km')),
 ('percentage-bar',dict(percent=37.5,secondary='ILLUSTRATIVE SHARE')),
 ('annotation-leader',dict(text='Evidence point',point=[.22,.7],x=.58,y=.33)),
 ('date-roll',dict(text='1998',alternate='2024')),
 ('number-crossfade',dict(text='42',alternate='58',units=' km')),
 ('footnote-link',dict(text='The source changed.',secondary='[12]')),
 ('definition-card',dict(text='A pivot',secondary='A change in approach')),
 ('caption-focus',dict(text='The evidence came later.',keyword=2)),
 ('source-banner',dict(text='Archive record 42',secondary='Illustrative attribution')),
 ('fade-in',dict(text='A',color='#ddbb66',accent='#fff9e1',font='italic',x=.52,y=.42)),
 ]
 with tempfile.TemporaryDirectory() as td:
  root=Path(td)
  for id,opt in tests:
   for w,h in [(640,360),(360,640)]:
    c=config(id,width=w,height=h,duration=2.1,alpha=True,**opt);e=Engine(c)
    n=round(c['duration']*24)
    allf=[e.frame(i/24) for i in range(n)]
    assert allf[-1].getchannel('A').getbbox()
    assert allf[-1].tobytes()==allf[-3].tobytes(),id
    if id in ('word-cumulative','grapheme-cumulative','word-mask','char-track','line-rise'):
     # At settled endpoint exact typography matches a whole-line raster for the same final placement.
     a,d=e.font.getmetrics();base=e.cy+(a-d)/2-(len(e.lines)-1)*e.lineh/2
     ref=Image.new('RGBA',(w,h))
     for li,l in enumerate(e.lines):e.put(ref,l,e.cx,base+li*e.lineh,align='center')
     # A cumulative prefix uses fixed text origin, so allow a one-pixel alignment difference only.
     x1,y1,x2,y2=ref.getchannel('A').getbbox();a1,b1,a2,b2=allf[-1].getchannel('A').getbbox()
     assert max(abs(x1-a1),abs(y1-b1),abs(x2-a2),abs(y2-b2))<=2,(id,(x1,y1,x2,y2),(a1,b1,a2,b2))
     assert abs(sum(ref.getchannel('A').histogram()[1:])-sum(allf[-1].getchannel('A').histogram()[1:]))<=max(10,sum(ref.getchannel('A').histogram()[1:])*.04)
    result.append({'id':id,'size':[w,h],'frames':n,'status':'PASS'})
  # Actual encoded MOV raw decoded equals the deterministic 8-bit RGBA frame bytes exactly.
  for id,opt in [tests[1],tests[3],tests[7],tests[9],tests[13],tests[14],tests[15]]:
   w,h=360,640
   out=root/(id+'.mov');dur=1.5
   render(id,out,24,alpha=True,width=w,height=h,duration=dur,**opt)
   raw=subprocess.check_output(['ffmpeg','-v','error','-i',str(out),'-f','rawvideo','-pix_fmt','rgba','-'])
   eng=Engine(config(id,width=w,height=h,duration=dur,alpha=True,**opt))
   expected=b''.join(eng.frame(j/24).tobytes() for j in range(round(dur*24)))
   assert raw==expected,id
   result.append({'id':id,'alpha':'RGBA PNG MOV exact frame bytes','frames':round(dur*24),'status':'PASS'})
  # reject unsupported text and malformed inputs explicitly; never leave partial file
  for id,opt in [('fade-in',dict(text='A',x=.01)),('char-rise',dict(text='中文')),('lower-third',dict(text='line one\nline two')),('date-roll',dict(text='1998',alternate='20')),('percentage-bar',dict(percent=130)),('fade-in',dict(text='𝄞'))]:
   out=root/'bad.mp4'
   try:render(id,out,24,width=360,height=640,duration=1,**opt)
   except (ValueError,OSError):assert not out.exists() and not list(root.glob('*.partial.*'));result.append({'id':id,'guard':'rejected invalid input','status':'PASS'})
   else:raise AssertionError('unexpected success '+id)
 Path('CUSTOM-TEST-RESULTS.json').write_text(json.dumps(result,indent=2))
 print('PASS',len(result),'custom checks')
if __name__=='__main__':test()
