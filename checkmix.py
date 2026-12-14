"""Check the place and level of each spoken cue in the stereo master."""
import numpy as np
import soundfile as sf
from film import FPS,script,timings,name
from master import SR,process

def check():
    stats=[]
    frame=0
    with sf.SoundFile('soundtrack.wav') as f:
        assert f.channels==2 and f.samplerate==SR
        for k,s in enumerate(script):
            n,ab=timings(k)
            for j,(a,b) in enumerate(ab):
                sound,sr=sf.read(name(s[3],j),dtype='float32')
                assert sr==SR
                v=process(sound)
                f.seek(round(frame*SR/FPS)+round(a*SR))
                m=f.read(len(v),dtype='float32').mean(axis=1)
                similarity=float((m*v).sum()/(np.linalg.norm(m)*np.linalg.norm(v)))
                stats.append((similarity,float(abs(m).max())))
            frame+=n
        assert f.frames==round(SR*frame/FPS)
    stats=np.array(stats)
    assert len(stats)==sum(len(s[-1]) for s in script)
    assert stats[:,0].min()>.965 and stats[:,1].max()<.86
    print(len(stats),'cues, minimum cosine similarity %.5f'%stats[:,0].min())

if __name__=='__main__':check()
