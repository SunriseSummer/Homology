# 同调代数 · 一圈之后，还留下什么？

这个分支只存放原版成片。源码、字幕、讲义及制作素材见 [main](https://github.com/SunriseSummer/Homology/tree/main)。

## 观看视频

在 [Releases](https://github.com/SunriseSummer/Homology/releases) 选择 Homological-Algebra.mp4。视频为 1920 × 1080，24 帧每秒，29 分 01 秒，含普通话旁白、内嵌字幕和 12 个章节。

## 从分片复原

也可以将这个分支下载到本地，用 Python 3 执行 `python restore.py`。脚本会先逐片校验，全部通过后再检查完整 MP4 的 SHA-256。合并只拼接字节，保留原片的全部画面、音频和章节。

```bash
git clone --single-branch --branch film-assets https://github.com/SunriseSummer/Homology.git Homology-film
cd Homology-film
python restore.py
```

文件大小为 267,931,371 字节。SHA-256 为 `a74dab5373d4732cec2bb6428f2f72ef7465ca02d75f583bb99f4506d20d96dc`。

`SOURCE_COMMIT` 记录制作工程对应的提交。`video/SHA256SUMS` 记录各个分片的校验值。
