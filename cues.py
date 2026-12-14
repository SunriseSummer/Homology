"""Use real word boundaries. No speech-rate conversion or digital time stretching."""
import json,sys,zipfile
from pathlib import Path
from scipy.signal import resample_poly
import soundfile as sf
import numpy as np
from voicegen import read,say,normalize,signature,name

def split_takes(ids=None):
 scenes=read()
 Path("voice").mkdir(exist_ok=True)
 if ids is None: ids=range(len(scenes))
 for k in ids:
  _,_,_,slug,_,_,captions=scenes[k]
  mp=Path('audio')/('%02d.mp3'%k)
  meta=mp.with_suffix('.json')
  if not mp.exists() or not meta.exists():
   with zipfile.ZipFile('narration.zip') as z:
    for file in (mp,meta):z.extract(file.as_posix(),'.')
  b=json.loads(meta.read_text())
  txt=''.join(map(say,captions))
  assert b['sig']==signature(k,txt),f'Changed speech, re-record scene {k}'
  marks=b['marks']
  assert normalize(txt)==normalize(''.join(m[2] for m in marks)),k
  x,s=sf.read(mp,dtype='float32')
  assert s==24000 and x.ndim==1
  m=0
  for j,c in enumerate(captions):
   i=m
   match=''
   while len(match)<len(normalize(say(c))):
    match+=normalize(marks[m][2])
    m+=1
   assert match==normalize(say(c)),(k,j,match)
   a=max(0,round((marks[i][0]-.05)*s))
   d=min(len(x),round((marks[m-1][1]+.205)*s))
   if m<len(marks):assert d<(marks[m][0]-.05)*s
   take=x[a:d]
   # Both cuts fall in pauses, not in a phoneme.
   assert max(np.max(abs(take[:480])),np.max(abs(take[-480:])))<.015,(k,j)
   pcm=resample_poly(take,147,80)
   assert len(pcm)>44100 and np.max(np.abs(pcm))<1.0
   sf.write(name(slug,j),pcm,44100,subtype='PCM_24')
  assert m==len(marks)
  print(f'{k:02d} {slug}: {m} word marks, {len(captions)} cues',flush=True)

if __name__=='__main__':split_takes([int(v) for v in sys.argv[1:]] or None)
