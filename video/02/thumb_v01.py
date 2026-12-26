"""第2話サムネイル。左＝昭和のマスター、右＝令和の澄子。/usr/bin/python3 thumb_v01.py"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1280,720; F="/System/Library/Fonts/ヒラギノ明朝 ProN.ttc"
def half(p,x,y,w,at):      # 元絵のx,yを画面のat,0へ。wは画面幅に入れる元絵の画素数
    im=Image.open(p).convert("RGB"); s=W/w; im=im.resize((round(im.width*s),round(im.height*s)),Image.LANCZOS)
    o=Image.new("RGB",(W,H)); o.paste(im,(round(at-x*s),round(-y*s))); return o
L=ImageEnhance.Brightness(half("絵/b02_toru.png",505,8,1010,330)).enhance(1.32)
R=ImageEnhance.Brightness(half("絵/c05_mado.png",425,75,800,965)).enhance(1.32)
m=Image.new("L",(W*2,H*2)); ImageDraw.Draw(m).polygon([(1340,0),(W*2,0),(W*2,H*2),(1220,H*2)],fill=255)
im=Image.composite(R,L,m.resize((W,H),Image.LANCZOS)); ImageDraw.Draw(im).line([(670,-4),(610,H+4)],fill=(255,244,226),width=5)
im.paste((16,10,14),(0,0),Image.linear_gradient("L").resize((W,H)).point(lambda v:max(0,v-120)))
def put(t,z,cx,by,st,glow):
    f=ImageFont.truetype(F,z,index=2); d=ImageDraw.Draw(im); b=d.textbbox((0,0),t,font=f,stroke_width=st); x=round(cx-(b[0]+b[2])/2); y=by-b[3]
    s=Image.new("L",im.size); ImageDraw.Draw(s).text((x,y+3),t,font=f,fill=255,stroke_width=st+glow,stroke_fill=255)
    im.paste((20,12,18),(0,0),s.filter(ImageFilter.GaussianBlur(glow))); ImageDraw.Draw(im).text((x,y),t,font=f,fill="white",stroke_width=st,stroke_fill=(26,14,20))
put("言わないで",236,640,706,14,12); put("昭和",92,120,118,8,6); put("令和",92,1160,118,8,6)
im.save("build/喫茶みずいろ_サムネ.jpg",quality=92)
o=Image.new("RGB",(1280,720),"white"); o.paste(im.resize((960,540)),(0,0)); o.paste(im.resize((336,189),Image.LANCZOS),(0,531)); o.paste(im.resize((168,94),Image.LANCZOS),(400,560)); o.save("build/thumb_check.jpg",quality=92)
