import skia as sk, numpy as np, subprocess as sp, ctypes as ct, sys, os, time, math, random
from math import sin,cos,pi,tau,hypot,atan2,sqrt
from functools import lru_cache
from voicegen import read,words,name,sf
from pathlib import Path
from PIL import Image
FPS=24
W,H=1920,1080
script=read()
BG=0x07141F; INK=0x0A202D; FG=0xFCF6E9; M=0x97AFBC; JADE=0x6FE3C8; PEACH=0xFF8C76; GOLD=0xF6CF8C; BLUE=0x80B1F1; DUSK=0xA695DB
P=[JADE,GOLD,PEACH,BLUE]
def limit(x,a=0,b=1):return max(a,min(b,x))
def smooth(x):x=limit(x);return x*x*(3-2*x)
def ler(a,b,u):return a+(b-a)*u
def mix(a,b,u):return tuple(ler(x,y,u) for x,y in zip(a,b))
def blend(a,b,u):return sum(round(ler(a>>k&255,b>>k&255,u))<<k for k in [0,8,16])
def plus(a,b):return (a[0]+b[0],a[1]+b[1])
def pol(o,r,q):return (o[0]+r*cos(q),o[1]+r*sin(q))
def rgba(col,a=1):return col|(round(limit(a)*255)<<24)
def paint(col,a=1,w=0):
 z=sk.Paint(AntiAlias=True,Color=rgba(col,a))
 if w:z.setStyle(sk.Paint.kStroke_Style);z.setStrokeWidth(w);z.setStrokeCap(sk.Paint.kRound_Cap);z.setStrokeJoin(sk.Paint.kRound_Join)
 return z
fonts=['/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc','/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc','fonts/CormorantGaramond_400Regular_Italic.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','fonts/Lato_400Regular.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf']
faces=[sk.Typeface.MakeFromFile(f,2 if i<3 else 0) for i,f in enumerate(fonts)]
assert all(faces)
@lru_cache(None)
def font(j,size):
 f=sk.Font(faces[j],size);f.setSubpixel(True);f.setHinting(sk.FontHinting.kSlight);return f
@lru_cache(9000)
def blob(txt,j,sz):
 f=font(j,sz)
 if 0 in f.textToGlyphs(txt):
  f=font(4,sz)
  if 0 in f.textToGlyphs(txt):print('missing',txt,j,flush=True)
 return sk.TextBlob.MakeFromText(txt,f),f.measureText(txt)
def txt(x,y,s,size=36,col=FG,f=0,a=1,al='c',mw=1800):
 if a<.01 or s=='':return
 s=str(s); b,w=blob(s,f,size)
 if w>mw:b,w=blob(s,f,int(size*mw/w))
 C.drawTextBlob(b,x-{'c':.5,'l':0,'r':1}[al]*w,y+size*(.35 if f<3 else .32),paint(col,a))
def line(a,b,col=FG,w=3,v=1):C.drawLine(*a,*b,paint(col,v,w))
def poly(pts,col=FG,w=2,v=1,close=False):
 if len(pts)<2 or v<=.001:return
 path=sk.Path();path.addPoly(list(map(tuple,pts)) if type(pts[0])==list else pts,close)
 C.drawPath(path,paint(col,v,w))
def disk(o,r,col=JADE,v=1,w=0):
 if r>0 and v>.001:C.drawCircle(*o,r,paint(col,v,w))
def oval(o,rx,ry,col,v=1,w=0):
 C.drawOval(sk.Rect.MakeXYWH(o[0]-rx,o[1]-ry,2*rx,2*ry),paint(col,v,w))
def arc(o,r,start,end,col=JADE,w=4,a=1):
 C.drawArc(sk.Rect.MakeXYWH(o[0]-r,o[1]-r,2*r,2*r),start*180/pi,(end-start)*180/pi,False,paint(col,a,w))
def glow(o,r,col,v=.4):
 if r<1 or v<.01:return
 pt=sk.Paint(Shader=sk.GradientShader.MakeRadial(o,r,[rgba(col,v),rgba(col,v*.24),rgba(col,0)],[0,.4,1]))
 C.drawCircle(*o,r,pt)
def spark(o,col=GOLD,r=7):
 glow(o,r*5,col,.65);disk(o,r,col);disk(o,r*.54,FG)
def dot(o,r=9,col=JADE):
 disk(o,r*1.8,col,.13);disk(o,r,col);disk(o,r*.53,BG)
def arr(a,b,col=JADE,w=4,v=1,trim=0,head=16):
 t=atan2(b[1]-a[1],b[0]-a[0]); b=pol(b,-trim,t);a=pol(a,trim,t)
 if (b[0]-a[0])*cos(t)+(b[1]-a[1])*sin(t)<head:return
 line(a,pol(b,-head*.66,t),col,w,v)
 poly([b,pol(b,-head,t-.44),pol(b,-head*.77,t),pol(b,-head,t+.44)],col,0,v,True)
def trail(a,b,u,col=JADE,w=5):
 v=limit(u);line(a,mix(a,b,v),col,w)
 if v>0:spark(mix(a,b,v),col,w*1.6)
def dashed(a,b,col=M,w=2,v=.6,n=12):
 for j in range(n):line(mix(a,b,j/n),mix(a,b,(j+.55)/n),col,w,v)
def axes(o,rx,ry):
 for i in range(-int(rx/50),int(rx/50)+1):line(plus(o,(i*50,-ry)),plus(o,(i*50,ry)),BLUE,1,.13)
 for i in range(-int(ry/50),int(ry/50)+1):line(plus(o,(-rx,i*50)),plus(o,(rx,i*50)),BLUE,1,.13)
 arr(plus(o,(-rx,0)),plus(o,(rx,0)),M,2,.8);arr(plus(o,(0,ry)),plus(o,(0,-ry)),M,2,.8)
def label(o,s,col=JADE,r=39,fs=37,a=1):
 disk(o,r*1.25,col,.08*a);disk(o,r,INK,a);disk(o,r,col,a,2.4);txt(*o,s,fs,col,0,a,mw=r*1.75)
def plate(x,y,sz,s,col=FG,a=1,style=0):
 txt(x,y,s,sz,col,style,a)
def tag(x,y,s,col=JADE,a=1):txt(x,y,s,31,col,0,a)
def bar(a,b,color,u):
 line(a,b,color,2,.45)
 spark(mix(a,b,u%1),color,5)
def at(i,d=.18):return smooth((p-i)/d)
def note(x,y,top,main,bot='',col=JADE,mw=660,fs=66):
 txt(x,y-100,top,32,col,mw=mw);txt(x,y,main,fs,FG,1,mw=mw)
 if bot:txt(x,y+104,bot,33,M,0,mw=mw)
def rows(x,y,data,gap=102,mw=660):
 for j,entry in enumerate(data):
  ss,ii=entry[:2];col=entry[2] if len(entry)>2 else P[j%4]
  a=at(ii,.13);yy=y+gap*j+12*(1-a)
  if a>0:
   disk((x,yy),4,col,a)
   txt(x+28,yy,ss,43,col,0,a,'l',mw)
def chain(x1,x2,y,objs,hl=0,colors=None,above=None,fs=66):
 count=len(objs);dx=(x2-x1)/(count-1)
 for j,name0 in enumerate(objs):
  x=x1+dx*j;co=(colors[j] if colors else JADE if j==hl else FG)
  if j==hl:glow((x,y),100,co,.21)
  txt(x,y,name0,fs,co,0,mw=dx*.68)
  if j<count-1:
   b=(x+dx*.68,y);a=(x+dx*.32,y)
   arr(a,b,M,3,.91);spark(mix(a,b,(t*.26-j*.13)%1),GOLD,4)
   if above and above[j]:txt(x+dx*.5,y-55,above[j],34,GOLD)
def clock(o,r,n,val,active=None,col=JADE,numbers=True):
 disk(o,r+13,col,.035);disk(o,r,M,.5,2);disk(o,r-18,col,.21,1)
 for i in range(n*5):
  th=tau*i/(5*n)-pi/2
  line(pol(o,r-2,th),pol(o,r-10-(i%5==0)*9,th),M,2,.64)
 for j in range(n):
  q=tau*j/n-pi/2
  if numbers:txt(*pol(o,r-47,q),j,34 if n>4 else 43,col if active==None or j in active else M)
  if active!=None and j in active:disk(pol(o,r-47,q),27,col,.17)
 q=tau*val/n-pi/2;arr(o,pol(o,r-80,q),col,5,head=21);dot(o,10,col);spark(pol(o,r,q),col)
def stage():
 global C,arrimg
 arrimg=np.empty((H,W,4),np.uint8)
 s=sk.Surface(arrimg,colorType=sk.ColorType.kBGRA_8888_ColorType)
 C=s.getCanvas();return s
@lru_cache(2)
def paper(ch):
 ss=sk.Surface(W,H);cv=ss.getCanvas();cv.clear(rgba(0x060F1C))
 for x,y,r,cl,alpha in [(445,450,1120,0x156065,.34),(1640,440,1150,0x223366,.32),(1000,1060,372,0x346469,.1)]:
  if ch%3==2:x=1920-x
  cv.drawCircle(x,y,r,sk.Paint(Shader=sk.GradientShader.MakeRadial((x,y),r,[rgba(cl,alpha),rgba(cl,0)])))
 rd=random.Random(917+ch)
 for n in range(1150):
  x,y=rd.random()*W,rd.random()*H
  cv.drawCircle(x,y,rd.uniform(.3,1.35),paint(M,rd.uniform(.07,.37)))
 for x in range(100,1830,80):
  for y in range(220,860,80):cv.drawCircle(x,y,1.35,paint(M,.20))
 for s in range(14):
  path=sk.Path()
  path.moveTo(-50,740+s*16);path.cubicTo(470,1220+s*17,1200,870+s*16,2000,525+s*24)
  cv.drawPath(path,paint(JADE,.038,1.2))
 return ss.makeImageSnapshot()
@lru_cache(80)
def picture(f):return sk.Image.open(f)
def showeq(id,y=820,x=960,mw=1580,mh=124):
 im=picture('formula/'+id+'.png')
 sc=min(.539,mw/im.width(),mh/im.height());w=im.width()*sc;h=im.height()*sc
 C.drawImageRect(im,sk.Rect.MakeXYWH(x-w/2,y-h/2,w,h),sk.SamplingOptions(sk.FilterMode.kLinear))
 for side in [-1,1]:
  xx=x+(w/2+55)*side;line((xx,y),(xx+side*84,y),GOLD,1.3,.51);disk((xx,y),3,GOLD)
def toroid(x,y,r,t,flat=False):
 # orthographic toroidal surface with helicoidal parameter lines
 u=np.linspace(0,tau,157);v=np.linspace(0,tau,51)[:,None]
 w=v+(u*2+.38*t if not flat else 0)
 ux=u+t*.141; m=.325+.067*np.sin(3*u+.6*t) if not flat else .32
 X=(1+m*np.cos(w))*np.cos(ux);Y=(1+m*np.cos(w))*np.sin(ux)
 Z=m*np.sin(w)+(.15*np.sin(3*u-.24*t) if not flat else 0)
 ang=.56+.17*sin(t*.38)
 YY=Y*sin(ang)-Z*cos(ang);ZZ=Y*cos(ang)+Z*sin(ang)
 X2=X*cos(.31)-YY*sin(.31);Y2=X*sin(.31)+YY*cos(.31)
 pts=np.stack((x+r*X2,y+r*Y2),axis=2)
 for j in np.argsort(ZZ[:,:-1].mean(axis=0)):
  a=pts[:,j,:];b=pts[:,j+1,:]
  if j%(4 if id=="end" else 2)==0:poly(a.tolist(),BLUE,1.35,.25+.13*sin(j*.12))
 for j in range(0,50,2 if id=="end" else 1):
  col=blend(JADE,BLUE,.5+.5*sin(j*.13))
  if j in [6,7,32]:col=GOLD
  for i in range(0,156,13):poly(pts[j,i:i+14].tolist(),col,1.75 if j%5 else 2.45,limit(.43+.36*ZZ[j,i+6],.15,.97))
 for i in [6,7,20,32,40]:
  k=(i*19+t*8)%156; j=int(k);spark(mix(pts[i,j],pts[i,j+1],k-j),GOLD if i in [6,7,32] else FG,4.5)
def opening():
 if id in ('title','end'):
  toroid(1350,509,337,t)
  txt(130,253,'H O M O L O G I C A L    A L G E B R A',28,JADE,5,al='l')
  txt(112,420,'同调代数',157,FG,2,al='l')
  line((128,556),(230,556),GOLD,4)
  txt(128,649,'一圈之后，还留下什么？' if id=='title' else '什么，会在选择之后留下？',52,GOLD,1,al='l')
  txt(131,751,'正合序列     /     非分裂扩张     /     导出函子' if id=='title' else '同调代数     ·     理论与工程',30,M,al='l')
  if id=='end' and p>2.5:txt(960,863,'∂² = 0',47,JADE,4,at(2.5))
  return
 if id=='echo':
  q=t*.08; o=(1180,517)
  for j in range(26):
   pts=[(o[0]+(400+j*9+27*sin(5*i*.0314+q)+17*cos(j*.2+i*.2198))*cos(i*.0314),o[1]+(255+j*5+18*sin(5*i*.0314+q)+9*cos(j*.2+i*.2198))*sin(i*.0314)) for i in range(201)]
   poly(pts,JADE,1.5,.055+j*.005)
  A,B,D=(845,692),(1160,290),(1550,634)
  pts=[A,B,D,A];u=3*smooth(t/5.55)
  poly(pts,BLUE,30,.11);poly(pts,BLUE,2,.8)
  for i in range(3):
   dot(pts[i],10)
   if i<=u:trail(pts[i],pts[i+1],min(1,u-i),JADE)
  j=min(2,int(u));o=mix(pts[j],pts[j+1],u-j)
  disk(o,27,FG,.19);disk(o,16,FG);spark(o,JADE,7)
  if p>1:
   up=plus(A,(0,-142*at(1,.65)));dashed(A,up,PEACH,3);spark(up,PEACH,11)
  txt(126,275,'P R O L O G U E',28,JADE,5,al='l')
  txt(117,425,'回到原点',99,FG,2,al='l')
  txt(128,585,'+1 m',106,PEACH,6,at(1.1,.6),'l')
  txt(130,723,'一米，藏在哪里？',43,GOLD,1,at(2),'l')
  return
def triangle():
 o=(603,495);A=(310,660);B=(594,264);D=(898,660)
 pts=[A,B,D,A]; names=['A','B','C'];deltas=[(-45,38),(0,-58),(44,38)]
 if id in ['walk','return','network','sections','lift','change','fault','project','hodge']:names=['1','2','3']
 def shape(n=3,fill=0,values=None,labels=names,cc=None):
  if fill:poly(pts[:3],JADE,0,fill,True)
  for j in range(3):
   a,b=pts[j:j+2]; col=cc[j] if cc else P[j]
   line(a,b,M,2,.17)
   if n>j:
    k=limit(n-j);arr(a,mix(a,b,k),col,5,1,30,21);spark(mix(a,b,limit((t*.28-j*.333)%1,.08,.92)*k),col,6)
    if values and k>.7:
     pt=plus(mix(a,b,.5),[(-80,-4),(76,-4),(0,52)][j])
     txt(*pt,values[j],41,col,0,mw=154)
  for j,nd in enumerate(pts[:3]):label(nd,labels[j],FG,32,33)
 if id in ['walk','return']:
  shape(3 if id=='return' else 2*at(0,.96)+at(1,.75),values=['+2','+3','−4'])
  base=619+(sin(t*.9)*46 if id=='walk' and p>=2 else 0)
  heights=[0,2,5,1]; q=[(1125+189*i,base-v*62) for i,v in enumerate(heights)]
  dashed((1090,base),(1770,base))
  for j in range(3):
   v=1 if id=='return' else smooth((p-.5*j)*2);line(q[j],mix(q[j],q[j+1],v),P[j],5);dot(mix(q[j],q[j+1],v),8,P[j])
  if p>1.45 or id=='return':
   arr((1720,base),(1720,base-62),PEACH);txt(1710,base+56,'+1 m',38,PEACH)
  txt(1410,237,'累计高度   /   m',33,M)
 elif id in ['edge','cancel','face','hole','hom']:
  if id=='edge':
   a,b=(207,488),(929,488);arr(a,b,JADE,6,trim=30,head=23);spark(mix(a,b,.07+.86*(t*.21%1)),JADE,9)
   for i,pt in enumerate([a,b]):
    label(pt,'AB'[i],FG,42,44);txt(pt[0],pt[1]+113,['−1','+1'][i],61,[PEACH,JADE][i],4,at(.88))
   txt(567,411,'方向',34,JADE)
   note(1400,485,'边界算子  ∂','终点 − 起点','从一维的边，到零维的点')
  elif id=='cancel':
   shape(1+at(0,.65)+at(2,.5));rows(1150,362,[('B − A',0,JADE),('C − B',.33,GOLD),('A − C',2,PEACH)],100)
   for j in range(2):
    if p>1+j:line((1170,362+j*100),(1310,362+j*100),M,1,.25)
   txt(1440,667,'相加   =   0',55,FG,0,at(2.5))
  else:
   a=1 if id=='face' else (1-at(0,.55) if id=='hole' else at(2.45,.4))
   shape(3,a*.22)
   if a:
    txt(600,512,'S',96,JADE,6,a)
    for i in range(1,8):line(mix(B,A,i/8),mix(B,D,i/8),JADE,1,.32*a)
   if id=='face':rows(1092,340,[('面    S',0),('边    AB + BC + CA',1),('点    (B−A) + (C−B) + (A−C)',2),('结果    0',2.6,FG)],105,725)
   elif id=='hole':note(1403,479,'只有三条边','闭链  ≠  边界','可用的面片数    0',GOLD)
   else:rows(1110,337,[('闭链空间      1 维',0),('边界空间      '+('1' if a>.5 else '0')+' 维',.72),('一阶同调      '+('0' if a>.5 else '1')+' 维',1.63,FG)],138)
 elif id=='quot':
  a=(571,480);R=247;r=130
  for i in range(20):
   th=tau*i/20-.07*t; th2=th+tau/20;g=[pol(a,v,q) for v,q in [(R,th),(R,th2),(r,th2),(r,th)]]
   poly(g,JADE,0,.16*at(.93+i*.04),True);poly(g,JADE,2,.42*(1-at(1.85,.74)),True)
  for rr,col in [(r,PEACH),(R,GOLD)]:
   disk(a,rr,col,1,4);spark(pol(a,rr,-.6*t),col,9)
  txt(*a,'孔',38,M)
  rows(1100,339,[('外圈    逆时针',0,GOLD),('内圈    逆时针',.27,PEACH),('环带的边界    外圈 − 内圈',1.4,JADE),('两圈属于同一同调类',2.6,FG)],108)
 else:networks(shape)
def abstract():
 if id in ['exact','defect']:
  chain(306,1600,286,['A','B','C'],1,above=['f','g'])
  if id=='exact':
   s=at(2.93,.74);v=at(1,.45)
   oval((960,554),354,164,M,.07);oval((960,554),354,164,M,.35,2)
   oval((887+73*s,554),155+63*s,104+16*s,JADE,.18*v);oval((887+73*s,554),155+63*s,104+16*s,JADE,v,3)
   oval((960,554),222,124,GOLD,at(2),3)
   for j in range(6):
    u=(t*.19+j*.17)%1; k=378+j*47
    target=(874+50*sin(j),494+j*24)
    if p>=1:spark(mix((306,k),target,u),JADE,5)
    if p>=2:spark(mix((996+56*sin(j),494+j*24),(1600,553),u),GOLD,5)
   txt(305,695,'像  im f',37,JADE,0,v);txt(1600,695,'核  ker g',37,GOLD,0,at(2));label((1600,553),'0',GOLD,23,29,at(2))
  else:
   for j in range(3):
    x=426+j*531;v=at([.1,1.7,2.65][j])
    oval((x,519),151,104,JADE,.16*v);oval((x,519),151,104,JADE,v,3)
    oval((x+[104,0,0][j],519),[103,92,147][j],[73,60,100][j],GOLD,.18*v);oval((x+[104,0,0][j],519),[103,92,147][j],[73,60,100][j],GOLD,v,3)
    txt(x,694,['复合非零','可取商，有剩余','正合'][j],38,[PEACH,GOLD,JADE][j],0,v)
   tag(1620,375,'青色是核  ·  金色是像',M)
def timings(k):
 a=script[k];c=a[-1]
 first=k==0 or script[k-1][0]!=a[0]
 v=1.35 if first else .74
 if k==0 or a[3]=='title':v=2.2
 intervals=[]
 for j in range(len(c)):
  d=sf.info(name(a[3],j)).duration
  intervals.append((v,v+d));v+=d+[.26,.27,.31,.36][j]
 v+=.71 if k!=len(script)-1 else 4.9
 return math.ceil(v*FPS),intervals
def draw(k,n,total,intvs):
 global id,t,p,duration,ch
 ch,chapter,eng,id,topic,eq,cc=script[k];t=n/FPS;duration=total/FPS
 starts=[a for a,b in intvs]+[intvs[-1][1]+.38]
 j=max(0,sum(t>=x for x in starts[:-1])-1)
 p=j+limit((t-starts[j])/(starts[j+1]-starts[j]))
 C.drawImage(paper(ch),0,0)
 if id not in ['title','end','echo']:
  # Small orbit mark
  for h in range(3):
   C.save();C.translate(118,73);C.rotate(h*60+t*4)
   oval((0,0),26,10,[GOLD,JADE,BLUE][h],.84,1.55);C.restore()
  txt(173,74,'%02d    /    '%ch+chapter,30,JADE,0,al='l')
  txt(1816,74,eng+'     ·     '+str(k+1).zfill(2),26,M,5,al='r')
  txt(93,159,topic,63,FG,2,al='l')
  showeq(id)
 C.save()
 if id in ['title','echo','end']:opening()
 elif id in ['walk','return','edge','cancel','face','hole','quot','hom','network','sections','lift','change','fault','project','hodge']:triangle()
 elif id in ['defect','exact']:abstract()
 elif ch==2:extension()
 elif ch==3:dynamics()
 elif ch in [4,5]:algebra()
 elif ch==6:networks(None)
 elif ch==7:least()
 elif ch==8:fields()
 elif ch==9:rips()
 elif ch in [10,11]:code()
 C.restore()
 # Subtitles, fade and screen timing
 if id not in ('title','end','echo'):
  line((102,911),(1818,911),M,1,.23)
  for jj in range(len(cc)):
   x=960+46*(jj-(len(cc)-1)/2);line((x-14,911),(x+14,911),JADE if j==jj else M,4,.9 if j==jj else .28)
 a,b=intvs[j]
 opacity=smooth((t-a+.12)/.17)*smooth((b+.16-t)/.19)
 txt(960,982,words(cc[j]),43,FG,0,opacity,mw=1740)
 fade=min(smooth((t+.04)/(.95 if k==0 else .46)),smooth((duration-t)/(2.8 if id=='end' else .46)))
 if fade<1:C.drawColor(rgba(0x050E16,1-fade))
def preview(k,pos,scale=.55):
 ss=stage();total,intvs=timings(k)
 n=int(FPS*intvs[min(int(pos),len(intvs)-1)][0]+(pos%1)*(intvs[min(int(pos),len(intvs)-1)][1]-intvs[min(int(pos),len(intvs)-1)][0])*FPS)
 draw(k,n,total,intvs)
 img=Image.fromarray(arrimg[:,:,:3][:,:,::-1])
 if scale!=1:img=img.resize((int(W*scale),int(H*scale)),Image.Resampling.LANCZOS)
 return img
def shoot(k):
 of='clips/%02d.mp4'%k
 if os.path.exists(of):return
 start=time.time();ss=stage();nfr,intvs=timings(k)
 lib=ct.CDLL('libyuv.so.0')
 yuv=np.empty(W*H*3//2,dtype='uint8')
 conv=lib.ARGBToI420
 conv.argtypes=[ct.c_void_p,ct.c_int]*4+[ct.c_int]*2
 ptr=yuv.ctypes.data; ba=arrimg.ctypes.data
 cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','yuv420p','-video_size','1920x1080','-framerate',str(FPS),'-i','pipe:0','-an','-c:v','libx264','-preset',os.getenv('PRESET','veryfast'),'-crf','17','-threads','2','-g','120','-pix_fmt','yuv420p',of+'.tmp.mp4']
 enc=sp.Popen(cmd,stdin=sp.PIPE)
 try:
  for n in range(nfr):
   draw(k,n,nfr,intvs)
   conv(ba,W*4,ptr,W,ptr+W*H,W//2,ptr+W*H*5//4,W//2,W,H)
   enc.stdin.write(yuv)
 finally:
  enc.stdin.close();status=enc.wait()
 if status:raise RuntimeError('ffmpeg')
 os.replace(of+'.tmp.mp4',of)
 print(k,id,nfr,'%.2f fps'%(nfr/(time.time()-start)),os.path.getsize(of)//1000,flush=True)
def main():
 import concurrent.futures
 args=sys.argv[1:]
 if args[0]=='view':
  for v in args[1:]:
   k,p0=map(float,v.split(':'));preview(int(k),p0,.63).save('pr%d.jpg'%k,quality=93)
 elif args[0]=='survey':
  for i in range(int(args[1]),int(args[2])):
   im=Image.new("RGB",(4*560,315))
   for j in range(4):im.paste(preview(i,j+.67,560/1920),(j*560,0))
   im.save('pages/q%02d.jpg'%i,quality=92)
 else:
  with concurrent.futures.ProcessPoolExecutor(int(os.environ.get('JOBS',3))) as exe:list(exe.map(shoot,map(int,args)))
def extension():
 o=(566,492)
 if id in ['fiber','section','split']:
  axes(o,415,232)
  m=0 if id=='fiber' else (.55*sin(.47*t) if id=='section' else -.42)
  dist=207+45*sin(.79*t)
  for x in list(range(-350,401,75))+[dist]:
   pt=plus(o,(x,x*m))
   islast=x==dist
   line((566+x,288),(566+x,706),JADE,3 if islast else 1.55,.88 if islast else .29)
   if id!='fiber':dot(pt,9 if islast else 5,GOLD)
  if id=='fiber':
   line((566,265),(566,723),PEACH,5,at(2.64));txt(538,248,'A',34,PEACH,6,at(2.64))
   for j in range(3):
    u=(sin(t*.67+j*1.85)*.5+.5)*300-150
    dot(plus(o,(dist,u)),12,JADE)
   dot(plus(o,(dist,0)),12,GOLD)
   rows(1115,321,[('B    完整状态    (x, y)',0,FG),('C    可见读数    x',.74,GOLD),('同一读数    一整条竖线',1.77,JADE),('A    隐藏部分    (0, y)',2.78,PEACH)],112)
  else:
   line(plus(o,(-398,-398*m)),plus(o,(398,398*m)),GOLD,4)
   a=plus(o,(dist,dist*m));b=plus(a,(0,-111))
   if id=='split' or p>2.7:
    arr(o,a,GOLD,5);arr(a,b,JADE,5);arr(o,b,FG,4);dot(b,10,FG)
    txt(b[0]+50,b[1],'b',40,FG,6)
   if id=='section':
    rows(1080,328,[('代表点    s(x) = (x, m x)',0,GOLD),('斜率 m 可以自由选择',.82,FG),('投影之后仍然读到 x',1.84,JADE),('原状态  =  代表点  +  核分量',2.82,FG)],108)
   else:note(1430,477,'分裂引理','b = s(c) + i(a)','一旦选定截面，分解就唯一',JADE,680,66)
 elif id=='ends':
  chain(195,1725,365,['0','A','B','C','0'],[1,3,2,2][min(3,int(p))],above=['','i','p',''])
  for j,(s1,s2) in enumerate([('单射','左侧没有压缩'),('像等于核','全部不可见的变化'),('满射','右侧没有遗漏')]):
   x=575+j*385;a=at([0,2,1][j]);line((x,441),(x,504),P[j],2,a);txt(x,565,s1,46,P[j],1,a);txt(x,644,s2,32,M,0,a)
 elif id=='book':
  for j in range(4):
   x=314+j*161
   for h in range(3):
    y=330+113*h;disk((x,y),41,JADE,.09);dot((x,y),12,[JADE,GOLD,BLUE][h])
    if h:bar((x,y-82),(x,y-31),JADE,.35*t+j*.31)
   arr((x,607),(x,662),M,2);label((x,706),str(j),FG,28,30)
  note(1408,465,'每个读数背后都有 3 个状态','3 × 4 = 12','有限群     |B| = |A| · |C|',GOLD)
  txt(1408,682,'数量相同，运算可以不同',34,JADE,0,at(2.7))
 elif id=='four':
  h=int(t/1.72)%4
  for j in range(4):
   xy=(365+(j%2)*236,373+(j//2)*194)
   if j<2:line(xy,plus(xy,(0,194)),M,2,.45)
   if j%2==0:line(xy,plus(xy,(236,0)),M,2,.45)
   col=JADE if j==h else M;label(xy,format(j,'02b'),col,52,39)
   if j==h:disk(xy,75+9*sin(t*4),col,.35,2)
  txt(480,254,'两位独立开关',37,JADE);txt(480,706,'逐位异或    01 + 01 = 00',36,FG)
  clock((1394,472),184,4,math.floor(t/1.6)+smooth(t/1.6%1),[1,3],GOLD)
  txt(1394,244,'四格计数轮',37,GOLD);txt(1394,706,'模 4 加法    1 + 1 = 2',36,FG)
  txt(937,472,'≠',71,PEACH,4,at(2.6))
 elif id=='odd':
  val=1 if (int(t/4)%2==0) else 3
  u=t/4%1;clock(o,223,4,val*(1+smooth((u-.24)*2)),[0,2] if p<1 else [1,3],PEACH)
  txt(563,229,'候选提升    '+str(val),36,PEACH)
  rows(1120,322,[('核    { 0, 2 }',0,JADE),('1 + 1  ≡  2',1,GOLD),('3 + 3  ≡  2   (mod 4)',1.42,GOLD),('读数要求    1 + 1  ≡  0   (mod 2)',2.21,PEACH)],111)
 elif id=='carry':
  u=at(.93,.82)
  clock((421,470),197,10,smooth((u-.35)/.08),[1],PEACH)
  clock((903,470),197,10,7+8*u,[5,7],GOLD)
  txt(421,717,'十位    /    核',38,PEACH);txt(903,717,'个位    /    商',38,GOLD)
  if .15<u<.95:spark((ler(853,453,u),270-56*sin(u*pi)),PEACH,11)
  rows(1230,338,[('07 + 08 = 15',.8,FG),('个位结果     05',1.87,GOLD),('两条路相差  10',2.48,PEACH),('核里的单位    1',3,JADE)],106,560)
 elif id=='cocycle':
  for j in range(10):
   a=-pi/2+tau*j/10
   u=pol(o,201,a);b=pol(o,201,a+tau/10)
   bar(u,b,JADE,t*.29-j*.08);label(u,str(10*j+1),GOLD if j==int(t*.62)%10 else JADE,33,32)
  txt(*o,'个位 1',48,FG,1)
  note(1415,461,'任取一个代表','b = 1 + 10k','10 b  ≡  10    (mod 100)',GOLD)
  txt(1415,675,'十次相加，仍然不是零',37,PEACH,0,at(2.2))
 elif id=='assoc':
  for j in range(2):
   y=358+j*248
   for k,z in enumerate([['(7 + 8) + 6','15 + 6','21'],['7 + (8 + 6)','7 + 14','21']][j]):
    x=401+k*537;v=at(j+k*.19)
    txt(x,y,z,61 if k<2 else 76,P[j] if k!=2 else FG,0,v)
    if k<2:
     a,b=(x+183,y),(x+359,y);arr(a,b,M,3,v)
     if v:spark(mix(a,b,(t*.37-k*.5)%1),P[j],6)
     txt(x+271,y-59,'进 1',33,GOLD,0,v)
   txt(1695,y,'两次进位',35,GOLD,0,at(j+.52))
def dynamics():
 o=(537,480)
 axes(o,418,241);txt(972,505,'位置',29,M);txt(528,215,'速度',29,M)
 if id in ['drift','jordan']:
  q=t*.52%5;k=int(q);h=k+smooth(q-k)
  for j in range(-3,4):
   b=plus(o,(-j*95,-j*46));f=plus(b,(j*46*h,0))
   col=JADE if j>0 else BLUE if j<0 else GOLD
   line(b,f,col,3,.62)
   for z in range(k+1):disk(plus(b,(j*46*z,0)),6,col,.7)
   spark(f,col,8)
  line((119,480),(955,480),GOLD,3,.68)
  if id=='drift':
   rows(1117,337,[('状态    (位置，速度)',0,FG),('每步    位置加上速度',.6,JADE),('隐藏位置轴    保持不变',1.95,GOLD),('可见速度    保持不变',2.4,BLUE)],102)
  else:
   for j in range(2):
    x=1214+365*j
    for row in range(2):
     for column in range(2):
      color=PEACH if j and column and not row else FG
      txt(x+column*95-46,395+row*87,int(row==column or (j and column>row)),61,color,4)
    for sgn in (-1,1):
     a=(x+sgn*104,341);poly([plus(a,(-sgn*16,0)),a,plus(a,(0,194)),plus(a,(-sgn*16,194))],M,3)
    txt(x,615,['单位矩阵','约旦块'][j],38,[M,PEACH][j])
   txt(1397,715,'相同的特征值    1 , 1',35,GOLD)
 else:
  q=t*.29%1;m=-1.55+3.1*q
  for k in range(5):
   mm=m-.14*k;line(plus(o,(-mm*170,170)),plus(o,(mm*170,-170)),JADE,4 if k==0 else 1.5,.96-.21*k)
  a=plus(o,(110*m,-110));b=plus(a,(110,0))
  dashed((150,370),(951,370));dot(a,12,JADE);arr(a,b,PEACH,4,trim=10);dot(b,12,PEACH)
  note(1410,457,'取速度为 1 的代表','(x, 1)  →  (x + 1, 1)','截面要求    x + 1 = x',PEACH,697,51)
  txt(1410,674,'没有不动的代表点',40,JADE,1,at(2.25))

def matrix(x,y,mat,col=JADE,dx=86,dy=74,fs=40,hi=-1):
 h=len(mat)*dy;w=len(mat[0])*dx
 for i,row in enumerate(mat):
  for j,val in enumerate(row):
   xx=x-w/2+dx*(j+.5);yy=y-h/2+dy*(i+.5)
   if i==hi:disk((xx,yy),min(dx,dy)*.47,col,.13)
   txt(xx,yy,val,fs,FG if val!=0 else M,0,mw=dx-4)
 for s in (-1,1):
  a=(x+s*(w/2+6),y-h/2);poly([plus(a,(-s*15,0)),a,plus(a,(0,h)),plus(a,(-s*15,h))],col,3)
def algebra():
 if id=='fun':
  a,b,c=(366,601),(898,302),(1516,601)
  for j,(u,v,col,start,ss,off) in enumerate([(a,b,JADE,0,'h',(-25,-37)),(b,c,GOLD,1.48,'f',(23,-45)),(a,c,PEACH,2.04,'f ∘ h',(0,52))]):
   op=at(start);arr(u,v,col,4,op,65,23)
   if op:spark(mix(u,v,.12+.76*((t*.23-.21*j)%1)),col,7)
   txt(*plus(mix(u,v,.5),off),ss,40,col,0,op)
  for z,ss,co in zip([a,b,c],['M','X','Y'],P):label(z,ss,co,62,61)
  txt(366,710,'固定探针',31,JADE)
  txt(1516,710,'新目标',31,PEACH)
 elif id=='left':
  chain(233,1636,337,['0','F(A)','F(B)','F(C)'],min(3,int(p)+1))
  for j,(co,ss,ss2) in enumerate([(JADE,'单射','保持'),(JADE,'像等于核','保持'),(PEACH,'满射','未必保持')]):
   x=701+j*467;v=at([0,1,2.8][j]);arc((x,558),82,-pi/2,-pi/2+tau*(.82 if j==2 else 1)*v,co,3)
   txt(x,558,ss,32,co,0,v);txt(x,699,ss2,35,FG,1,v)
 elif id=='probe':
  clock((471,492),208,4,2*int((t/3)%2),[0,2],JADE)
  for j in range(2):
   a=(1077,363+241*j);b=(1537,482);arr(a,b,P[j],3,.85,51);spark(mix(a,b,.16+.68*(t*.36%1)),P[j],6)
   label(a,str(j*2),P[j],42,44)
  label((1537,482),'0',FG,48,42);label((1738,482),'1',PEACH,48,42,at(1.72))
  txt(1064,246,'允许的落点',34,M);txt(1626,246,'投影到奇偶',34,M)
  txt(1626,689,'恒等映射无法提升',35,PEACH,0,at(2.6))
 elif id in ['resolve','tor']:
  for row,y in enumerate([327,580]):
   co=[BLUE,JADE][row];txt(177,y,['整数','模 2'][row],34,co)
   line((315,y),(1740,y),M,2,.41)
   for i in range(-5,6):
    x=1030+139*i
    if row==0 or id=='resolve':
     val=i if row==0 else i%2
    else:val=2*i%2
    color=GOLD if (i%2==0 or (id=='tor' and row==1)) else BLUE
    label((x,y),str(val).replace('-','−'),color,32,33)
    if row:
     a,b=(x,370),(x,538);arr(a,b,color,2,.44);spark(mix(a,b,(t*.31+i*.13)%1),color,4)
  txt(997,718,'偶数构成核    ·    每个偶数唯一来自某个整数的两倍' if id=='resolve' else '合成映射    n  →  2n  →  0     ·     商上诱导零映射',35,FG)
  if id=='resolve':disk((1030+278*(round(t*.48)%5-2),327),45,GOLD,.84,3)
  if id=='tor':txt(1012,237,'先乘 2，再模 2',33,JADE)
 elif id=='reverse':
  chain(415,1505,307,['Z','Z'],1,above=['× 2'])
  for x in [415,1505]:
   arr((x,374),(x,528),M,2,.68);txt(x+123,444,'Hom(−, A)',33,M)
   if p>1:spark((x,379+138*(t*.21%1)),GOLD,5)
   txt(x,612,'A',71,JADE)
  if p>1.45:
   a,b=(1390,612),(531,612);arr(a,b,JADE,4);spark(mix(a,b,t*.25%1),JADE,7)
   txt(960,559,'× 2',38,GOLD)
  txt(415,707,'次数 1    /    余核',34,PEACH,0,at(2.82));txt(1505,707,'次数 0    /    核',34,BLUE,0,at(2.82))
 elif id=='ext':
  for j,(co,l,s1,s2) in enumerate([(GOLD,'整数','2Z','Z / 2'),(BLUE,'模 2 整数','0','Z / 2'),(JADE,'实数','R','0')]):
   x=446+515*j;v=at([.7,1.4,1.99][j])
   txt(x,289,l,44,co,1)
   for h in range(-3,4):disk((x+47*h,388),9 if j!=1 or h%2==0 else 5,co,.28+.71*(.5+.5*cos(h*1.4+t)))
   txt(x,475,'二倍像    '+s1,36,M,0,v)
   arr((x,532),(x,591),co,3,v)
   if v:spark((x,532+59*((t*.38+j*.25)%1)),co,5)
   txt(x,668,s2,60,co,0,v)
 elif id in ['classify','invariant']:
  A=(549,480)
  for j in range(-3,4):
   for k in range(-2,3):
    x=549+120*j;y=480-84*k;co=JADE if k%2==0 else GOLD
    disk((x,y),13 if k in [0,1] else 6,co,.87 if k in [0,1] else .35)
    if k in [0,1] and j!=3:line((x+13,y),(x+107,y),co,1,.33)
  if id=='invariant':
   q=int(t*.29)%3-1
   b=(549+120*q,396);c=(549+120*q*2,312);z=plus(c,(120,168))
   arr(A,b,GOLD,3,trim=9);arr(b,c,GOLD,3,trim=8);arr(c,z,PEACH,3,trim=10)
   txt(c[0],c[1]-58,'2b',38,GOLD);spark(z,PEACH,9)
   rows(1100,317,[('p(b) = 1',0,GOLD),('2b = i(a)',.92,JADE),('b′ = b + i(u)',1.82,GOLD),('2b′ = i(a + 2u)',2.41,PEACH)],110)
  else:
   for j in [-2,0,2]:
    a=(549+120*j,312);b=plus(a,(120,168));arr(a,b,PEACH,3,trim=14);spark(mix(a,b,t*.24%1),PEACH,6)
   rows(1115,331,[('加入生成元    b',0),('唯一的关系    2b = i(a)',.39),('每个元素    i(u) 或 i(u) + b',1,FG),('等价扩张    a′ − a 属于 2A',2.36,JADE)],110)
  txt(545,718,'示意格点    A = Z，a = 1',30,M)
 elif id=='delta':
  chain(275,1640,326,['Hom(C, B)','Hom(C, C)','Ext¹(C, A)'],2,above=['p  ∘  −','δ'],fs=50)
  for j,(s1,s2,s3,co) in enumerate([('截面 s','恒等映射','零类',JADE),('无原像','恒等映射','非零类',PEACH)]):
   y=504+j*155
   for k,z in enumerate([s1,s2,s3]):txt(275+k*682.5,y,z,39,co,1)
   for k in range(2):
    a=(442+k*682.5,y);b=plus(a,(346,0))
    if j and not k:dashed(a,b,PEACH);txt(615,y,'×',60,PEACH)
    else:arr(a,b,co,3);spark(mix(a,b,(t*.27-k*.5)%1),co,6)
 elif id=='recipe':
  for j,ls in enumerate([['X','I⁰','I¹','I²','…'],['','F(I⁰)','F(I¹)','F(I²)','…'],['','F(X)','R¹F(X)','R²F(X)','…']]):
   for k,z in enumerate(ls):
    x=241+366*k;y=303+178*j;v=at([0,.9,1.37][j]);co=[M,JADE,GOLD][j]
    if not z:continue
    txt(x,y,z,49,co,0,v)
    if k<4 and j<2:arr((x+111,y),(x+254,y),co,3,v)
    if j and k<4:
     a,b=(x,y-124),(x,y-53);dashed(a,b,co,2,v,6)
     if v:spark(mix(a,b,(t*.36-k*.21)%1),co,4)
  txt(232,481,'作用函子',33,JADE,0,at(.9));txt(232,659,'取上同调',33,GOLD,0,at(1.37))
 elif id=='torlist':
  for k in range(4):
   x=371+k*391;co=JADE if k%2==0 else GOLD
   label((x,317),str(k),FG,44,42)
   a,b=(x,387),(x,532);arr(a,b,co,4)
   if p>1.3:spark(mix(a,b,(t*.43-k*.16)%1),co,7)
   txt(x+76,457,'× 6',32,M)
   label((x,601),str((6*k)%4),co,47,45,at(1.76+k*.21))
   if k%2==0:txt(x,715,'在核中',37,JADE,0,at(2.76))
 elif id=='compare':
  for j in range(2):
   x=532+855*j;co=[BLUE,JADE][j]
   txt(x,266,['Tor₁','Ext¹'][j],61,co)
   for k in range(-3,4):
    a,b=(x+96*k,391),(x+96*k,549);disk(a,10,M,.8)
    if abs(k)<=1:
     z=plus(b,(k*96,0));arr(a,z,co,2,.84,20);spark(mix(a,z,(t*.34)%1),co,5)
    disk(b,10,GOLD if k%2 else co)
    if (j==1 and k%2) or (j==0 and k==0):disk(b if j else a,20,co,.84,2)
   txt(x,685,['整数乘 2 的核    0','整数乘 2 的余核    Z / 2'][j],38,co,0,at(1.53))

def networks(shape):
 if id=='network':
  shape(3,values=['y₁₂','y₂₃','y₃₁']);matrix(1316,489,[[-1,1,0],[0,-1,1],[1,0,-1]],hi=int(t*.52)%3)
  txt(1052,489,'d  =',46,FG);txt(1316,287,'有向差分矩阵',36,JADE);txt(1316,697,'每一行    终点 − 起点',37,GOLD)
 elif id=='relative':
  for row,labs in enumerate([['0','R','R³','R²','0'],['0','R³','R³','0','0']]):
   y=341+287*row;chain(202,1718,y,labs,2,above=['','i','p',''],fs=56)
  for j,w0 in enumerate(['内部  A','完整  B','接口  C']):
   x=581+379*j;txt(x,229,w0,35,P[j]);a,b=(x,399),(x,555);arr(a,b,P[j],3);spark(mix(a,b,t*.33%1),P[j],6);txt(x+70,471,['dA','dB','dC'][j],31,P[j])
  txt(231,262,'点',32,M);txt(231,704,'边',32,M)
  txt(960,727,'i(t) = (0, t, 0)        p(x) = (x₁, x₃)',34,FG,4)
 elif id=='sections':
  shape(labels=['10','?','15'],cc=[M,M,M])
  txt(600,525,'全局要求相等',31,JADE)
  rows(1120,338,[('完整网络   (t, t, t)',0),('接口允许   (u, v)',1),('指定读数   (10, 15)',1.98,PEACH),('不存在 t 同时等于 10 和 15',2.55,FG)],107)
 elif id in ['lift','change']:
  s=id=='change'
  j=12+round(88*at(.06,.68)) if s else 12
  shape(3,values=[str(j-10),str(15-j).replace('-','−'),'−5'] if p>.79 or s else None,labels=['10',str(j),'15'])
  if s:rows(1060,324,[('第一次    ( 2, 3, −5 )',0,FG),('第二次    ( 90, −85, −5 )',.56,GOLD),('相减        ( 88, −88, 0 )',1,PEACH),('只改变内部点    Δx(2) = 88',1.92,JADE)],110)
  else:rows(1097,300,[('接口        ( 10, 15 )',0,FG),('提升        ( 10, 12, 15 )',.45,JADE),('差分        ( 2, 3, −5 )',.96,GOLD),('限制到接口的边    0',1.87,BLUE)],125)
 elif id=='compress':
  # All vectors in this orbit have the same quotient coordinates.
  u=(1-cos(.56*t))/2;m=12+round(88*u);v=(m-10,15-m,-5)
  for j,x in enumerate([357,727,1088]):
   y=476;z=y-2.1*v[j];line((x-112,y),(x+112,y),M,2,.4)
   if abs(z-y)>0:line((x,y),(x,z),P[j],38,.7)
   spark((x,z),P[j],6);txt(x,z-49 if v[j]>=0 else z+49,str(v[j]).replace('-','−'),41,P[j])
   txt(x,746,['y₁₂','y₂₃','y₃₁'][j],34,M,4)
  txt(540,471,'+',44,FG);txt(918,471,'|',57,M)
  arr((1222,476),(1361,476),M,3);note(1578,478,'不变量','( 5, −5 )','与二号表的值无关',JADE,436,60)
 elif id in ['boundary','long']:
  for j in range(2):
   x=[530,1404][j];y=481;axes((x,y),276,220);s=[-1,1][j];co=[BLUE,GOLD][j]
   line((x-200,y-200*s),(x+200,y+200*s),co,4)
   txt(x,235,['接口空间','内部障碍空间'][j],34,co)
   txt(x,738,['可提升    u = v','可由接口产生    p + q = 0'][j],35,co)
   if j==0:
    u=65*sin(.51*t);v=100*cos(.51*t);z=(u-v)
    o=(x+u,y-v)
    dot(o,11,FG);dashed(o,(x+(u+v)/2,y-(u+v)/2),PEACH,2,.9,7)
   else:dot((x-z,y-z),11,FG)
  arr((841,477),(1090,477),GOLD,4);spark((850+219*(t*.25%1),477),GOLD,6);txt(955,420,'δ',57,GOLD,6)
  if id=='long':
   txt(965,616,'(p, q) → p + q',31,JADE,4)
 elif id=='fault':
  bad=p>1.45;shape(3,values=['2','3','−4' if bad else '−5'])
  txt(1391,307,'环路总和',36,M)
  txt(1391,470,'+1' if bad else '0',144,PEACH if bad else JADE,4)
  txt(1391,620,'无精确的节点解释' if bad else '相容，可恢复节点差值',46,FG,1)
  if p>2.75:txt(1391,715,'无法仅据此定位故障边',33,PEACH,0,at(2.75))
 elif id=='project':
  shape(labels=['0','5/3','13/3'],values=['5/3','8/3','−13/3'])
  rows(1108,328,[('每一段都减去 1/3',0),('节点高度    0，5/3，13/3',.8,GOLD),('闭环总和    0',1.96,FG),('整体抬高，差分不变',2.84,BLUE)],110)
 elif id=='hodge':
  shape(3,values=['1/3']*3,cc=[GOLD]*3)
  rows(1068,334,[('梯度      节点差分',0),('调和      绕圈的残差',.86),('来自面的一项      此处为零',1.5,M),('此例只估计一维高度',2.93,FG)],109)
def least():
 if id=='least':
  o=(567,567)
  def uv(x,y):return plus(o,(x*260+y*133+sin(.47*t)*y*17,x*34-y*105))
  poly([uv(-1,-1),uv(-1,1),uv(1,1),uv(1,-1)],JADE,0,.09,True)
  for j in range(-6,7):
   a=j/6;line(uv(a,-1),uv(a,1),JADE,1.7,.36);line(uv(-1,a),uv(1,a),JADE,1.7,.36)
  m=(607,293);dashed(o,m,PEACH,3,.94);spark(m,PEACH,10);txt(688,287,'测量 y',34,PEACH)
  u=smooth((t*.24)%1);spark(mix(m,o,u),GOLD,9);dot(o,10,JADE)
  txt(525,740,'可实现的平面    各分量之和为零',32,JADE,0)
  rows(1112,327,[('误差总和    1 m',0,PEACH),('等权    最小化平方和',.95,FG),('法向量    (1, 1, 1)',1.85,JADE),('残差    (1/3, 1/3, 1/3)',2.83,GOLD)],110)
 else:
  for k in range(2):
   x=378;y=360+k*247
   txt(227,y,['等权','加权'][k],43,[FG,GOLD][k])
   lengths=[[2,2,2],[1,1,4]][k]
   for j,w0 in enumerate(lengths):
    w=220*w0;z=at(0 if k==0 else 1+j*.19,.49)
    line((x,y),(x+w-12,y),P[j],5,.32)
    if z:
     C.drawRoundRect(sk.Rect.MakeXYWH(x,y-40,(w-12)*z,80),6,6,paint(P[j],.23))
     txt(x+(w-12)/2,y,['1/6','1/3','','2/3'][w0-1],45,FG,0,z)
     if z<1:spark((x+(w-12)*z,y),P[j],6)
    txt(x+w/2-6,y+92,['第一段','第二段','回程'][j],31,P[j])
    x+=w
  txt(1038,229,'修正量的总和固定为一米',35,M)

def fields():
 o=(569,487)
 if id in ['vortex','period']:
  axes(o,362,235);a=203
  for i in range(-6,7):
   for j in range(-4,5):
    r2=i*i+j*j
    if not r2 or r2>45:continue
    x,y=plus(o,(i*55,j*55));z=31/r2
    arr((x-j*z,y+i*z),(x+j*z,y-i*z),JADE,2.2,.64,0,min(11,19/sqrt(r2)))
  for rr in [67,120,169,203,251]:
   disk(o,rr,JADE,.21,1.3)
   if id=='vortex':
    for k in range(3):spark(pol(o,rr,k*tau/3-t*(75/rr)**2),JADE,4)
  disk(o,21,BG);disk(o,13,PEACH,.95,2)
  if id=='vortex':
   q=-.28*t;a=pol(o,165,q)
   disk(a,72,GOLD,.1);disk(a,72,GOLD,.86,2);dashed(o,a,GOLD,2)
   rows(1080,318,[('定义域    平面去掉原点',0,M),('局部    ω = dθ',.92,GOLD),('旋度    0',1.86,JADE),('方向在变，局部旋度仍为零',2.87,FG)],113)
  else:
   u=t/8%1;disk(o,a,GOLD,.43,2);arc(o,a,0,-tau*u,GOLD,5);v=pol(o,a,-tau*u)
   line(o,v,GOLD,2,.78);spark(v,GOLD,9)
   rows(1070,305,[('x = cos t，y = sin t',0),('−y dx + x dy = (sin²t + cos²t) dt',.48,GOLD),('一周的积分    2π',1,PEACH),('单值势函数要求    0',2,FG)],119,741)
 elif id=='helix':
  # Unequal perspective of two projections of the same helix.
  a=at(.19,.94);u=t*.53%(2*tau)
  def hel(q,r=199):
   return (559+r*cos(q),475-r*sin(q)*(1-.68*a)+a*(tau-q)*32)
  for m in range(22):
   q=m*tau/22;line(hel(q),hel(q+2*tau),BLUE,1.4,.22)
  for j in range(3):
   q=j*tau;oval((559,475+a*(tau-q)*32),199,199*(1-.68*a),M,.41,1.6)
   spark(hel(q),PEACH,6)
  for j in range(24):
   g=[hel((j+k/11)*tau/12) for k in range(12)];poly(g,blend(JADE,GOLD,j/24),5)
  spark(hel(u),FG,11)
  xx=1064;yy=667
  arr((xx,yy),(1790,yy),M,2);arr((xx,yy),(xx,280),M,2)
  for j in range(2):
   start=(xx+333*j,yy);end=plus(start,(333,-164))
   line(start,end,PEACH,3.4);dashed(end,plus(end,(0,164)),PEACH,1.7,.87)
  line((xx,yy),(xx+666,yy-328),JADE,4)
  spark((xx+666*u/(2*tau),yy-328*u/(2*tau)),JADE,7)
  spark((xx+666*u/(2*tau),yy-164*(u/tau%1)),PEACH,6)
  txt(1210,281,'展开相位',33,JADE);txt(1625,725,'折回一周的读数',33,PEACH)
 elif id=='mesh':
  mesh={}
  def xy(j,i):return 193+j*118+19*sin(i*7+j*8+.4*t),269+104*i+14*cos(i*6+j*4+.34*t)
  for j in range(7):
   for i in range(5):mesh[j,i]=xy(j,i)
  for j in range(6):
   for i in range(4):
    a,b,c,d=[mesh[k] for k in [(j,i),(j+1,i),(j+1,i+1),(j,i+1)]]
    poly([a,b,c],JADE,0,.08+.05*sin(i+j+t*.45),True)
    poly([a,b,c,d,a,c],JADE,1.9,.5)
  for a in mesh.values():disk(a,4.4,FG)
  j=1+int(t*.37)%4;i=1+int(t*.19)%2
  pts=[mesh[j,i],mesh[j+1,i],mesh[j+1,i+1]]
  poly(pts,GOLD,0,.24,True);poly(pts,GOLD,4,.96,True)
  for n,a in enumerate(pts):spark(a,GOLD,6);arr(a,pts[(n+1)%3],GOLD,3,1,12)
  A,B,D=(1142,641),(1438,278),(1705,641);pts=[A,B,D]
  for n,(v,q) in enumerate(zip(pts,pts[1:]+pts[:1])):
   arr(v,q,P[n],4,1,38,22)
   txt(*plus(mix(v,q,.5),[(-49,-24),(52,-18),(0,57)][n]),['+2','+3','−5'][n],40,P[n])
   label(v,['0','2','5'][n],FG,35,34)
  txt(1430,519,'Σ = 0',44,FG)
  txt(537,751,'变形网格    /    选中一个面',30,M)
 elif id=='feec':
  for j in range(2):
   y=312+325*j
   for i in range(2):
    x=557+808*i
    txt(x,y,['Vᵏ','Vᵏ⁺¹','Vₕᵏ','Vₕᵏ⁺¹'][2*j+i],64,FG,4)
    if i==0:
     a=(x+113,y);b=plus(a,(580,0));arr(a,b,P[j],4)
     txt(960,y-53,'微分  d',31,P[j])
    if j==0:
     a,b=(x,y+63),(x,y+262);arr(a,b,P[1-i],4);txt(x+(-98 if not i else 98),473,'投影',34,P[1-i])
  z=(t*.24)%1
  for j,path in enumerate([[(669,312),(1365,312),(1365,593)],[(557,368),(557,637),(1256,637)]]):
   u=2*z;k=min(int(u),1);spark(mix(path[k],path[k+1],u-k),P[j],8)
  txt(960,474,'两条路径，同一个结果',37,FG,1)
  txt(1650,312,'连续空间',32,M);txt(1650,637,'离散空间',32,M)
def rips():
 if id=='square':s=min(1.65,.3+.40*p)
 if id=='birth':s=.62+.38*at(.25,.48)+.31*at(1.15,2.7)
 if id=='death':s=1.24+.35*at(.12,.65)
 if id=='barcode':s=.41+1.31*((t/11)%1)
 st=int(s>=1-1e-8)+int(s>=sqrt(2))
 o=(534,463);L=319;v=(at(.45,.68) if st==2 else 0) if id=='death' else (smooth((s-sqrt(2))*8) if st==2 else 0)
 a=sin(t*.38)*.24
 pts=[]
 base=[(-1,-1),(1,-1),(1,1),(-1,1)]
 for k,(x,y) in enumerate(base):
  end=[(-1.25,.75),(.9,1.05),(.41,-1.14),(-.44,-.12)][k]
  r,h=mix((x,y),(end[0]+a*end[1],end[1]),v)
  pts.append(plus(o,(r*L*.5,h*L*.5)))
 edges=[(0,1),(1,2),(2,3),(3,0),(0,2),(1,3)]
 if st==2:
  for j in range(4):poly([q for i,q in enumerate(pts) if i!=j],P[j],0,.105+.065*sin(t+j),True)
 for j,(b,c) in enumerate(edges):
  u,w=pts[b],pts[c]
  if (st==1 and j<4) or st==2:
   line(u,w,JADE if j<4 else GOLD,4.5)
   spark(mix(u,w,(.28*t+.15*j)%1),[JADE,GOLD][int(j>=4)],5.5)
  elif j<4:dashed(u,w,M,1.4,.38,14)
 for j,u in enumerate(pts):label(u,'ABCD'[j],FG,26,26)
 if not st:txt(536,240,'边长 1   ·   对角线 √2',32,M)
 if st==2:txt(529,235,'抽象四面体的投影',32,GOLD)
 txt(531,715,'阈值    r ≈ %.3f'%s,37,FG)
 xx=1010
 for k,h in enumerate(['顶点','边','三角面','四面体']):
  x=xx+k*228;txt(x,290,h,33,M);txt(x,380,[4,[0,4,6][st],[0,0,4][st],[0,0,1][st]][k],59,P[k],4)
 txt(1347,508,['四个连通分支','一条独立的环','所有闭链都可填充'][st],46,FG,1)
 x0=989;y=648;le=439
 arr((x0,y),(1812,y),M,2.5);line((x0+le,y),(x0+le*sqrt(2),y),JADE,10)
 for r,val in [(0,'0'),(1,'1'),(sqrt(2),'√2')]:
  x=x0+le*r;disk((x,y),10,JADE);txt(x,y+57,val,37,FG)
  if r>1:disk((x,y),6,INK)
 x=x0+le*s;line((x,y-50),(x,y+13),PEACH,3.6);spark((x,y-49),PEACH,6);txt(1132,593,'一阶条形码',32,JADE)

def torus3(o,r,t):
 # Parameter lines at 0, 1/3 and 2/3 give the 3 by 3 cellulation.
 q=t*.145;ang=.60+.17*sin(.28*t)
 def point(u,v):
  x=(1+.37*cos(v))*cos(u+q);y=(1+.37*cos(v))*sin(u+q);z=.37*sin(v)
  return plus(o,(r*x,r*(y*sin(ang)-z*cos(ang))))
 for j in range(36):
  u=j*tau/36
  a=j%12==0
  poly([point(u,i*tau/48) for i in range(49)],JADE,3 if a else 1.25,.98 if a else .18)
  poly([point(i*tau/78,u) for i in range(79)],GOLD,3 if a else 1.15,.98 if a else .16)
 for j in range(3):
  for k in range(3):dot(point(j*tau/3,k*tau/3),7,FG)
 spark(point(t*.46,tau/3),GOLD,7);spark(point(0,t*.73),JADE,7)
def code():
 def u(x,y):return (317+153*x,259+146*y)
 if id=='lattice':
  torus3((555,472),213,t)
  rows(1086,323,[('周期边界    左右、上下相接',0,FG),('顶点    3 × 3 = 9',.97,JADE),('边        2 × 9 = 18',1.62,GOLD),('面        3 × 3 = 9',2.13,BLUE)],111)
  return
 for j in range(4):
  for i in range(4):
   a=u(i,j)
   if j<3:line(a,u(i,j+1),BLUE,3,.54)
   if i<3:line(a,u(i+1,j),BLUE,3,.54)
 for j in range(4):
  for i in range(4):
   a=u(i,j);disk(a,7,M,.81)
   if i==3 or j==3:disk(a,12,BLUE,.63,1.4)
 # periodic identification markers
 for j in range(3):
  for s0 in [-1,1]:
   col=[GOLD,JADE,BLUE][j]
   for q0 in [u(j+.5,1.5+s0*1.5),u(1.5+s0*1.5,j+.5)]:
    disk(q0,6,col,.75)
 txt(548,752,'相对的边重合    ·    周期网格',28,M)
 def edge(x,y,dx,dy,co,v=1):
  a=u(x,y);b=u(x+dx,y+dy)
  line(a,b,co,22,.16*v);line(a,b,co,6.5,v)
  if v>.1:spark(mix(a,b,(t*.47+.2*x+.17*y)%1),co,5)
 def alarm(x,y):
  a=u(x,y);disk(a,16,PEACH);disk(a,7,FG);disk(a,26+7*sin(t*3),PEACH,.76,2.4)
 if id=='syndrome':
  q=at(1.98,.42)
  edge(1,1,1,0,GOLD);edge(2,1,0,1,GOLD);edge(2,2,-1,0,JADE,q);edge(1,2,0,-1,JADE,q)
  if q<.97:alarm(1,1);alarm(2,2)
  if q>.97:
   poly([u(1,1),u(1,2),u(2,2),u(2,1)],JADE,0,.18,True)
   txt(*u(1.5,1.5),'面',36,JADE)
  note(1389,454,'星形检查    /    模 2','2 个端点' if q<.97 else '0 个端点','开放错误链' if q<.97 else '单个面的边界',PEACH if q<.97 else JADE)
  txt(1389,662,'Z 型错误    ·    X 型检查',35,M)
 elif id=='logical':
  for i in range(3):edge(i,1,1,0,GOLD)
  co=at(.87);dashed(u(1.5,-.2),u(1.5,3.2),PEACH,4,co,23)
  if p>1:
   spark(u(1.5,1),PEACH,10)
   poly([u(1,2),u(2,2),u(2,3),u(1,3)],JADE,3,at(1.42),True)
   disk(u(1.5,2),9,JADE,at(1.42));disk(u(1.5,3),9,JADE,at(1.42))
  rows(1040,321,[('横向闭链    没有端点',0,GOLD),('穿过对偶切线    1 次',.88,PEACH),('任一面边界    0 次或 2 次',1.6,JADE),('逻辑相位操作    非零类',2.82,FG)],110)
 elif id=='rank':
  for j in range(3):edge(j,1,1,0,GOLD);edge(1,j,0,1,JADE)
  rows(1060,311,[('边空间        18 维',0,FG),('端点约束    秩 8',.58,BLUE),('面边界        秩 8',1.27,GOLD),('一阶同调    2 维',1.85,JADE)],111)
 elif id=='decode':
  edge(1,1,1,0,GOLD)
  q=at(1.68,.49)
  edge(0,1,1,0,JADE,q);edge(2,1,1,0,JADE,q)
  if q<.95:alarm(1,1);alarm(2,1)
  else:dot(u(0,1),9,JADE);dot(u(3,1),9,JADE)
  txt(1383,294,'相同的两个端点',35,M)
  for j,(s0,s1,co) in enumerate([('真实错误','一步',GOLD),('另一条修复路线','两步',JADE)]):
   y=411+j*95;txt(1070,y,s0,39,co,al='l');txt(1664,y,s1,39,co,al='r')
  txt(1387,646,'合起来是一条非平凡闭链',44,PEACH,1,at(1.94))

#CONT
if __name__=='__main__':main()
