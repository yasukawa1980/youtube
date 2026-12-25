#!/bin/bash
# 昭和版の「1番」と「最後のサビ」を1本につなぐ → audio/showa_main.wav（130秒）
# サビの頭どうしの差は98.845秒（拍の照合で測定）。歌のない間奏の77.0秒 → 175.845秒で乗り換える
set -euo pipefail; cd "$(dirname "$0")/audio"
ffmpeg -y -loglevel error -i showa.wav -filter_complex "[0:a]atrim=10.515:77.03,asetpts=PTS-STARTPTS[a];[0:a]atrim=175.815:239.36,asetpts=PTS-STARTPTS[b];[a][b]acrossfade=d=0.06:c1=qsin:c2=qsin" -ar 48000 -c:a pcm_s16le showa_main.wav
