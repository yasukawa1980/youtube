"""草川信童謠曲集 第一輯（白眉出版社 1923.6.15）どこかで春が、歌の段。"""
import numpy as np, os, csv, subprocess as sp
from pathlib import Path
from scipy.signal import butter,sosfilt
from 和楽器 import SR,koto,shakuhachi,sho,reverb
os.chdir(Path(__file__).resolve().parent)
out=Path('_work/音声')
out.mkdir(exist_ok=True,parents=True)
duration=150
lead,back,water=[np.zeros((duration*SR,2),np.float32) for _ in range(3)]
def place(dest,x,s,pan=0):
    a=round(s*SR)
    dest[a:a+len(x)]+=x[:,None]*np.sqrt([.5-.5*pan,.5+.5*pan])
def pluck(dest,n,s,v,p=0,d=2.7):
    # normalize string excitation to keep individual plucks in proportion
    a=koto(n,d,bright=.62 if dest is lead else .48)
    peak=np.sqrt(np.mean(a[:9600]**2))
    place(dest,a*(v/max(peak,.025)),s,p)
# Upper case C D E are in the fifth octave. Durations in eighths.
pitch=dict(c=61,e=64,f=66,a=69,b=71,C=73,D=74,E=76)
line='e2c1f1e2c2'
a=[line,'e2c1f1e2a1b1','C3a1','b6r2']
b=[line,'e2c1f1e2a1C1','b3C1','a6r2']
bridge=['C3D1E2C2','C2b1a1b2r2']*2
bars=(a+b)*2+bridge+b
chords={'A':[45,52,57,61,64],'D':[50,57,62,66,69],'E':[40,52,56,59,62],
        'F':[42,49,57,61,64],'B':[47,54,57,62,66],'C':[49,52,57,61,64]}
harmony=['A','A','F','E','C','A','E','A','F','A','D','E','A','D','E','A','A','E','F','E','A','D','E','A']
rows=[]
for start,end in [(11.0,773),(17.0,863)]:
    t=np.arange(round(SR*.5))/SR
    sig=.26*np.sin(2*np.pi*end*(t+.010*(np.exp(-t*64)-1)))*np.exp(-t*34)
    sig+=.065*np.sin(2*np.pi*end*2.3*t)*np.exp(-t*89)
    place(water,sig,start,.12)
for i,v in enumerate([.038,.014,.019,.033,.018,.018,.040,.02,.024,.034,.018,.02]):
    pluck(back,64,.75+[0,1,1.5,2,3,3.5][i%6]*.75+3*(i//6),v,.12,1.8)
for i,n in enumerate([52,51,50,49]):
    pluck(back,n,.75+[0,4,5,6][i]*.75,.035,-.27)
for cycle,start in enumerate([6.75,75.75]):
    beat=0
    for j,(bar,key) in enumerate(zip(bars,harmony)):
        t0=start+beat*.75
        tones=chords[key]
        flute=(cycle==0 and 16<=j<20) or (cycle==1 and (j<8 or 16<=j<20))
        # double the first return softly in the upper register
        high=(cycle==0 and 8<=j<16) or (cycle==1 and 8<=j<12)
        eighths=0
        for name,d in zip(bar[::2],bar[1::2]):
            now=t0+eighths*.375
            length=int(d)*.375
            eighths+=int(d)
            if name=='r': continue
            n=pitch[name]
            level=.067 if d!='1' else .054
            if flute:
                place(lead,shakuhachi(n,length+.16,.48,air=.30),now,.025)
                if d in '36':pluck(lead,n+12,now+.022,.018,.18)
            else:
                pluck(lead,n,now,level*(.85 if high else 1),.055,2.55 if d!='6' else 3.55)
                if high:pluck(lead,n+12,now+.012,level*.51,.21,1.95)
            rows.append([cycle+1,j+1,now,round(now*24),length,n,'尺八' if flute else '箏＋高音箏' if high else '箏',key])
        assert eighths==(4 if j in [2,6,10,14,22] else 8)
        barlen=eighths//2
        beat+=barlen
        pluck(back,tones[0],t0,.033,-.29,3.25)
        place(back,sho(tones[1:4],barlen*.75+.68,.126,breath=.012),t0,-.16)
        walk=[(1,2),(2,1),(3,3)] if barlen==4 else [(1,2)]
        if (flute or high) and barlen==4:walk=[(.5,1),(1,2),(1.5,3),(2,1),(3,4),(3.5,3)]
        if j%4==3 and j!=19:walk=[(.5,1),(1,2),(1.5,3),(2,1)]
        for u,k in walk:pluck(back,tones[k],t0+u*.75+.011,.017 if u%1 else .021,.30,2.38)
    assert beat==86
for t,n in [(71.25,50),(72,57),(72.75,66),(73.5,52),(74.25,59),(75,64),(139.5,45),(140.25,52),(141,61),(142,64),(143,69),(144.25,76),(145.5,81)]:
    pluck(back,n,t,.032 if n<70 else .021,.19,3.9)
with open('旋律時刻.csv','w',encoding='utf-8-sig') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow(['周','反復展開後小節','開始秒','開始F','音価秒','MIDI','主奏','和音']);w.writerows(rows)
def finish(x):
    for i in range(2):
        x[:,i]=reverb(x[:,i],rt=3.15+.16*i,mix=.252)
    x[:]=sosfilt(butter(2,60,'highpass',fs=SR,output='sos'),x,axis=0)
    x[-3*SR:]*=np.linspace(1,0,3*SR)[:,None]**2
for track in [lead,back,water]:finish(track)
raw=lead+back+water
def save(name,data):
    sp.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','48000','-ac','2','-i','-','-c:a','pcm_s24le',str(out/(name+'.wav'))],input=data.astype('f').tobytes(),check=True)
# common smooth dynamics control for independently remixable tracks
gain=3.12
factor=gain/(1+(np.abs(raw)*gain/.68)**4)**.25
for name,data in [('主旋律',lead),('伴奏',back),('しずく',water),('どこかで春が_映画版_v01',raw)]:
    save(name,data*factor)
print(len(rows),np.max(abs(raw*factor)))
