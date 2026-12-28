"""絵のフォルダを1枚の見本にする。一覧.py 出力.jpg 絵..."""
import sys,os
from PIL import Image,ImageDraw
P=sys.argv[2:];c=3 if len(P)<=9 else 4;w=660 if c==3 else 500;h=w*9//16;r=-(-len(P)//c);S=Image.new('RGB',(c*w,r*h))
for i,p in enumerate(P):
    S.paste(Image.open(p).convert('RGB').resize((w,h),1),(i%c*w,i//c*h));ImageDraw.Draw(S).text((i%c*w+5,i//c*h+3),os.path.basename(p)[:3],fill=(255,0,0),stroke_width=2,stroke_fill=(255,255,255))
S.save(sys.argv[1],quality=88)
