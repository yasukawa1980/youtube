"""DOYO04 映画版v05。Macで /usr/bin/python3 -B bgm/DOYO04_映画版_v05.py"""
import csv
import hashlib
from pathlib import Path
import subprocess as sp
import sys
import tempfile
import cv2 as cv
import numpy as np

ROOT = Path(__file__).resolve().parent / 'DOYO04_赤とんぼ_映画版'
BASE = Path.home() / 'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
MASTER = BASE / '映画版_v04_20261228/赤とんぼ_映画版_v04_4カット編集.mp4'
PICK = BASE / '映画版_v04_指先比較_v02_20261228/指先_DomoAI2.6_A_一音.mp4'
WIDE = BASE / '映画版_v04_演奏全景比較_v01_20261228/演奏全景_DomoAI2.6_A_指先中心.mp4'
DEST = ROOT / '_work/箏編集_v05'
MOV = DEST / '赤とんぼ_映画版_v05_箏演奏編集.mp4'
SMALL = DEST / '赤とんぼ_映画版_v05_スマホ試写.mp4'
TABLE = DEST / '場面表_v05.csv'
TIME = DEST / '箏演奏_対応表_v05.csv'
FF = ['ffmpeg','-nostdin','-n','-v','error','-xerror']
ENC = ['-c:v','libx264','-threads','4','-preset','fast','-pix_fmt','yuv420p',
       '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
       '-video_track_timescale','12288']
# 235..247 等速。指が返る箇所だけ隣接フレームを補間、最後の打弦は等速。
TRACK = list(range(12,25)) + [25+i/2 for i in range(13)] + [32]
assert len(TRACK)==27 and TRACK[247-235]==24 and TRACK[261-235]==32

def run(*args):
    sp.run([*FF,*map(str,args)],check=True)

def packets(path,stream):
    fields = 'pts,dts,duration,data_hash' if stream=='a' else 'pts,flags'
    return sp.check_output(['ffprobe','-v','error','-select_streams',stream+':0',
        '-show_entries','packet='+fields,'-show_data_hash','sha256','-of','csv=p=0',str(path)])

def check(path):
    rows = [r.split(b',') for r in packets(path,'v').splitlines() if r]
    assert sorted(int(r[0]) for r in rows)==list(range(0,3875*512,512))
    assert packets(path,'a')==packets(MASTER,'a')
    run('-i',path,'-f','null','-')

def frames(path,start,end):
    cap=cv.VideoCapture(str(path))
    assert cap.isOpened() and cap.get(cv.CAP_PROP_FPS)==24
    for i in range(end):
        if i<start:
            assert cap.grab()
        else:
            ok,x=cap.read()
            assert ok and x.shape==(768,1376,3)
            yield x
    cap.release()

def middle(a,b):
    # 双方向の動き推定。右端の指周辺のみを補間し、弦の二重像を避ける。
    left,top=680,210
    roi=np.s_[top:690,left:1180]
    x,y=np.meshgrid(np.arange(500,dtype='f'),np.arange(480,dtype='f'))
    a0,b0=a[roi],b[roi]
    g,h=[cv.cvtColor(t,cv.COLOR_BGR2GRAY) for t in (a0,b0)]
    def warp(im,p,q):
        v=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(p,q,None)
        return cv.remap(im,x-.5*v[:,:,0],y-.5*v[:,:,1],cv.INTER_CUBIC,borderMode=cv.BORDER_REFLECT)
    r=cv.addWeighted(a,.5,b,.5,0)
    mask=np.minimum(np.minimum(x,499-x),np.minimum(y,479-y)).clip(0,40)[:,:,None]/40
    r[roi]=np.rint((1-mask)*r[roi]+mask*cv.addWeighted(warp(a0,g,h),.5,warp(b0,h,g),.5,0))
    return r

def cut(v):
    hand=list(frames(PICK,12,33))
    wide=frames(WIDE,204,243)
    for n in range(235,301):
        t=n/24
        if n<262:
            pos=TRACK[n-235]-12
            im=hand[int(pos)] if int(pos)==pos else middle(hand[int(pos)],hand[int(pos)+1])
            z=1.105+.035*(n-235)/26
            ax,ay=.62,.60
        else:
            im=next(wide)
            z,ax,ay=1,.5,.5
        k=1080/768*z
        mat=np.float32([[k,0,-(k*1376-1920)*ax],[0,k,-(k*768-1080)*ay]])
        im=cv.warpAffine(im,mat,(1920,1080),flags=cv.INTER_LANCZOS4,borderMode=cv.BORDER_REPLICATE)
        v.base.pollen(im,t,2 if n<262 else 1,.2 if n<262 else .4)
        if n>=293:
            # 同一時刻の場面03を再描画。旧全景を重ねずv04のディゾルブを保つ。
            u=v.S((t-12.35)/.35+.5)
            im=cv.addWeighted(im,1-u,v.scene(v.EDL[2],t),u,0)
        g=np.random.default_rng(int(t*24)+1).normal(0,2,(270,480)).astype('f')
        yield np.clip(im.astype('f')+cv.resize(g,(1920,1080),interpolation=cv.INTER_CUBIC)[:,:,None],0,255).astype('u1')

def tables():
    with (MASTER.parent/'場面表_v04.csv').open(encoding='utf-8-sig') as src:
        rows=list(csv.reader(src))
    assert len(rows)==25
    w,p=str(WIDE.relative_to(BASE)),str(PICK.relative_to(BASE))
    rows[2:3]=[
        ['2a',6.23,'9.791667',.9,'縁側の演奏全景','試作v02の部品 play',139,235,'映画版v04',139,235],
        ['2b','9.791667','10.916667',0,'右端の爪の離弦と返し。箏演奏_対応表_v05.csv参照','pick.png',235,262,p,12,33],
        ['2c','10.916667',12.35,0,'余韻の全景から場面3へ','play.png',262,301,w,204,243]]
    with TABLE.open('x',encoding='utf-8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(rows)
    with TIME.open('x',encoding='utf-8',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['本編f','本編秒','素材','素材f_小数は隣接補間','発音目安秒','動き'])
        for n in range(235,301):
            cue={247:(10.29,'離弦'),261:(10.864,'爪の返し'),297:(12.36,'場面3へ')}.get(n,('',''))
            writer.writerow([n,f'{n/24:.6f}','指先A' if n<262 else '全景A',TRACK[n-235] if n<262 else n-58,*cue])

def main():
    DEST.mkdir(exist_ok=True,parents=True)
    assert not any(f.exists() for f in (MOV,SMALL,TABLE,TIME))
    for path,digest in [(MASTER,'9903554ad04261ecc5a1706250269b85b4249f91c3926d417e98ffafa768b9c0'),
                        (PICK,'a6c1ab441d3f48114ed9abfd8874bd4f76d0565e02c8d02705e4d7963cc6ec6b'),
                        (WIDE,'bae2f016be5de1777a0e9bc5c8ccb3413a7aa625e9c687505c89eca449fe18ec')]:
        assert hashlib.sha256(path.read_bytes()).hexdigest()==digest
    sys.path.insert(0,str(ROOT))
    import 映像 as v
    assert b'256000,K' in packets(MASTER,'v')
    with tempfile.TemporaryDirectory(dir=DEST) as d:
        tmp=Path(d)
        proc=sp.Popen([*FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0',
            '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*ENC,'-crf','13',str(tmp/'b.mp4')],stdin=sp.PIPE)
        try:
            for im in cut(v):
                proc.stdin.write(memoryview(im))
        finally:
            proc.stdin.close()
            rc=proc.wait()
        assert rc==0
        print('insert ready',flush=True)
        pieces=[]
        for name,i,j in [('a',0,235),('b',235,301),('c',301,500),('d',500,3875)]:
            if name!='b':
                opt=['-c:v','copy'] if i==500 else [*ENC,'-crf','9']
                run('-ss',f'{i/24:.9f}','-i',MASTER,'-map','0:v:0','-frames:v',j-i,*opt,tmp/(name+'.mp4'))
            pieces.append(f'file {name}.mp4\nduration {(j-i)/24:.9f}\n')
        (tmp/'list.txt').write_text(''.join(pieces))
        out=tmp/'out.mp4'
        run('-f','concat','-i',tmp/'list.txt','-i',MASTER,'-map','0:v:0','-map','1:a:0',
            '-c','copy','-movflags','+faststart',out)
        check(out)
        out.rename(MOV)
    tables()
    print('master checked',flush=True)
    run('-i',MOV,'-map','0:v:0','-map','0:a:0','-vf','scale=960:540:flags=lanczos',*ENC,
        '-preset','veryfast','-crf','20','-c:a','copy','-movflags','+faststart',SMALL)
    check(SMALL)
    print('preview checked',flush=True)

if __name__=='__main__':
    main()
