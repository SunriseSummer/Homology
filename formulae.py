from voicegen import *
from matplotlib import mathtext, font_manager, rcParams
from PIL import Image
import io
rcParams.update({'mathtext.fontset':'stix','mathtext.default':'it'})
def render(s,path,color='#FADFA6',sz=30):
 eq=(s.replace(r'\xrightarrow{\times 2}',r'\overset{\times\,2}{\longrightarrow}').replace(r'\xrightarrow{0}',r'\overset{0}{\longrightarrow}').replace(r'\xrightarrow{\delta}',r'\overset{\delta}{\longrightarrow}').replace(r'\pmod 4',r'\ (\mathrm{mod}\ 4)').replace(r'\leadsto',r'\Longrightarrow').replace(r'\mathbb Z',r'\mathbb{Z}').replace(r'\mathbb R',r'\mathbb{R}').replace(r'\mathcal H',r'\mathcal{H}').replace(r'\Vert',r'\|'))
 buf=io.BytesIO()
 try:mathtext.math_to_image('$'+eq+'$',buf,prop=font_manager.FontProperties(size=sz),dpi=288,format='png',color=color)
 except Exception as e:print(path,e);return
 im=Image.open(buf).convert('RGB')
 alpha=np.array(im)[:,:,2]
 mask=Image.fromarray(np.uint8(np.clip((255.-alpha)/(255-int(color[-2:],16)),0,1)*255))
 fill=Image.new('RGB',mask.size,color)
 fill.putalpha(mask)
 fill.crop(mask.getbbox()).save(path)
if __name__=='__main__':
 os.makedirs('formula',exist_ok=True)
 for a in read():
  if a[5].strip():render(a[5],'formula/'+a[3]+'.png')
