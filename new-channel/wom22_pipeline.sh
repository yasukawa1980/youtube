#!/bin/sh
set -eu
cd "$(dirname "$0")"
python="${QO_PYTHON:-/Users/ryo/youtube/_work/qo-production-python/bin/python}"
for lang in en ja
do
    "$python" wom22_render.py "$lang" 1
    "$python" wom22_qc.py "$lang" subtitles
    "$python" wom22_qc.py "$lang" 1
    "$python" wom22_qc.py "$lang" 1 sub
done
"$python" wom22_render.py en 2
"$python" wom22_qc.py en 2
