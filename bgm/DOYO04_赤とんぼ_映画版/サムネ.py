"""赤とんぼ映画版のサムネイル。場面21の絵＋「母と歩いた道」。/usr/bin/python3 サムネ.py"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np,glob
im=Image.open('絵/s21_michi.png').convert('RGB')
w=1290;x,y=395,150;im=im.crop((x,y,x+w-21,y+int(w*9/16)-12)).resize((1280,720),Image.LANCZOS)
im=ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.12)).enhance(1.06)
a=np.asarray(im).astype('f');yy,xx=np.mgrid[:720,:1280]
g=np.exp(-((xx-560)/420)**2-((yy+40)/300)**2)[...,None]*np.array([120,70,20]);a=255-(255-a)*(255-g)/255   # 夕日の光
a*=(1-.50*np.clip((xx-600)/260,0,1))[...,None]
im=Image.fromarray(np.uint8(np.clip(a,0,255))).convert('RGBA')
F=glob.glob('/System/Library/Fonts/*明朝*')[0]
def f(s):
    for i in range(6):
        t=ImageFont.truetype(F,s,index=i)
        if 'W6' in t.getname()[1] and 'ProN' in t.getname()[0]:return t
    return ImageFont.truetype(F,s,index=2)
L=Image.new('RGBA',im.size);d=ImageDraw.Draw(L)
d.text((950,205),'母と',font=f(190),fill=(255,248,226),anchor='mm');d.text((950,410),'歩いた道',font=f(150),fill=(255,248,226),anchor='mm')
d.line((690,520,1210,520),fill=(255,205,130),width=3);d.text((950,585),'赤とんぼ',font=f(78),fill=(255,205,130),anchor='mm')
sh=Image.new('RGBA',im.size,(0,0,0,0));sh.putalpha(L.split()[3].filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(12)).point(lambda v:min(255,int(v*1.5))))
im=Image.alpha_composite(Image.alpha_composite(im,sh),L).convert('RGB');im.save('work/サムネイル.jpg',quality=93)
o=Image.new('RGB',(1280+340,720));o.paste(im,(0,0));o.paste(im.resize((168,94),Image.LANCZOS),(1340,40));o.paste(im.resize((320,180),Image.LANCZOS),(1290,180));o.save('work/t2.jpg')
