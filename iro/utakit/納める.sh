#!/bin/bash
# 納める.sh 2 寄り道の犯人はきみ v02 … Macの投稿用と ESD-02 の控えをそろえ、MD5で照合する
set -euo pipefail
n=$1; N=$2; v=$3; M=~/Desktop/BGM/IRO/Songs/0${n}_$N; S=/Volumes/ESD-02/BGM/IRO/Songs/0${n}_$N
cp -c "$S/書き出し/${N}_日英字幕_$v.mp4" "$S/投稿用/${N}_本編_日英字幕.mp4" 2>/dev/null || cp "$S/書き出し/${N}_日英字幕_$v.mp4" "$S/投稿用/${N}_本編_日英字幕.mp4"
rsync -a "$S/投稿用/" "$M/投稿用/"
for d in 絵 音源 投稿用; do mkdir -p "$S/$d"; rsync -a --exclude .DS_Store "$M/$d/" "$S/$d/"; done
a=0; while IFS= read -r f; do [ "$(md5 -q "$M/$f")" = "$(md5 -q "$S/$f")" ] || { echo "不一致 $f"; exit 1; }; a=$((a+1)); done < <(cd "$M" && find 絵 音源 投稿用 -type f ! -name .DS_Store)
echo "第${n}作 $a ファイル MD5一致"
