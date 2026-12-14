#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p clips pages
python verify.py
python voicegen.py
python music.py
python master.py
python checkmix.py
python sample.py
python film.py {0..65}
bash mux.sh
ffprobe -v error -show_streams -show_chapters -show_format -of json Homological-Algebra.mp4 >probe.json
python audit.py
ffmpeg -nostdin -v error -xerror -i Homological-Algebra.mp4 -f null -
