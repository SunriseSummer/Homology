import os,sys,math,subprocess as sp
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly,sosfilt,butter
from scipy.ndimage import uniform_filter1d
from film import FPS,script,timings,name,words
SR=44100
def stamp(sec,subs=False):
 n=round(sec*1000);h,n=divmod(n,3600000);m,n=divmod(n,60000);s,n=divmod(n,1000)
 return ('%02d:%02d:%02d,%03d'%(h,m,s,n)) if subs else ('%02d:%02d'%(60*h+m,s))
def subtitles():
 srt=[];md=['# 同调代数 · 一圈之后，还留下什么？','','按场景整理的中文字幕与核心公式。时间码指向成片中的镜头起点。','']
 idx=0;frames=0;chapters=[]
 for k,scene in enumerate(script):
  ch,cn,en,id,top,eq,cc=scene
  if k==0 or script[k-1][0]!=ch:
   chapters.append((frames,cn));md+=[f'## {ch:02d}　{cn}','']
  n,bounds=timings(k);base=frames/FPS;frames+=n
  md+=[f'### {stamp(base)}　{top}','']
  if eq.strip():md+=['$$',eq,'$$','']
  for c,(l,r) in zip(cc,bounds):
   idx+=1
   srt.extend([str(idx),stamp(base+l-.07,True)+' --> '+stamp(base+r+.10,True),words(c),''])
  md+=[''.join(words(c) for c in cc),'']
 Path('Subtitles.zh.srt').write_text('\n'.join(srt),encoding='utf-8-sig')
 Path('Transcript.md').write_text('\n'.join(md))
 meta=[';FFMETADATA1','title=同调代数 · 一圈之后，还留下什么？','artist=同调代数 · 数学与工程','comment=中文合成旁白 · 原创程序化音乐与动画']
 for i,(f,cn) in enumerate(chapters):
  end=chapters[i+1][0] if i+1<len(chapters) else frames
  meta+=['[CHAPTER]',f'TIMEBASE=1/{FPS}',f'START={f}',f'END={end}',f'title={i:02d}  {cn}']
  print(stamp(f/FPS),cn,f)
 Path('chapters.ffmeta').write_text('\n'.join(meta)+'\n')
 Path('concat.txt').write_text(''.join(f"file 'clips/{i:02d}.mp4'\nduration {timings(i)[0]/FPS:.10f}\n" for i in range(len(script))))
 print('total',frames,frames/FPS,idx)
 return frames
def process(w):
 w=sosfilt(butter(2,74,btype='highpass',fs=SR,output='sos'),w).astype(np.float32)
 # Broad, gentle leveling. Silence does not command large gain.
 e=np.sqrt(np.maximum(0,uniform_filter1d(w*w,size=round(.31*SR),mode='nearest')))
 factor=np.clip((.102/np.maximum(.022,e))**.57,.65,2.15)
 w=w*uniform_filter1d(factor,round(.15*SR))
 w=w*(.111/max(.01,np.sqrt((w*w).mean())))
 w[:260]*=np.linspace(0,1,260);w[-640:]*=np.linspace(1,0,640)
 return w
def mix():
 frames=0
 with sf.SoundFile('soundtrack.wav','w',samplerate=SR,channels=2,subtype='PCM_16') as out:
  for ch in range(12):
   group=[i for i,r in enumerate(script) if r[0]==ch]
   score,sr=sf.read('stems/%02d.flac'%ch,dtype='float32')
   score=resample_poly(score,2,1,axis=0);off=0
   for k in group:
    n,bounds=timings(k);L=round((frames+n)*SR/FPS)-round(frames*SR/FPS)
    m=score[off:off+L].copy();off+=L
    if len(m)<L:m=np.pad(m,((0,L-len(m)),(0,0)))
    v=np.zeros(L,np.float32)
    for j,(l,r) in enumerate(bounds):
     sig,sr=sf.read(name(script[k][3],j),dtype='float32');assert sr==SR
     b=round(l*SR)
     v[b:b+len(sig)]=process(sig)
    # Short early reflections, -31 dB or below. Equal intelligibility on a mono downmix.
    lev=uniform_filter1d((abs(v)>.015).astype('f'),int(SR*.57))
    m*=((2.35 if ch not in [0,11] else 1.95)*(1-.39*np.minimum(lev/.58,1)))[:,None]
    m+=v[:,None]
    for delt,g,channel in [(37,.025,0),(59,.022,1),(74,.011,0),(112,.009,1)]:
     d=round(delt*SR/1000);m[d:,channel]+=g*v[:-d]
    m=.85*np.tanh(m/.85)
    assert np.isfinite(m).all() and abs(m).max()<.85
    out.write(m)
    frames+=n
   print(ch,frames,flush=True)
if __name__=='__main__':
 subtitles()
 if len(sys.argv)==1:mix()
