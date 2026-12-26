"""第2話「喫茶みずいろ」v01。/usr/bin/python3 build_v01.py [--table | --still 秒… | --notext]
既存の動画は上書きしない。絵7枚（顔あり）が無い間は --still だけ仮の絵で動く。"""
import argparse, json, subprocess as sp, sys, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent; B=R/'build'; W,H,FPS,L=1920,1080,24,331; N=L*FPS
AUDIO='build/全体音声_v01.wav'; cv2.setNumThreads(1)
JP='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'; EN='/System/Library/Fonts/Palatino.ttc'
# 開始秒, 絵, 開始倍率, 終了倍率, 固定点x, y, 内容
C=[(0,'c03_master',1.10,1.16,.5,.3,'令和のマスター'),
(3.4,'c02_mise',1,1.05,.25,.3,'今の喫茶みずいろ'),
(6.4,'c06_sumaho',1.18,1.10,.1,.35,'光るスマホ'),
(9.5,'b01_denwa',1.0,1.06,.2,.4,'鳴る黒電話'),
(13,'b02_toru',1.0,1.05,.5,.35,'受話器を取るマスター'),
(16.9,'a01_yukimise',1.0,1.09,.3,.35,'雪の駅前と喫茶店'),
(24.4,'a05_mado',1.0,1.06,.3,.35,'窓ぎわの澄子'),
(29.9,'b01_denwa',1.25,1.32,.15,.35,'鳴る黒電話の寄り'),
(33.6,'b03_koshu',1.05,1.16,.85,.55,'公衆電話の後ろ姿'),
(37.2,'b02_toru',1.12,1.18,.5,.3,'誰だか分かるマスター'),
(41.7,'a05_mado',1.35,1.42,.2,.25,'何も知らない澄子'),
(44.8,'b04_juwaki',1.05,1,.5,.5,'戻された受話器'),
(48.2,'a09_baiten',1.0,1.05,.5,.4,'窓ごしの駅と売店の灯り'),
(55.2,'a08_tokei',1.05,1,.4,.3,'振り子時計と誰もいないカウンター'),
(62.6,'a02_kanban',1.0,1.06,.4,.25,'看板の灯を半分落とす'),
(69.6,'a03_neru',1.0,1.07,.5,.4,'ネルの雫'),
(76.8,'a05_mado',1.08,1.0,.5,.4,'湯気のむこうの澄子'),
(82.0,'a09_baiten',1.30,1.45,.63,.4,'駅の売店の灯り'),
(88.2,'a08_tokei',1.45,1.4,.05,.05,'時計の寄り'),
(91.6,'a04_yokogao',1.0,1.06,.5,.35,'マスターの横顔'),
(98.8,'a06_mame',1.0,1.07,.5,.4,'豆をひく手'),
(105.7,'a01_yukimise',1.35,1.45,.18,.12,'喫茶みずいろの看板'),
(112.9,'a03_neru',1.38,1.30,.5,.45,'珈琲のしずくの寄り'),
(120.7,'a04_yokogao',1.22,1.28,.5,.25,'知らぬふりのマスター'),
(127.2,'a07_sato',1.0,1.08,.4,.35,'角砂糖をひとつ多く'),
(135.3,'a05_mado',1.2,1.1,.35,.4,'珈琲と澄子'),
(141.9,'b04_juwaki',1.25,1.18,.1,.35,'黒電話'),
(147.6,'a01_yukimise',1.0,1.03,.4,.4,'昭和の店'),
(150.6,'c02_mise',1.03,1.06,.4,.4,'同じ構図で令和の店へ'),
(154.6,'c01_ame',1.0,1.06,.5,.4,'雨の駅前通り'),
(160.2,'c04_counter',1.0,1.05,.5,.4,'カウンターごしの二人'),
(164.0,'c02_mise',1.4,1.5,.17,.13,'看板の寄り'),
(167.7,'c03_master',1.0,1.06,.5,.35,'カウンターのマスター'),
(173.4,'c05_mado',1.0,1.05,.35,.35,'窓ぎわの令和の澄子'),
(177.4,'c01_ame',1.4,1.5,.76,.42,'駅の灯り'),
(183.9,'c04_counter',1.18,1.12,.4,.35,'言わずにおくマスター'),
(188.6,'a06_mame',1.25,1.32,.5,.4,'昭和の記憶・豆をひく'),
(195.1,'c09_glass',1.0,1.05,.5,.35,'雨のガラスに映る顔'),
(199.2,'c07_kire',1.4,1.32,.42,.35,'珈琲の寄り'),
(204.3,'c03_master',1.25,1.3,.5,.25,'知らぬふり'),
(208.8,'a07_sato',1.3,1.22,.45,.35,'昭和の記憶・砂糖'),
(215.8,'c01_ame',1.12,1.0,.2,.4,'濡れた通り'),
(221.0,'c05_mado',1.32,1.42,.22,.2,'澄子の寄り'),
(226.2,'c06_sumaho',1.0,1.07,.2,.4,'スマホの着信'),
(230.0,'b03_koshu',1.0,1.09,.5,.55,'昭和の記憶・公衆電話と汽車'),
(236.4,'c07_kire',1.0,1.06,.2,.4,'切れたスマホ'),
(240.6,'b04_juwaki',1.35,1.28,.85,.5,'昭和の記憶・冷めた珈琲'),
(246.4,'c04_counter',1.05,1.12,.6,.35,'約束を預かったまま'),
(251.0,'c08_isu',1.05,1.0,.5,.4,'カウンターごしの夜'),
(257.6,'c02_mise',1.08,1.0,.3,.3,'今の喫茶みずいろ'),
(261.4,'c09_glass',1.12,1.2,.5,.3,'黙ったままのわたし'),
(266.6,'b02_toru',1.22,1.28,.5,.25,'昭和の記憶・受話器'),
(271.6,'c08_isu',1.25,1.4,.72,.5,'空けておく椅子'),
(279.0,'c05_mado',1.1,1.04,.4,.35,'駅を見る澄子'),
(282.5,'c10_akari',1.0,1.10,.62,.42,'消さずにおく灯り'),
(291.0,'c11_miokuru',1.0,1.06,.5,.4,'帰る澄子を見送る'),
(298.6,'c01_ame',1.18,1.28,.7,.4,'雨の通りの先の駅'),
(305.6,'c10_akari',1.35,1.45,.63,.42,'ひとつ残した灯り'),
(313.1,'d01_yukiasa',1.0,1.05,.35,.4,'雪の朝の店先'),
(316.6,'d02_bin',1.0,1.09,.35,.35,'レモンソーダの空き瓶'),
(320.6,'d04_ashiato',1.06,1.0,.4,.4,'来て戻った足跡'),
(324.5,'d03_te',1.0,1.07,.5,.35,'瓶を手に駅を見るマスター')]
SIGN={'a01_yukimise','a02_kanban','c02_mise','d01_yukiasa','c01_ame','d04_ashiato'}
FX={'a01_yukimise':'snow','b03_koshu':'snow','c01_ame':'rain','c02_mise':'rain','c06_sumaho':'glow'}
shots=[]
for i,(t,k,a,b,x,y,d) in enumerate(C):
    s=dict(id=f'K{i+1:02d}',first=round(t*FPS),stop=round(C[i+1][0]*FPS) if i+1<len(C) else N,img=k,
      source=f"絵/{'店名入り/' if k in SIGN else ''}{k}.png",era='令和' if k[0]=='c' else '昭和',zoom=[a,b],anchor=[x,y],fx=FX.get(k),description=d)
    s.update(start=s['first']/FPS,end=s['stop']/FPS)
    s['dissolve']=0 if i+1==len(C) else 48 if k=='a01_yukimise' and t==147.6 else 14
    shots.append(s)
E=[]
def cap(a,b,t,en,st): E.append(dict(start=round(a,2),end=round(b,2),text=t,en=en,style=st))
cap(.6,16.2,'言えない電話を、\nふたつの時代で歌う。','One phone call he could never speak of, sung in two eras.','title')
cap(17.2,21.6,'昭和48年　みずいろ駅前（架空）','Winter 1973, Mizuiro Station (fictional)','place')
nj=json.loads((R/'narration_times.json').read_text())
NE={'1':['The end of the year, 1973.','By Mizuiro Station stood a little café.','At the window sat Sumiko, alone as always after work.',
 'One snowy night, the café telephone rang.','“Is the light at the kiosk still on?”','He gave no name, but the café owner knew who it was.',
 '“Please don\'t tell her.”','And with that, the line went dead.'],
 '2':['That was the Showa version.','A secret kept in a low, quiet voice.','Now the same words, in the sound of a Reiwa night.'],
 '3':['On New Year\'s morning, outside the café,\none empty lemon soda bottle.','Had that young man come home after all?','Next: “Lemon Soda on the Last Train”']}
for n,off in (('1',16.9),('2',142.2),('3',313.3)):
    row=nj[n]; assert len(row)==len(NE[n])
    for j,((a,b,t),en) in enumerate(zip(row,NE[n])):
        cap(off+a-.1,off+(min(row[j+1][0]-.12,b+.6) if j+1<len(row) else b+(.4 if n!='3' else 2)),t,en,'tell')
cap(48.6,55.4,'喫茶みずいろ\n昭和版','Café Mizuiro (Showa Version)','title')
cap(154.9,161.2,'喫茶みずいろ\n令和版','Café Mizuiro (Reiwa Version)','title')
LY=[('看板の灯を 半分おとし','I dim the signboard to half its light',(62.75,69.6),(164.2,167.7)),
('ネルの雫を かぞえてる','and count the drops through the cloth.',(69.85,76.7),(167.75,172.4)),
('窓ぎわの席 湯気のむこうで','In the window seat, beyond the steam,',(77.05,82.05),(173.5,177.45)),
('あの娘は今日も 駅を見る','she watches the station again today.',(82.15,88.2),(177.5,182.6)),
('聞かれぬかぎり 言わずにおこう','Unless she asks, I will not say.',(91.7,97.6),(184.0,188.65)),
('聞かれたときは 豆をひく','And if she asks, I\'ll grind the beans.',(98.95,104.6),(188.7,194.3)),
('喫茶みずいろ 苦いのは','Café Mizuiro: let the only bitter thing',(105.8,112.8),(195.2,199.2)),
('珈琲だけに しておきな','be the coffee in your cup.',(113.1,119.0),(199.25,204.35)),
('知っているのに 知らぬふり','I know, and I pretend I don\'t.',(120.95,127.0),(204.4,208.85)),
('砂糖をひとつ 多めにそえる','I set one extra sugar by your cup.',(127.2,135.2),(208.9,216.0)),
('電話が鳴った 雪の夜ふけに','The telephone rang, late one snowy night.',None,(226.3,230.0)),
('受話器のむこう 汽車の音','Behind the voice, the sound of a train.',None,(230.05,235.2)),
('名前も告げず 切れたあとには','No name was given, and when it went dead,',None,(236.5,240.7)),
('冷めた一杯 残るだけ','one cold cup was all that remained.',None,(240.75,245.0)),
('約束ひとつ 預かったまま','Still holding a promise that isn\'t mine,',None,(246.6,251.05)),
('カウンターごし 年を越す','I see the old year out across the counter.',None,(251.1,256.4)),
('喫茶みずいろ 苦いのは','Café Mizuiro: the bitter one here',None,(257.7,261.45)),
('黙ったままの このわたし','is me, who never said a word.',None,(261.5,266.5)),
('知っているから 言えなくて','Because I know, I cannot tell her.',None,(266.65,271.6)),
('今夜も椅子を ひとつ空けとく','Tonight again, I keep one chair empty.',None,(271.65,279.0)),
('明かりをひとつ 消さずにおくよ','I\'ll leave one light on for you.',None,(282.5,290.4))]
for t,en,s,r in LY:
    for q in (s,r):
        if q: cap(*q,t,en,'lyric')
E.sort(key=lambda e:e['start'])
subs=[e for e in E if e['style'] in('tell','lyric')]
assert all(a['end']<=b['start'] for a,b in zip(subs,subs[1:])),[(a['text'],b['text']) for a,b in zip(subs,subs[1:]) if a['end']>b['start']]
def tc(t):
    m,ms=divmod(round(t*1000),60000); return f'00:{m:02d}:{ms//1000:02d},{ms%1000:03d}'
def table():
    (R/'timeline_v01.json').write_text(json.dumps(dict(fps=FPS,width=W,height=H,frames=N,length=L,audio=AUDIO,shots=shots,text=E),ensure_ascii=False,indent=1)+'\n')
    for f,key in (('字幕_v01.srt','text'),('字幕_v01_英語.srt','en')):
        es=subs if key=='text' else [e for e in E if e['style']!='place']
        (R/f).write_text('\n'.join(f"{i}\n{tc(e['start'])} --> {tc(e['end'])}\n{e[key]}\n" for i,e in enumerate(es,1)))
rng=np.random.default_rng(2)
grain=[cv2.resize(rng.normal(0,4,(H//2+20,W//2+20)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
yy,xx=np.ogrid[-1:1:2/H,-1:1:2/W]; vg=cv2.merge([(1-.24*np.clip(np.hypot(xx,yy)-.5,0,1)).astype('f')]*3)
flk=rng.random((150,5)); rn=rng.random((260,4))
LIFT=np.clip((np.arange(256)/255)**.90*255+3,0,255).astype('uint8')
@lru_cache(maxsize=3)
def art(p):
    im=cv2.imread(str(R/p))
    if im is None:
        if '--still' not in sys.argv: raise FileNotFoundError(p)
        im=np.full((936,1664,3),70,'uint8')
    return cv2.LUT(im,LIFT)
def fx(f,kind,k,s):
    t=k/FPS
    if kind=='glow':
        g=.5+.5*np.sin(2*np.pi*(t-s['start'])/1.6)
        m=np.clip((f[...,0].astype('f')-f[...,2]-50)/120,0,1); return np.clip(f*(1-m*.28*g)[...,None],0,255).astype('uint8')
    o=np.zeros((H//2,W//2),'uint8')
    if kind=='snow':
        for a,b,z,p,q in flk:
            v=28+70*z; y=(b*H+v*t)%(H+40)-20; x=(a*W+14*np.sin(t*.7+p*6.3)-10*t*z)%W
            cv2.circle(o,(int(x*4),int(y*4)),int((1.0+2.0*z)*4),int(70+120*z),-1,cv2.LINE_AA,3)
        o=cv2.GaussianBlur(o,(3,3),.8); g=.55
    else:
        for a,b,z,p in rn:
            v=900+500*z; y=(b*H+v*t)%(H+120)-60; x=(a*W)%W; n=22+30*z
            cv2.line(o,(int(x*4),int(y*4)),(int((x-3)*4),int((y+n)*4)),int(60+70*z),1,cv2.LINE_AA,3)
        g=.42
    o=cv2.resize(o,(W,H)); return cv2.add(f,cv2.convertScaleAbs(cv2.merge([o]*3),alpha=g))
def pic(i,k):
    s=shots[i]; im=art(s['source']); h,w=im.shape[:2]
    u=min(1,max(0,(k-s['first'])/(s['stop']-s['first']))); u=.5*u+.5*u*u*(3-2*u)
    a,b=s['zoom']; z=max(W/w,H/h)*(a+(b-a)*u); x,y=s['anchor']
    f=cv2.warpAffine(im,np.float32([[z,0,(W-w*z)*x],[0,z,(H-h*z)*y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s['fx']: f=fx(f,s['fx'],k,s)
    if s['era']=='昭和':
        g=grain[k//2%6]; cv2.add(f,cv2.merge([g]*3),dst=f,dtype=cv2.CV_8U); cv2.multiply(f,vg,dst=f,dtype=cv2.CV_8U)
    return f
@lru_cache(maxsize=4)
def layer(j):
    e=E[j]; st=e['style']; c=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(c); ls=e['text'].split('\n'); en=e['en'].split('\n')
    if st=='place': size,gap,base,es=50,0,96,38
    elif st=='title': size,gap,base,es=98,124,944-124*(len(ls)-1),46
    else: size,gap,base,es=(74 if st=='lyric' else 66),84,(924 if len(en)==1 else 896)-84*(len(ls)-1),44
    f=ImageFont.truetype(JP,size,index=2)
    for i,l in enumerate(ls):
        adv=[f.getlength(ch)+size*.05 for ch in l]; x=(W-sum(adv))/2
        for ch,a in zip(l,adv):
            d.text((round(x),base+i*gap),ch,font=f,anchor='lm',fill='white',stroke_width=6,stroke_fill='#140d12'); x+=a
    y0=base+(len(ls)-1)*gap+size*.5+(38 if st!='place' else 32)
    g=ImageFont.truetype(EN,es,index=2)
    for i,l in enumerate(en): d.text((W/2,y0+i*52),l,font=g,anchor='mm',fill='white',stroke_width=4,stroke_fill='#140d12')
    l,u,r,b=c.getbbox(); assert l>=30 and r<=W-30 and b<=H-14,(e['text'],(l,u,r,b))
    q=np.array(c.crop((l,u,r,b))); return l,u,q[:,:,2::-1].copy(),q[:,:,3].copy()
def frame(i,k,burn=True):
    s=shots[i]; f=pic(i,k); a=s['stop']-s['dissolve']
    if s['dissolve'] and k>=a:
        w=(k-a+1)/(s['dissolve']+1); w=w*w*(3-2*w); f=cv2.addWeighted(f,1-w,pic(i+1,k),w,0)
    t=k/FPS
    if burn:
        for j,e in enumerate(E):
            if not e['start']<=t<e['end']: continue
            fd=.12 if e['style']=='lyric' else .3; o=min(1,(t-e['start'])/fd,(e['end']-t)/fd)
            x,y,c,al=layer(j); h,w=al.shape; roi=f[y:y+h,x:x+w]; m=cv2.merge([cv2.convertScaleAbs(al,alpha=o)]*3)
            cv2.add(cv2.multiply(c,m,scale=1/255),cv2.multiply(roi,cv2.bitwise_not(m),scale=1/255),dst=roi)
    if N-k<40: f=cv2.convertScaleAbs(f,alpha=(N-k)/40)
    return f
def at(k): return next(i for i,s in enumerate(shots) if s['first']<=k<s['stop'])
def part(job):
    a,b,burn,out=job
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-c:v','libx264',
        '-preset','veryfast','-crf','18','-threads','2','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',str(out)],stdin=sp.PIPE)
    for k in range(a,b): p.stdin.write(memoryview(frame(at(k),k,burn)))
    p.stdin.close(); assert p.wait()==0; return out
def main():
    p=argparse.ArgumentParser(); p.add_argument('--table',action='store_true'); p.add_argument('--notext',action='store_true'); p.add_argument('--still',nargs='*',type=float); o=p.parse_args()
    table()
    if o.table: return
    if o.still is not None:
        for t in o.still or [(s['first']+s['stop'])/2/FPS for s in shots]:
            k=round(t*FPS); cv2.imwrite(str(B/'still'/f'{t:07.2f}.jpg'),cv2.resize(frame(at(k),k),(960,540),interpolation=cv2.INTER_AREA))
        return
    miss=[s['source'] for s in shots if not (R/s['source']).is_file()]; assert not miss,miss
    out=B/('喫茶みずいろ_v01'+('_字幕なし' if o.notext else '')+'.mp4'); assert not out.exists(),out
    c=[round(N*i/9) for i in range(10)]
    with tempfile.TemporaryDirectory(prefix='v01_',dir=B) as d:
        js=[(a,b,not o.notext,Path(d)/f'{i}.mp4') for i,(a,b) in enumerate(zip(c,c[1:]))]
        with ProcessPoolExecutor(3) as ex:
            for q in ex.map(part,js): print(q.name,flush=True)
        (Path(d)/'l.txt').write_text(''.join(f"file '{j[3]}'\n" for j in js))
        sp.run(['ffmpeg','-n','-v','error','-f','concat','-safe','0','-i',f'{d}/l.txt','-i',str(R/AUDIO),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-t',str(L),'-movflags','+faststart',str(out)],check=True)
    print(out)
if __name__=='__main__': main()
