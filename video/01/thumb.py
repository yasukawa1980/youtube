"""サムネイル：絵_画風候補/thumb_base.png に「帰らぬ人へ」を載せて build/ に出す"""
from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open("絵_画風候補/thumb_base.png").convert("RGB").resize((1280,720),Image.LANCZOS)
f=None
for i in range(12):
    try: g=ImageFont.truetype("/System/Library/Fonts/ヒラギノ明朝 ProN.ttc",232,index=i)
    except Exception: break
    if g.getname()[1]=="W6" and "ProN" in g.getname()[0]: f=g;break
assert f,"明朝W6がない"
t="帰らぬ人へ";d=ImageDraw.Draw(im);b=d.textbbox((0,0),t,font=f,stroke_width=16)
x=(1280-(b[2]-b[0]))//2-b[0];y=704-b[3]
s=Image.new("L",im.size,0);ImageDraw.Draw(s).text((x,y+4),t,font=f,fill=255,stroke_width=24,stroke_fill=255)
im.paste((20,12,18),(0,0),s.filter(ImageFilter.GaussianBlur(14)))
d.text((x,y),t,font=f,fill="white",stroke_width=14,stroke_fill=(26,14,20))
im.save("build/サムネイル_v02.jpg",quality=92)
c=Image.new("RGB",(1280,830),"white");c.paste(im,(0,0));c.paste(im.resize((168,94),Image.LANCZOS),(20,728));c.save("build/サムネイル_v02_確認.png")
