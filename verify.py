"""Exact checks for the worked examples in the film. Requires Python 3.10+ and SymPy."""
from itertools import product, combinations
from math import gcd,prod
import sympy as s
M=s.Matrix
passed=[]
def check(desc,x):
 if not bool(x):raise AssertionError(desc)
 passed.append(desc)
 print('PASS  '+desc)
def rank2(cols):
 pivots={}
 for x in cols:
  while x:
   h=x.bit_length()-1
   if h not in pivots:pivots[h]=x;break
   x^=pivots[h]
 return len(pivots)
def span2(cols):
 S={0}
 for a in cols:S|={x^a for x in S}
 return S
def apply2(cols,v):
 a=0
 for j,u in enumerate(cols):
  if (v>>j)&1:a^=u
 return a
def d1(edges):
 return [2**a ^ 2**b for a,b in edges]
def exact(*ar):
 for a,b in zip(ar,ar[1:]):
  if not (b*a==s.zeros(b.rows,a.cols) and a.rank()+b.rank()==a.rows==b.cols):return False
 return True
D=M([[-1,1,0],[0,-1,1],[1,0,-1]])
e=s.ones(3,1)
check('三角形三条有向边首尾相接，边界再取边界为零',D.T*e==s.zeros(3,1))
check('三角框与填面三角形的一阶 Betti 数分别为 1、0',list(map(lambda j:3-D.rank()-j,[0,1]))==[1,0])
# annulus of n sectors, edges ordered as outer, inner, radial
n=20
d=s.zeros(2*n,3*n);b=s.zeros(3*n,n)
for j in range(n):
 k=(j+1)%n
 d[j,j],d[k,j]=-1,1
 d[n+j,n+j],d[n+k,n+j]=-1,1
 d[n+j,2*n+j],d[j,2*n+j]=-1,1
 b[j,j],b[n+j,j],b[2*n+j,j],b[2*n+k,j]=1,-1,1,-1
check('环带 20 块有向面片的内边互消，外圈减内圈是边界',d*b==s.zeros(2*n,n) and b*s.ones(n,1)==M([1]*n+[-1]*n+[0]*n) and 3*n-d.rank()-b.rank()==1)
x,y,m,u,v=s.symbols('x y m u v',real=True);i=M([0,1]);p=M([[1,0]]);sec=M([1,m])
check('竖直核、斜线截面与唯一分解',exact(i,p) and p*sec==s.eye(1) and sec*x+i*(y-m*x)==M([x,y]))
check('每个读数背后 3 个状态，4 个读数，共 12 项',len(list(product(range(3),range(4))))==12)
def sections(add):
 return [z for z in [1,3] if add(z,z)==0]
check('按位异或群有两个截面，四格轮没有截面',sections(int.__xor__)==[1,3] and sections(lambda a,b:(a+b)%4)==[] and all(2*a%4==2 for a in [1,3]))
assert (3+3)%6==0 and 3%2==1 and sorted(2*j%3 for j in range(3))==[0,1,2]
check('个位 7+8 路径相差十，个位为一的 10 个提升乘十全是十',7+8-(7+8)%10==10 and {10*j%100 for j in range(1,100,10)}=={10})
def c(a,b):return (a+b)//10
def two(a,b,d):return c(a,b)+c((a+b)%10,d),c(b,d)+c(a,(b+d)%10)
check('进位结合律覆盖 1000 个三元组，7、8、6 两边都进两次',all(l==r for l,r in (two(*z) for z in product(range(10),repeat=3))) and two(7,8,6)==(2,2))
# A normalized alternative section with cochain k changes carry by a coboundary.
k=lambda j:j*j%10
check('换代表后的余边界公式，100 对输入',all((a+10*k(a)+b+10*k(b)-((a+b)%10+10*k((a+b)%10)))%100==10*((c(a,b)+k(a)+k(b)-k((a+b)%10))%10) for a,b in product(range(10),repeat=2)))
T=M([[1,1],[0,1]]);N=T-s.eye(2)
l=s.symbols('l',positive=True,integer=True)
check('约旦块幂公式、幂零部分和速度为 1 的截面障碍',N**2==s.zeros(2) and N!=s.zeros(2) and T**l==s.eye(2)+l*N and T*M([x,1])-M([x,1])==M([1,0]))
check('二元探针在四格轮上的落点，投影后全为 0',[a for a in range(4) if a*2%4==0]==[0,2] and {a%2 for a in [0,2]}=={0})
check('整数乘 2 的核为零、像指数为 2，实数上可逆',M([[2]]).rank()==1 and abs(M([[2]]).det())==2 and M([[2]]).inv()==M([[s.Rational(1,2)]]))
check('二元系数下乘二为零，余核两类',len({(a*2)%2 for a in range(2)})==1 and gcd(2,2)==2)
# The presentation (A + Z)/<(-a,2)> has representatives (u,i) with i=0,1.
def add(z,w,a,m):return ((z[0]+w[0]+a*((z[1]+w[1])//2))%m,(z[1]+w[1])%2)
for h in range(2,8):
 for a in range(h):
  pts=list(product(range(h),range(2)))
  assert all(add(add(q,r,a,h),z,a,h)==add(q,add(r,z,a,h),a,h) for q,r,z in product(pts,repeat=3))
  assert any(add((u,1),(u,1),a,h)==(0,0) for u in range(h))==(a%gcd(2,h)==0)
check('循环核阶数 2 至 7 的扩张模型，逐个验证结合律与零类判据',True)
check('六倍映射模四的值表、核及 Tor₁',[(6*i)%4 for i in range(4)]==[0,2,0,2] and [i for i in range(4) if 6*i%4==0]==[0,2])
A0=M([0,1,0]);R=M([[1,0,0],[0,0,1]])
a1=M([1,-1,0]);Q=M([[1,1,0],[0,0,1]])
check('相对上链复形逐次短正合，差分方块交换',exact(A0,R) and A0.rank()==1 and R.rank()==2 and D*A0==a1 and exact(s.eye(3),s.zeros(0,3)))
check('两个提升及其差分',D*M([10,12,15])==M([2,3,-5]) and D*M([10,100,15])==M([90,-85,-5]) and D*M([0,88,0])==M([88,-88,0]))
delta=M([[-1,1],[1,-1]])
check('取商恰好消去内部方向，两次提升均映到 (5,−5)',exact(a1,Q) and Q*D*M([u,x,v])==delta*M([u,v]) and delta*M([10,15])==M([5,-5]))
check('长正合序列的复合为零与秩条件逐项成立',exact(s.zeros(1,0),M([1,1]),delta,M([[1,1]]),s.zeros(0,1)) and M([[1,1]])*Q==e.T)
obs=M([2,3,-4])
check('两组高差的环路总和 0 与 1',sum(M([2,3,-5]))==0 and sum(obs)==1 and D.T*e==s.zeros(3,1))
for var in [[1,1,1],[1,1,4]]:
 B=D[:,1:];W=s.diag(*var).inv();xx=(B.T*W*B).inv()*B.T*W*obs;r=obs-B*xx
 check('加权最小二乘，方差 '+str(var)+'，残差 '+str(list(r)),r==M(var)/sum(var) and B.T*W*r==s.zeros(2,1) and sum(B*xx)==0)
 if var[2]==1:
  check('投影与节点高度',B*xx==M([5,8,-13])/3 and xx==M([5,13])/3)
  check('等权霍奇投影算子对称、幂等，梯度项与调和项正交',B*(B.T*B).inv()*B.T==s.eye(3)-e*e.T/3 and (e*e.T/3)**2==e*e.T/3 and (B*xx).dot(r)==0)
t=s.Symbol('t',real=True);P=-y/(x*x+y*y);Q=x/(x*x+y*y)
pull=s.trigsimp((P*(-s.sin(t))+Q*s.cos(t)).subs({x:s.cos(t),y:s.sin(t)}))
check('穿孔平面场在原点外无旋，单位圆逆时针积分为 2π',s.simplify(Q.diff(x)-P.diff(y))==0 and pull==1 and s.integrate(pull,(t,0,2*s.pi))==2*s.pi)
check('螺线上升一个周期后投影重合',s.simplify(s.exp(s.I*(t+2*s.pi))-s.exp(s.I*t))==0)
# 7 by 5 vertices, 6 by 4 quadrilaterals split into 48 triangles
faces=[]
for i,j in product(range(6),range(4)):
 a=7*j+i;faces.extend([(a,a+1,a+8),(a,a+8,a+7)])
edges=sorted(set(e for f in faces for e in combinations(f,2)))
G=s.zeros(len(edges),35);L=s.zeros(len(faces),len(edges))
for j,(a,b) in enumerate(edges):G[j,a],G[j,b]=-1,1
for j,(a,b,d) in enumerate(faces):
 for v0,v1,c0 in [(a,b,1),(b,d,1),(a,d,-1)]:L[j,edges.index((v0,v1))]=c0
check('48 个网格三角形逐面取边界，D₁D₀ 精确为零',L*G==s.zeros(48,35) and G.rank()==34 and L.rank()==48)
# Rips complexes using squared distance, GF(2) coefficients
coords=[(0,0),(1,0),(1,1),(0,1)]
def dist(a,b):return sum((z-w)**2 for z,w in zip(coords[a],coords[b]))
def rips(sq):
 levels=[[q for q in combinations(range(4),k) if all(dist(a,b)<=sq for a,b in combinations(q,2))] for k in [1,2,3,4]]
 cols=[[sum(1<<levels[k-1].index(sub) for sub in combinations(face,k)) for face in levels[k]] for k in [1,2,3]]
 assert all(apply2(cols[k-1],v)==0 for k in [1,2] for v in cols[k])
 r=[rank2(c) for c in cols]
 return list(map(len,levels)),r,len(levels[1])-sum(r[:2]),levels[1],cols[1]
for sq,exp in [(0,([4,0,0,0],[0,0,0],0)),(1,([4,4,0,0],[3,0,0],1)),(2,([4,6,4,1],[3,3,1],0))]:
 check('Rips 距离平方上限 '+str(sq)+'，单形数、边界秩与 β₁ '+str(exp),rips(sq)[:3]==exp)
_,_,_,E,F=rips(2)
check('方环在包含映射下首次落入边界，持续区间 [1,√2)',sum(1<<E.index(e) for e in rips(1)[3]) in span2(F) and 15 not in span2(rips(1)[4]))
# Toric code. Edges h(i,j), v(i,j); faces based at (i,j).
V=lambda i,j:i%3+3*(j%3)
h=V
v=lambda i,j:9+V(i,j)
ind=list(product(range(3),repeat=2))
d=[0]*18;b=[0]*9
for i,j in ind:
 d[h(i,j)]=(1<<V(i,j))^(1<<V(i+1,j))
 d[v(i,j)]=(1<<V(i,j))^(1<<V(i,j+1))
 b[V(i,j)]=sum(1<<q for q in (h(i,j),v(i+1,j),h(i,j+1),v(i,j)))
check('环面码矩阵复合为零，秩 8 和 8，编码 18−8−8=2',all(apply2(d,x)==0 for x in b) and rank2(d)==rank2(b)==8 and len(d)-rank2(d)-rank2(b)==2)
B=span2(b);Z={z for z in range(1<<18) if apply2(d,z)==0}
a=sum(1<<h(i,1) for i in range(3));w=sum(1<<v(1,j) for j in range(3));cut=sum(1<<h(1,j) for j in range(3))
check('穷举 262144 条二元链，1024 条闭链恰好分为 4 类，每类 256 条',len(Z)==1024 and len(B)==256 and {z^g for z in B for g in [0,a,w,a^w]}==Z)
check('纵向对偶切线与面边界交数为偶，和横向绕行交数为奇',all((cut&x).bit_count()%2==0 for x in B) and (cut&a).bit_count()==1)
e=(1<<h(1,1))^(1<<v(2,1))
check('面稳定子补齐一条两边链，两个警报消失',apply2(d,e).bit_count()==2 and apply2(d,b[V(1,1)])==0)
e=1<<h(1,1);r=a^e
check('一步与两步修复得到相同症状，合成非平凡逻辑环',e.bit_count()==1 and r.bit_count()==2 and apply2(d,e)==apply2(d,r)!=0 and e^r in Z-B)
print('%d checks passed.'%len(passed))
