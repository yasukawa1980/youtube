"""サムネイル v08：左＝昭和の澄子(faceS)、右＝令和の澄子(tear)。A=文字だけ、B=時代の札つき。"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
W,H=1280,720
F="/System/Library/Fonts/ヒラギノ明朝 ProN.ttc"
def font(z):
    f=ImageFont.truetype(F,z,index=2);assert f.getname()==("Hiragino Mincho ProN","W6");return f
def crop(p,cx,top,w):            # cx,top,w は元絵の幅・高さに対する割合。縦横比は16:9の右左それぞれ同じ倍率
    im=Image.open(p).convert("RGB");iw,ih=im.size;s=W/(w*iw)
    im=im.resize((round(iw*s),round(ih*s)),Image.LANCZOS)
    return im,round(cx*im.width),round(top*im.height)
def half(p,cx,top,w,at):
    im,x,y=crop(p,cx,top,w);o=Image.new("RGB",(W,H));o.paste(im,(at-x,-y));return o
L=half("絵_差し替え/faceS.png",.50,.02,.93,335)
R=half("絵_差し替え/v03/tear.png",.555,0,.86,955)
L=ImageEnhance.Brightness(ImageEnhance.Color(L).enhance(.95)).enhance(1.05)
R=ImageEnhance.Brightness(ImageEnhance.Contrast(R).enhance(1.05)).enhance(1.22)
m=Image.new("L",(W*2,H*2),0);ImageDraw.Draw(m).polygon([(1340,0),(W*2,0),(W*2,H*2),(1220,H*2)],fill=255)
im=Image.composite(R,L,m.resize((W,H),Image.LANCZOS))
ImageDraw.Draw(im).line([(670,-4),(610,H+4)],fill=(255,244,226),width=5)
g=Image.linear_gradient("L").resize((W,H)).point(lambda v:max(0,v-135))
im.paste((16,10,14),(0,0),g)
def put(im,t,z,cx,by,st,glow):
    f=font(z);d=ImageDraw.Draw(im);b=d.textbbox((0,0),t,font=f,stroke_width=st)
    x=round(cx-(b[0]+b[2])/2);y=by-b[3]
    s=Image.new("L",im.size,0);ImageDraw.Draw(s).text((x,y+3),t,font=f,fill=255,stroke_width=st+glow,stroke_fill=255)
    im.paste((20,12,18),(0,0),s.filter(ImageFilter.GaussianBlur(glow)))
    ImageDraw.Draw(im).text((x,y),t,font=f,fill="white",stroke_width=st,stroke_fill=(26,14,20))
put(im,"帰らぬ人へ",232,640,708,14,12)
A=im.copy();B=im.copy()
put(B,"昭和",92,120,118,8,6);put(B,"令和",92,1160,118,8,6)
o=Image.new("RGB",(1300,560),"white")
for i,(n,k) in enumerate((("A",A),("B",B))):
    k.save(f"build/サムネイル_v08_{n}.jpg",quality=92)
    o.paste(k.resize((640,360),Image.LANCZOS),(5+i*650,5));o.paste(k.resize((336,189),Image.LANCZOS),(5+i*650,370));o.paste(k.resize((168,94),Image.LANCZOS),(360+i*650,370))
o.save("build/サムネイル_v08_比較.jpg",quality=92)
