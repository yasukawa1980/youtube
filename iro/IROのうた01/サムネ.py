"""本編サムネ（1280×720）。曲がった線と犬の顔が見えるE06に「まちがえた。」。"""
import os
from PIL import Image,ImageDraw,ImageFont,ImageFilter
B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/');O=B+'投稿用/';os.makedirs(O,exist_ok=True)
F='/System/Library/Fonts/ヒラギノ角ゴシック W%d.ttc'
def 作る(窓,大,xy,小,名):
    x,y,w=窓;i=Image.open(B+'絵/_合成/E06_線.png').convert('RGB');z=i.width/1664
    i=i.resize((1280,720),Image.LANCZOS,box=[v*z for v in (x,y,x+w,y+w*9/16)])
    m=Image.new('L',i.size,0);d=ImageDraw.Draw(m);f=ImageFont.truetype(F%9,大);g=ImageFont.truetype(F%8,小)
    b=d.textbbox(xy,'まちがえた。',font=f);d.rectangle((-60,b[1]-20,b[2]-20,760),fill=175)
    i=Image.composite(Image.new('RGB',i.size,(58,30,16)),i,m.filter(ImageFilter.GaussianBlur(45)))
    s=Image.new('L',i.size,0);e=ImageDraw.Draw(s);e.text(xy,'まちがえた。',font=f,fill=255,stroke_width=9,stroke_fill=255)
    i=Image.composite(Image.new('RGB',i.size,(58,30,16)),i,s.filter(ImageFilter.GaussianBlur(3)))
    d=ImageDraw.Draw(i);d.text(xy,'まちがえた。',font=f,fill=(255,252,244))
    tw=d.textlength('IROのうた',font=g);tx,ty=30,26
    d.rounded_rectangle((tx,ty,tx+tw+44,ty+小+26),(小+26)//2,fill=(243,238,227));d.text((tx+22,ty+(小+26)/2),'IROのうた',font=g,fill=(58,54,56),anchor='lm')
    i.save(O+名,quality=93);i.resize((168,95),Image.LANCZOS).save('%s'%(O+'../書き出し/サムネ168.png'));return i
if __name__=='__main__':print(作る((170,0,1494),150,(34,534),46,'一行目にきみがいた_サムネ.jpg').size)
