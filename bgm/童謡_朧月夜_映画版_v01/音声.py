"""1914年『尋常小學唱歌』第6學年用「朧月夜」8頁。教育図書館 EG00016929、PDF 7枚目左。"""
from pathlib import Path
import csv,os,sys,subprocess as sp
import numpy as np
from scipy.signal import butter,sosfilt
os.chdir(Path(__file__).resolve().parent)
if not Path('和楽器.py').is_file():
    sys.path.insert(0,str(Path('../童謡_どこかで春が_映画版_v01').resolve()))
from 和楽器 import koto,shakuhachi,sho,SR,reverb

out=Path('_work/仕上がり/音声')
out.mkdir(exist_ok=True,parents=True)
base='朧月夜_映画版_v01'
tracks=[np.zeros((SR*165,2),np.float32) for _ in range(3)]
lead,strings,reeds=tracks
def put(bus,x,t,p):
    i=round(t*SR)
    bus[i:i+len(x)]+=x[:,None]*np.sqrt([.5-.5*p,.5+.5*p])
def pick(bus,n,t,vol,p=.08,d=2.5):
    x=koto(n,d,bright=.6 if bus is lead else .45)
    put(bus,x*(vol/max(.023,np.sqrt(np.mean(x[:9600]**2)))),t,p)
def breath(notes,t,d,v=.11):
    put(reeds,sho(notes,d,v,breath=.012),t,-.17)
# 原譜の各段。半拍を1とし、段頭の弱起2単位を前の小節の第3拍に置く。
lines=[
 'f1f1 d3e1f1a1 a1b1a2e2 f3d1e1a1 f4',
 'a1a1 f3g1a1D1 D1E1D2a2 b3f1e1e1 d4',
 'a1a1 D3D1D1E1 D1b1a2a1f1 a3b1f1f1 e4',
 'd1e1 f3d1f1g1 a1D1b2a2 b3f1e1e1 d4']
pitch=dict(d=62,e=64,f=66,g=67,a=69,b=71,D=74,E=76)
chords={'D':[50,57,62,66,69],'G':[43,55,59,62,69],'A':[45,52,57,61,64],
'B':[47,54,59,62,66],'F':[42,54,57,62,69],'E':[40,52,55,59,64],'S':[45,52,57,62,64]}
unit=10/24
# 序。高音を一度遅れて返す。家に着いた時に同じ弦をもう一度。
for t,n,v in [(.62,50,.033),(.7,69,.04),(1.94,76,.022),(3.1,57,.025),(4.1,66,.032),(5.1,43,.029),(5.93,62,.025),(6.77,71,.029),(7.6,45,.03),(8.38,64,.019)]:
    pick(strings,n,t,v,-.22 if n<60 else .2,3.6)
breath([57,62,66],.42,5.75,.093)
breath([57,62,64],5,4.5,.083)
rows=[]
for cycle,down in enumerate([10,60,110]):
    progression=['DSDD FGED BGSA DGAD'.replace(' ',''),'BADD DGSD GBSA DFAD'.replace(' ',''),'DABD FGAD DGSA DGAD'.replace(' ','')][cycle]
    assert len(progression)==16
    for j,key in enumerate(progression):
        t=down+j*2.5
        tones=chords[key]
        amp=(.83,1,.93)[cycle]*(1.09 if 8<=j<=10 else 1)
        if j==15:amp*=.82
        pick(strings,tones[0],t,.035*amp,-.29,3.4)
        if j%4!=3:
            seq=[(2,1),(4,2)] if cycle==0 and j<8 else [(1,1),(2,2),(3,3),(4,1)]
            if cycle==2 and j>=12:seq=[(2,2),(4,1)]
            for offset,k in seq:
                pick(strings,tones[k],t+offset*unit+.018,(.013 if offset%2 else .019)*amp,.35,2.32)
        else:pick(strings,tones[1],t+unit,.016,.32)
        if j>=4 or cycle:
            breath(tones[1:4],t-.18,3.4 if j%4!=3 else 2.23,.116*amp)
    for i,line in enumerate(lines):
        u=0
        flute=(cycle,i) in [(0,2),(1,0),(1,1),(1,3),(2,2),(2,3)]
        for col,bar in enumerate(line.split()):
            for name,ds in zip(bar[::2],bar[1::2]):
                n=pitch[name]; dur=int(ds)*unit
                frame=down*24+240*i+10*(u-2)
                t=frame/24
                vol=(.78+.26*np.sin(np.pi*u/24))*(1.10 if i==2 else 1)
                if flute:
                    put(lead,shakuhachi(n,dur+.125,.392*vol,air=.29),t,.045)
                    if ds in '34':pick(lead,n,t+.023,.026*vol,.18,2.90)
                else:
                    pick(lead,n,t,(.072 if ds!='1' else .058)*vol,.06,2.9 if ds!='4' else 3.25)
                    if cycle==2 or (cycle==1 and i==2):pick(lead,n+12,t+.018,.018*vol,.22,2.08)
                rows.append([cycle+1,i+1,col,round(t,6),frame,int(ds)*10,round(dur,6),n,'尺八' if flute else '箏'])
                u+=int(ds)
        assert u==24
# 二つの間奏。同じ歩幅を低い音で返す。後半は足を止めてから余韻だけにする。
for t,n,vol in [(49.6,47,.034),(50,66,.043),(50.42,69,.037),(50.84,74,.047),(51.25,76,.046),
                (54.2,43,.026),(55,62,.031),(55.83,71,.03),(56.67,74,.031),(57.5,45,.032),(58.33,64,.021),
                (99.6,43,.031),(100,54,.04),(100.42,57,.037),(100.84,62,.05),(101.25,64,.045),
                (104.17,69,.027),(105,62,.022),(105.83,55,.026),(107.5,45,.026),(108.33,64,.022)]:
    pick(strings,n,t,vol,.13 if n>60 else -.18,2.1 if t<52 or 99<t<102 else 3.)
breath([55,59,62],53.6,4.2,.104)
breath([52,57,64],105.8,3.6,.095)
for t,n in [(150,43),(150.83,59),(151.67,62),(152.5,45),(153.33,64),(154.17,69),(155,50),(155.08,57),(155.17,66),(156.67,69),(158.05,76),(159.4,74)]:
    pick(strings,n,t,.03 if n<70 else .021,.2 if n>60 else -.2,4.6)
breath([55,59,62],149,4.5,.098)
breath([57,62,66],154.4,7,.103)
with open('旋律時刻.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['周','原譜の段','段内小節_弱起0','開始秒','開始F','音価F','音価秒','MIDI','主奏'])
    w.writerows(rows)
for track in tracks:
    for ch in range(2):
        track[:,ch]=sosfilt(butter(2,53,'highpass',fs=SR,output='sos'),reverb(track[:,ch],rt=3.22+ch*.14,mix=.274))
    track[-3*SR:]*=np.linspace(1,0,3*SR)[:,None]**2
raw=sum(tracks)
gain=3.28
scale=gain/(1+(np.abs(raw)*gain/.66)**4)**.25
for title,data in zip(['主旋律','箏伴奏','笙',base],tracks+[raw]):
    sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',str(out/(title+'.wav'))],input=(data*scale).astype('f').tobytes(),check=True)
print(len(rows),'notes',len(raw),'samples')
