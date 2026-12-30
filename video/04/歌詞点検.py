#!/usr/bin/env python3
"""候補曲の歌詞をMac内蔵の音声認識で読み、行ごとの時刻にまとめる。使い方: 歌詞点検.py 曲.wav ..."""
import subprocess,sys,re,os
H=os.path.dirname(os.path.abspath(__file__))
for w in sys.argv[1:]:
    m=os.path.join(H,'build/check',os.path.basename(w)[:1]+'.wav')
    os.makedirs(os.path.dirname(m),exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',w,'-ac','1','-ar','16000',m],check=True)
    d=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',w],capture_output=True,text=True).stdout.strip()
    o=subprocess.run([os.path.join(H,'../01/build/lyric_times'),m],capture_output=True,text=True).stdout
    r=[(float(a),float(b),c) for a,b,c in re.findall(r'^([\d.]+)-([\d.]+) (.*)$',o,re.M)]
    print('\n==',os.path.basename(w),d,'秒'); cur=None
    for a,b,c in r:
        if cur is None or a-cur[1]>0.45:
            if cur: print('%6.1f-%6.1f %s'%tuple(cur))
            cur=[a,b,c]
        else: cur[1]=b; cur[2]+=c
    if cur: print('%6.1f-%6.1f %s'%tuple(cur))
