# 同调代数 · 一圈之后，还留下什么？

**29 分 37 秒 · 12 章 · 66 个场景 · 云扬 · 普通话合成旁白 · 立体声**

从机器人绕一圈却多出一米的高差开始。建议第一次看时，只追踪每个例子里「允许怎样改变」和「改变以后，什么保持不动」。第二次看时，再把这些动作换成像、核、商和连接同态。

[**下载完整视频（1080p MP4）**](https://github.com/SunriseSummer/Homology/releases/download/v1.1.0/Homological-Algebra.mp4)　·　[试听新版旁白（70 秒）](https://github.com/SunriseSummer/Homology/releases/download/v1.1.0/Mandarin-Preview.mp3)　·　[分章讲稿](Transcript.md)　·　[补充证明与练习](Companion.md)　·　[计算验算](verify.py)

[![同调代数，影片封面](Still.jpg)](https://github.com/SunriseSummer/Homology/releases/tag/v1.1.0)

v1.1.0 使用微软「云扬」重新配音。试听包含开场、正合的定义、扩张类与高差计算，均摘自本版混音。逐场合成保留段落内的语气和停顿。旁白居中，配乐在人声出现时降低音量。画面、字幕和章节跟随新旁白重新计时。[初版](https://github.com/SunriseSummer/Homology/releases/tag/v1.0.0) 仍可下载。

新版 MP4 保留 12 个可跳转章节。备用的逐字节备份存放在 [film-v1.1 分支](https://github.com/SunriseSummer/Homology/tree/film-v1.1)，其中附有跨平台合并脚本。只需制作工程时，可以使用 `git clone --single-branch https://github.com/SunriseSummer/Homology.git`。

## 放映索引

| 起点（约） | 章节 | 暂停讨论 |
|---|---|---|
| 00:00 | 序幕 | 仅凭一圈测量能锁定故障边吗？ |
| 00:55 | 从边界到正合 | 把面抽走，哪一个矩阵发生变化？ |
| 04:02 | 藏在进位里的扩张 | 为什么四格轮和两位独立开关不能互换？ |
| 08:28 | 当时间也参与运算 | 把速度嵌回完整状态，能不能与演化交换？ |
| 09:48 | 把障碍算出来 | 为何提升恒等映射足以判定分裂？ |
| 14:34 | 张量积的另一面 | 乘二的核与余核各是多少？ |
| 15:57 | 连接同态的现场 | 任意填入的数字如何从结果中消失？ |
| 20:12 | 一米应该分给谁 | 改动方差，什么会变，什么不会变？ |
| 22:00 | 绕过一个洞的场 | 局部无旋，闭路积分一定为零吗？ |
| 24:25 | 点云里，洞活了多久 | 如果维数保持不变，是否仍是原来的环？ |
| 26:20 | 把洞用来记忆 | 不触发警报的操作有几种逻辑效果？ |
| 28:15 | 归途 | 能消掉症状的修复，一定恢复了原信息吗？ |

## 先读什么

- `Transcript.md` 按成片的字幕组织，附逐镜头时间码和 LaTeX 公式。少数数字串与连接语在配音中按口语展开。
- `Companion.md` 给出影片中省略的证明、常见误会、练习与延伸阅读。
- `Subtitles.zh.srt` 是同步字幕。原片已有画面内字幕，播放时无须再叠一层。
- `verify.py` 是独立验算脚本，只需 Python 与 SymPy。`results.txt` 记录本次实际运行的 36 项结果。
- `quality.txt` 记录成片检查结果。`chapters.ffmeta` 是 FFmpeg 章节表。

## 从数值检查开始

在目录中执行 `python -m pip install sympy` 和 `python verify.py`。输出结尾应为 `36 checks passed.`。保持 Python 默认的断言检查，不要加优化开关。代码用整数、有理数、符号微积分或二元域运算。有限枚举验证对应实例，一般定理的论证和适用前提见讲义与参考文献。

## 重新渲染

发行包附上人声干声及公式图层，重建时无需调用在线服务。原成片单独交付。测试环境为 Linux x86-64、Python 3.12、FFmpeg 7.1（libx264、AAC）、libyuv.so.0。字体使用 Noto Sans CJK SC、Noto Serif CJK SC、DejaVu、Lato、Cormorant Garamond。后两款西文字体的相关字重及其开放字体许可证已附在 fonts 目录。可按本机安装路径修改 film.py 顶部的 fonts 列表。Noto CJK 合集的简体中文面索引为 2。

```bash
python -m pip install -r requirements.txt
python verify.py
python voicegen.py
python film.py view 2:1.4 40:2.2 61:3.1
bash build.sh
```

预览参数中的冒号左边是从零开始的场景序号，右边是从零开始的句子序号加句内进度。完整重建会创建 clips 与 stems 目录，渲染为 1920 × 1080、24 帧每秒。JOBS 环境变量控制并行数量。更改某段后，移走 clips 内该段旧 MP4，脚本会跳过已存在的片段。不同字体、库和编码器版本可能产生细微差异。

## 文件与制作方法

- `story.txt` 每一行是章节或镜头。竖线依次分隔标识、标题、公式、逐句字幕。波浪线后可写配音时使用的口语读法。
- `film.py` 用 Skia 绘图，按音频切分计算时间。曲面由三维参数方程投影，图、场和矩阵由代码生成。libyuv 做像素格式变换，FFmpeg 编码。
- `formulae.py` 使用 Matplotlib 的 STIX 数学排版。修改公式后执行 `python formulae.py`，刷新 formula 目录。
- `narration.zip` 收录 66 段普通话原声及逐词时间戳。音源为微软中文神经语音 `zh-CN-YunyangNeural`。正常构建时，`voicegen.py` 从归档恢复原始录音，`cues.py` 在停顿处切分并检查波形，生成 258 段 44.1 kHz FLAC。没有对人声做后期变速。
- `checkmix.py` 按句检查人声在立体声混音中的位置与波形。`sample.py` 从最终混音提取四段试听，不调整语速。
- `music.py` 从振荡器和包络生成配乐。`master.py` 生成人声混音、字幕、文稿及章节。`mux.sh` 封装成片。试听与视频在编码前同样预留 2 dB 余量。`audit.py` 检查长度、采样全片各场景。
- 本片没有使用外部影视片段或音乐采样。用户提供的图文材料用于选题与例题线索，影片重新编排、独立绘图并复算。细节与延伸资料见 Companion.md。

## 修改旁白

如果只想复现这版视频，无须联网合成。修改口播后才需要安装 `edge-tts==7.4.2` 并连接语音服务。下面以场景 47 为例。语音服务会收到该段口播文字，不要在讲稿中写入私密内容。

```bash
python -m pip install edge-tts==7.4.2
python voicegen.py --record 47
python voicegen.py --pack
```

`--record` 根据口播、音色和语速计算签名，只生成缺少或发生变化的段落。修改后移走对应的 `clips/47.mp4`，再执行 `bash build.sh`。若改变场景顺序，请从干净的工作目录重建。服务升级后，新合成的读法和时长可能变化。离线归档保留了本次制作采用的音源。
