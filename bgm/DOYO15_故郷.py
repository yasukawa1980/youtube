"""DOYO15　故郷　あの川は、今も。 1914年『尋常小學唱歌』第6學年用14–15頁より。"""
import sys, csv, json, subprocess as sp, xml.etree.ElementTree as ET, shutil, hashlib
from pathlib import Path
import numpy as np
B=Path(__file__).resolve().parent
R=B/'童謡_故郷_映画版_v01'
W=R/'_work'
REL=Path('BGM/1_Whispers of Japan/童謡単曲/13_故郷/映画版_v01_歌唱版_v01_めろう_日英字幕_20270101')
D=Path('/Volumes/ESD-02')/REL
MAC=Path.home()/'Desktop'/REL
name='故郷_あの川は今も_めろう歌唱版_v01'
A=D/'音声素材'
S=D/'字幕素材'
V=D/'_work'
P=D/'元絵'
F=24
SR=48000
seconds=180
N=seconds*F
scorefile='doyo15_merrow_furusato'
ff=['ffmpeg','-nostdin','-hide_banner','-v','error','-xerror','-n']
def table(p,cols,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        wr=csv.writer(f,lineterminator='\n')
        wr.writerow(cols.split())
        wr.writerows(rows)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''):h.update(b)
    return h.hexdigest()
# 原調ト長調から全音下げたヘ長調。1単位は八分音符。0は休符。
bars=[
([65,65,65],[2,2,2]),([67,69,67],[3,1,2]),([69,69,70],[2,2,2]),([72,0],[4,2]),
([70,72,74],[2,2,2]),([69,70,69],[3,1,2]),([67,67,64],[2,2,2]),([65,0],[4,2]),
([67,65,67,60],[1,1,2,2]),([65,67,69,69],[1,1,2,2]),([70,69,70,74],[1,1,3,1]),([72,70,69,0],[1,1,2,2]),
([72,72,72],[2,2,2]),([65,67,69],[3,1,2]),([70,70,67],[2,2,2]),([65,0],[4,2])]
verse=[12,66,126]
words=[
('兎追いし かの山','Those hills where we chased rabbits,','うさぎおいしかのやま'),
('小鮒釣りし かの川','that stream where we fished for carp,','こぶなつりしかのかわ'),
('夢は今も','even now, in dreams,','ゆうめわいいまも'),
('めぐりて','I wander there again.','めえぐうりいて'),
('忘れがたき 故郷','My home, how could I ever forget you?','わすれがたきふるさと'),
('いかにいます 父母','How are you, Mother and Father?','いかにいますちちはは'),
('つつがなしや 友がき','Are you well, my childhood friends?','つつがなしやともがき'),
('雨に風に','When the rain falls,','ああめにかあぜに'),
('つけても','when the wind blows,','つうけえてえも'),
('思いいずる 故郷','my thoughts turn home.','おもいいずるふるさと'),
('志を はたして','When I have done what I set out to do,','こころざしおはたして'),
('いつの日にか 帰らん','someday I will come home.','いつのひにかかえらん'),
('山は青き','Home, where the hills are green,','やあまわああおき'),
('故郷','my dear home,','ふうるうさあと'),
('水は清き 故郷','where the waters run clear.','みずわきよきふるさと')]
def clock(f):
    t=round(f*1000/F)
    return f'{t//3600000:02}:{t//60000%60:02}:{t//1000%60:02},{t%1000:03}'
def score():
    W.mkdir(exist_ok=True)
    e=ET.SubElement
    root=ET.Element('score-partwise',version='3.1')
    e(e(e(root,'part-list'),'score-part',id='P1'),'part-name').text='Voice'
    part=e(root,'part',id='P1')
    sub=[]; notes=[]
    for k in range(60):
        m=e(part,'measure',number=str(k+1))
        if k==0:
            a=e(m,'attributes')
            e(a,'divisions').text='480'
            e(e(a,'key'),'fifths').text='-1'
            t=e(a,'time'); e(t,'beats').text='3'; e(t,'beat-type').text='4'
            c=e(a,'clef');e(c,'sign').text='G';e(c,'line').text='2'
            dr=e(m,'direction',placement='above'); met=e(e(dr,'direction-type'),'metronome')
            e(met,'beat-unit').text='quarter'; e(met,'per-minute').text='60'
            e(dr,'sound',tempo='60')
        v=next((i for i,start in enumerate(verse) if start<=k*3<start+48),None)
        ps,ds=[0],[6]
        if v is not None:
            b=k-verse[v]//3;ps,ds=bars[b]
            if b==0: vocals=iter(''.join(w[2] for w in words[v*5:v*5+5]))
            if b in [0,4,8,10,12]:
                j=[0,4,8,10,12].index(b);ja,en,_=words[5*v+j]
                sub.append([v+1,j+1,k*3*F-5,(k*3+[11,11,6,5,11][j])*F+3,ja,en])
        offset=0
        for p,d in zip(ps,ds):
            n=e(m,'note')
            if not p:e(n,'rest')
            else:
                kana=next(vocals)
                notes.append([v+1,b+1,k*3+offset/2,d/2,p,kana])
                pt=e(n,'pitch'); e(pt,'step').text={0:'C',2:'D',4:'E',5:'F',7:'G',9:'A',10:'B'}[p%12]
                if p%12==10:e(pt,'alter').text='-1'
                e(pt,'octave').text=str(p//12-1)
            e(n,'duration').text=str(d*240);e(n,'type').text={1:'eighth',2:'quarter',3:'quarter',4:'half',6:'half'}[d]
            if d in (3,6):e(n,'dot')
            if p:e(e(n,'lyric',number='1'),'text').text=kana
            offset+=d
        assert offset==6
        if v is not None and b==15:assert not list(vocals)
    for a,b in zip(sub,sub[1:]):a[3]=min(a[3],b[2])
    ET.indent(root)
    (W/(scorefile+'.musicxml')).write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n'+ET.tostring(root,encoding='utf-8'))
    table(R/'歌唱時刻.csv','番 原譜小節 開始秒 音価秒 MIDI 発音',notes)
    table(R/'字幕時刻.csv','番 句 開始F 終了F除外 日本語 英語',sub)
    for lg,idx in [('ja',[4]),('en',[5]),('ja-en',[4,5])]:
        (R/('歌詞字幕.'+lg+'.srt')).write_text(''.join(f'{i+1}\n{clock(r[2])} --> {clock(r[3])}\n'+'\n'.join(r[z] for z in idx)+'\n\n' for i,r in enumerate(sub)))
    print(len(notes),len(sub))
if __name__=='__main__' and sys.argv[1]=='score':score()

master=D/(name+'_本編用.wav')
main=D/(name+'_日英字幕.mp4')
clean=S/(name+'_歌詞字幕なし.mp4')
pre=D/(name+'_スマホ試写.mp4')
def put(source,target):
    if not target.exists():
        target.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source,target)
    assert sha(source)==sha(target),(source,target)
def setup():
    assert Path('/Volumes/ESD-02').is_mount()
    for p in [P,S,V,A]:p.mkdir(parents=True,exist_ok=True)
    for ext,src in [('musicxml',W),('wav',Path.home()/'Downloads')]:
        f=scorefile+'.'+ext
        if not (A/f).exists():put(src/f,A/f)
    for p in R.glob('*.srt'):put(p,S/p.name)
def mix():
    import soundfile as sf
    from scipy import signal,ndimage
    from functools import lru_cache
    sys.path.insert(0,str(B/'童謡_どこかで春が_映画版_v01'))
    import 和楽器 as jp
    setup()
    raw,sr=sf.read(A/(scorefile+'.wav'),dtype='float32')
    assert sr==SR and raw.shape==(SR*seconds,)
    def db(x):return 10**(x/20.)
    def level(x):
        import re
        result=sp.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ac','2','-ar','48000','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=x.astype('<f4').tobytes(),stderr=sp.PIPE,check=True).stderr.decode()
        return [float(re.findall(k,result)[-1]) for k in [r'I:\s*([-0-9.]+) LUFS',r'Peak:\s*([-0-9.]+) dBFS']]
    def soften(x,rt,wet):
        rng=np.random.default_rng(2715)
        t=np.arange(round(rt*SR))/SR
        for i in range(2):
            ir=rng.standard_normal(len(t))*np.exp(-6.91*t/rt)*np.clip((t-.022)/.054,0,1)
            ir=signal.sosfilt(signal.butter(2,[220,5300],'bandpass',fs=SR,output='sos'),ir)
            ir*=wet/np.linalg.norm(ir)
            ir[int((.024+.005*i)*SR)]+=.066
            ir[int((.047-.004*i)*SR)]+=.043
            x[:,i]+=signal.fftconvolve(x[:,i],ir.astype('f'))[:len(x)]
        return x
    x=signal.sosfilt(signal.butter(2,95,fs=SR,btype='highpass',output='sos'),raw)
    rms=np.sqrt(np.maximum(ndimage.uniform_filter1d(x*x,7200),1e-9))
    x*=db(-.38*np.maximum(0,20*np.log10(rms)+19))
    for t in verse:
        sel=slice((t-1)*SR,(t+48)*SR)
        x[sel]*=db(np.interp(np.arange(49*SR)/SR-1,[-1,1,8,10.9,12,16,22.9,24,29,32,34.9,36,40,43,45,47],[0,-.4,.25,-1.8,0,.2,-1.5,-.75,-.45,.5,-1.6,0,.6,.2,-.3,-2.4]))
    v=soften(np.repeat(x.astype('f')[:,None],2,axis=1),1.93,.155)
    v*=db(-18-level(v)[0]);del x,rms
    a=np.zeros_like(v)
    rng=np.random.default_rng(1501)
    @lru_cache(None)
    def sample(kind,p,d):
        if kind=='箏': y=jp.koto(p,d,bright=.42 if p<60 else .57,damp=.997)
        if kind=='笙': y=jp.sho(p,d)
        if kind=='尺': y=jp.shakuhachi(p,d,air=.41)
        amp=np.sqrt(np.mean(y[:round(SR*(.25 if kind=='箏' else d))]**2))
        return y*min(.085/amp,.78/np.max(np.abs(y)))
    log=[]
    def play(t,p,g,d=2.82,pan=-.24,kind='箏'):
        y=sample(kind,p,d)
        i=round(t*SR);y=y[:len(a)-i]
        a[i:i+len(y)]+=y[:,None]*(g*np.sqrt([1-pan,1+pan])).astype('f')
        log.append([kind,round(t,5),p,g,d,pan])
    # 低い箏を左、高い箏を右。各番で音数と間の長さを変える。
    harm=[(41,48,57,60),(40,48,55,62),(38,45,53,60),(45,52,57,60),
          (46,53,58,65),(45,53,60,65),(43,50,58,64),(41,48,57,60),
          (38,45,53,60),(45,52,57,60),(46,53,60,65),(45,53,60,65),
          (38,45,53,60),(41,48,55,57),(36,43,52,58),(41,48,57,60)]
    for vi,t in enumerate(verse):
        for j,(low,fifth,third,high) in enumerate(harm):
            z=t+3*j
            g=[.78,.93,1][vi]*(.8 if 8<=j<12 else 1.)
            play(z+.014,low,.83*g,3.65,-.14)
            play(z+1+rng.uniform(-.02,.02),fifth,.49*g)
            if j not in (3,7,11,15):
                play(z+2.018,third,.43*g,pan=.19)
                if vi==1 or vi==2 and j>6:play(z+1.515,high,.38*g,pan=.37)
                if j in [0,4,12] and vi:play(z+.53,third,.34*g,pan=.26)
            elif j!=15:
                play(z+1.56,high,.45*g,pan=.24)
                play(z+2.5,third,.37*g,pan=.26)
            if vi or j>=4:
                play(z-.08,(fifth+12,third+12),.162*g,3.68,.06,'笙')
        for off,p in [(10,60),(22,65),(34,69)]:
            if vi==0 and off==10:continue
            play(t+off+.13,p,.24,1.76,.23,'尺')
    for start,seq in [(0,[(.32,41),(.41,48),(.56,60),(1.53,65),(2.56,69),(3,72),(4.5,67),(5.12,65),(6,46),(6.16,53),(7,62),(8.5,60),(9,48),(9.16,55),(10,64),(11.54,60)]),
        (60,[(0,46),(.1,53),(.22,65),(1,69),(1.5,70),(2,72),(3,48),(3.5,55),(4,67),(5,64)]),
        (114,[(0,38),(.14,45),(.25,57),(1,65),(2,69),(3,46),(3.12,53),(4,62),(5,65),(6,43),(6.5,50),(7.5,58),(8,62),(9,36),(9.1,48),(9.22,55),(10,64),(10.55,67),(11,72)]),
        (174,[(0,41),(.11,48),(.24,57),(.42,60),(.66,65),(1.57,72),(2.6,65)])]:
        for off,p in seq:play(start+off,p,1.06 if p<55 else .88,3.25,-.2 if p<60 else .23)
    for t,p,d in [(2.97,60,1.74),(4.5,57,1.35),(6,58,2.8),(9,55,2.5),(60,65,2.88),(63,64,2.45),
                  (114,57,2.1),(116,60,1.1),(117,62,2.63),(120,58,1.45),(121.5,57,1.42),(123,55,2.6),(173.64,53,3.84)]:
        play(t,p,.63,d,.18,'尺')
    for t,ch in [(0,(60,65,69)),(6,(58,65)),(9,(60,67)),(60,(58,65)),(63,(60,67)),(114,(57,65)),(117,(58,65)),(120,(58,62)),(123,(55,64)),(174,(60,65,69))]:
        play(t,ch,.19,5.4 if t in [0,174] else 3.3,0,'笙')
    a=soften(a,2.4,.245)
    a*=db(-23.5-level(a)[0])
    for t in verse:
        sel=slice((t-1)*SR,(t+48)*SR)
        a[sel]*=db(np.interp(np.arange(49*SR)/SR-1,[-1,0,46,48],[0,-.75,-.75,0]))[:,None]
    a[-SR*3:]*=np.linspace(1,0,SR*3)[:,None]**1.35
    peaks=np.max(abs(a+v).reshape(-1,48,2),axis=(1,2))
    limit=ndimage.gaussian_filter1d(np.minimum(1,.70/np.maximum(.01,ndimage.maximum_filter1d(peaks,95))),13)
    gain=np.interp(np.arange(len(a))/48,np.arange(len(limit)),limit).astype('f')[:,None]
    a*=gain;v*=gain
    l,p=level(a+v)
    gain=db(min(-16.5-l,-2.2-p))
    for track in (a,v):track[:]=np.round(track*gain*8388608)/8388608
    for f,y in [(A/'歌唱.wav',v),(A/'和楽器.wav',a),(master,v+a)]:
        assert not f.exists()
        sf.write(f,y,SR,subtype='PCM_24')
        print(f.name,level(y),flush=True)
    table(R/'伴奏.csv','楽器 開始秒 MIDI 強さ 長さ秒 定位',sorted(log,key=lambda x:x[1]))
if __name__=='__main__' and sys.argv[1]=='mix':mix()

# 頭の秒、元絵、入口の重なり(フレーム)、開始倍率、終了倍率、注視点x,y、演出。
shots=[
(0,1,0,1.01,1.077,.66,.52,'雨上がりの町。0–0.8秒明転、0.75–6.1秒題字'),
(6.5,2,0,1.04,1.126,.73,.42,'仕事帰り、郵便受けに封書'),
(9.5,3,0,1.02,1.088,.68,.24,'机の灯り。歌い出しは12秒'),
(14,4,0,1.04,1.32,.48,.46,'封筒から出てきた写真。顔に寄る'),
(19,5,27,1.13,1.012,.7,.45,'写真から記憶へ。山の子供たち'),
(24,8,0,1.01,1.135,.63,.34,'小鮒。二人の釣り竿'),
(30,25,12,1.125,1.02,.6,.48,'水の中を覗く'),
(36,6,26,1.13,1.005,.58,.48,'村全体へと引く'),
(42,9,14,1.015,1.124,.48,.39,'笹の露'),
(48,7,0,1.012,1.105,.59,.24,'小さな舟を見せる'),
(56.5,10,0,1.23,1.14,.5,.99,'舟を水辺へ'),
(60,11,0,1.14,1.01,.64,.53,'箏で二艘が並ぶ'),
(66,24,26,1.006,1.137,.5,.47,'父母。故郷の縁側'),
(76.5,26,18,1.04,1.135,.48,.27,'幼なじみの表情'),
(82.5,13,0,1.125,1.033,.68,.37,'川沿いをかける'),
(87,12,0,1.012,1.088,.51,.42,'笑い声の記憶'),
(93,27,12,1.04,1.16,.6,.53,'競争を舟の側から。22の笹舟二艘を合成'),
(98,14,20,1.125,1.012,.70,.44,'並んで座った日'),
(106,4,32,1.62,1.025,.50,.37,'写真の縁が再び見える'),
(113.5,15,12,1.015,1.118,.41,.42,'間奏。窓の外へ目線を移す'),
(119.5,23,0,1.29,1.236,.55,.54,'高架線の灯り'),
(126,17,16,1.086,1.012,.64,.36,'3番。決心'),
(132,18,0,1.01,1.135,.59,.57,'まっさらな便箋'),
(138,20,0,1.12,1.01,.6,.67,'ペン先が触れる'),
(143,19,0,1.13,1.005,.68,.5,'返事を書き始める'),
(150,21,30,1.012,1.109,.56,.35,'山の稜線'),
(160.5,6,28,1.45,1.72,.49,.7,'澄んだ水面へ'),
(166.5,27,24,1.005,1.005,.5,.5,'笹舟22と水面27の合成。173–179秒クレジット、178–180秒暗転')]
thumb=Path('サムネ確認用/童謡単曲/doyo15_サムネ.jpg')
def assets():
    setup()
    if (W/'inputs.json').exists():
        for i,f in enumerate(json.loads((W/'inputs.json').read_text()),1):
            if not (P/f'{i:02}.png').exists():put(Path(f),P/f'{i:02}.png')
    rows=[]
    for j,(t,k,d,a,b,x,y,note) in enumerate(shots):
        start=round(t*F)
        end=round(shots[j+1][0]*F) if j+1<len(shots) else N
        assert (P/f'{k:02}.png').exists()
        rows.append([f'S{j+1:02}',start,end,t,end/F,f'元絵/{k:02}.png',d,a,b,x,y,note])
    table(R/'場面表.csv','ID 開始F 終了F除外 開始秒 終了秒除外 元絵 入口重なりF 初倍率 終倍率 注視X 注視Y 内容',rows)
    print('shots',len(rows))
if __name__=='__main__' and sys.argv[1]=='assets':assets()

from functools import lru_cache
import cv2, math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
cv2.setNumThreads(4)
width,height=1920,1080
@lru_cache(5)
def img(k):
    z=cv2.imread(str(P/f'{k:02}.png'))
    return cv2.resize(z,(1672,941),interpolation=cv2.INTER_LANCZOS4) if z.shape[:2]!=(941,1672) else z
def ease(u):
    u=max(0,min(1,u));return u*u*(3-2*u)
@lru_cache(60)
def layer(kind,jp='',en=''):
    h=300 if kind=='lyrics' else height
    im=Image.new('RGBA',(width,h))
    shade=Image.new('RGBA',im.size)
    y,x=np.mgrid[:h,:width].astype('f')
    if kind=='lyrics':
        g=np.clip(y/229,0,1)
        alpha=158*g*g*(3-2*g)
    elif kind=='credit':alpha=177*np.clip((x-475)/670,0,1)
    else:alpha=(162 if kind=='thumb' else 108)*np.clip((1120-x)/850,0,1)
    shade.paste((10,14,21),mask=Image.fromarray(alpha.astype('uint8')))
    d=ImageDraw.Draw(im)
    def text(s,xc,y,size,spacing=0,latin=False,heavy=False,ink='#fff9ec',stroke=0):
        f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc' if latin else '/System/Library/Fonts/ヒラギノ明朝 ProN.ttc',size,index=2 if heavy else 0)
        w=f.getlength(s)+(len(s)-1)*spacing
        assert xc-w/2>0 and xc+w/2<width
        if not spacing:
            d.text((xc,y),s,font=f,anchor='mm',fill=ink,stroke_width=stroke,stroke_fill='#251f1c')
        else:
            z=xc-w/2
            for c in s:
                d.text((z,y),c,font=f,anchor='lm',fill=ink)
                z+=f.getlength(c)+spacing
    if kind=='lyrics':
        text(jp,960,110,60,heavy=True,stroke=1)
        text(en,960,195,47,latin=True,stroke=1)
    elif kind=='credit':
        text('故郷',1430,331,91,18)
        text('作詞　高野 辰之　　作曲　岡野 貞一',1430,469,36,2)
        text('歌　めろう（NEUTRINO）',1430,539,36,2)
        d.line((1345,636,1515,636),fill='#e5c589',width=2)
        text('WHISPERS OF JAPAN',1430,720,33,6,True,ink='#fde9ba')
    else:
        th=kind=='thumb'
        c=371 if th else 472
        text('故郷',c,323 if th else 385,219 if th else 161,26,heavy=th)
        text('あの川は、今も。',c,545 if th else 565,67 if th else 54,4,heavy=th,ink='#ffebbd')
        if not th:
            text('F U R U S A T O',c,691,33,3,True)
    m=im.getchannel('A').filter(ImageFilter.GaussianBlur(5))
    sh=Image.new('RGBA',im.size,(10,8,5,0));sh.putalpha(m)
    out=Image.alpha_composite(Image.alpha_composite(shade,sh),im)
    return cv2.cvtColor(np.asarray(out),cv2.COLOR_RGBA2BGRA)
def apply(frame,top,f=1):
    if f<=0:return
    part=frame[-len(top):]
    alpha=cv2.cvtColor(top[:,:,3],cv2.COLOR_GRAY2BGR)
    if f<1:alpha=cv2.convertScaleAbs(alpha,alpha=f)
    part[:]=cv2.add(cv2.multiply(part,cv2.bitwise_not(alpha),scale=1/255),cv2.multiply(top[:,:,:3],alpha,scale=1/255))
def thumbnail():
    # 左側に題字、舟と二人の目線を右に寄せる。元絵はそのまま残す。
    frame=cv2.resize(img(7),(1920,1080),interpolation=cv2.INTER_LANCZOS4)
    apply(frame,layer('thumb'))
    cv2.imwrite(str(W/'thumb.png'),frame)
    jpg=cv2.resize(frame,(1280,720),interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(W/'thumb.jpg'),jpg,[cv2.IMWRITE_JPEG_QUALITY,93])
def boatplate(t,race=False):
    # 笹舟と水面を別レイヤーで合成。移動量に対して水面の反射・接水線も追従。
    out=img(27).copy()
    xx,yy=np.meshgrid(np.arange(418,dtype='f'),np.arange(181,dtype='f'))
    w1=np.sin(xx*.143+yy*.42-4.2*t)
    w2=np.sin(xx*.078-yy*.55+3.3*t)
    w3=np.sin(xx*.029+yy*.86-2.6*t)
    illum=(np.maximum(0,(w1+w2+w3)/3)**8*180 - (w2+w3)*4)
    illum*=np.clip((yy-3)/24,0,1)*(.15+.85*np.exp(-((xx-287)/54)**2))
    out[217:]=cv2.add(out[217:],cv2.cvtColor(cv2.resize(illum,(1672,724)),cv2.COLOR_GRAY2BGR),dtype=cv2.CV_8U)
    a=np.zeros((300,500),np.uint8)
    coords=[[354,443],[382,455],[415,465],[455,472],[504,475],[546,476],[552,416],[535,417],[557,394],[575,419],[562,416],[567,476],[646,471],[696,464],[722,457],[684,506],[651,538],[632,546],[594,549],[453,550],[423,545],[398,517],[374,483]]
    cv2.fillPoly(a,[np.int32(coords)-[287,370]],255,lineType=cv2.LINE_AA)
    cv2.ellipse(a,(248,187),(162,11),0,0,360,234,-1)
    cv2.ellipse(a,(246,220),(156,39),0,0,360,184,-1)
    cv2.ellipse(a,(246,264),(44,18),0,0,360,122,-1)
    a[176:]=cv2.GaussianBlur(a[176:],(51,19),8)
    a[:176]=cv2.GaussianBlur(a[:176],(5,5),.72)
    tex=cv2.cvtColor(img(22)[370:670,287:787],cv2.COLOR_BGR2BGRA)
    tex[:,:,3]=a
    reflect=tex[180:]
    ry,rx=np.indices(reflect.shape[:2],dtype='f')
    fade=np.minimum(1,ry/22)
    reflect[:]=cv2.remap(reflect,rx+fade*5*np.sin(.25*ry-3*t),ry+fade*2*np.sin(.41*ry+.04*rx-4*t),cv2.INTER_LINEAR)
    if race:
        for q,(px,py,rate,scale) in enumerate([(350,420,103,.56),(585,565,134,.91)]):
            mat=cv2.getRotationMatrix2D((250,178),2.4*math.sin(3.3*t+q),scale)
            left=px+rate*t-250
            top=py+6*t+math.sin(3*t+q)*4-178
            mat[:,2]+=[left-round(left),top-round(top)]
            piece=cv2.warpAffine(tex,mat,(500,300),flags=cv2.INTER_CUBIC)
            i,j=round(left),round(top)
            apply(out[j:j+300,i:i+500],piece)
        return out
    pos=445+29*t+3*math.sin(t*1.04)
    y=505+3.6*t+2.7*math.sin(t*2.8)+1.3*math.sin(t*4.1)
    M=cv2.getRotationMatrix2D((250,178),1.3*math.sin(2.6*t)+.5*math.sin(4*t),.884+.008*t)
    M[:,2]+=[pos-round(pos),y-round(y)]
    boat=cv2.warpAffine(tex,M,(500,300),flags=cv2.INTER_CUBIC)
    i,j=round(pos)-250,round(y)-178
    apply(out[j:j+300,i:i+500],boat)
    return out

@lru_cache(1)
def carriages():
    # 線路・架線柱・信号は固定。電車の後方は同じ形式の車両を連ねる。
    orig=img(23)
    train=orig[315:436,:1298].copy()
    train[:,1100:1119]=orig[315:436,1013:1032]
    train[:,112:132]=orig[315:436,190:210]
    train[:,64:89]=orig[315:436,202:227]
    train[:,260:282]=orig[315:436,176:198]
    more=train[:,480:891]
    pack=np.concatenate([more]*7+[train[:,480:]],axis=1)
    ramp=np.ones(pack.shape[:2],np.uint8)*255
    ramp[:6]=0;ramp[-3:]=0
    ramp[:13,-34:]=0;ramp[:66,-10:]=0
    ramp=cv2.GaussianBlur(ramp,(5,5),1)
    rails=cv2.cvtColor(pack,cv2.COLOR_BGR2BGRA);rails[:,:,3]=ramp
    return rails
def trainplate(t):
    out=img(23).copy()
    offset=1298+258*t
    out[275:326,570:675]=img(23)[275:326,713:818]
    src=carriages()
    strip=cv2.warpAffine(src,np.float32([[1,0,offset-src.shape[1]],[0,1,0]]),(1672,121))
    for l,r in [(63,88),(113,131),(1101,1118),(1621,1641)]:strip[:,l:r,3]=0
    strip[97:103,:,3]=0
    apply(out[315:436],strip)
    # 架線との接点を保ったままパンタグラフを移動
    for origin in [570,570-822,570-1644]:
        loc=round(origin+258*t)
        if loc<0 or loc+105>1672:continue
        top=img(23)[275:326,570:675]
        mask=cv2.cvtColor(top,cv2.COLOR_BGR2GRAY)<46
        dst=out[275:326,loc:loc+105]
        dst[mask]=np.minimum(dst[mask],top[mask])
    return out
@lru_cache(8)
def glints(k):
    g=cv2.cvtColor(img(k),cv2.COLOR_BGR2GRAY)
    dots=g>228
    dots[:{6:560,8:671,10:570,11:465,13:685,14:620,25:0,9:596}[k]]=False
    y,x=np.where(dots)
    rng=np.random.default_rng(k)
    select=rng.choice(len(x),min(len(x),140),replace=False)
    return [(int(x[i]),int(y[i]),rng.uniform(0,6.28),rng.uniform(2.1,6.2),rng.uniform(1,4)) for i in select]
def shot(j,f):
    t,k,d,a,b,x,y,_=shots[j]
    dur=(shots[j+1][0] if j+1<len(shots) else seconds)-t
    now=f/F-t
    u=min(1,max(0,now/dur))
    z=a+(b-a)*(.53*u+.47*ease(u))
    source=img(k)
    if k==27:source=boatplate(now,t==93)
    if k==23:source=trainplate(now)
    if k in [6,8,9,10,11,13,14,25]:
        source=source.copy()
        for px,py,ph,v,r in glints(k):
            bright=(.5+.5*math.cos(now*v+ph))**6
            if bright<.06:continue
            a1,b1=max(0,px-9),max(0,py-7)
            tile=source[b1:py+8,a1:px+10]
            yy,xx=np.ogrid[b1:b1+len(tile),a1:a1+tile.shape[1]]
            glow=(bright*82*np.exp(-((xx-px)**2*.49+(yy-py)**2)/r**2)).astype('uint8')
            cv2.add(tile,cv2.cvtColor(glow,cv2.COLOR_GRAY2BGR),dst=tile)
    sc=max(width/source.shape[1],height/source.shape[0])*z
    m=np.array([[sc,0,(width-source.shape[1]*sc)*x],[0,sc,(height-source.shape[0]*sc)*y]],np.float64)
    return cv2.warpAffine(source,m,(width,height),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
@lru_cache(1)
def subs():
    with (R/'字幕時刻.csv').open(encoding='utf-8-sig') as f:
        return [(int(a),int(b),ja,en) for v,n,a,b,ja,en in list(csv.reader(f))[1:]]
def frame(f):
    j=max(i for i,s in enumerate(shots) if f>=round(s[0]*F))
    start,_,overlap,*_=shots[j]
    out=shot(j,f)
    n=f-round(start*F)
    if n<overlap:
        a=ease((n+1)/(overlap+1))
        out=cv2.addWeighted(shot(j-1,f),1-a,out,a,0)
    if 18<=f<147:apply(out,layer('title'),min(ease((f-18)/19),ease((147-f)/17)))
    if 4152<=f<4296:apply(out,layer('credit'),min(ease((f-4152)/20),ease((4296-f)/19)))
    if f<20 or f>N-49:out=cv2.convertScaleAbs(out,alpha=min(ease(f/19),ease((N-1-f)/48)))
    return out
def caption(out,f):
    for start,end,ja,en in subs():
        if start<=f<end:
            apply(out,layer('lyrics',ja,en),min(ease((f-start+1)/5),ease((end-f)/6)))
            break
    return out
def proof():
    thumbnail()
    frames=[3,7,12.8,17,21,26,34,38,45,51,58,62,71,79,84,89,95,102,110,117,122,129,136,140,147,154,158,164,168,171,175,178]
    board=[cv2.resize(caption(frame(round(t*F)),round(t*F)),(416,234),interpolation=cv2.INTER_AREA) for t in frames]
    cv2.imwrite(str(W/'proof.jpg'),np.vstack([np.hstack(board[i:i+4]) for i in range(0,len(board),4)]))
if __name__=='__main__' and sys.argv[1]=='proof':proof()


def render():
    assets()
    thumbnail()
    put(W/'thumb.jpg',B.parent/thumb)
    put(W/'thumb.jpg',D/(name+'_サムネ.jpg'))
    put(W/'thumb.png',D/(name+'_サムネ原寸.png'))
    sound=V/'音声.m4a'
    if not sound.exists():sp.run(ff+['-i',master,'-c:a','aac','-b:a','320k',sound],check=True)
    def pipe(path):
        return sp.Popen(ff+['-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-framerate','24','-i','-','-i',sound,'-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-threads','4','-preset','veryfast','-crf','15','-g','48','-c:a','copy','-movflags','+faststart',path],stdin=sp.PIPE)
    procs=[(path,pipe(path)) for path in (clean,main) if not path.exists()]
    if procs:
        for f in range(N):
            out=frame(f)
            for path,proc in procs:
                if path==main:caption(out,f)
                proc.stdin.write(memoryview(out).cast('B'))
            if not f%240:print('encoded',f,flush=True)
        for _,p in procs:p.stdin.close()
        assert all(p.wait()==0 for _,p in procs)
    if not pre.exists():sp.run(ff+['-i',main,'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast','-threads','5','-crf','21','-c:a','copy','-movflags','+faststart',pre],check=True)
if __name__=='__main__' and sys.argv[1]=='render':render()


def verify():
    import soundfile as sf
    import re
    from scipy.signal import correlate
    report={}
    def pcm(p):return sf.read(p,dtype='int32')[0]>>8
    y=pcm(master)
    assert y.shape==(SR*seconds,2) and np.array_equal(y,pcm(A/'和楽器.wav')+pcm(A/'歌唱.wav'))
    report['分離音声和一致_各ch']=len(y)
    raw=sf.read(A/(scorefile+'.wav'))[0]
    vol=raw.reshape(-1,480).std(axis=1)
    report['歌い出し秒_10ms窓標準偏差70超']=[float((s-1)+np.where(vol[(s-1)*100:]*32768>70)[0][0]/100) for s in verse]
    probe=['ffprobe','-v','error','-of','json']
    starts=[round(t*F) for t,*_ in shots]
    look=set([0,N-1,18,81,146,4152,4230,4295])
    for i,(s,e) in enumerate(zip(starts,starts[1:]+[N])):
        look.update([s,(s+e)//2,s+shots[i][2],e-1])
        if shots[i][2]:look.add(s+shots[i][2]//2)
    for u,v,ja,en in subs():look.update([u-1,u,u+6,(u+v)//2,v-6,v-1,v])
    expected={}
    for n in sorted(look):
        z=frame(n)
        expected[n]=[cv2.resize(a,(320,180),interpolation=cv2.INTER_AREA) for a in [z.copy(),caption(z,n)]]
    hashes=[]
    for path in [main,clean,pre]:
        data=json.loads(sp.check_output(probe+['-show_streams',path]))
        vid,aud=data['streams']
        assert (int(vid['nb_frames']),float(vid['duration']),vid['avg_frame_rate'])==(N,seconds,'24/1')
        assert float(aud['duration'])==seconds and float(aud['start_time'])==float(vid['start_time'])==0
        digest=sp.check_output(ff+['-i',path,'-map','0:a:0','-c:a','copy','-f','hash','-']).decode().strip()
        hashes.append(digest)
        r=sp.Popen(ff+['-i',path,'-map','0:v:0','-vf','scale=320:180:flags=area:in_color_matrix=bt709','-pix_fmt','bgr24','-f','rawvideo','-','-map','0:a:0','-f','null','-'],stdout=sp.PIPE)
        imgs=[];errors=[];n=0
        while True:
            chunk=r.stdout.read(320*180*3)
            if not chunk:break
            arr=np.frombuffer(chunk,'uint8').reshape(180,320,3)
            if n in expected:
                ref=expected[n][int(path!=clean)]
                errors.append((float(cv2.absdiff(ref,arr).mean()),n))
            if path==main and n in look:imgs.append(arr)
            n+=1
        assert r.wait()==0 and n==N
        if imgs:
            while len(imgs)%5:imgs.append(np.zeros_like(imgs[0]))
            for i in range(0,len(imgs),35):
                cv2.imwrite(str(W/f'検品{i//35}.jpg'),np.vstack([np.hstack(imgs[j:j+5]) for j in range(i,min(i+35,len(imgs)),5)]))
        report[path.name]=dict(frames=n,fps=vid['avg_frame_rate'],size=[vid['width'],vid['height']],duration=vid['duration'],audioHash=digest,checked=len(errors),maxMAE=max(errors),bytes=path.stat().st_size)
        print(path.name,n,max(errors),flush=True)
        assert max(errors)[0]<8
    assert len(set(hashes))==1
    mix=np.frombuffer(sp.check_output(ff+['-i',main,'-map','0:a','-ac','1','-f','f32le','-']),dtype='<f4')
    offsets=[]
    for s in range(1,178,6):
        m=y[s*SR:(s+2)*SR].mean(axis=1)
        c=correlate(mix[s*SR-4800:(s+2)*SR+4800],m,mode='valid',method='fft')
        offsets.append(int(c.argmax()-4800))
    report['AAC対WAV_6秒毎2秒窓_ずれsample']=offsets
    assert max(map(abs,offsets))<15
    val=sp.run(['ffmpeg','-hide_banner','-nostats','-i',main,'-af','ebur128=peak=true:framelog=verbose','-vn','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
    report['本編LUFS_dBTP']=[float(re.findall(x,val)[-1]) for x in [r'I:\s*([-0-9.]+) LUFS',r'Peak:\s*([-0-9.]+) dBFS']]
    print(report['本編LUFS_dBTP'],offsets,flush=True)
    (R/'検査結果.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()


def sync():
    assert Path('/Volumes/ESD-02').is_mount()
    assert (R/'検査結果.json').is_file() and main.exists() and pre.exists() and clean.exists()
    for p in [*B.glob('DOYO15_*.md'),B/'DOYO15_故郷.py',B/'童謡_どこかで春が_映画版_v01/和楽器.py',*R.glob('*.csv'),R/'画像プロンプト.json',R/'検査結果.json']:
        put(p,D/p.name)
    check={}
    for p in sorted(D.rglob('*')):
        rel=p.relative_to(D)
        if not p.is_file() or any(i.startswith(('_','.')) for i in rel.parts) or p.name=='保存照合.json':continue
        put(p,MAC/rel)
        check[str(rel)]=[p.stat().st_size,sha(p)]
    data=json.dumps({'Mac':str(MAC),'SSD':str(D),'一致_相対パス_バイト数_SHA256':check},ensure_ascii=False,indent=2)+'\n'
    (R/'保存照合.json').write_text(data)
    for d in (D,MAC):put(R/'保存照合.json',d/'保存照合.json')
    print(len(check),sum(n for n,h in check.values()),'bytes + 保存照合.json')
if __name__=='__main__' and sys.argv[1]=='sync':sync()

