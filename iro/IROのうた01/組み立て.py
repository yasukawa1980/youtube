"""試写版を書き出す。字幕なし本編と、日英字幕入りを同時に作る。
使い方: 組み立て.py <版名>        全編
        組み立て.py <版名> 一覧   各場面の中央の画だけを並べる"""
import os,sys,subprocess
import cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 字幕 import 字幕
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/');A=B+'絵/';C=A+'_合成/';K=B+'確認用の絵/'
W,H,F,T=1920,1080,24,168.24
# (開始, 画, 窓の始め(x,y,幅), 窓の終わり, 前の画からの溶かし秒) 窓は元絵1664x936の座標
場面=[
(0,C+'紙_線',(290,8,1250),(320,12,1190),0),
(5.6,A+'E02_撫でる手とノート_直し',(60,0,1540),(150,0,1420),.5),
(12.25,A+'E03_部屋の全景_直し',(0,0,1664),(150,20,1440),.5),
(17.55,A+'E04_ノートを直す_直し',(60,40,1540),(0,0,1664),.5),
(23.2,A+'E05a_あごが来る前',(0,0,1664),(40,0,1600),.12),
(25.3,A+'E05_あごが乗る',(40,0,1600),(90,0,1540),.08),
(29.72,C+'E06_線',(60,30,1540),(150,60,1380),.04),
(33.45,C+'紙_線',(150,0,1480),(200,0,1400),.25),
(38.76,C+'紙_線',(480,185,1040),(610,190,1000),.3),
(44.7,A+'E07_困った顔',(60,0,1560),(170,0,1400),.35),
(49.15,C+'E08_線',(0,0,1664),(80,30,1480),.35),
(55.4,A+'E09a_消しゴムへ伸びる手',(0,0,1420),(200,30,1240),.6),
(63.15,C+'E09_線',(20,215,1160),(60,235,1100),.12),
(65.7,A+'E10b_v02_尻尾が下',(0,0,1664),(0,0,1664),.1),
(66.92,A+'E10a_v02_尻尾が上',(0,0,1664),(0,0,1664),.13),
(67.2,A+'E10b_v02_尻尾が下',(0,0,1664),(0,0,1664),.1),
(67.55,A+'E10a_v02_尻尾が上',(0,0,1664),(0,0,1664),.13),
(67.8,A+'E10b_v02_尻尾が下',(0,0,1664),(0,0,1664),.1),
(68.38,A+'E11a_犬が顔を上げる',(0,0,1664),(40,0,1600),.12),
(71.3,A+'E11b_耳が揺れる',(40,0,1600),(80,0,1540),.16),
(74.15,K+'K2_E12_犬の耳',(0,0,1664),(150,0,1480),.4),
(83.65,C+'K3b_線',(150,0,1480),(150,0,1480),.8),
(90.3,C+'E14_目前',(170,0,1250),(170,0,1250),.2),
(91.45,C+'E14_目',(170,0,1250),(170,0,1250),.1),
(92.55,C+'紙_線_目',(170,0,1250),(170,0,1250),.15),
(93.75,C+'E14_鼻',(170,0,1250),(170,0,1250),.12),
(95.05,C+'紙_全',(170,0,1330),(150,0,1480),.5),
(99.5,C+'E15_全',(60,0,1560),(0,0,1664),.5),
(105.2,C+'E16_塗',(160,40,1240),(160,60,1160),.25),
(108.3,C+'E17_触',(160,60,1160),(180,90,1040),.25),
(112.35,C+'紙_完',(180,90,1040),(230,150,700),.35),
(117.0,A+'E18_笑顔',(60,0,1560),(0,0,1664),.5),
(121.1,C+'紙_完',(150,0,1400),(130,0,1500),.4),
(124.75,A+'E18_笑顔',(300,0,1364),(400,20,1200),.4),
(127.4,C+'E19a_完',(0,0,1664),(130,20,1500),.6),
(133.3,C+'E19_完',(130,20,1500),(400,120,1180),.5),
(143.0,C+'E20_字なし',(690,95,800),(700,100,780),.6),
(147.65,C+'E20_毛',(700,100,780),(745,175,600),.0),
(155.2,C+'E20_毛',(745,175,600),(0,0,1664),.0)]
E_=[s[0] for s in 場面[1:]]+[T]
絵={}
def 読(p):
    if p not in 絵:
        if len(絵)>5:絵.pop(next(iter(絵)))
        絵[p]=cv2.imdecode(np.fromfile(p+'.png',np.uint8),1)
    return 絵[p]
滑=lambda u:u*u*(3-2*u)
def 窓(i,w):
    z=i.shape[1]/1664;x,y,b=[v*z for v in w];s=W/b
    if s<.72:i=cv2.GaussianBlur(i,(0,0),.45/s);
    return cv2.warpAffine(i,np.float32([[s,0,-x*s],[0,s,-y*s]]),(W,H),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def 画(n,t):
    a,p,w0,w1,_=場面[n];u=滑(min(1,max(0,(t-a)/(E_[n]-a))));w=[p0+(p1-p0)*u for p0,p1 in zip(w0,w1)]
    o=窓(読(p),w)
    if p.endswith('字なし'): # 「晴れ」を左から書く
        k=min(1,max(0,(t-143.9)/2.6))
        if k>0:
            q=窓(読(C+'E20_晴れ'),w);x=int(((880+75*k)-w[0])*W/w[2]);o=o.copy();o[:,:x]=q[:,:x]
    return o
def フレーム(t):
    n=max(i for i,s in enumerate(場面) if s[0]<=t+1e-6);d=場面[n][4];o=画(n,t)
    if d and t<場面[n][0]+d:
        u=滑((t-場面[n][0])/d);o=cv2.addWeighted(画(n-1,場面[n][0]),1-u,o,u,0)
    if t>167.2:
        u=min(1,(t-167.2)/1.0);o=(o*(1-u)+np.float32([227,238,243])*u).astype(np.uint8)
    return o
G='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc';M='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
def 字(行,色,縁,中央=True,x=W//2):
    """行=[(文字,書体,番号,大きさ,y)] → RGBAの配列"""
    a=Image.new('L',(W,H),0);b=Image.new('L',(W,H),0)
    for s,f,ix,z,y in 行:
        fo=ImageFont.truetype(f,z,index=ix);an='mm' if 中央 else 'lm'
        ImageDraw.Draw(a).text((x,y),s,font=fo,fill=255,anchor=an);ImageDraw.Draw(b).text((x,y),s,font=fo,fill=255,anchor=an,stroke_width=縁[1],stroke_fill=255)
    b=np.maximum(np.asarray(b.filter(ImageFilter.GaussianBlur(1.2)),np.float32),np.asarray(b.filter(ImageFilter.GaussianBlur(9)),np.float32)*.95) if 縁[1] else np.zeros((H,W),np.float32)
    a=np.asarray(a,np.float32)/255;b=b/255*縁[2]
    ys=np.where((a+b).max(1)>.004)[0];y0,y1=ys.min(),ys.max()+1
    return y0,y1,a[y0:y1,:,None],b[y0:y1,:,None],np.float32(色)[::-1],np.float32(縁[0])[::-1]
def 載せる(o,g,k):
    y0,y1,a,b,c,e=g;r=o[y0:y1].astype(np.float32);r=r*(1-b*k)+e*b*k;r=r*(1-a*k)+c*a*k;o=o.copy();o[y0:y1]=r;return o
題=字([('一行目に、',M,2,92,430),('きみがいた。',M,2,92,560)],(58,54,56),((0,0,0),0,0),False,130)
題2=字([('IROのうた',G,0,34,300),('One Line In, and There You Were',M,0,36,672)],(105,98,96),((0,0,0),0,0),False,134)
字幕画=[(s,e,字([(j,G,0,50,918),(x,G,0,33,984)],(255,255,255),((52,36,28),4,.86))) for s,e,j,x in 字幕]
def 仕上げ(t,o):
    if t<5.7:
        k=min(1,max(0,(t-.7)/.8))*min(1,max(0,(5.5-t)/.6))
        if k>0:o=載せる(載せる(o,題,k),題2,k)
    q=o
    for s,e,g in 字幕画:
        if s<=t<e:q=載せる(o,g,min(1,(t-s)/.15,(e-t)/.12+.05));break
    return o,q
if __name__=='__main__':
    v=sys.argv[1];os.makedirs(B+'書き出し',exist_ok=True)
    if len(sys.argv)>2:
        n=len(場面);r=-(-n//5);S=Image.new('RGB',(5*480,r*270))
        for i in range(n):
            t=場面[i][0]+(E_[i]-場面[i][0])*.7;S.paste(Image.fromarray(仕上げ(t,フレーム(t))[1][...,::-1]).resize((480,270),1),(i%5*480,i//5*270));ImageDraw.Draw(S).text((i%5*480+6,i//5*270+4),f'{場面[i][0]:.1f}',fill=(255,0,0))
        S.save(sys.argv[2],quality=88);sys.exit()
    p=[subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(F),'-i','-','-i',B+'音源/候補3_採用.wav','-af','volume=2.3dB','-map','0:v','-map','1:a','-c:v','h264_videotoolbox','-b:v','14M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','320k','-movflags','+faststart',B+f'書き出し/一行目にきみがいた_{x}_{v}.mp4'],stdin=subprocess.PIPE) for x in('字幕なし','日英字幕')]
    for i in range(round(T*F)):
        a,b=仕上げ(i/F,フレーム(i/F));p[0].stdin.write(a.tobytes());p[1].stdin.write(b.tobytes())
    for q in p:q.stdin.close();assert q.wait()==0
    print('完了',round(T*F),'コマ')
