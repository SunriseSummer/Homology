from film import *
from PIL import Image
import json,concurrent.futures
p=json.loads(Path('probe.json').read_text())
video,audio=p["streams"][:2]
length=sum(timings(i)[0] for i in range(len(script)))
assert int(video["nb_frames"])==length
assert video['width']==1920 and video['height']==1080
assert abs(float(video['duration'])-float(audio['duration']))<.03
assert len(p['chapters'])==12
print(video['codec_name'],video['avg_frame_rate'],video['duration'],audio['codec_name'],audio['duration'],length,'frames',len(p['chapters']),'chapters')
print('bytes',p['format']['size'])
for cc in p['chapters']:print(cc['start_time'],cc['tags']['title'])
def collect(k):
 T=sum(timings(i)[0] for i in range(k))/FPS
 n,it=timings(k);tm=T+sum(it[min(len(it)-1,2)])/2
 path='pages/f%02d.jpg'%k
 sp.run(['ffmpeg','-loglevel','error','-nostdin','-ss',str(tm),'-threads','1','-i','Homological-Algebra.mp4','-frames:v','1','-vf','scale=600:338','-threads','1','-q:v','2','-y',path],check=True)
 im=Image.open(path)
 assert np.mean(im)>12 and np.max(im)>175
 return np.mean(im)
with concurrent.futures.ThreadPoolExecutor(3) as e:
 vals=list(e.map(collect,range(len(script))))
print('66 sampled frames',min(vals),max(vals))
# Confirm every visual segment, embedded chapter boundary and sidecar subtitle.
import re
def seconds(t):
 h,m,s,ms=map(int,re.split('[:,]',t))
 return ((h*60+m)*60+s)+ms/1000
subs=Path('Subtitles.zh.srt').read_text(encoding='utf-8-sig').strip().split('\n\n')
prev=0
index=frame=0
for k,s in enumerate(script):
 n,intervals=timings(k)
 if k==0 or script[k-1][0]!=s[0]:
  chapter=p['chapters'][s[0]]
  assert abs(float(chapter['start_time'])-frame/FPS)<.002
  assert chapter['tags']['title'].endswith(s[1])
 nf=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',f'clips/{k:02d}.mp4'])
 assert int(nf)==n,(k,n,nf)
 for caption,(l,r) in zip(s[-1],intervals):
  seq,ts,line=subs[index].splitlines()
  a,b=map(seconds,ts.split(' --> '))
  assert int(seq)==index+1 and line==words(caption) and prev<a<b<length/FPS
  assert abs(a-(frame/FPS+l-.07))<.001 and abs(b-(frame/FPS+r+.10))<.001
  prev=b;index+=1
 frame+=n
assert index==len(subs)==258 and frame==length
print(index,'cues, 66 segment lengths and 12 chapter starts verified.')
