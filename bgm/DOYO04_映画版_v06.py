"""赤とんぼ v06。/usr/bin/python3 -B bgm/DOYO04_映画版_v06.py"""
from pathlib import Path
import csv, hashlib, subprocess as sp, sys, tempfile
import numpy as np
import cv2 as cv

ROOT=Path(__file__).resolve().parent/'DOYO04_赤とんぼ_映画版'
BASE=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
SRC=BASE/'映画版_v05_20261228/赤とんぼ_映画版_v05_箏演奏編集.mp4'
REF=BASE/'映画版_v04_20261228/場面表_v04.csv'
OUT=ROOT/'_work/映画版_v06'
ART=OUT/'素材'
MASTER=OUT/'赤とんぼ_映画版_v06.mp4'
PREVIEW=OUT/'赤とんぼ_映画版_v06_スマホ試写.mp4'
CSV=OUT/'場面表_v06.csv'
FPS=24
N=3875
FF=['ffmpeg','-v','error','-xerror','-n','-nostdin']
ENC=['-c:v','libx264','-threads','5','-preset','veryfast','-pix_fmt','yuv420p',
     '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','12288']
sys.path.insert(0,str(ROOT))
import 映像 as v
with REF.open(encoding='utf-8-sig') as f:
    header,*rows=csv.reader(f)
assert len(rows)==24
CLIPS=(6,19,21)
# v04・v05の重なりをそのまま使う。場面12の開始は68.75秒。
v.EDL[:]=[(float(row[1]),e[1],float(row[3]),*e[3:]) for row,e in zip(rows,v.EDL)]
# 新しい手元は装着部と弦の接点が見える、余白のある構図で使う。
v.EDL[2]=(12.35,'pick',.35,1.035,1.105,.58,.64,.2)
v.EDL[14]=(92.2,'bridge',1.9,1.18,1.055,.54,.18,.3)
REVISED={1:'s01_tombo.png',3:'s03_pick.png',16:'s16_sao.png'}
def draw_info():
    res=[header+['演出','寄り始','寄り終','中心x','中心y']]
    for i,(e,r) in enumerate(zip(v.EDL,rows),1):
        r=list(r)
        if i in CLIPS:
            mode='既存動画・等速'
        else:
            if i in REVISED:
                r[5]='素材/'+REVISED[i]
            if i==17:
                r[5]='試作v02 face(57.5) の静止画'
            r[8:11]=[r[5],'','']
            mode='静止画とカメラ'
            if i in (13,14): mode+='・雪'
            if i in (22,23): mode+='・赤とんぼの飛翔'
            if i==24: mode+='・灯り'
        if i in (2,3,11,17,20):
            r[4]={2:'縁側の箏奏者',3:'弦に添えた箏爪',11:'箏を教える母',17:'目を閉じた奏者',20:'弦に触れた娘の指'}[i]
        res.append(r+[mode,*e[3:7]])
    return res

class Scene:
    def __init__(self):
        self.cap=None
        self.number=None
        self.images={}
        for i in range(1,25):
            if i in CLIPS or i in (13,14,23,24): continue
            key=v.EDL[i-1][1]
            if i in REVISED:
                im=cv.imread(str(ART/REVISED[i]))
            elif i==17:
                im=v.v2.face(57.5)
            elif i==22:
                continue
            elif key in ('play','face','girl','hands','bridge'):
                im=v.v2.original[key]
            else:
                im=v.load(key)
            assert im is not None,key
            if im.shape[1]<1000:
                im=cv.resize(im,None,fx=2,fy=2,interpolation=cv.INTER_LANCZOS4)
                im=cv.addWeighted(im,1.38,cv.GaussianBlur(im,(0,0),1.6),-.38,0)
            self.images[i]=im

    def live(self,i,n):
        row=rows[i-1]
        pos=int(row[9])+n-int(row[6])
        assert int(row[9])<=pos<int(row[10])
        if self.number!=i:
            if self.cap is not None: self.cap.release()
            self.cap=cv.VideoCapture(str(BASE/row[8]))
            assert self.cap.isOpened() and self.cap.get(cv.CAP_PROP_FPS)==24
            for _ in range(pos): assert self.cap.grab()
            self.number=i
        assert round(self.cap.get(cv.CAP_PROP_POS_FRAMES))==pos
        ok,im=self.cap.read()
        assert ok
        return cv.resize(im,(1920,1080),interpolation=cv.INTER_LANCZOS4)

    def render(self,i,n):
        t=n/FPS
        e=v.EDL[i-1]
        if i in (13,14,23,24):
            return v.scene(e,t)
        if i in CLIPS:
            a=self.live(i,n)
        elif i==22:
            # 人物は止め、竿を離れる赤とんぼだけを残す。
            full,empty=v.clean22()
            u=t-146.35
            a,ctr=v.cam(full if u<0 else empty,e,t)
            if u>=0:
                x,y,k=ctr(1348,166)
                g=min(1,u/.5)
                a=v.fly(a,x-110*u*g-75*u*u+22*np.sin(3*u),y-85*u*g+34*u*u-9*u**3+10*np.sin(5*u),
                        k*max(.42,1-.21*u),t,(.10+.10*np.sin(6*u))*g)
        else:
            a,_=v.cam(self.images[i],e,t)
        if e[7]: v.base.pollen(a,t,i-1,e[7])
        return a

    def frame(self,n):
        t=n/FPS
        i=max(j for j,row in enumerate(rows,1) if n>=int(row[6]))
        a=self.render(i,n)
        if i>1 and n<int(rows[i-2][7]):
            e=v.EDL[i-1]
            k=v.S((t-e[0])/e[2]+.5)
            a=cv.addWeighted(self.render(i-1,n),1-k,a,k,0)
        v.base.overlay(a,v.base.title,v.S(t-19.2)*v.S((24.9-t)/.9))
        v.base.overlay(a,v.CRE,v.S((t-155.2)/1.1)*v.S(160.4-t))
        v.base.overlay(a,v.CTA,v.S((t-156.2)/1.1)*v.S(160.4-t))
        d=v.S(t/1.0)*v.S((161.3-t)/1.3)
        return cv.convertScaleAbs(a,alpha=d) if d<1 else a

def run(*args):
    sp.run([*FF,*args],check=True)

def packets(p,s):
    fields='pts,dts,duration,data_hash' if s=='a' else 'pts'
    return sp.check_output(['ffprobe','-v','error','-select_streams',s+':0','-show_entries',
        'packet='+fields,'-show_data_hash','sha256','-of','csv=p=0',p])

def check(p):
    assert sorted(int(r.split(b',')[0]) for r in packets(p,'v').splitlines() if r)==list(range(0,N*512,512))
    assert packets(SRC,'a')==packets(p,'a')
    run('-i',p,'-f','null','-')

def main():
    assert not any(p.exists() for p in (MASTER,PREVIEW,CSV))
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='fdfaa8cb088c7146d3eef0a729240bc7cb539ccbdc3bbca4701175ab0ad1246a'
    scene=Scene()
    with tempfile.TemporaryDirectory(dir=OUT) as d:
        tmp=Path(d)
        cmd=[*FF,'-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','pipe:0',
             '-i',SRC,'-map','0:v','-map','1:a:0','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
             *ENC,'-crf','14','-c:a','copy','-movflags','+faststart',tmp/MASTER.name]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for n in range(N):
                frame=scene.frame(n)
                if n%240==0: print(n,flush=True)
                proc.stdin.write(memoryview(frame))
            proc.stdin.close()
            assert proc.wait()==0
        check(tmp/MASTER.name)
        (tmp/MASTER.name).rename(MASTER)
        print('master OK',flush=True)
        with CSV.open('x',encoding='utf8',newline='') as stream:
            csv.writer(stream,lineterminator='\n').writerows(draw_info())
        run('-i',MASTER,'-vf','scale=960:540:flags=lanczos',*ENC,'-crf','20','-c:a','copy',
            '-movflags','+faststart',tmp/PREVIEW.name)
        check(tmp/PREVIEW.name)
        (tmp/PREVIEW.name).rename(PREVIEW)
        print('preview OK',flush=True)

if __name__=='__main__':
    main()

