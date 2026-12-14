#!/bin/bash
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p clips pages
python verify.py
python music.py
python master.py
python film.py 1 2 3 5 7 8 9 10
PRESET=superfast python film.py 0 4 6 {11..23}
python film.py {24..65}
bash mux.sh
ffprobe -v error -show_streams -show_chapters -show_format -of json Homological-Algebra.mp4 >probe.json
python audit.py
