"""Reassemble the exact published film using only the Python standard library."""
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

ROOT = Path(__file__).resolve().parent
DIGEST = 'a74dab5373d4732cec2bb6428f2f72ef7465ca02d75f583bb99f4506d20d96dc'
OUTPUT = ROOT / 'Homological-Algebra.mp4'

def main():
    if OUTPUT.exists():
        raise SystemExit(f'已存在文件，请先移走以免覆盖。{OUTPUT.name}')
    video = ROOT / 'video'
    parts = (video / 'SHA256SUMS').read_text('ascii').splitlines()
    if len(parts) != 86:
        raise SystemExit('分片清单不完整。')
    h = sha256()
    tmp = NamedTemporaryFile(dir=ROOT, suffix='.part', delete=False)
    try:
        with tmp:
            for i, row in enumerate(parts):
                expected, name = row.split()
                if name != f'part-{i:03d}':
                    raise ValueError('分片顺序错误')
                data = (video / name).read_bytes()
                if sha256(data).hexdigest() != expected:
                    raise ValueError(f'分片校验失败  {name}')
                tmp.write(data)
                h.update(data)
            if h.hexdigest() != DIGEST or tmp.tell() != 267931371:
                raise ValueError('完整视频校验失败')
        os.replace(tmp.name, OUTPUT)
        print('校验通过', OUTPUT)
    finally:
        Path(tmp.name).unlink(missing_ok=True)

if __name__ == '__main__':
    main()
