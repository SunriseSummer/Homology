"""An original score. Notes are rendered from oscillators, no sample library."""
from film import script,timings,FPS
import numpy as np,math,os,random
from functools import lru_cache
import soundfile as sf
from scipy.signal import butter,sosfilt
from pathlib import Path
SR=22050
# Open voicings, with returning fourth and ninth.
score=[[38,45,52,53,60,64],[34,41,48,53,57,62],[41,48,55,57,60,67],[36,43,50,52,55,62],
[31,38,45,46,53,57],[33,40,50,52,57,60],[36,43,48,52,57,64],[38,45,50,55,60,65]]
paths=[[0,1,2,3],[4,1,2,3],[0,6,1,4],[5,0,2,6],[4,5,0,3],[1,0,4,3],[0,2,1,3],[2,6,1,0],[4,0,1,2],[1,2,3,5],[0,4,5,3],[1,6,4,0]]
@lru_cache(180)
def sample(note,style):
 freq=440*2**((note-69)/12)
 n=int(SR*[9.3,5.4,2.85,1.3,5.8][style])
 t=np.arange(n,dtype=np.float32)/SR;phase=t*(2*np.pi*freq)
 if style==0:
  w=.52*np.sin(phase)+.235*np.sin(phase*1.0025+.45)+.18*np.sin(phase*.997-1)+.13*np.sin(phase*2.001)
  env=np.sin(np.pi*t/9.3)**1.65
 elif style==1:
  w=.73*np.sin(phase+.36*np.exp(-4*t)*np.sin(2*phase))+.2*np.sin(phase*1.0019)+.24*np.sin(phase*2.001)*np.exp(-2*t)+.12*np.sin(phase*3.006)*np.exp(-3*t)
  env=(1-np.exp(-96*t))*np.exp(-1.23*t)
 elif style==2:
  w=np.sin(phase)+.19*np.sin(2.007*phase)+.09*np.sin(phase*4.06);env=(1-np.exp(-160*t))*np.exp(-2.5*t)
 elif style==3:
  w=np.sin(phase*1.003+.6*np.sin(phase*2.5)*np.exp(-32*t))
  env=(1-np.exp(-440*t))*np.exp(-6.4*t)
 else:
  w=.67*np.sin(phase)+.31*np.sin(phase*1.005)+.17*np.sin(phase*2.008+.2)
  env=np.sin(np.pi*t/5.8)**2
 return (w*env).astype(np.float32)
def score_audio():
 os.makedirs('stems',exist_ok=True)
 total=0
 for ch in range(12):
  group=[i for i,r in enumerate(script) if r[0]==ch]
  rng=random.Random(711+ch)
  offsets=[0]+list(np.cumsum([timings(k)[0]/FPS for k in group]))
  dur=offsets[-1]
  n=int(round(SR*dur))
  stereo=np.zeros((n,2),np.float32)
  def cue(sec,note,style,gain,pan=.5):
   a=round(SR*sec)
   if a>=n:return
   line=sample(note,style)
   for channel in range(2):
    j=max(0,a);i=max(0,-a);m=min(n-j,len(line)-i)
    if m>0:stereo[j:j+m,channel]+=line[i:i+m]*(gain*np.sqrt(abs(1-pan-channel)))
  beat=[.94,.83,.74,.84,.96,.82,.83,.81,1.02,.74,.795,1.05][ch]
  pat=paths[ch]
  for i in range(math.ceil(dur/(beat*8))):
   sec=i*beat*8; idx=pat[i%4]; c=score[idx]
   if i and i%8 in (6,7) and ch not in [0,11]:continue
   for h in range(5):
    cue(sec-1.65+h*.06,c[h],0,[.0088,.0064,.0047,.0037,.0026][h],[.48,.65,.28,.8,.17][h])
   for j in range(2):
    if i%4==2 and j==1:continue
    start=sec+beat*(j*4+.04)
    if rng.random()<.88:cue(start,c[1]+12*(i%3==2),1,.0092,rng.uniform(.23,.71))
    if rng.random()<.64:cue(start+beat*rng.choice([1.5,2,3,3.5]),c[rng.choice([2,4,5])],1,.008,rng.uniform(.25,.87))
    if ch in [2,5,7,9,10] and i%3!=0:
     for m in range(3):cue(start+beat*(.5+m),c[3+(j+m)%3]+12,2,.0036,.19+.28*m)
   if i%4==0:
    for j,n0 in enumerate([0,7,14,15,14,7]):
     cue(sec+[.35,1.23,2.89,3.86,4.74,6.6][j]*beat,62+n0,1,.011 if ch in [0,11] else .0055,.2+.11*j)
  for t0,k in zip(offsets,group):
   prominent=(k==group[0] or k in [2,65])
   if prominent:
    for j,tone in enumerate([50,57,64,69,77]):
     cue(t0+.04+j*.19,tone,1,.027-j*.003,.2+j*.135)
    cue(t0,38,4,.032,.5)
   elif k%2:cue(t0+.23,rng.choice([62,69,74]),2,.009,.4)
   if script[k][3] in ['carry','assoc','change','birth','death','logical','fault','cancel','torlist','weights','decode','odd','lift','compress','lattice','helix']:
    for j,(a,b) in enumerate(timings(k)[1]):
     cue(t0+a-.16,[62,69,72,76][j],3,.012,.22+.18*j)
  if ch==11:
   for j,note in enumerate([38,45,52,57,62,69]):cue(dur-5.25+.26*j,note,1,.035,.22+.088*j)
  # sparse cross-channel echoes
  for delay,weight in [(0.217,.15),(.36,.093),(.52,.064),(.817,.053)]:
   d=int(delay*SR);stereo[d:]+=stereo[:-d,::-1].copy()*weight
  stereo[:int(.22*SR)]*=np.linspace(0,1,int(.22*SR),dtype=np.float32)[:,None]
  stereo[-2*SR:]*=np.linspace(1,0,2*SR,dtype=np.float32)[:,None]
  sf.write(f'stems/{ch:02d}.flac',stereo,SR,subtype='PCM_24')
  print(ch,round(dur,1),round(20*np.log10(np.mean(stereo**2)**.5),1),flush=True)
if __name__=='__main__':score_audio()
