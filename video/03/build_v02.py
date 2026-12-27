"""第3話「終電のレモンソーダ」試写v02。/usr/bin/python3 build_v02.py [--table | --still 秒… | --notext]
既存の動画は上書きしない。大きいファイルはESD-EPBへ書く。v01との違いは、音声（mix_v02.py）と最後のD10を1.25秒長くしたことだけ。
絵が変わらない先頭8184コマは、v01の映像をそのまま写して使う（--full で全部を描き直す）。"""
import argparse, json, subprocess as sp, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent; B=R/'build'; OUT=Path('/Volumes/ESD-EPB/BGM/みずいろ商店街の歌/第3話_試写v02'); NAME='終電のレモンソーダ_試写v02'; V1=OUT.parent/'第3話_試写v01'; HEAD=8184
W,H,FPS,L=1920,1080,24,373.25; N=round(L*FPS); AUDIO='build/全体音声_v04.wav'; cv2.setNumThreads(1)
JP='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'; EN='/System/Library/Fonts/Palatino.ttc'
def P(k):
    if k[0] in 'ABCD' and k[1:].isdigit(): return 'video/03/絵/'+{'A':'A_風景小道具','B':'B_昭和の人物','C':'C_令和の人物','D':'D_元日の再会'}[k[0]]+f'/{k}_v01.png'
    return {'電話笑':'video/03/絵/本番候補/06_S1_電話の笑いかけ_v01.png','電話伏':'video/03/絵/確認用/showa_S1_電話_v01.png','再会31':'video/03/絵/本番候補/31_R1と澄子_元日の再会_v01.png',
      'D03v2':'video/03/絵/D_元日の再会/D03_v02.png','d03_te':'video/02/絵/店名入り/d03_te.png','K45':'video/02/絵/v03_令和確認/K45_青年の電話.png','K52':'video/02/絵/v03_令和確認/K52_マスターの電話.png',
      'mikan':'video/01/絵_差し替え/mikan.png','S2':'video/01/絵_差し替え/v05/S2.png','R3':'video/01/絵_差し替え/v05/R3.png','R4':'video/01/絵_差し替え/v05/R4.png','farewell':'video/01/絵_差し替え/v03/farewell.png'}.get(k) or \
      (f'video/03/絵/編集用/{k[2:]}.png' if k.startswith('編:') else f'video/02/絵/{k}.png')
ROOT=R.parents[1]; S_,R_='昭和','令和'
# 開始秒, 絵, 時代, 開始倍率, 終了倍率, 固定点x, y, 動き, 次の絵へ溶かすコマ数, 内容
C=[(0,'A01',R_,1.0,1.05,.45,.45,None,14,'令和の瓶と膝。ひと口ぶん残る'),
(3.6,'編:A02_明るく',R_,1.12,1.18,.5,.45,'lights',0,'灯りの流れる暗い車窓'),
(7.1,'A03',S_,1.0,1.05,.45,.45,None,14,'同じ画角の昭和の瓶'),
(10.2,'編:A02_明るく',S_,1.18,1.12,.5,.45,'lights',24,'暗い窓に題字'),
(14.0,'d02_bin',S_,1.0,1.06,.35,.35,None,14,'元日の朝の空き瓶'),
(16.0,'d03_te',S_,1.12,1.18,.15,.25,None,20,'瓶を手に駅を見るマスター'),
(18.0,'A04',S_,1.0,1.06,.35,.4,None,14,'昨夜。封の切られていない瓶'),
(20.4,'b03_koshu',S_,1.0,1.10,.85,.5,'snow',14,'雪の公衆電話'),
(23.4,'A05',S_,1.25,1.32,.06,.12,None,14,'葉書の折れ角を伸ばす手'),
(25.2,'b02_toru',S_,1.0,1.05,.4,.3,None,14,'受話器を取るマスター'),
(28.0,'a09_baiten',S_,1.10,1.22,.63,.4,None,14,'窓ごしの売店の灯り'),
(31.9,'A05',S_,1.55,1.48,.04,.10,None,14,'折れたところへ戻る葉書の角'),
(35.7,'電話笑',S_,1.10,1.13,.38,.15,None,0,'笑ってごまかす青年。初めて見せる顔'),
(39.5,'電話伏',S_,1.0,1.05,.45,.2,None,14,'目を伏せる青年'),
(43.2,'b02_toru',S_,1.30,1.36,.30,.18,None,14,'黙って聞くマスター'),
(46.3,'B01',S_,1.05,1.10,.10,.2,None,14,'汽車の音に髪を直す澄子'),
(50.0,'B02',S_,1.05,1.12,.25,.15,None,14,'声を落とすマスター'),
(56.2,'電話伏',S_,1.42,1.50,.52,.12,None,8,'青年の目もと'),
(60.4,'b04_juwaki',S_,1.05,1.0,.5,.4,None,0,'戻された受話器'),
(65.0,'A06',S_,1.06,1.0,.3,.35,None,14,'王冠が抜ける'),
(68.6,'A07',S_,1.0,1.08,.35,.45,None,14,'泡の瓶とお釣りへ伸びる手'),
(73.0,'S2',S_,1.05,1.10,.45,.3,None,14,'硬貨の上の澄子の指'),
(76.6,'A08',S_,1.0,1.07,.35,.35,None,14,'秋。空き瓶を柱の下へ返す澄子'),
(80.4,'mikan',S_,1.0,1.06,.5,.3,None,14,'青いみかん'),
(83.1,'B03',S_,1.02,1.08,.35,.2,None,14,'青年の肩越しの澄子'),
(86.4,'B04',S_,1.0,1.05,.35,.6,None,18,'空の右手を鼻にあてる青年'),
(93.6,'A09',S_,1.0,1.07,.5,.4,'rain',14,'春。雨の印刷所'),
(98.6,'A10',S_,1.04,1.10,.45,.35,None,14,'親方へ鍵を返す手'),
(103.8,'B05',S_,1.0,1.06,.5,.25,'rain',14,'戸の紙を抜く青年'),
(107.9,'編:A11_宛名',S_,1.10,1.16,.28,.18,None,14,'宛名だけの葉書'),
(114.6,'A11',S_,1.38,1.46,.27,.15,None,14,'白い裏'),
(117.9,'編:A13_日焼け跡',S_,1.10,1.04,.28,.18,None,18,'日に焼けた机の白い四角'),
(122.9,'A03',S_,1.14,1.22,.42,.35,None,14,'終電の瓶'),
(130.7,'B06',S_,1.0,1.08,.3,.25,'snow_in',14,'ひと口'),
(139.6,'編:A02_明るく',S_,1.10,1.20,.5,.45,'lights',14,'暗い窓'),
(143.9,'B07',S_,1.72,1.76,.22,.16,None,0,'一度目のごめんで目をそらす'),
(146.05,'B08',S_,1.0,1.06,.55,.25,None,18,'二度目は自分の目を見る'),
(151.0,'A14',S_,1.0,1.05,.5,.5,'snow',14,'二番線に降りる靴'),
(154.0,'編:A15_月なし',S_,1.0,1.05,.35,.45,'snow',14,'離れる赤い尾灯'),
(157.0,'A16',S_,1.0,1.05,.35,.35,'snow',18,'柱の下へ瓶を置く手'),
(160.1,'A17',S_,1.06,1.30,.50,.36,None,20,'雪の入る瓶の口'),
(166.4,'C01',R_,1.0,1.06,.35,.3,None,14,'令和のつり革と座る青年'),
(172.0,'C02',R_,1.0,1.07,.45,.25,None,14,'向かいを見る青年'),
(178.6,'A18',R_,1.0,1.06,.4,.4,None,14,'向かいの空席'),
(183.9,'R3',R_,1.0,1.05,.5,.35,None,14,'みかんを渡す手'),
(186.4,'C03',R_,1.02,1.07,.35,.2,None,14,'令和の澄子'),
(189.2,'farewell',R_,1.0,1.05,.4,.4,None,14,'別れのホーム'),
(191.2,'C04',R_,1.0,1.06,.35,.6,None,14,'指先を見つめる青年'),
(195.1,'A19',R_,1.0,1.06,.6,.4,'rain_far',14,'機械のなくなった工場'),
(199.1,'C05',R_,1.0,1.05,.35,.6,None,14,'入館証を返す'),
(204.7,'編:A20_入力0',R_,1.95,2.0,.50,.05,'type',14,'打っては消す便り'),
(209.2,'編:A21_宛名',R_,1.10,1.18,.28,.18,None,14,'宛名だけの葉書'),
(215.1,'A22',R_,1.0,1.10,.45,.45,'snow',14,'雪を走る令和の終電'),
(219.1,'C06',R_,1.0,1.07,.35,.25,None,14,'ひと口'),
(225.6,'編:A02_明るく',R_,1.10,1.18,.5,.45,'lights',14,'暗い窓'),
(228.8,'編:C07_反射',R_,1.0,1.02,.3,.3,None,0,'一度目のごめんで目をそらす'),
(230.5,'編:窓_反射',R_,1.0,1.06,.6,.3,'pass',18,'二度目は自分を見る。対向列車の灯りが反射を消す'),
(237.2,'A23',R_,1.0,1.06,.6,.35,None,14,'年末の別の印刷所'),
(242.0,'C08',R_,1.0,1.08,.35,.35,None,14,'働く青年'),
(247.4,'C09',R_,1.0,1.05,.45,.35,None,14,'紙をそろえる青年'),
(253.4,'C09',R_,1.38,1.44,.49,.86,None,14,'紙をそろえる手'),
(258.0,'編:A24_迎春',R_,1.08,1.16,.5,.25,None,14,'迎春の束'),
(264.2,'A25',R_,1.0,1.06,.35,.25,None,14,'金のインクの指先'),
(267.3,'A26',R_,1.22,1.24,.17,.02,None,20,'白い裏'),
(268.9,'編:A26_春',R_,1.24,1.32,.17,.02,None,18,'裏に春の一字'),
(275.3,'K45',R_,1.0,1.05,.7,.3,'snow',14,'雪のホームの背中'),
(277.7,'K52',R_,1.0,1.05,.34,.3,None,14,'令和のマスター'),
(279.8,'C10',R_,1.0,1.05,.5,.3,'snow',14,'電話を下ろした青年'),
(283.0,'c11_miokuru',R_,1.0,1.04,.6,.4,'rain_far',14,'傘で帰る澄子'),
(285.0,'C11',R_,1.0,1.05,.45,.3,'snow',14,'瓶を受け取る'),
(286.9,'C12',R_,1.0,1.05,.75,.4,'snow',14,'終電に乗る'),
(288.6,'C01',R_,1.50,1.60,.72,.28,None,14,'車窓と青年'),
(292.2,'C13',R_,1.0,1.06,.35,.25,None,14,'最後のひと口'),
(297.4,'R4',R_,1.04,1.08,.70,.20,None,10,'髪を直す澄子（第1話）'),
(302.7,'C14',R_,1.08,1.12,.37,.58,None,14,'同じ仕草の青年'),
(308.5,'A27',R_,1.0,1.05,.45,.5,'snow',14,'二番線に降りた靴'),
(312.3,'C15',R_,1.0,1.06,.55,.4,'snow',18,'長いホームと小さな後ろ姿'),
(319.5,'編:A28_店名',R_,1.0,1.06,.3,.35,'snow',14,'駅前の店に灯りがひとつ'),
(322.9,'編:C16_店名',R_,1.0,1.06,.4,.35,'snow',14,'店へ歩く背中'),
(326.0,'編:c10_akari_雨なし',R_,2.15,2.35,.88,.27,None,14,'灯りと一脚の椅子'),
(328.8,'C17',R_,1.25,1.29,.18,.88,None,14,'たたかずに止まる手'),
(331.4,'A29',R_,1.0,1.04,.35,.35,None,8,'柱の下の空き瓶'),
(334.1,'D01',R_,1.0,1.06,.4,.35,None,14,'元日の朝。瓶を拾う令和のマスター'),
(337.2,'D01',R_,1.85,1.93,.97,.38,None,14,'駅と、売店の灯りへ寄る'),
(339.0,'D02',R_,1.0,1.06,.6,.2,None,0,'顔を上げる澄子'),
(342.4,'D03v2',R_,1.0,1.04,.45,.3,None,0,'鼻へ持っていきかけて止まる手'),
(345.5,'D04',R_,1.0,1.07,.38,.2,None,0,'正面から謝る青年'),
(352.75,'編:R2_朝',R_,1.04,1.08,.45,.3,None,0,'硬貨の上の指'),
(354.3,'D05',R_,1.0,1.05,.6,.2,None,0,'春に聞きたかった'),
(357.7,'D06',R_,1.03,1.05,.38,.2,None,0,'うなずく青年'),
(359.1,'再会31',R_,1.0,1.02,.5,.3,None,0,'二秒の沈黙'),
(361.2,'D07',R_,1.0,1.04,.45,.4,None,0,'丸椅子を引き出す手'),
(363.15,'D08',R_,1.297,1.315,.60,0,None,0,'座って。わたしの話も、長いから'),
(367.0,'編:D09_春',R_,1.10,1.15,.62,.25,None,14,'ほどける手と春の葉書'),
(369.0,'D10',R_,1.0,1.03,.5,.4,None,0,'澄子の言葉を待つ青年')]
shots=[]
for i,(t,k,era,a,b,x,y,fx_,dis,d) in enumerate(C):
    s=dict(id=f'L{i+1:02d}',first=round(t*FPS),stop=round(C[i+1][0]*FPS) if i+1<len(C) else N,img=k,source=P(k),era=era,zoom=[a,b],anchor=[x,y],fx=fx_,description=d,dissolve=dis if i+1<len(C) else 0)
    s.update(start=round(s['first']/FPS,3),end=round(s['stop']/FPS,3)); shots.append(s)
E=[]
def cap(a,b,t,en,st,**k): E.append(dict(start=round(a,2),end=round(b,2),text=t,en=en,style=st,**k))
cap(10.6,13.7,'終電のレモンソーダ','Lemon Soda on the Last Train','title')
cap(14.3,17.9,'昭和49年　元日の朝　喫茶みずいろ（架空）','New Year\'s Day, 1974 — Café Mizuiro (fictional)','place',dx=290)
cap(18.4,23.2,'昭和48年　大みそかの夜　乗り換えの駅','New Year\'s Eve, 1973 — the transfer station','place',dx=330)
cap(66.4,72.8,'終電のレモンソーダ\n昭和版','Lemon Soda on the Last Train (Showa Version)','title')
cap(173.2,179.6,'終電のレモンソーダ\n令和版','Lemon Soda on the Last Train (Reiwa Version)','title')
cap(334.5,337.1,'元日の朝　令和のみずいろ駅','New Year\'s morning — Mizuiro Station, today','place',dx=330)
NE=['When this bottle was still full.','The young man who had promised, “I\'ll be back in spring.”','He was calling Café Mizuiro.','“Is the light at the kiosk still on?”','“The print shop closed down this spring.”',
 '“I meant to come home once I had a new job…”','“Then it wasn\'t the job anymore.\nI couldn\'t tell her how long I\'d kept quiet.”','“Every time a train comes in,\nshe fixes her hair, you know.”','“…Shall I be the one to tell her?”','“Please don\'t tell her.”',
 'That was the Showa version.','Words he practiced, over and over, to the window.','The same words, now on a Reiwa last train.','The new year came. Before the first train arrived,\nSumiko looked up.','“Sumiko. In the spring, I lost my job.”','“…I\'m sorry I never told you.”',
 '“I wish you\'d told me in the spring.”','“…Yeah.”','“Sit down. I\'ve got a long story, too.”']
meta=json.loads((R/'narration_times_v01.json').read_text()); au={x['name']:x for x in json.loads((B/'audio_v04.json').read_text())['tracks']}; assert len(NE)==len(meta)==19
for i,(m,en) in enumerate(zip(meta,NE)):
    k=m['no']; a,b=au[f'語り{k:02d}']['start'],au[f'語り{k:02d}']['end']; nx=au[f'語り{k+1:02d}']['start'] if k<19 else L
    t=m['subtitle'] if m['speaker']=='語り' else '「'+m['subtitle']+'」'
    end=min(b+.6,nx-.22); end={14:b+.5,18:359.08,19:366.98}.get(k,end); cap(a-.1,end,t,en,'tell',**({'raise':174} if k==19 else {}))
LY=[('ごめん　ごめんと　言ってみる','“I\'m sorry, I\'m sorry,” I try to say.',[(1.6,6.3)]),
('終電の　レモンソーダ','Lemon soda on the last train',[(7.2,10.4),(123.55,129.4),(215.25,219.05),(288.45,292.15)]),
('青いみかんは　終点まで','The green mandarin lasted to the end of the line.',[(80.25,84.8),(185.1,189.25)]),
('むいた指には　朝まで香った','On the fingers that peeled it, the scent stayed till dawn.',[(86.55,92.4),(189.35,194.3)]),
('春の雨降る　印刷所','Spring rain on the print shop,',[(93.8,99.7),(195.2,198.95)]),
('最後に返した　小さな鍵','one small key, the last thing I gave back.',[(100.95,106.3),(199.1,203.2)]),
('仕事が決まれば　便りを出すと','I\'ll write once I find a job, I told myself,',[(107.9,113.6),(204.9,209.0)]),
('白い葉書に　夏が過ぎた','and summer passed over the blank postcard.',[(114.85,121.2),(209.2,214.4)]),
('ひと駅ごとに　ひと口ずつ','One sip for every station,',[(131.0,136.6),(219.2,224.25)]),
('窓に映った　僕を相手に','talking to myself in the window glass,',[(137.45,143.2),(224.35,229.05)]),
('ごめん　ごめんと　言ってみる','“I\'m sorry, I\'m sorry,” I try to say.',[(144.65,150.3),(229.15,232.95)]),
('暮れの三日だけ　雇われて','Hired for just three days at the year\'s end,',[(255.5,260.6)]),
('よその春なら　千枚刷った','I printed a thousand New Years for other people.',[(260.8,264.1)]),
('君への葉書に　春と書き','On my card to you, I wrote one word: spring,',[(264.2,269.75)]),
('その字の先で　年が暮れる','and past that word, the year runs out.',[(269.85,273.8)]),
('あの娘にだけは　言わないで','Please, don\'t tell her.',[(275.55,279.75)]),
('僕が言うまで　言わないで','Not until I tell her myself.',[(279.95,285.0)]),
('最後のひと口　甘いだけ','The last sip is nothing but sweet.',[(292.25,297.3)]),
('ベルが鳴るたび　髪を直す','Each time the bell rings, she fixes her hair;',[(297.4,302.5)]),
('今度は僕が　髪を直す','this time, I\'m the one fixing mine.',[(302.65,308.1)]),
('遅れたのは　僕ひとり','The only one running late was me.',[(308.55,312.5)]),
('汽車は今日も　定刻どおり','Today, too, the train is right on time.',[(312.75,319.3)])]
for t,en,qs in LY:
    for q in qs: cap(*q,t,en,'lyric',**({'raise':170} if q[0] in(86.55,189.35) else {'raise':300} if q[0]==199.1 else {}))
E.sort(key=lambda e:e['start']); subs=[e for e in E if e['style'] in('tell','lyric')]
assert all(a['end']<=b['start'] for a,b in zip(subs,subs[1:])),[(a['text'],b['text']) for a,b in zip(subs,subs[1:]) if a['end']>b['start']]
def tc(t): m,ms=divmod(round(t*1000),60000); return f'00:{m:02d}:{ms//1000:02d},{ms%1000:03d}'
def table():
    (R/'timeline_v02.json').write_text(json.dumps(dict(title='終電のレモンソーダ',version='試写v02',path_base='リポジトリの先頭',fps=FPS,width=W,height=H,frames=N,length=L,audio='video/03/'+AUDIO,shots=shots,text=E),ensure_ascii=False,indent=1)+'\n')
    for f,key in (('字幕_v02.srt','text'),('字幕_v02_英語.srt','en')):
        es=subs if key=='text' else E
        (R/f).write_text('\n'.join(f"{i}\n{tc(e['start'])} --> {tc(e['end'])}\n{e[key]}\n" for i,e in enumerate(es,1)))
rng=np.random.default_rng(2)
grain=[cv2.resize(rng.normal(0,4,(H//2+20,W//2+20)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
yy,xx=np.ogrid[-1:1:2/H,-1:1:2/W]; vg=cv2.merge([(1-.24*np.clip(np.hypot(xx,yy)-.5,0,1)).astype('f')]*3)
flk=rng.random((150,5)); rn=rng.random((260,4)); lt=rng.random((14,4))
LIFT=np.clip((np.arange(256)/255)**.90*255+3,0,255).astype('uint8')
@lru_cache(maxsize=4)
def art(p):
    im=cv2.imread(str(ROOT/p)); assert im is not None,p; return cv2.LUT(im,LIFT)
@lru_cache(maxsize=1)
def pane():
    m=np.zeros((941,1672),'f'); cv2.fillPoly(m,[np.int32([(785,0),(1672,0),(1672,780),(860,675),(785,600)])],1); return cv2.GaussianBlur(m,(0,0),14)[...,None]
def passing(im,t):
    """対向列車の窓の灯りが左から右へ流れ、反射の顔だけを一瞬消す"""
    e=np.clip(min((t-232.75)/.22,(235.0-t)/.6),0,1)
    if e<=0: return im
    x=np.arange(im.shape[1],dtype='f'); u=(x-(t-232.75)*820)/330; b=np.clip((np.abs((u%1)-.5)<.33).astype('f'),0,1); b=cv2.GaussianBlur(b[None],(0,0),28)[0]
    y=np.arange(im.shape[0],dtype='f'); v=np.exp(-((y-330)/190)**4); g=(b[None]*.85+.15)*v[:,None]; m=pane()*e
    return np.clip(im*(1-m*(.45+.5*g[...,None]))+np.float32([120,186,226])*(g[...,None]*m*.80),0,255).astype('uint8')
def typed(t):
    u=t-204.7; n=min(8,max(0,int((u-.5)/.17))) if u<2.7 else max(0,8-int((u-2.7)/.09)); return P(f'編:A20_入力{n}')
def fx(f,kind,k,s):
    t=k/FPS; o=np.zeros((H//2,W//2),'uint8')
    if kind in('snow','snow_in'):
        if kind=='snow_in': return f
        for a,b,z,p,q in flk:
            v=28+70*z; y=(b*H+v*t)%(H+40)-20; x=(a*W+14*np.sin(t*.7+p*6.3)-10*t*z)%W
            cv2.circle(o,(int(x*4),int(y*4)),int((1.0+2.0*z)*4),int(70+120*z),-1,cv2.LINE_AA,3)
        o=cv2.GaussianBlur(o,(3,3),.8); g=.45
    elif kind=='lights':
        c=np.zeros((H//2,W//2,3),'uint8')
        for a,b,z,p in lt:
            sp_=700+900*z; ln=70+170*z; x=(a*3200-sp_*t)%3200-400; y=H*(.40+.17*b)
            cv2.line(c,(int(x*2),int(y*2)),(int((x+ln)*2),int(y*2)),(70+int(60*p),150+int(40*p),215),int(2+3*z),cv2.LINE_AA,2)
        c=cv2.GaussianBlur(c,(0,0),sigmaX=7,sigmaY=1.3); return cv2.add(f,cv2.convertScaleAbs(cv2.resize(c,(W,H)),alpha=.95))
    else:
        for a,b,z,p in rn:
            v=900+500*z; y=(b*H+v*t)%(H+120)-60; x=(a*W)%W; n=22+30*z
            cv2.line(o,(int(x*4),int(y*4)),(int((x-3)*4),int((y+n)*4)),int(60+70*z),1,cv2.LINE_AA,3)
        g=.30 if kind=='rain' else .0
        if not g: return f
    o=cv2.resize(o,(W,H)); return cv2.add(f,cv2.convertScaleAbs(cv2.merge([o]*3),alpha=g))
def pic(i,k):
    s=shots[i]; im=art(typed(k/FPS) if s['fx']=='type' else s['source'])
    if s['fx']=='pass': im=passing(im,k/FPS)
    h,w=im.shape[:2]; u=min(1,max(0,(k-s['first'])/(s['stop']-s['first']))); u=.5*u+.5*u*u*(3-2*u)
    a,b=s['zoom']; z=max(W/w,H/h)*(a+(b-a)*u); x,y=s['anchor']
    f=cv2.warpAffine(im,np.float32([[z,0,(W-w*z)*x],[0,z,(H-h*z)*y]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if s['fx'] and s['fx'] not in('type','pass'): f=fx(f,s['fx'],k,s)
    if s['era']==S_:
        g=grain[k//2%6]; cv2.add(f,cv2.merge([g]*3),dst=f,dtype=cv2.CV_8U); cv2.multiply(f,vg,dst=f,dtype=cv2.CV_8U)
    return f
@lru_cache(maxsize=6)
def layer(j):
    e=E[j]; st=e['style']; c=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(c); ls=e['text'].split('\n'); en=e['en'].split('\n'); up=e.get('raise',0); X=W/2+e.get('dx',0)
    if st=='place': size,gap,base,es=50,0,96,38
    elif st=='title': size,gap,base,es=98,124,944-124*(len(ls)-1),46
    else: size,gap,base,es=(74 if st=='lyric' else 66),84,(924 if len(en)==1 else 896)-84*(len(ls)-1)-up,44
    f=ImageFont.truetype(JP,size,index=2)
    for i,l in enumerate(ls):
        adv=[f.getlength(ch)+size*.05 for ch in l]; x=X-sum(adv)/2
        for ch,a in zip(l,adv): d.text((round(x),base+i*gap),ch,font=f,anchor='lm',fill='white',stroke_width=6,stroke_fill='#140d12'); x+=a
    y0=base+(len(ls)-1)*gap+size*.5+(38 if st!='place' else 32); g=ImageFont.truetype(EN,es,index=2)
    for i,l in enumerate(en): d.text((X,y0+i*52),l,font=g,anchor='mm',fill='white',stroke_width=4,stroke_fill='#140d12')
    l,u,r,b=c.getbbox(); assert l>=30 and r<=W-30 and b<=H-14,(e['text'],(l,u,r,b)); q=np.array(c.crop((l,u,r,b))); return l,u,q[:,:,2::-1].copy(),q[:,:,3].copy()
def frame(i,k,burn=True):
    s=shots[i]; f=pic(i,k); a=s['stop']-s['dissolve']
    if s['dissolve'] and k>=a:
        w=(k-a+1)/(s['dissolve']+1); w=w*w*(3-2*w); f=cv2.addWeighted(f,1-w,pic(i+1,k),w,0)
    t=k/FPS
    if burn:
        for j,e in enumerate(E):
            if not e['start']<=t<e['end']: continue
            fd=.12 if e['style']=='lyric' or e['end']-e['start']<1.2 else .3; o=min(1,(t-e['start'])/fd,(e['end']-t)/fd)
            x,y,c,al=layer(j); h,w=al.shape; roi=f[y:y+h,x:x+w]; m=cv2.merge([cv2.convertScaleAbs(al,alpha=max(0,o))]*3)
            cv2.add(cv2.multiply(c,m,scale=1/255),cv2.multiply(roi,cv2.bitwise_not(m),scale=1/255),dst=roi)
    if k<12: f=cv2.convertScaleAbs(f,alpha=(k+1)/12)
    if N-k<30: f=cv2.convertScaleAbs(f,alpha=((N-k-1)/29)**1.3)
    return f
def at(k): return next(i for i,s in enumerate(shots) if s['first']<=k<s['stop'])
def part(job):
    a,b,burn,out=job
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-framerate',str(FPS),'-i','-','-c:v','libx264','-preset','veryfast','-crf','19','-threads','2','-pix_fmt','yuv420p',
        '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',str(out)],stdin=sp.PIPE)
    for k in range(a,b): p.stdin.write(memoryview(frame(at(k),k,burn)))
    p.stdin.close(); assert p.wait()==0; return out
def main():
    p=argparse.ArgumentParser(); p.add_argument('--table',action='store_true'); p.add_argument('--notext',action='store_true'); p.add_argument('--full',action='store_true'); p.add_argument('--still',nargs='*',type=float); o=p.parse_args()
    miss=[s['source'] for s in shots if not (ROOT/s['source']).is_file()]; assert not miss,miss
    if o.still is not None:
        (B/'still').mkdir(exist_ok=True)
        for t in o.still or [(s['first']+s['stop'])/2/FPS for s in shots]:
            k=round(t*FPS); cv2.imwrite(str(B/'still'/f'{t:07.2f}.jpg'),cv2.resize(frame(at(k),k),(960,540),interpolation=cv2.INTER_AREA))
        return
    table()
    if o.table: return
    OUT.mkdir(parents=True,exist_ok=True); out=OUT/(NAME+('_字幕なし' if o.notext else '')+'.mp4'); assert not out.exists(),out
    c=[round(N*i/12) for i in range(13)] if o.full else [round(HEAD+(N-HEAD)*i/2) for i in range(3)]
    with tempfile.TemporaryDirectory(prefix='tmp_',dir=OUT) as d:
        head=[]
        if not o.full:
            q=V1/f"終電のレモンソーダ_試写v01{'_字幕なし' if o.notext else ''}.mp4"; head=[Path(d)/'head.mp4']
            sp.run(['ffmpeg','-n','-v','error','-i',str(q),'-map','0:v','-c','copy','-frames:v',str(HEAD),str(head[0])],check=True)
        js=[(a,b,not o.notext,Path(d)/f'{i:02d}.mp4') for i,(a,b) in enumerate(zip(c,c[1:]))]
        with ProcessPoolExecutor(4 if o.full else 2) as ex:
            for q in ex.map(part,js): print(q.name,flush=True)
        (Path(d)/'l.txt').write_text(''.join(f"file '{q.name}'\n" for q in head+[j[3] for j in js]))
        sp.run(['ffmpeg','-n','-v','error','-f','concat','-safe','0','-i',f'{d}/l.txt','-i',str(R/AUDIO),'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','320k','-t',str(L),'-movflags','+faststart',str(out)],check=True)
    print(out)
if __name__=='__main__': main()
