"""Extract four continuous, unretimed excerpts from the stereo master."""
from film import FPS,script,timings
import numpy as np
import soundfile as sf
import subprocess

def sample():
 out=[]
 with sf.SoundFile('soundtrack.wav') as src:
  rate=src.samplerate
  starts=np.cumsum([0]+[timings(n)[0] for n in range(len(script))])/FPS
  for k,first,last in [(0,0,2),(9,2,3),(32,0,2),(47,0,2)]:
   _,cues=timings(k)
   a=starts[k]+cues[first][0]-(.67 if first==0 else .2)
   b=starts[k]+cues[last][1]+(.62 if last==len(cues)-1 else .23)
   src.seek(round(a*rate))
   wave=src.read(round((b-a)*rate),dtype='float32')
   n=round(.17*rate)
   wave[:n]*=np.linspace(0,1,n)[:,None]
   wave[-n:]*=np.linspace(1,0,n)[:,None]
   if out:out.append(np.zeros((int(rate*.23),2),'float32'))
   out.append(wave)
 subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-f','f32le','-ar',str(rate),'-ac','2','-i','pipe:0',
  '-af','volume=-2dB','-c:a','libmp3lame','-b:a','160k','-metadata','title=同调代数 · 新版普通话试听','Mandarin-Preview.mp3'],
  input=np.concatenate(out).astype('<f4').tobytes(),check=True)

if __name__=='__main__':sample()
