"""映画版v02の4場面を差し替える。/usr/bin/python3 -B bgm/DOYO04_映画版_v04.py"""
import csv
import hashlib
import io
import math
import subprocess as sp
import sys
import tempfile
from pathlib import Path

import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent / 'DOYO04_赤とんぼ_映画版'
BASE = Path.home() / 'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
SRC = ROOT / '完成/赤とんぼ_映画版_v02.mp4'
OUT = ROOT / '完成/赤とんぼ_映画版_v04_4カット編集.mp4'
TABLE = ROOT / '場面表_v04.csv'
FPS = 24
TOTAL = 3875
# 場面番号、差し替え元動画と最初に使うフレーム（すべて順方向、等速）
SHOTS = {
    6: ('映画版_v02_カット02-04_Relax試作_v01_20261228/DOYO04_赤とんぼ_02_幼い頃の帰り道_S06_Relax_v01.mp4', 10),
    11: ('映画版_v02_カット02-04_Relax試作_v01_20261228/DOYO04_赤とんぼ_03_母が少女に箏を教える_S11_Relax_v01.mp4', 0),
    19: ('映画版_v02_カット04_Relax試作_v02_20261228/DOYO04_赤とんぼ_04_主人公と現在の娘_S19_Relax_v02.mp4', 8),
    21: ('映画版_v02_カット01_Relax試作_v01_20261228/DOYO04_赤とんぼ_現在の母娘の帰り道_S21_Relax_v01.mp4', 0),
}
# 場面11で母が袖口に手を戻すときに場面12へ移る。
CUT12 = (68.75, .75)
ENC = ['-c:v','libx264','-preset','veryfast','-threads','4','-pix_fmt','yuv420p',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
       '-video_track_timescale','12288']
FF = ['ffmpeg','-nostdin','-v','error','-xerror','-n']

def run(*args):
    sp.run([*FF,*map(str,args)],check=True)

def probe(path):
    data = sp.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_entries','packet=pts,flags','-of','csv=p=0',str(path)],text=True)
    packets = [s.split(',') for s in data.splitlines() if s]
    assert sorted(int(s[0]) for s in packets) == list(range(0,TOTAL*512,512))
    return [i for i,s in enumerate(packets) if 'K' in s[1]]

def audio_packets(path):
    return sp.check_output(['ffprobe','-v','error','-select_streams','a:0',
        '-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256',
        '-of','compact',str(path)])

def interval(edl,i):
    e,f = edl[i-1:i+1]
    return math.ceil((e[0]-e[2]/2)*FPS), math.ceil((f[0]+f[2]/2)*FPS)

def render(v,edl,i,path):
    file,first = SHOTS[i]
    lo,hi = interval(edl,i)
    cap = cv.VideoCapture(str(BASE / file))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS)==FPS
    assert cap.get(cv.CAP_PROP_FRAME_COUNT)>=first+hi-lo
    for _ in range(first):
        assert cap.grab()
    proc = sp.Popen([*FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080',
        '-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        *ENC,'-crf','14',str(path)],stdin=sp.PIPE)
    e,f = edl[i-1:i+1]
    print('scene',i,lo,hi,'source',first,first+hi-lo,flush=True)
    try:
        for k in range(lo,hi):
            ok,bgr = cap.read()
            assert ok and bgr.shape==(720,1280,3)
            t = k/FPS
            a = cv.resize(bgr,(1920,1080),interpolation=cv.INTER_LANCZOS4)
            v.base.pollen(a,t,i-1,e[7])
            # 元の隣接場面を同じ時刻に描画。旧映像のディゾルブを重ねない。
            if t < e[0]+e[2]/2:
                u = v.S((t-e[0])/e[2]+.5)
                a = cv.addWeighted(v.scene(v.EDL[i-2],t),1-u,a,u,0)
            elif t >= f[0]-f[2]/2:
                u = v.S((t-f[0])/f[2]+.5)
                a = cv.addWeighted(a,1-u,v.scene(v.EDL[i],t),u,0)
            # 映像.py と同じ粒状感を切り替え全体に適用
            g = np.random.default_rng(int(t*FPS)+1).normal(0,2.0,(270,480)).astype('f')
            g = cv.resize(g,(1920,1080),interpolation=cv.INTER_CUBIC)
            a = np.clip(a.astype('f')+g[:,:,None],0,255).astype('u1')
            proc.stdin.write(memoryview(a))
    finally:
        cap.release()
        proc.stdin.close()
        rc = proc.wait()
    assert rc==0

def finish_dissolve(v,lo,hi,path):
    # 切替を早めた分だけ旧クロスフェードが残る。場面12の元のカメラを維持。
    proc = sp.Popen([*FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080',
        '-r','24','-i','pipe:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
        *ENC,'-crf','11',str(path)],stdin=sp.PIPE)
    try:
        for k in range(lo,hi):
            t = k/FPS
            a = v.scene(v.EDL[11],t)
            g = np.random.default_rng(int(t*FPS)+1).normal(0,2.0,(270,480)).astype('f')
            g = cv.resize(g,(1920,1080),interpolation=cv.INTER_CUBIC)
            proc.stdin.write(memoryview(np.clip(a.astype('f')+g[:,:,None],0,255).astype('u1')))
    finally:
        proc.stdin.close()
        rc = proc.wait()
    assert rc==0

def table(edl):
    with (ROOT/'場面表.csv').open(encoding='utf-8-sig') as src:
        rows = list(csv.reader(src))
    assert len(rows)==25
    with io.StringIO(newline='') as dst:
        w = csv.writer(dst,lineterminator='\n')
        w.writerow(rows[0]+['描画開始f','描画終了f除外','映像素材','素材開始f','素材終了f除外'])
        for i,row in enumerate(rows[1:],1):
            e = edl[i-1]
            row[1:4] = [e[0],edl[i][0] if i<24 else '161.458333',e[2]]
            lo = math.ceil((e[0]-e[2]/2)*FPS)
            hi = interval(edl,i)[1] if i<24 else TOTAL
            file,first = SHOTS.get(i,('映画版v02',lo))
            w.writerow(row+[lo,hi,file,first,first+hi-lo])
        data = dst.getvalue()
    if TABLE.exists():
        assert TABLE.read_text(encoding='utf-8')==data, '既存の場面表が異なります'
    else:
        with TABLE.open('x',encoding='utf-8',newline='') as output:
            output.write(data)

def main():
    assert not OUT.exists()
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='2895ef2af4d297c37aaa0a7cde371590a6a1dff15ab14b0510fefbdb9845205a'
    sys.path.insert(0,str(ROOT))
    import 映画版_v02 as orig
    orig.install()  # 場面20はv02の指と弦の動きを使用
    v = orig.v
    edl = list(v.EDL)
    edl[11] = (CUT12[0],edl[11][1],CUT12[1],*edl[11][3:])
    table(edl)
    keys = probe(SRC)+[TOTAL]
    with tempfile.TemporaryDirectory(dir=ROOT/'work',prefix='v04_') as folder:
        tmp = Path(folder)
        parts = []
        def part(lo,hi):
            p = tmp / f'{lo:04}.mp4'
            parts.append(f'file {p.name}\nduration {(hi-lo)/FPS:.9f}\n')
            return p
        def preserve(lo,hi):
            # キーフレームで囲まれた区間はコピー。両端の端数のみ高品質で再圧縮。
            inside = [k for k in keys if lo<=k<=hi]
            a,b = (inside[0],inside[-1]) if inside else (hi,hi)
            for x,y in ((lo,a),(a,b),(b,hi)):
                if x==y:
                    continue
                opt = ['-c:v','copy'] if x==a and y==b else [*ENC,'-crf','11']
                run('-ss',f'{x/FPS:.9f}','-i',SRC,'-map','0:v:0','-frames:v',y-x,*opt,part(x,y))
        pos = 0
        for i in SHOTS:
            lo,hi = interval(edl,i)
            preserve(pos,lo)
            render(v,edl,i,part(lo,hi))
            pos = hi
            if i==11:
                pos = interval(v.EDL,i)[1]
                assert (hi,pos)==(1659,1674)
                finish_dissolve(v,hi,pos,part(hi,pos))
        preserve(pos,TOTAL)
        (tmp/'parts.txt').write_text(''.join(parts))
        movie = tmp/'master.mp4'
        run('-f','concat','-i',tmp/'parts.txt','-i',SRC,'-map','0:v:0','-map','1:a:0',
            '-c','copy','-movflags','+faststart',movie)
        probe(movie)
        assert audio_packets(movie)==audio_packets(SRC)
        run('-i',movie,'-f','null','-')
        movie.rename(OUT)
        print(OUT,flush=True)

if __name__=='__main__':
    main()
