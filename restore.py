"""Reassemble the exact published film using only the Python standard library."""
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile
import os

ROOT = Path(__file__).resolve().parent
DIGEST = '59041967217719952b3bea95ddf7c01e6f7530231699b6b309f4b46400ed1d27'
OUTPUT = ROOT / 'Homological-Algebra.mp4'

def main():
    if OUTPUT.exists():
        raise SystemExit(f'已存在文件，请先移走以免覆盖。{OUTPUT.name}')
    video = ROOT / 'video'
    parts = (video / 'SHA256SUMS').read_text('ascii').splitlines()
    if len(parts) != 25:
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
            if h.hexdigest() != DIGEST or tmp.tell() != 230690626:
                raise ValueError('完整视频校验失败')
        os.replace(tmp.name, OUTPUT)
        print('校验通过', OUTPUT)
    finally:
        Path(tmp.name).unlink(missing_ok=True)

if __name__ == '__main__':
    main()
