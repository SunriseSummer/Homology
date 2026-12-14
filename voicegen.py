"""MeloTTS Chinese via sherpa-onnx. Re-use release voice clips to reproduce exact timings."""
import os,sys,time,hashlib,re,glob
from concurrent.futures import ProcessPoolExecutor
import numpy as np,soundfile as sf
from pathlib import Path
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
 return c.split('~')[0].replace('^','')
def say(c):
 txt=c.split('~')[-1].replace('^','')
 for a,b in [('作差。','做差分。'),('相减','相减'),('同调','同调'),('模二','摩二'),('模四','摩四'),('模十','摩十'),('模六','摩六'),('模一','摩一'),('几何','几何'),('张量','张量'),('行列','行列'),('齐次','齐次')]:
  txt=txt.replace(a,b)
 return txt
def name(id,j):return 'voice/'+id+'-%d.flac'%j
def init():
 import sherpa_onnx as s
 global t
 p=os.environ['MELO']+'/'
 m=s.OfflineTtsVitsModelConfig(model=p+'model.onnx',tokens=p+'tokens.txt',lexicon=p+'lexicon.txt',dict_dir=p+'dict',noise_scale=.42,noise_scale_w=.52)
 t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(vits=m,num_threads=1)))
def synth(work):
 id,j,tx=work
 f=name(id,j)
 if os.path.exists(f):return
 a=t.generate(tx,speed=.83)
 w=np.asarray(a.samples); sr=a.sample_rate
 pos=np.where(np.abs(w)>.008)[0]
 w=w[max(0,pos[0]-int(.105*sr)):pos[-1]+int(.155*sr)]
 w=w/np.max(np.abs(w))*.88
 sf.write(f+'.new',w,sr,format='FLAC')
 os.replace(f+'.new',f)
 print(f,round(len(w)/sr,2),tx,flush=True)
if __name__=='__main__':
 jobs=[(a[3],j,say(c)) for a in read() for j,c in enumerate(a[-1]) if int(os.environ.get('MIN',0))<=a[0] and not os.path.exists(name(a[3],j))]
 if jobs:
  with ProcessPoolExecutor(int(os.environ.get("N",4)),initializer=init) as ex: list(ex.map(synth,jobs))
