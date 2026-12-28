"""DOYO04 歌唱版v03. Render new credits from original scene sources and add paired captions."""
import csv
from functools import lru_cache
import hashlib
from pathlib import Path
import shutil
import subprocess as sp
import sys

import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent/'DOYO04_赤とんぼ_映画版'
WORK = ROOT/'_work/歌唱版_v03'
OUT = WORK/'納品'
ASSETS = OUT/'字幕素材'
BASE = Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
V1 = BASE/'映画版_v08_歌唱版_v01_めろう_20261229'
V2 = BASE/'映画版_v08_歌唱版_v02_めろう_歌詞字幕_20261229'
SRC = V1/'赤とんぼ_映画版_v08_めろう歌唱版_v01.mp4'
NAME = '赤とんぼ_映画版_v08_めろう歌唱版_v03'
CLEAN = ASSETS/(NAME+'_歌詞字幕なし.mp4')
MAIN = OUT/(NAME+'_日英字幕.mp4')
JP = next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))
EN = '/System/Library/Fonts/Supplemental/Georgia.ttf'
CAPS = '/System/Library/Fonts/Supplemental/Baskerville.ttc'
IVORY, GOLD = (255,249,232),(251,216,167)
FF = ['ffmpeg','-v','error','-nostdin','-n','-xerror']
ENC = ['-c:v','libx264','-threads','5','-preset','veryfast','-pix_fmt','yuv420p',
       '-colorspace','bt709','-color_range','tv','-video_track_timescale','12288']
# English wording is divided at the same musical points as the 16 Japanese phrases.
LINES = [
    'In the glow of sunset', 'A red dragonfly',
    'She carried me on her back', 'How long ago was that?',
    'In the fields up on the hill', 'The mulberries',
    'I gathered in my little basket…', 'Was it all a dream?',
    'At fifteen, my nursemaid', 'Went away to be married',
    'Even the letters from home', 'Stopped coming',
    'In the glow of sunset', 'A red dragonfly',
    'Rests so still', 'At the tip of a bamboo pole',
]
# x, y, size, tracking, font, weight index, colour, text, in, out, fade-in, fade-out
CARDS = [
    (351,502,124,11,JP,0,IVORY,'赤とんぼ',19.2,24.9,1.,.9),
    (351,639,39,6.5,CAPS,0,GOLD,'RED DRAGONFLY',19.2,24.9,1.,.9),
    (960,758,40,9,CAPS,0,GOLD,'WHISPERS OF JAPAN',155.,160.65,.85,.92),
    (960,825,35,2,JP,0,IVORY,'作詞　三木露風　　作曲　山田耕筰　　歌　めろう',155.,160.65,.85,.92),
    (960,909,43,2,JP,0,IVORY,'心に残りましたら、チャンネル登録と高評価をお願いします',155.46,160.65,.76,.92),
    (960,977,34,.55,EN,0,IVORY,'If this song touched your heart, please like and subscribe.',155.46,160.65,.76,.92)
]
W,H = 1024,166
OX,OY = (1920-W)//2,900
with (V2/'字幕時刻_歌唱版_v02.csv').open(encoding='utf-8-sig') as f:
    HEADER,*ROWS = csv.reader(f)
assert len(ROWS)==len(LINES)==16

def smooth(x):
    x=max(0.,min(1.,x))
    return x*x*(3-2*x)


@lru_cache(maxsize=48)
def type_layer(text,font,size,tracking,idx,colour):
    # Supersample and centre on the visible ink. Keep a soft dark rim over the snow and sky.
    s=3
    face=ImageFont.truetype(str(font),s*size,index=idx)
    widths=[face.getlength(c) for c in text]
    canvas=Image.new('L',(int(sum(widths)+s*tracking*len(text)+size*s*2),size*s*3))
    draw=ImageDraw.Draw(canvas)
    x=size*s
    for c,w in zip(text,widths):
        draw.text((x,1.5*size*s),c,255,font=face,anchor='lm')
        x+=w+tracking*s
    ink=canvas.crop(canvas.getbbox())
    ink=ink.resize((round(ink.width/s),round(ink.height/s)),Image.Resampling.LANCZOS)
    mask=Image.new('L',(ink.width+48,ink.height+48))
    mask.paste(ink,(24,24))
    result=Image.new('RGBA',mask.size)
    def layer(rgb,m,k,dy=0):
        part=Image.new('RGBA',mask.size,(*rgb,0))
        part.putalpha(m.point(lambda v:round(k*v)))
        result.alpha_composite(part,(0,dy))
    layer((17,11,9),mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4.3)),.88,3)
    layer((19,13,9),mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.05)),.76)
    layer(colour,mask,.993)
    return result


@lru_cache(maxsize=16)
def caption(i):
    result=Image.new('RGBA',(W,H))
    for y,txt,font,size,gap,idx in [(953,ROWS[i][-1],JP,52,5,2),(1008,LINES[i],EN,36,.7,0)]:
        label=type_layer(txt,font,size,gap,idx,IVORY)
        assert label.width<W
        result.alpha_composite(label,((W-label.width)//2,y-OY-label.height//2))
    x0,y0,x1,y1=result.getbbox()
    assert x0>0 and x1<W and y0>0 and y1<H
    return result


@lru_cache(maxsize=1)
def scenes():
    args=sys.argv[:]
    sys.path.insert(0,str(ROOT))
    import 映像 as v
    sys.argv[:]=args
    return v


def card(n):
    v=scenes()
    t=n/24
    if n<1000:
        e=v.EDL[3]
        frame,_=v.cam(v.v2.original['face'],e,t)
        v.base.pollen(frame,t,3,e[7])
    else:
        frame=v.scene(v.EDL[23],t)
    for cx,cy,sz,spc,font,index,col,txt,a,b,fi,fo in CARDS:
        op=smooth((t-a)/fi)*smooth((b-t)/fo)
        if op<=0:continue
        label=np.asarray(type_layer(txt,font,sz,spc,index,col))
        h,w=label.shape[:2]
        x,y=cx-w//2,cy-h//2
        assert x>=0 and y>=0 and x+w<=1920 and y+h<=1080
        area=frame[y:y+h,x:x+w]
        m=label[:,:,3:4].astype('f')*(op/255.)
        area[:]=np.rint(area*(1-m)+label[:,:,2::-1]*m)
    d=v.S((161.3-t)/1.3)
    return cv.convertScaleAbs(frame,alpha=d) if d<1 else frame


def preview():
    board=Image.new('RGB',(1440,405*3))
    for k,t in enumerate([21,40,57,80,103,158]):
        if t in (21,158):
            img=Image.fromarray(cv.cvtColor(card(24*t),cv.COLOR_BGR2RGB))
        else:
            buf=sp.check_output(FF+['-ss',str(t),'-i',SRC,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
            img=Image.frombytes('RGB',(1920,1080),buf)
        for i,r in enumerate(ROWS):
            if int(r[3])<=24*t<int(r[4]):
                label=caption(i)
                img.paste(label,(OX,OY),label)
        board.paste(img.resize((720,405),Image.Resampling.LANCZOS),((k%2)*720,k//2*405))
    board.save(WORK/'preview.jpg',quality=95)
    for i in range(16):caption(i)


def stamp(n):
    seconds,ms=divmod(round(n*1000/24),1000)
    return f'00:{seconds//60:02}:{seconds%60:02},{ms:03}'


def metadata():
    ASSETS.mkdir(parents=True)
    for p in [Path(__file__),V1/'場面表_v08.csv',V1/'歌唱時刻_歌唱版_v01.csv']:
        shutil.copyfile(p,OUT/p.name)
    with (OUT/'字幕時刻_歌唱版_v03.csv').open('x',encoding='utf-8-sig') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(HEADER[:-1]+['日本語','英語'])
        for row,en in zip(ROWS,LINES):w.writerow(row+[en])
    for lang in ['ja','en','ja-en']:
        cues=[]
        for i,(row,en) in enumerate(zip(ROWS,LINES),1):
            a,b=map(int,row[3:5])
            text={'ja':row[-1],'en':en,'ja-en':row[-1]+'\n'+en}[lang]
            cues.append(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}')
        (ASSETS/f'歌詞字幕_歌唱版_v03.{lang}.srt').write_text('\n\n'.join(cues)+'\n',encoding='utf-8')


def copied_part(src,a,b,path):
    sp.run(FF+['-ss',f'{a/24:.9f}','-i',src,'-map','0:v:0','-frames:v',str(b-a),'-c:v','copy',path],check=True)


def changed_part(a,b,path):
    # Only the two full-opacity, single-scene ranges contain the original burned-in cards.
    dec=FF+['-ss',f'{a/24:.9f}','-i',SRC,'-map','0:v:0','-frames:v',str(b-a),
            '-vf','scale=in_color_matrix=bt709:in_range=tv,format=bgr24','-f','rawvideo','pipe:1']
    enc=FF+['-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','24','-i','pipe:0',
            '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',*ENC,'-crf','12',path]
    with sp.Popen(dec,stdout=sp.PIPE) as source, sp.Popen(enc,stdin=sp.PIPE) as dest:
        for n in range(a,b):
            buf=source.stdout.read(1920*1080*3)
            assert len(buf)==1920*1080*3
            if 456<=n<603 or n>=3718:
                buf=memoryview(card(n))
            dest.stdin.write(buf)
        dest.stdin.close()
        assert source.wait()==0 and dest.wait()==0


def join(parts,out,listing):
    path=WORK/listing
    path.write_text(''.join(f"file '{p.name}'\nduration {n/24:.9f}\n" for p,n in parts))
    sp.run(FF+['-f','concat','-i',path,'-i',SRC,'-map','0:v:0','-map','1:a:0',
               '-map_metadata','1','-c','copy','-movflags','+faststart',out],check=True)


def clean():
    assert not OUT.exists()
    assert hashlib.sha256(SRC.read_bytes()).hexdigest()=='54b0107351060bf0cf4843af8a4184a8745f3f2c1558a9df6ee3c28417fdbbd7'
    metadata()
    parts=[]
    for a,b in [(0,250),(250,750),(750,3500),(3500,3875)]:
        path=WORK/f'card_{a}.mp4'
        if a in (250,3500):
            changed_part(a,b,path)
        else:
            copied_part(SRC,a,b,path)
        print('complete',a,b,flush=True)
        parts.append((path,b-a))
    join(parts,CLEAN,'clean.txt')


def frames():
    empty=bytes(W*H*4)
    cursor=0
    for i,row in enumerate(ROWS):
        a,b,fi,fo=map(int,row[3:7])
        assert cursor<=a<b<3000
        for _ in range(cursor,a):yield empty
        img=np.array(caption(i))
        alpha=img[:,:,3].copy()
        full=img.tobytes()
        for n in range(a,b):
            f=smooth((n-a+.5)/fi)*smooth((b-n-.5)/fo)
            if f==1:yield full
            else:
                img[:,:,3]=np.rint(alpha*f)
                yield img.tobytes()
        cursor=b
    for _ in range(cursor,3000):yield empty


def subbed():
    first=WORK/'lyrics.mp4'
    last=WORK/'coda.mp4'
    cmd=FF+['-threads','4','-i',CLEAN,'-f','rawvideo','-pixel_format','rgba','-video_size',
            f'{W}x{H}','-framerate','24','-i','pipe:0','-filter_complex',
            f'[0:v][1:v]overlay=x={OX}:y={OY}:format=yuv420:shortest=1[v]',
            '-map','[v]','-frames:v','3000',*ENC,'-crf','14',first]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for data in frames():proc.stdin.write(data)
        proc.stdin.close()
        assert proc.wait()==0
    copied_part(CLEAN,3000,3875,last)
    join([(first,3000),(last,875)],MAIN,'full.txt')


if __name__=='__main__':
    WORK.mkdir(parents=True,exist_ok=True)
    mode=sys.argv[1]
    if mode=='preview':preview()
    if mode in ('clean','build'):clean()
    if mode in ('subbed','build'):subbed()
