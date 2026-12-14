# 同调代数 · 暂停之后

这份讲义从片中的七个疑问出发，把动画里一闪而过的推导补全。每道题都可以先遮住后文，自己在纸上试一次。成片处理的代数对象以阿贝尔群、模和线性空间为主，符号 $A,B,C$ 会随例子重新指定。

## 一　没有填面，为什么会多出来一维？

取有向边 $12,23,31$。用列向量记录节点高度，令

$$
D=\begin{pmatrix}
-1&1&0\\
0&-1&1\\
1&0&-1
\end{pmatrix}.
$$

每行都是终点减起点。沿着三条边走一遍的链记作 $z=(1,1,1)^T$。边界算子从边走向点，矩阵为 $D^T$。上边界从点走向边，矩阵为 $D$。这两种走法互为对偶，区别可以从等式 $\langle Dx,z\rangle=\langle x,D^Tz\rangle$ 看出来。

- 没有填面时，$\partial_2$ 的定义域为零，$\ker D^T=\mathbb R z$，所以 $H_1\cong\mathbb R$。
- 加一个有向面后，它的边界是 $z$。可用的边完全没变，允许消掉的闭链却多了一维，恰好把原来的一维同调全部消去。
- 当复形同时出现 $H_0$ 时要另看。填满的三角形连通，普通零阶同调依然有一维。讨论每一处正合时，必须说明次数及是否增广。

正合是对两个相邻箭头的精确关系。维数相加可以从短正合推出，仅凭维数相加推不回指定的箭头正合。比如在 $0\to\mathbb R\to\mathbb R^2\to\mathbb R\to0$ 中把中间两支箭都取为零，维数依然正确。

## 二　有多少种进位？

在阿贝尔群扩张 $0\to A\xrightarrow{i}B\xrightarrow{p}C\to0$ 中选一个集合截面 $s$，使 $s(0)=0$。把两个代表相加，和直接取和的代表比较，得到

$$
i(c(x,y))=s(x)+s(y)-s(x+y).
$$

结合律给出

$$
c(x,y)+c(x+y,z)=c(y,z)+c(x,y+z).
$$

若用 $s'=s+i h$ 替换代表，误差相应变成

$$
c'(x,y)=c(x,y)+h(x)+h(y)-h(x+y).
$$

最后三项称为余边界。所有输入能同时把误差修成零，才有群同态截面。片中十进制计数器的 $A=C=\mathbb Z/10$，$B=\mathbb Z/100$，$i(a)=10a$，$p$ 取个位，$c$ 是普通进位按模十解释。对个位一的任一提升 $1+10k$，加十次在模一百下得到十，在核内代表一。

**要留意二余循环和一阶 Ext 的区别。** 阿贝尔群扩张要求加法交换，所以上述余循环还满足对称性。一般群上同调的二阶群可以容纳非交换中间群，不能对任意输入都把它直接认成阿贝尔群范畴的 $\operatorname{Ext}^1$。片中用二余循环写出结合律，用一阶 Ext 分类阿贝尔群扩张。

## 三　为什么一个商群能分类整条序列？

让 $C=\mathbb Z/n$，$n>0$。选 $b\in B$ 提升生成元 $1$，则 $nb=i(a)$。换成 $b+i(u)$ 后，$a$ 变为 $a+nu$。所以能保持下来的数据是 $[a]\in A/nA$。

反方向给定 $a$，构造 $B_a=(A\oplus\mathbb Z)/\langle(-a,n)\rangle$。把 $(u,j)$ 送到 $i(u)+jb$，关系 $(-a,n)$ 被消去，由此得到 $B_a\to B$。它满射，因为每个元素在商中的像都由 $1$ 生成。若 $i(u)+jb=0$，则投影说明 $j=nk$，从而 $u=-ka$，核恰好是刚刚模掉的关系。这个同构在左端和右端都诱导恒等。

于是 $\operatorname{Ext}^1_{\mathbb Z}(\mathbb Z/n,A)\cong A/nA$，零类正对应分裂。这里固定两个端点及其识别。仅仅知道中间对象抽象同构还不足以判断两条扩张等价。

**试算**　把四格轮换成六格轮，读数仍取奇偶，核变为三元群。模六的三是奇数，且两倍等于零，因此存在截面。核中乘二可逆，余核为零。可以先猜一猜，再把三代回去。

## 四　导出函子为什么要先做分解？

给定左正合加性函子 $F$，在有足够内射对象的阿贝尔范畴中取内射分解 $0\to X\to I^0\to I^1\to\cdots$，再取非增广复形 $F(I^\bullet)$ 的上同调。比较定理在同伦意义下消除分解的任意性。得到 $R^0F\cong F$ 以及一串高阶函子。对右正合函子相应采用投射分解。

给定短正合序列后，右导出函子的长正合序列以这几项开始

$$
0\to F(A)\to F(B)\to F(C)\xrightarrow{\delta} R^1F(A)\to R^1F(B)\to\cdots.
$$

因此对这一条指定序列，满射缺口为 $\operatorname{coker}(F(B)\to F(C))\cong\operatorname{im}\delta$，它一般只是 $R^1F(A)$ 的一个子对象。避免把某次缺口直接等同于整个导出函子。

取 $F=\operatorname{Hom}(M,-)$，连接同态把 $f:M\to C$ 送到沿 $f$ 拉回的扩张类。令 $M=C$，取 $f=\operatorname{id}_C$，就读回原扩张。这里采用 Yoneda 拉回对应的符号约定。换一种连接映射符号约定可能出现整体负号，零类判定不变。

通过第一变量的自由分解 $0\to\mathbb Z\xrightarrow{n}\mathbb Z\to\mathbb Z/n\to0$，也能计算同一个 Ext。用这个分解分别做 Hom 与张量积可得

| 次数 | 同态函子 | 张量积 |
|---|---|---|
| 零阶 | $A[n]=\ker(n:A\to A)$ | $A/nA$ |
| 一阶 | $A/nA$ | $A[n]$ |
| 更高阶 | 零 | 零 |

最后一行针对这里给出的循环群探针和底环 $\mathbb Z$。换到其他环，可能存在任意高阶的导出函子。

## 五　如何追踪一条连接箭头？

在上链复形短正合序列 $0\to A^\bullet\to B^\bullet\to C^\bullet\to0$ 中，从 $C^q$ 的闭元 $c$ 开始。

1. 把 $c$ 提到 $B^q$ 中的 $b$。
2. 计算 $db$。它在 $C^{q+1}$ 中的像是 $dc=0$，故唯一写成 $i(a)$。
3. 由 $i(da)=d^2b=0$ 和单射性得 $da=0$，于是有类 $[a]$。
4. 若提升改成 $b+i(u)$，则 $a$ 改成 $a+du$。若把代表 $c$ 加上一个上边界，可把 $b$ 同时加上相应提升的微分，结果也不变。

三角形图中，把 1、3 号点当作不带边的子复形 $Y$，完整图记为 $X$。内部分量就是相对上链 $C^\bullet(X,Y)$。这个定义没有把连接两点的边 31 留在 $Y$ 里。若保留了那条边，接口的零次上同调会改变。

内部点可任意改变 $t$，它造成的边数据变化只有 $(t,-t,0)$。取 $Q(y)=(y_{12}+y_{23},y_{31})$，有 $\ker Q=\mathbb R(1,-1,0)$。接口提升 $(u,x,v)$ 得到

$$
QD(u,x,v)^T=(v-u,u-v)^T.
$$

整条长正合序列删去平凡项后成为

$$
0\longrightarrow\mathbb R\xrightarrow{t\mapsto(t,t)}\mathbb R^2
\xrightarrow{\delta}\mathbb R^2\xrightarrow{(p,q)\mapsto p+q}\mathbb R\longrightarrow0.
$$

这里的内部类 $(5,-5)$ 非零，表示边界值 10 和 15 无法延拓成常值函数。它映到全图中为零，表示这组高差确实由某个节点函数产生。这两种判断可以同时为真。

## 六　多出的一米应该怎样分？

设三条观测为 $y=(2,3,-4)^T$，$r=y-Dx$，$\mathbf{1}=(1,1,1)^T$。任何可行残差都满足 $\mathbf1^Tr=1$。协方差矩阵 $\Sigma$ 正定，用拉格朗日乘子最小化 $r^T\Sigma^{-1}r$，得到

$$
r=\frac{\Sigma\mathbf1}{\mathbf1^T\Sigma\mathbf1}.
$$

独立等方差时残差是 $(1,1,1)/3$。独立且方差比为 $1:1:4$ 时变成 $(1,1,4)/6$。有相关误差时要保留协方差的非对角项。只有单个环路时，总代价准则选出的修正无法证明某只表确实损坏。

片中把实际机器人问题约化为一维高差。三维位姿涉及旋转、平移及其合成，通常需要在相应的李群上处理。影片中的线性计算不能直接代替完整的位姿图优化。穿孔平面一节的闭路积分针对去掉原点后的区域，原点处场没有定义，因此不能直接拿穿过原点的圆盘对该场应用斯托克斯定理。

## 七　什么时候要主动保留非零同调？

**四点点云。** 用边长上限 $r$ 定义 Vietoris–Rips 复形。在 $r=1$ 时四条边形成一个环。在 $r=\sqrt2$ 时六条边全出现，同时出现四个三角面和一个抽象三维单形。四个面边界相加为零，秩为三。在二元域上，方环就是沿任一对角线划分的两个三角面的边界和。它的持续区间是 $[1,\sqrt2)$。仅画四个点的圆盘并集采用另一种建模规则，阈值不可原样照搬。

**环面码。** 取二元域。$3\times3$ 周期网格有 18 条边，端点约束秩为 8，面边界秩也为 8。因此闭链有 $2^{10}$ 条，面边界有 $2^8$ 条，商有四个元素。四个类组成二维二元向量空间，对应两个逻辑量子比特的四种逻辑相位操作。这里仅追踪 Z 型误差，完整的量子错误模型还要处理 X 型以及两类的组合。

最后一幕有一个比“修复成功了吗”更精确的判据。若真实误差为 $e$、修复链为 $r$，检查通过只需 $\partial_1(e+r)=0$。逻辑信息保持还要求 $e+r\in\operatorname{im}\partial_2$。两种要求之间的距离，正好回到第一章的商空间。

## 延伸阅读

1. [The Stacks Project · Extensions](https://stacks.math.columbia.edu/tag/010I)、[Ext groups](https://stacks.math.columbia.edu/tag/06XP)、[复形的长正合序列](https://stacks.math.columbia.edu/tag/0117)、[Tor 的长正合序列](https://stacks.math.columbia.edu/tag/00M0)。
2. [Hansen 与 Ghrist，Toward a Spectral Theory of Cellular Sheaves](https://arxiv.org/abs/1808.01513)。可把网络从标量差分推广到每个节点、每条边各有自己的数据空间与限制映射。
3. [Jiang、Lim、Yao 与 Ye，Statistical Ranking and Combinatorial Hodge Theory](https://arxiv.org/abs/0811.1067)。把节点势与环路矛盾的思路带到成对比较及排序。
4. [Arnold、Falk 与 Winther，Finite Element Exterior Calculus](https://arxiv.org/abs/0906.4325)。重点读离散子复形、有界交换投影与稳定性的联系。
5. [GUDHI · Rips complex](https://gudhi.inria.fr/python/latest/rips_complex_user.html)。核对边长阈值和最大维数的约定。
6. [Error Correction Zoo · Toric code](https://errorcorrectionzoo.org/c/toric) 与 [CSS code](https://errorcorrectionzoo.org/c/qubit_css)。从边界算子走到稳定子检查。
