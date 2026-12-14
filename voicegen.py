"""Mandarin narration. The release contains the finished takes, with no online dependency for rendering."""
import os,sys,asyncio,json,hashlib,re
from pathlib import Path
import numpy as np
import soundfile as sf

VOICE="zh-CN-YunyangNeural"
def read():
 out=[]
 for l in Path("story.txt").read_text().splitlines():
  if l.startswith('#'):
   ch,title,eng=l[1:].split('|')
  elif l and not l.startswith('//'):
   id,topic,eq,*cc=l.split('|')
   assert len(cc)>=3,l
   out.append((int(ch),title,eng,id,topic,eq,cc))
 assert len(set(x[3] for x in out))==len(out)
 return out
def words(c):
 return c.split('~')[0]
def say(c):
 return c.split('~')[-1]
def name(id,j):
 return f'voice/{id}-{j}.flac'
def normalize(s):
 return re.sub('[^一-龥a-zA-Z0-9]','',s).lower()
def rate(k):
 return '-4%' if k in (0,2,8,35,41,43,47,64,65) else '-2%'
def signature(k,tx):
 return hashlib.sha256((VOICE+rate(k)+tx).encode()).hexdigest()
async def record(k,scene):
 import edge_tts
 a=Path('audio')/('%02d.mp3'%k);b=a.with_suffix('.json')
 tx=''.join(say(c) for c in scene[-1])
 if a.exists() and b.exists() and json.loads(b.read_text())['sig']==signature(k,tx):return
 for attempt in range(4):
  try:
   pieces=[];marks=[]
   async for seg in edge_tts.Communicate(tx,VOICE,rate=rate(k),boundary='WordBoundary',connect_timeout=20,receive_timeout=90).stream():
    if seg['type']=='audio':pieces.append(seg['data'])
    elif seg['type']=='WordBoundary':marks.append([seg['offset']/1e7,(seg['offset']+seg['duration'])/1e7,seg['text']])
   assert marks and len(b''.join(pieces))>10000
   a.write_bytes(b''.join(pieces))
   b.write_text(json.dumps(dict(sig=signature(k,tx),rate=rate(k),marks=marks),ensure_ascii=False))
   msg=''.join(d[2] for d in marks)
   print('take',k,len(marks),marks[-1][1],sf.info(a).duration,normalize(tx)==normalize(msg),flush=True)
   return
  except Exception as exc:
   print(k,attempt,type(exc).__name__,str(exc)[:130],flush=True)
   if attempt==3:raise
   await asyncio.sleep(2**(attempt+1))
async def generate(indices):
 Path('audio').mkdir(exist_ok=True)
 tasks=asyncio.Semaphore(3);scenes=read()
 async def run(k):
  async with tasks:await record(k,scenes[k])
 results=await asyncio.gather(*(run(k) for k in indices),return_exceptions=True)
 for r in results:
  if isinstance(r,BaseException):raise r
if __name__=='__main__':
 if '--pack' in sys.argv:
  from cues import split_takes
  from zipfile import ZipFile, ZIP_DEFLATED
  split_takes()
  with ZipFile('narration.tmp.zip','w',compression=ZIP_DEFLATED) as archive:
   for k in range(len(read())):
    for ext in ('.json','.mp3'):archive.write('audio/%02d'%k+ext)
  os.replace('narration.tmp.zip','narration.zip')
 elif '--record' in sys.argv:
  ids=[int(v) for v in sys.argv[2:]] or list(range(len(read())))
  asyncio.run(generate(ids))
 else:
  from cues import split_takes
  split_takes()
