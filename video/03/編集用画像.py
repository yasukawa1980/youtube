"""第3話の編集用画像。元絵は変えず、絵/編集用/ へ別名で保存。/usr/bin/python3 編集用画像.py"""
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent; O=R/'絵/編集用'; A,B,C,D='絵/A_風景小道具/','絵/B_昭和の人物/','絵/C_令和の人物/','絵/D_元日の再会/'
F='/System/Library/AssetsV2/com_apple_MobileAsset_Font8/81e879dcb4d596ab140f7cffcd5ccaaf8108519b.asset/AssetData/Klee.ttc'
MIN='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'; KG='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'; K3='/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc'
rng=np.random.default_rng(3)
def rd(p): im=cv2.imread(str(R/p)); assert im is not None,p; return im.astype('f')
def wr(n,im): cv2.imwrite(str(O/f'{n}.png'),np.clip(im,0,255).round().astype('uint8')); print(n)
def text(size,items):
    """items=(x,y,文字,書体,大きさ,番号)。中心合わせの文字の濃さ(0-1)"""
    m=Image.new('L',size); d=ImageDraw.Draw(m)
    for x,y,t,f,s,i in items: d.text((x,y),t,font=ImageFont.truetype(f,s,index=i),anchor='mm',fill=255)
    return np.array(m).astype('f')/255
def hand(a,amp,sig):
    """手書きのわずかな揺れと、インクのむら"""
    h,w=a.shape; dx,dy=[cv2.GaussianBlur(rng.normal(size=(h,w)).astype('f'),(0,0),sig) for _ in 'xy']; y,x=np.mgrid[:h,:w].astype('f')
    a=cv2.remap(a,x+dx/abs(dx).max()*amp,y+dy/abs(dy).max()*amp,cv2.INTER_LINEAR); n=cv2.GaussianBlur(rng.normal(size=(h,w)).astype('f'),(0,0),sig/3); return a*np.clip(.93+.10*n/n.std(),.72,1)
def warp(a,quad,shape):
    h,w=a.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32(quad)*4)
    b=cv2.warpPerspective(a,M,(shape[1]*4,shape[0]*4),flags=cv2.INTER_AREA); return cv2.resize(b,(shape[1],shape[0]),interpolation=cv2.INTER_AREA)
def ink(im,a,bgr,k=.92): a=a[...,None]*k; return im*(1-a)+im*np.float32(bgr)*a
def soft(shape,poly,s): m=np.zeros(shape[:2],'f'); cv2.fillPoly(m,[np.int32(poly)],1); return cv2.GaussianBlur(m,(0,0),s)[...,None]
def ell(shape,c,r,s): m=np.zeros(shape[:2],'f'); cv2.ellipse(m,c,r,0,0,360,1,-1); return cv2.GaussianBlur(m,(0,0),s)[...,None]
def gam(im,g,k=1.): return (np.clip(im,0,255)/255)**g*255*k
INK=(.20,.13,.12)
# 明るさ
wr('A02_明るく',gam(rd(A+'A02_v01.png'),.80,1.35))
im=rd(A+'A13_v01.png'); m=soft(im.shape,[(472,142),(868,140),(874,676),(470,678)],5); wr('A13_日焼け跡',im*(1+.20*m)+m*np.float32([8,6,3]))
# 月を消す：横の空を重ねる
im=rd(A+'A15_v01.png'); m=ell(im.shape,(773,107),(46,46),9); src=np.roll(im,150,1); lo=lambda z:cv2.GaussianBlur(z,(0,0),25); near=im.copy(); near[45:170,705:842]=src[45:170,705:842]
wr('A15_月なし',im*(1-m)+near*m)
# 宛名
card=text((400,592),[(200,150+i*140,c,F,112,1) for i,c in enumerate('澄子様')])
q11=[(492,134),(870,132),(883,670),(475,673)]; q21=[(492,135),(871,134),(884,672),(475,672)]
a=hand(card,1.6,14)
wr('A11_宛名',ink(rd(A+'A11_v01.png'),warp(a,q11,(941,1672)),INK)); wr('A21_宛名',ink(rd(A+'A21_v01.png'),warp(a,q21,(941,1672)),INK))
# 迎春（活字の印刷）
k=text((400,512),[(200,170,'迎',MIN,150,2),(200,345,'春',MIN,150,2)]); wr('A24_迎春',ink(rd(A+'A24_v01.png'),warp(k,[(630,74),(1024,74),(1051,602),(607,602)],(941,1672)),(.16,.13,.14)))
# 同じ筆跡の「春」。A26は縦、D09は同じ紙を右へ90度回した向き
spring=hand(text((600,600),[(300,300,'春',F,520,1)]),5,30)
im=rd(A+'A26_v01.png'); cx,cy,s=664,268,125; wr('A26_春',ink(im,warp(spring,[(cx-s,cy-s),(cx+s,cy-s),(cx+s,cy+s),(cx-s,cy+s)],im.shape),INK))
gold=im[80:150,772:846]/np.median(im[150:190,772:846],(0,1)); w=np.clip(1-gold[...,0:1]*1.0,0,1); g=np.ones_like(gold); e=np.zeros(gold.shape[:2],'f'); e[8:-8,8:-8]=1; e=cv2.GaussianBlur(e,(0,0),3)[...,None]; gold=g*(1-e)+gold*e
im=rd(D+'D09_v02.png'); old=rd(D+'D09_v01.png')
# 左上の折れ角を平らに戻す（指はそのまま）
yy,xx=np.mgrid[:941,:1672].astype('f'); hsv=cv2.cvtColor(im.astype('uint8'),cv2.COLOR_BGR2HSV); skin=((hsv[...,1]>62)).astype('uint8'); skin=cv2.dilate(cv2.morphologyEx(skin,cv2.MORPH_OPEN,np.ones((3,3),'uint8')),np.ones((3,3),'uint8'))
reg=np.zeros(im.shape[:2],'f'); cv2.fillPoly(reg,[np.int32([(612,146),(666,146),(633,177),(611,178)])],1); reg*=1-skin; reg=cv2.GaussianBlur(reg,(0,0),.8)[...,None]
paper=np.median(im[150:170,850:900],(0,1))*.965; im=im*(1-reg)+(paper+rng.normal(0,1.2,im.shape[:2]+(1,)).astype('f'))*reg
# 右上へ同じ形の折れ角（v01の実物の折れを移す）
x0,y0,x1,y1=1196,136,1262,196; z=np.zeros(im.shape[:2],'f'); cv2.fillPoly(z,[np.int32([(1203,138),(1258,138),(1258,192),(1246,192)])],1); z=cv2.GaussianBlur(z,(0,0),1.5)[...,None]; im=im*(1-z)+old*z
# 指跡を右へ90度回して右下へ
gr=cv2.resize(np.rot90(gold,-1).copy(),None,fx=1.1,fy=1.1,interpolation=cv2.INTER_CUBIC); h,w=gr.shape[:2]; gx,gy=1201-w//2,516-h//2; im[gy:gy+h,gx:gx+w]*=gr
s=137; cx,cy=1034,357; im=ink(im,warp(np.rot90(spring,-1).copy(),[(cx-s,cy-s),(cx+s,cy-s),(cx+s,cy+s),(cx-s,cy+s)],im.shape),INK); wr('D09_春',im)
# スマホの入力文
S='仕事が決まったら'
for n in range(9):
    im=rd(A+'A20_v01.png'); W,H=498,1078
    p=Image.new('RGB',(W,H),(236,242,247)); d=ImageDraw.Draw(p); d.rectangle((0,0,W,150),fill=(222,230,238)); d.text((W/2,92),'澄子',font=ImageFont.truetype(KG,46,index=0),anchor='mm',fill=(40,50,64))
    d.rounded_rectangle((22,300,W-22,410),26,fill='white',outline=(170,184,198),width=3); f=ImageFont.truetype(K3,50,index=0); d.text((42,355),S[:n],font=f,anchor='lm',fill=(28,34,44)); x=46+f.getlength(S[:n]); d.rectangle((x,328,x+4,382),fill=(40,120,210))
    ov=warp(np.array(p)[:,:,::-1].astype('f'),[(712,30),(961,30),(961,569),(712,569)],im.shape); white=(im.min(2)>205).astype('f'); white=cv2.erode(cv2.morphologyEx(white,cv2.MORPH_OPEN,np.ones((5,5))),np.ones((3,3)))
    box=np.zeros_like(white); box[24:575,708:966]=1; a=cv2.GaussianBlur(white*box,(0,0),1)[...,None]; wr(f'A20_入力{n}',im*(1-a)+ov*(im/255)*a)
# 店名
sign=text((1200,440),[(600,220,'喫茶みずいろ',KG,172,0)]); q=[(344,182),(467,167),(467,215),(344,230)]
for n,p,g,k in (('A28_店名',A+'A28_v01.png',.74,1.12),('C16_店名',C+'C16_v01.png',.80,1.10)):
    im=ink(rd(p),warp(sign,q,(941,1672)),(.30,.20,.16),.95); m=soft(im.shape,q,4); im=im*(1+.45*m); wr(n,gam(im,g,k))
# 窓の反射だけ少し明るく
for n,p,c in (('C07_反射',C+'C07_v01.png',(1350,400)),('窓_反射','絵/確認用/reiwa_R1_窓_v01.png',(1310,400))):
    im=rd(p); m=ell(im.shape,c,(250,330),45); wr(n,im*(1-m)+gam(im,.80,1.12)*m); f=(slice(300,520),slice(c[0]-160,c[0]-20)); print('  反射の平均',im[f].mean().round(1),'→',(im*(1-m)+gam(im,.80,1.12)*m)[f].mean().round(1))
# 店内：窓の雨筋を消す
im=rd('../02/絵/c10_akari.png'); win=soft(im.shape,[(1082,120),(1664,60),(1664,560),(1480,560),(1480,410),(1085,395)],3); blue=np.clip((im[...,0]-im[...,2]-4)/14,0,1)[...,None]*win; bl=cv2.GaussianBlur(im,(0,0),sigmaX=11,sigmaY=5)*.42
wr('c10_akari_雨なし',gam(im*(1-blue)+bl*blue,.92,1.08))
# 元日の朝の色へ
def dawn(im,k,b): g=cv2.cvtColor(np.clip(im,0,255).astype('uint8'),cv2.COLOR_BGR2GRAY).astype('f')[...,None]; return (im*.62+g*.38)*np.float32(b)*k
wr('d01_yukiasa_夜明け前',dawn(rd('../02/絵/店名入り/d01_yukiasa.png'),.66,(1.16,.98,.84)))
wr('R2_朝',dawn(rd('../01/絵_差し替え/v05/R2.png'),1.0,(1.10,.99,.90))*.35+rd('../01/絵_差し替え/v05/R2.png')*.60)
