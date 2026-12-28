"""線・犬の鉛筆画・手を紙に重ね、場面ごとの合成画（_合成/）を作る。元の絵は変えない。"""
import os,sys,glob
import cv2,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from 線 import 線,ノートへ,鉛筆,なめらか
from PIL import Image,ImageDraw,ImageFont
B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/');A=B+'絵/';K=B+'確認用の絵/';O=B+'絵/_合成/'
def 読(p):return cv2.imdecode(np.fromfile(p,np.uint8),1).astype(np.float32)
def 書(n,i):cv2.imencode('.png',np.clip(i,0,255).astype(np.uint8))[1].tofile(O+n+'.png')
W,H=1664,936
P1=読(A+'P1_鉛筆画.png')
紙=cv2.GaussianBlur(cv2.morphologyEx(P1,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27))),(0,0),5)
# 描き跡のしみを避け、手のない所は白い紙の絵（K3b）をそのまま使う
_k=読(A+'K3b_白い紙と消しゴム.png')
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32);_yy/=H;_xx/=W
_q=np.stack([np.ones_like(_xx),_xx,_yy,_xx*_yy,_xx**2,_yy**2],-1) # 手の下の明るさは、まわりの紙から滑らかに推し量る
_s=np.zeros((H,W),bool);_s[330:900,950:1640]=1;_s[520:,1230:]=0;_s[:, 860:1300]&=(cv2.GaussianBlur(_k,(0,0),3).min(2)>184)[:,860:1300]
_c=np.linalg.lstsq(_q[_s][::7],_k[_s][::7],rcond=None)[0]
紙=np.clip(_q@_c+(紙-cv2.GaussianBlur(紙,(0,0),12)),0,255)
_m=np.ones((H,W),np.float32);_m[590:,1300:]=0;_m=cv2.GaussianBlur(_m,(0,0),30)[...,None]
紙=_k*_m+紙*(1-_m)
def 線の層(w=9,割合=1.):
    i=鉛筆(Image.new('RGB',(W,H),(255,255,255)),線,w,割合);return np.asarray(i,np.float32)[...,::-1].min(2)/255
# 鉛筆画から、耳の線を除いた描き足し分だけを取り出す
g=P1.min(2);bg=cv2.morphologyEx(g,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(27,27)))
画=np.clip(g/cv2.GaussianBlur(bg,(0,0),4),0,1);画=np.where(画>.955,1,画/.97).clip(0,1)
耳m=np.zeros((H,W),np.uint8);cv2.polylines(耳m,[線.astype(np.int32)],False,255,22);画[耳m>0]=1;画[:,:120]=1;画[:14]=1;画[:,1500:]=1;画[720:]=1
画=1-(1-画)*1.25;画=画.clip(.2,1)
def 部分(x0,y0,x1,y1,l):o=np.ones_like(l);o[y0:y1,x0:x1]=l[y0:y1,x0:x1];return o
目=部分(620,140,850,300,画);鼻=部分(355,300,468,425,画)
耳線=線の層()
# 塗った鼻：鼻の輪郭の内側を鉛筆の濃さで埋める。光はひと粒
nm=np.zeros((H,W),np.uint8);cv2.ellipse(nm,(415,352),(42,33),-8,0,360,255,-1);nm=cv2.GaussianBlur(nm,(0,0),2.2).astype(np.float32)/255
r=np.random.RandomState(5).rand(H,W).astype(np.float32);r=cv2.GaussianBlur(r,(0,0),1);r=(r-r.mean())/r.std()
黒鼻=1-nm*np.clip(.76+.07*r,.5,.92)
hl=np.zeros((H,W),np.uint8);cv2.ellipse(hl,(402,338),(9,6),-20,0,360,255,-1);hl=cv2.GaussianBlur(hl,(0,0),1.3).astype(np.float32)/255
光鼻=黒鼻*(1-hl)+hl
全=耳線*画;塗=全*黒鼻;完=全*光鼻
層=lambda l:l[...,None]
def 手(n,矩形,消=None,足し=()):
    """紙の上の手を切り抜く（1=手）"""
    i=読(A+n);m=np.full((H,W),cv2.GC_PR_BGD,np.uint8);h=cv2.cvtColor(i.astype(np.uint8),cv2.COLOR_BGR2HSV)
    base=cv2.GaussianBlur(紙,(0,0),9);d=np.abs(cv2.cvtColor(i.astype(np.uint8),cv2.COLOR_BGR2LAB).astype(int)-cv2.cvtColor(base.clip(0,255).astype(np.uint8),cv2.COLOR_BGR2LAB)).astype(int)
    c=d[...,1]+d[...,2]
    x0,y0,x1,y1=矩形;m[:]=cv2.GC_BGD;m[y0:y1,x0:x1]=cv2.GC_PR_BGD
    m[(c>26)&(m==cv2.GC_PR_BGD)]=cv2.GC_PR_FGD;m[(c>45)&(m!=cv2.GC_BGD)]=cv2.GC_FGD
    if 消 is not None:cv2.fillPoly(m,[np.array(消,np.int32)],cv2.GC_FGD)
    for q in 足し:cv2.fillPoly(m,[np.array(q,np.int32)],cv2.GC_FGD)
    cv2.grabCut(i.astype(np.uint8),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
    f=((m==1)|(m==3)).astype(np.uint8);n_,lab,st,_=cv2.connectedComponentsWithStats(f)
    f=np.isin(lab,1+np.where(st[1:,4]>2500)[0]).astype(np.uint8)
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((9,9)))
    return i,cv2.GaussianBlur(f.astype(np.float32),(0,0),1.)
def 手を置く(手絵,m,dx,dy,l):
    """手を(dx,dy)動かして、絵lのある紙に置く。影は紙に落とす"""
    M=np.float32([[1,0,dx],[0,1,dy]]);sh=(cv2.GaussianBlur(手絵,(0,0),3)/cv2.GaussianBlur(紙,(0,0),3)).mean(2)
    lo=1-m;sh=cv2.GaussianBlur(np.clip(sh,0,1)*lo+m,(0,0),2)
    g=lambda x,v:cv2.warpAffine(x,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=v)
    sh=np.clip(sh/.97,0,1);sh[:,:130]=1;sh[:30]=1;s=g(sh,1);mm=g(m,0)[...,None];hh=cv2.warpAffine(手絵,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return 紙*層(s)*層(l)*(1-mm)+hh*mm
def 貼る(im,quad,l,高さ,覆=None,倍=1,濃=1.):
    """ノートの右ページ（左上・右上・右下・左下）へ、紙の絵を遠近をつけて貼る"""
    q=np.float32(quad)*倍;s=np.float32([[55,10],[1640,10],[1640,10+高さ],[55,10+高さ]])
    l=cv2.GaussianBlur(l,(0,0),1.2 if 倍==1 else .6);T=cv2.warpPerspective(l,cv2.getPerspectiveTransform(s,q),(im.shape[1],im.shape[0]),flags=cv2.INTER_AREA,borderValue=1)
    T=1-(1-T)*濃;o=im*層(T)
    if 覆 is not None:
        k=np.zeros(im.shape[:2],np.uint8);cv2.fillPoly(k,[np.int32(np.array(覆)*倍)],255);k=cv2.GaussianBlur(k,(0,0),1.2).astype(np.float32)[...,None]/255;o=o*(1-k)+im*k
    return o
if __name__=='__main__':
    os.makedirs(O,exist_ok=True)
    k1=cv2.cvtColor(np.asarray(鉛筆(Image.open(K+'K1_E06_手首とあご.png').convert('RGB'),ノートへ(線,(893,470),.52,(.99,-.12),(.28,.92)),5.5)),cv2.COLOR_RGB2BGR);書('E06_線',k1)
    書('紙_白',紙);書('紙_線',紙*層(耳線));書('紙_線_目',紙*層(耳線*目));書('紙_線_目鼻',紙*層(耳線*目*鼻));書('紙_全',紙*層(全));書('紙_塗',紙*層(塗));書('紙_完',紙*層(完))
    k3=読(A+'K3b_白い紙と消しゴム.png');書('K3b_線',k3*層(耳線))
    a,m=手('E14_描き足す手.png',(300,190,1664,936),[(960,480),(1300,560),(1664,720),(1664,936),(1250,930),(950,690)],[[(400,300),(560,215),(660,215),(700,260),(700,300),(940,460),(900,600),(700,540),(560,450),(420,400)],[(905,465),(1010,480),(960,680),(870,630)],[(345,405),(840,235),(850,250),(380,410)]])
    書('E14_目',手を置く(a,m,703-329,232-412,耳線*目));書('E14_目前',手を置く(a,m,703-329,232-412,耳線))
    書('E14_鼻',手を置く(a,m,400-329,366-412,耳線*目*鼻));書('マスクE14',cv2.merge([m*255]*3))
    a,m=手('E16_鼻を塗る手.png',(300,90,1664,936),[(1200,380),(1640,480),(1664,936),(1570,900),(1230,640)],[[(1130,340),(1215,320),(1290,350),(1190,570),(1105,545)]])
    書('E16_塗',手を置く(a,m,418-322,362-385,塗));書('マスクE16',cv2.merge([m*255]*3))
    a,m=手('E17_消しゴムの角.png',(345,210,1664,936),[(1010,700),(1230,680),(1480,800),(1570,936),(1000,936)])
    書('E17_触',手を置く(a,m,404-356,340-368,塗));書('マスクE17',cv2.merge([m*255]*3))
    書('E09_線',貼る(読(A+'E09_手が止まる.png'),[(578,495),(990,450),(1200,638),(795,712)],線の層(16),1050,[(816,548),(845,520),(870,440),(900,400),(1300,400),(1300,560),(1050,534),(960,562),(905,566),(848,593),(828,575)]))
    書('E15_全',貼る(読(A+'E15_絵と本物の犬.png'),[(406,607),(1331,483),(1618,845),(374,940)],全,1000))
    書('E19a_完',貼る(読(A+'E19a_ページに添える手.png'),[(782,440),(1003,452),(982,612),(725,598)],線の層(13)*画*光鼻,1500))
    書('E19_完',貼る(読(A+'E19_手のひらにあご.png'),[(777,440),(997,452),(975,612),(722,592)],線の層(13)*画*光鼻,1500))
    書('E08_線',貼る(読(A+'E08_目を閉じた犬_直し.png'),[(1533,187),(1800,200),(1790,285),(1500,262)],線の層(20),1500))
    # 最後の俯瞰は3倍で作る
    e=cv2.resize(読(A+'E20_最後の俯瞰.png'),None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4)
    e=貼る(e,[(762,146),(1082,137),(1106,530),(760,537)],線の層(11)*画*光鼻,1700,倍=3);書('E20_字なし',e)
    f=ImageFont.truetype(next(iter(glob.glob('/System/Library/Fonts/**/Klee.ttc',recursive=True)+glob.glob('/System/Library/AssetsV2/*/*/AssetData/Klee.ttc'))),70)
    c=Image.new('L',(e.shape[1],e.shape[0]),255);ImageDraw.Draw(c).text((880*3,322*3),'晴れ',font=f,fill=70,stroke_width=1,stroke_fill=70)
    t=np.asarray(c.rotate(1.2,center=(2700,990),fillcolor=255),np.float32)/255;t=cv2.GaussianBlur(t,(0,0),.8);rr=np.random.RandomState(9).rand(*t.shape).astype(np.float32);t=1-(1-t)*(.8+.25*cv2.GaussianBlur(rr,(0,0),1))
    e2=e*層(t);書('E20_晴れ',e2)
    h=なめらか(np.array([(868,398),(886,386),(910,380),(938,384),(962,394),(984,396),(1003,386)],float)*3,60)
    s=np.zeros((e.shape[0],e.shape[1]),np.uint8);v=np.zeros_like(s);n=len(h)
    for k in range(n-1): # 先へ行くほど細い
        a=int(1.25+2*np.sin(np.pi*(.12+.8*k/n))**.7)
        cv2.line(v,tuple(np.int32(h[k]*8)),tuple(np.int32(h[k+1]*8)),255 if a>1 else 235,a,cv2.LINE_AA,3)
        cv2.line(s,tuple(np.int32((h[k]+[2,5])*8)),tuple(np.int32((h[k+1]+[2,5])*8)),255,a,cv2.LINE_AA,3)
    s=cv2.GaussianBlur(s,(0,0),2.2).astype(np.float32)[...,None]/255*.45;v=cv2.GaussianBlur(v,(0,0),.6).astype(np.float32)[...,None]/255
    書('E20_毛',e2*(1-s)*(1-v)+np.float32([50,145,222])*v)
