"""v06の場面03を静止画で差し替える。/usr/bin/python3 -B bgm/DOYO04_映画版_v07.py"""
import csv
import hashlib
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
import DOYO04_映画版_v06 as old

BASE=old.BASE/'映画版_v06_20261228'
OUT=old.ROOT/'_work/映画版_v07'
PIC=OUT/'素材/s03_pick_v07.png'
FULL=OUT/'赤とんぼ_映画版_v07.mp4'
MOBILE=OUT/'赤とんぼ_映画版_v07_スマホ試写.mp4'
CLIP=OUT/'赤とんぼ_映画版_v07_手元確認.mp4'
STILL=OUT/'赤とんぼ_映画版_v07_13秒.jpg'
TABLE=OUT/'場面表_v07.csv'
SRC=BASE/old.MASTER.name
run=old.run

def check(p):
    assert old.packets(SRC,'a')==old.packets(p,'a')
    assert sorted(int(s.split(b',')[0]) for s in old.packets(p,'v').splitlines() if s)==list(range(0,3875*512,512))
    run('-i',p,'-f','null','-')

def splice(tmp,src,replacement,dest):
    # 交換区間を囲むキーフレームの外側は再圧縮しない。
    parts=[]
    for i,j in [(0,250),(250,500),(500,3875)]:
        path=tmp/(dest.stem+str(i)+'.mp4')
        if i==250:
            path=replacement
        else:
            run('-ss',f'{i/24:.9f}','-i',src,'-map','0:v:0','-frames:v',str(j-i),'-c:v','copy',path)
        parts.append(f"file '{path.name}'\nduration {(j-i)/24:.9f}\n")
    manifest=tmp/(dest.stem+'.txt')
    manifest.write_text(''.join(parts))
    out=tmp/dest.name
    run('-f','concat','-safe','0','-i',manifest,'-i',SRC,'-map','0:v:0','-map','1:a:0',
        '-c','copy','-movflags','+faststart',out)
    check(out)
    out.rename(dest)
    print('checked',dest,flush=True)

def main():
    assert not any(f.exists() for f in [FULL,MOBILE,CLIP,STILL,TABLE])
    for p,h in [(SRC,'742ed1a9e5c7c2cc12c8e87dd53822c81ecb6c0639d7c611613f2cea7f329ba9'),
                (BASE/old.PREVIEW.name,'12850a2d0ec45e609575aff2542be65b244e2f6c0a574a8ae0475e53ba2ec628')]:
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h
    old.ART=OUT/'素材'
    old.REVISED[3]=PIC.name
    # 手の甲は画外に置き、箏爪を付けた三つの指先と弦に寄る。
    old.v.EDL[2]=(12.35,'pick',.35,1.58,1.705,.74,.785,.2)
    scene=old.Scene()
    with TemporaryDirectory(dir=OUT) as d:
        tmp=Path(d)
        shot=tmp/'replacement.mp4'
        small=tmp/'replacement_small.mp4'
        cmd=[*old.FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0',
             '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*old.ENC,'-crf','14',shot]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for n in range(250,500):
                proc.stdin.write(memoryview(scene.frame(n)))
            proc.stdin.close()
            assert proc.wait()==0
        run('-i',shot,'-vf','scale=960:540:flags=lanczos',*old.ENC,'-crf','20',small)
        splice(tmp,SRC,shot,FULL)
        splice(tmp,BASE/old.PREVIEW.name,small,MOBILE)
    run('-ss','13','-i',FULL,'-frames:v','1','-q:v','2','-update','1',STILL)
    run('-ss','10','-i',FULL,'-t','10','-map','0:v','-map','0:a',*old.ENC,
        '-crf','15','-c:a','copy','-movflags','+faststart',CLIP)
    run('-i',CLIP,'-f','null','-')
    with TABLE.open('x',encoding='utf8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(old.draw_info())

if __name__=='__main__':
    main()
