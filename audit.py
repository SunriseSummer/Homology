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
