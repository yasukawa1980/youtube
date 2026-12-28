"""赤とんぼ 第1節。既存のDOYO01の拍と和楽器、v08の帰り道の映像を使う。"""
from pathlib import Path
import sys, csv, hashlib, subprocess as sp
import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d as smooth

B=Path(__file__).resolve().parent
sys.path.insert(0,str(B/'DOYO01_秋の童謡'))
import album, synth, songs
OUT=B/'DOYO04_赤とんぼ_映画版/_work/歌唱試作_v01'
SRC=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v08_20261228'
FILM=SRC/'赤とんぼ_映画版_v08.mp4'
NAME='赤とんぼ_歌唱試作_v01_1番'
SR=48000
F0,F1=728,1460
N=(F1-F0)*2000
S=songs.load()['akatombo']
sec,dur=album.timeline(S,52)
T=.44
# 1928年『山田耕作童謠百曲集』普及版Ⅱ p.14-15の一節。_ は前の母音を継続。
syl='yu _ ya ke ko ya ke _ no a ka to m bo o wa re te mi ta no _ wa _ i tsu no _ hi _ ka'.split()
on=T+np.array([sec(b) for b,d,p in S['notes']])
pitch=np.array([p+3 for b,d,p in S['notes']])
assert len(on)==len(syl)==31
def rms(x):return np.sqrt(np.mean(x*x)+1e-14)
def gain(x,db):return x*(10**(db/20)/rms(x))
def filt(x,hz,mode='lowpass',order=2):
    return signal.sosfilt(signal.butter(order,hz,mode,fs=SR,output='sos'),x)
def ramp(a,b,t):
    z=np.clip((t-a)/(b-a),0,1)
    return z*z*(3-2*z)
def spread(t,rng,frq):
    a=np.arange(0,N/SR+1,1/frq)
    return np.interp(t,a,rng.normal(size=len(a)))
def voice():
    # 1msごとに声の高さ・母音の共鳴・息・音量を指定し、位相が途切れないように合成。
    rng=np.random.default_rng(381)
    t=np.arange(0,N/SR+.002,.001)
    ta=np.arange(N)/SR
    up=lambda a:np.interp(ta,t,a)
    data={
     'a':[860,1500,3160,3970,4780], 'i':[323,2600,3360,4020,5000],
     'u':[385,1520,2590,3840,4760], 'e':[600,2240,3070,4020,4830],
     'o':[540,1060,2860,3890,4680], 'm':[265,1100,2280,3360,4400],
     'n':[285,1650,2670,3710,4550], 'r':[440,1700,2480,3690,4590],
     'w':[345,780,2550,3720,4560], 'y':[295,2710,3440,4100,4980]}
    env=np.ones(len(t)); noise=np.zeros(N); nas=np.zeros(len(t))
    breath=np.zeros(len(t)); form=np.tile(np.array(data['y'],float),(len(t),1))
    def phone(q,s,e,fade=.022):
        f=ramp(s,s+fade,t)*ramp(e,e-fade,t)
        form[:]+=f[:,None]*(data[q]-form)
        return f
    def hiss(s,e,band,amount):
        sl=slice(max(0,round(SR*s)),min(N,round(SR*e)))
        x=filt(rng.normal(size=ta[sl].size),band,'bandpass')
        shape=ramp(s,s+min(.014,(e-s)*.25),ta[sl])*ramp(e,e-(e-s)*.69,ta[sl])
        noise[sl]+=x/rms(x)*shape*amount
    start=on+np.array([0,0,12,0,-7,14,2,7,-11,28,8,11,12,26,25,-5,3,6,19,15,10,0,0,0,34,15,3,0,5,0,10])*.001
    P=np.full(len(t),float(pitch[0]))
    amp=np.array([.69,.82,.89,.83,.91,1.,1.03,.96,.84,.94,.82,.8,.63,.85,
                  .83,.89,.9,.84,1.01,.99,.90,.95,.86,.79,.86,.81,.83,.82,.79,.73,.77])
    flow=np.interp(t,start+.15,amp)
    for j,s in enumerate(start):
        if syl[j]!='_':
            flow*=1-.14*np.exp(-((t-s+.065)/.095)**2)+.09*np.exp(-((t-s-.132)/.13)**2)
    flow*=1-.26*ramp(12,14,t)*ramp(15,14,t)-.38*ramp(26,29,t)
    vibr=np.zeros(len(t))
    for j,(ph,s,p) in enumerate(zip(syl,start,pitch)):
        stop=start[j+1] if j+1<len(start) else T+dur
        if j:
            dp=p-pitch[j-1]
            glide=.079+.007*abs(dp)
            P+=dp*ramp(s-glide,s+glide*.73,t)
            P+=.125*np.sign(dp)*np.exp(-((t-s-glide*.72)/.078)**2)
        vibr+=ramp(s+.08,s+.55,t)*ramp(stop+.04,stop-.09,t)
        if ph=='_':continue
        if ph=='m':
            nas+=phone('m',s-.058,stop+.06,.078)
            env*=1-.28*nas
            continue
        c=ph[:-1];v=ph[-1]
        phone(v,s-.059,N/SR+.4,.098)
        if c in ('k','t','ts','b'):
            delta=.092 if c!='ts' else .143
            cl=s-delta
            env*=1-(.87 if c=='b' else .997)*ramp(cl-.06,cl,t)*ramp(s+.043,s-.01,t)
            if c=='k':
                hiss(s-.047,s-.023,([1700,4050] if v=='e' else [850,3100]),.28)
                hiss(s-.034,s+.033,[1100,5100],.105)
                hiss(s-.026,s+.044,[3400,8700],.057)
            elif c in ('t','ts'):
                hiss(s-.024,s+.013,[3450,9100],.155)
                if c=='ts':hiss(s-.102,s+.03,[4080,9300],.155)
            else:hiss(s-.013,s+.02,[550,2050],.32)
        if c in ('n','m','w','y'):
            q=phone(c,s-(.075 if c=='y' else .145),s+(.119 if c=='y' else .070),.068)
            if c in ('m','n'): nas+=q
            env*=1-q*(.24 if c in ('n','m') else .18)
        if c=='r':
            phone('r',s-.085,s+.044,.028)
            env*=1-.92*np.exp(-((t-s+.03)/.022)**2)
            hiss(s-.022,s+.009,[1400,3400],.057)
        if c=='h':
            env*=1-.96*ramp(s-.134,s-.084,t)*ramp(s+.022,s-.04,t)
            hiss(s-.112,s+.067,[1900,4800],.116)
        if j in (0,9,14,24):
            env*=1-ramp(s-(.72 if j in (0,14) else .20),s-.094,t)*ramp(s+.133,s-.12,t)
            P-=np.exp(-((t-s+.055)/.084)**2)*(.65 if j!=14 else .88)
            breath+=np.exp(-((t-s)/.095)**2)
    env*=ramp(T-.132,T+.06,t)*ramp(29.31,27.94,t)*ramp(14.39,13.31,t)+ramp(14.65,15.17,t)*ramp(29.31,28.1,t)
    for s in [14.67,29.58]:
        P-=.53*ramp(s-.83,s-.13,t)*ramp(s+.3,s+.09,t)
    for s,e in [(14.55,15.02)]:
        hiss(s,e,[620,1730],.008);hiss(s+.03,e,[2550,6750],.004)
    P+=.054*spread(t,rng,6.2)+.017*spread(t,rng,27)
    phi=2*np.pi*(5.13*t+.086*np.sin(4.7*t)+.03*np.sin(11*t))
    P+=(.033+.154*vibr)*np.sin(phi)
    flow*=1+.057*spread(t,rng,6)+.036*np.sin(phi-.54)+.032*np.sin(t*3.9)
    hz=440*2**((P-69)/12)
    form[:,0]=np.maximum(form[:,0],hz*.93)
    form*=1+spread(t,rng,5)[:,None]*np.float64([.018,.012,.008,.005,.004])
    form[:,0]*=1+.035*np.sin(3*t)
    freq=up(hz)
    phase=2*np.pi*np.cumsum(freq*(1+.008*rng.normal(size=N)+.0017*up(spread(t,rng,74))))/SR
    harmonics=np.arange(1,36)
    f=hz[:,None]*harmonics
    high=np.clip((hz[:,None]-340)/360,0,1)
    mag=1./harmonics**1.52
    # 並列共鳴と声門のスペクトル傾斜
    mag=mag+np.zeros_like(f)
    for i,(bw,wt) in enumerate(zip([107,125,174,220,290],[3.35,1.38,.64,.24,.121])):
        fc=form[:,i:i+1]
        b=bw+.09*hz[:,None]
        mag+=wt/(1+((f-fc)/b)**2)*(600/f)**.28
    mag[:,0]+=.66
    mag[:,1:]*=(1-.7*nas[:,None])
    mag*=np.exp(-f*(1+high*.48)/6600)
    mag*=np.clip((9700-f)/2000,0,1)
    mag/=np.sqrt(np.sum(mag**2,axis=1,keepdims=True)*.5)
    signal_v=np.zeros(N)
    for j,k in enumerate(harmonics):
        # 倍音の位相は声道の共鳴点を通過して遅れる
        lag=np.zeros(len(t))
        for z in range(3):
            lag+=np.arctan((k*hz-form[:,z])/(143+z*35))
        signal_v+=np.sin(k*phase-up(smooth(lag,4)))*up(smooth(mag[:,j],3.2))
    air=rng.normal(size=N)
    wh=0
    for band,vol in [([850,1850],.069),([2300,4400],.065),([5400,9400],.034)]:
        q=filt(air,band,'bandpass')
        wh+=q/rms(q)*vol
    signal_v+=wh*(.42+.39*np.cos(phase-.6))*up((1+breath)*(1-.71*nas))
    signal_v*=up(smooth(env*flow,5))
    signal_v-=filt(signal_v,3500,'highpass')*.18
    return filt(signal_v+noise*.82,115,'highpass')
def room(x,seed,rt,delay,amount):
    rng=np.random.default_rng(seed)
    t=np.arange(int(rt*SR))/SR
    h=filt(rng.normal(size=len(t)),[175,6800],'bandpass')*np.exp(-6.91*t/rt)*ramp(0,.042,t)
    h=h/np.sqrt(h@h)
    rev=signal.fftconvolve(x,h)[:len(x)]
    return x+np.r_[np.zeros(int(delay*SR)),gain(rev,20*np.log10(rms(x)*amount))][:len(x)]
def build():
    v=voice()
    mx=album.Mix(N/SR)
    album.place_pass(mx,T,S,52,3,None)
    a=np.stack([room(x,j,2.8,.022,.35) for j,x in enumerate((mx.L,mx.R))],1)
    a=gain(filt(a.T,6200).T,-23.8)
    u=gain(np.stack([room(v,j+6,2.15,.026,.244) for j in range(2)],1),-19.32)
    t=np.arange(N)/SR
    for j,sg in enumerate([1,-1]):
        delay=.029+.012*j+.0019*np.sin(5.43*t+sg)+.0010*np.sin(9.23*t+3*j)
        u[:,j]+=.137*np.interp(t-delay,t,filt(u[:,j],4800),left=0)
    mix=a+u
    fade=ramp(N/SR,29.43,t)[:,None]
    mix*=fade
    a*=fade
    u*=fade
    g=min(.855/np.max(abs(mix)),1.32)
    return [mix*g,u*g,a*g]
def wav(p,x):
    assert not p.exists()
    wavfile.write(p,SR,np.float32(x))
if __name__=='__main__' and '--listen' in sys.argv:
    wav(OUT/sys.argv[-1],build()[0])

# v08の元カットに含まれる他場面の映り込みを避ける。冒頭のみ竹かごからのフェード込み。
EDL=[('05→06',0,180,728,908,'竹かごから幼い母娘の帰り道へ'),
     ('09',157,371,1210,1313,'少女と赤とんぼ'),
     ('10',340,593,1339,1459,'背中から眺める夕焼け'),
     ('15',562,732,2237,2388,'橋の上の二人')]
DEST=OUT/'納品'
def picture():
    def stream(first,last,length):
        p=sp.Popen(['ffmpeg','-v','error','-xerror','-ss',str(first/24),'-i',FILM,
                    '-map','0:v:0','-frames:v',str(last-first),'-pix_fmt','yuv420p','-f','rawvideo','-'],stdout=sp.PIPE)
        def read():
            b=p.stdout.read(1920*1080*3//2)
            assert len(b)==1920*1080*3//2
            return np.frombuffer(b,'u1')
        a=b=read()
        idx=0
        for j in range(length):
            x=j*(last-first-1)/(length-1)
            while idx<x:
                a,b=b,read()
                idx+=1
            if idx==x:yield b
            else:yield cv.addWeighted(a,idx-x,b,1+x-idx,0).reshape(-1)
        assert p.wait()==0
    import cv2 as cv
    its=[stream(a,b,y-x) for _,x,y,a,b,_ in EDL]
    black=np.full(1920*1080*3//2,128,'u1');black[:1920*1080]=16
    for n in range(F1-F0):
        layer=None
        for j,(_,x,y,_,_,_) in enumerate(EDL):
            if not x<=n<y:continue
            f=next(its[j])
            if layer is None:layer=f
            else:
                k=float(ramp(x,EDL[j-1][2]-1,n))
                layer=cv.addWeighted(layer,1-k,f,k,0).reshape(-1)
        k=float(ramp(0,18,n)*ramp(731,700,n))
        yield layer if k==1 else cv.addWeighted(black,1-k,layer,k,0).reshape(-1)
    for it in its:assert next(it,None) is None
def render():
    assert hashlib.sha256(FILM.read_bytes()).hexdigest()=='be21ca40a20d1e2a8be01f22b0c43fac0f608c7977829dc6c39ebceb394641ec'
    DEST.mkdir(exist_ok=False,parents=True)
    tracks=DEST/'音声素材'
    tracks.mkdir()
    mix,u,a=build()
    assert np.max(abs(mix-u-a))<1e-6
    def write(path,y):
        sp.run(['ffmpeg','-v','error','-n','-f','f32le','-ac','2','-ar',str(SR),'-i','-',
                '-c:a','pcm_s24le',path],input=np.float32(y*10**(-3.1/20)).tobytes(),check=True)
    master=DEST/(NAME+'.wav')
    write(master,mix)
    write(tracks/'歌声.wav',u)
    write(tracks/'和楽器伴奏.wav',a)
    with (DEST/'場面表_歌唱試作_v01.csv').open('x',encoding='utf8') as f:
        cw=csv.writer(f,lineterminator='\n')
        cw.writerow(['v08場面','開始f','終了f除外','v08開始f','v08終了f除外','内容','開始秒','終了秒','前との重なりf'])
        for i,row in enumerate(EDL):
            cw.writerow([*row,round(row[1]/24,6),round(row[2]/24,6),EDL[i-1][2]-row[1] if i else 0])
    with (tracks/'発音_歌唱試作_v01.csv').open('x',encoding='utf8') as f:
        cw=csv.writer(f,lineterminator='\n')
        cw.writerow(['音番号','開始秒_拍基準','音価秒','発音_下線は前音を継続','MIDI音高'])
        for j,(b,d,p) in enumerate(S['notes']):
            cw.writerow([j+1,round(on[j],6),round(sec(b+d)-sec(b),6),syl[j],int(pitch[j])])
    movie=DEST/(NAME+'.mp4')
    cmd=['ffmpeg','-v','error','-n','-f','rawvideo','-s','1920x1080','-r','24','-pix_fmt','yuv420p',
         '-i','pipe:0','-i',master,'-c:v','libx264','-preset','fast','-crf','15','-threads','5','-colorspace','bt709',
         '-color_trc','bt709','-color_primaries','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',movie]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for frame in picture():p.stdin.write(memoryview(frame))
        p.stdin.close()
        assert p.wait()==0
    sp.run(['ffmpeg','-v','error','-xerror','-i',movie,'-f','null','-'],check=True)
    print(movie,hashlib.sha256(movie.read_bytes()).hexdigest())
if __name__=='__main__' and '--listen' not in sys.argv:render()
