"""無地の看板に店名「喫茶みずいろ」を入れる。元絵は変えず 絵/店名入り/ へ別に保存。/usr/bin/python3 看板.py"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
F='/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
# 切り出し原点x,y・倍率・看板の正面の四隅（左上→右上→右下→左下）
S={'a01_yukimise':(300,120,.48,[(95,125),(350,97),(350,212),(98,228)]),
   'a02_kanban':(260,100,.8,[(48,97),(395,35),(395,187),(48,247)]),
   'c02_mise':(300,130,.48,[(90,102),(343,74),(343,192),(92,208)]),
   'd01_yukiasa':(300,130,.48,[(85,103),(342,76),(342,195),(88,214)]),
   'c01_ame':(380,170,.48,[(177,94),(393,82),(393,204),(177,210)]),
   'd04_ashiato':(230,40,.48,[(80,88),(333,68),(333,222),(82,232)]),
   'd03_te':(520,60,.125,[(25,385),(860,305),(860,590),(25,655)])}
W,H=1200,440; f=ImageFont.truetype(F,172); t='喫茶みずいろ'
m=Image.new('L',(W,H)); ImageDraw.Draw(m).text((W/2,H/2),t,font=f,anchor='mm',fill=255); m=np.array(m)
for n,(ox,oy,k,q) in S.items():
    im=cv2.imread(f'絵/{n}.png').astype('f'); h,w=im.shape[:2]
    q=np.float32([(ox+x*k,oy+y*k) for x,y in q])*4
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(W,0),(W,H),(0,H)]),q)
    a=cv2.resize(cv2.warpPerspective(m,M,(w*4,h*4),flags=cv2.INTER_AREA),(w,h),interpolation=cv2.INTER_AREA).astype('f')/255
    ink=im*np.float32([.42,.24,.17])           # 地の明暗を残した紺の塗り
    o=im*(1-a[...,None]*.92)+ink*a[...,None]*.92
    cv2.imwrite(f'絵/店名入り/{n}.png',np.clip(o,0,255).astype('uint8'))
