#!/bin/bash
set -euo pipefail
ffmpeg -v warning -y -f concat -safe 0 -i concat.txt -i soundtrack.wav -f ffmetadata -i chapters.ffmeta -map 0:v:0 -map 1:a:0 -map_metadata 2 -map_chapters 2 -c:v copy -af volume=-2dB -c:a aac -b:a 192k -movflags +faststart -metadata:s:a:0 language=zho -metadata:s:a:0 title="普通话 · 立体声" Homological-Algebra.mp4
