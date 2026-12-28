"""DOYO04　歌唱版v01に、歌声のフレーズに合わせた日本語字幕を追加。"""
import csv
from pathlib import Path
import shutil
import subprocess as sp
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
SOURCE = BASE/'映画版_v08_歌唱版_v01_めろう_20261229'
MOVIE = SOURCE/'赤とんぼ_映画版_v08_めろう歌唱版_v01.mp4'
STEM = '赤とんぼ_映画版_v08_めろう歌唱版_v02_歌詞字幕'
WORK = Path(__file__).resolve().parent/'DOYO04_赤とんぼ_映画版/_work/歌唱版_v02'
OUT = WORK/'納品'
WORK.mkdir(parents=True,exist_ok=True)
FF = ['ffmpeg','-hide_banner','-v','error','-nostdin','-xerror','-n']
FONT = next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))
RATE = 24
SPLIT = 3000  # 125s, a source IDR after the last lyric.
WIDTH,HEIGHT = 640,144
X,Y = 640,888
SIZE,SPACE = 52,5
WORDS = [
    ('夕焼け小焼けの','赤とんぼ','負われて見たのは','いつの日か'),
    ('山の畑の','桑の実を','小かごに摘んだは','まぼろしか'),
    ('十五でねえやは','嫁にゆき','お里のたよりも','絶えはてた'),
    ('夕焼け小焼けの','赤とんぼ','とまっているよ','竿の先'),
]
# Measured ends of the vocal phrases, before room decay.
ENDS = [(14.86,29.59),(45.58,60.28),(76.20,90.93),(106.87,121.54)]


def cues():
    with (SOURCE/'歌唱時刻_歌唱版_v01.csv').open(encoding='utf-8-sig') as f:
        starts = {(int(r['番']),int(r['音番号'])):float(r['開始秒_拍基準']) for r in csv.DictReader(f)}
    result = []
    for v,words in enumerate(WORDS,1):
        for j,n in enumerate((1,10,15,25)):
            t = starts[v,n]
            a = round(t*RATE) - (4 if j%2 else 6)
            if j%2:
                b = round((ENDS[v-1][j//2] + (.17 if j==1 else .36))*RATE)
                fade = (8,11 if j==1 else 14)
            else:
                b = round(starts[v,(10 if n==1 else 25)]*RATE)-4
                fade = (11,7)
            assert 0 <= a < b < SPLIT and (not result or result[-1][4] <= a)
            result.append((v,n,t,a,b,*fade,words[j]))
    return result


def stamp(frame):
    seconds,ms = divmod(round(frame*1000/RATE),1000)
    return f'00:{seconds//60:02}:{seconds%60:02},{ms:03}'


def titles(text):
    # Supersample the type and the two soft shadows. No strip behind the words.
    s = 3
    font = ImageFont.truetype(str(FONT),SIZE*s,index=2)
    assert font.getname()==('Hiragino Mincho ProN','W6')
    mask = Image.new('L',(WIDTH*s,HEIGHT*s))
    draw = ImageDraw.Draw(mask)
    for i,c in enumerate(text):
        x = (WIDTH/2 + (i-(len(text)-1)/2)*(SIZE+SPACE))*s
        draw.text((x,HEIGHT*s/2),c,255,font=font,anchor='mm')
    bbox = mask.getbbox()
    assert bbox and 60 < bbox[0] and bbox[2]<WIDTH*s-60
    mask = mask.resize((WIDTH,HEIGHT),Image.Resampling.LANCZOS)
    shade = mask.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(4.3))
    rim = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(1.05))
    def layer(rgb,m,k):
        img = Image.new('RGBA',mask.size,(*rgb,0))
        img.putalpha(m.point(lambda x:round(x*k)))
        return img
    result = Image.new('RGBA',mask.size)
    result.alpha_composite(layer((19,12,9),shade,.86),(0,3))
    result.alpha_composite(layer((20,13,10),rim,.74))
    result.alpha_composite(layer((255,249,232),mask,.985))
    return np.array(result)


def ease(x):
    x = max(0,min(1,x))
    return x*x*(3-2*x)


def frames():
    empty = bytes(WIDTH*HEIGHT*4)
    cursor = 0
    for verse,n,t,a,b,fi,fo,text in cues():
        for _ in range(cursor,a):
            yield empty
        img = titles(text)
        alpha = img[:,:,3].copy()
        full = img.tobytes()
        for i in range(a,b):
            f = ease((i-a+.5)/fi) * ease((b-i-.5)/fo)
            if f == 1:
                yield full
            else:
                img[:,:,3] = np.rint(alpha*f)
                yield img.tobytes()
        cursor = b
    for _ in range(cursor,SPLIT):
        yield empty


def preview():
    snaps = [3,13,21,28,40,47,63,74,80,87,103,117]
    board = Image.new('RGB',(2*544,6*306))
    for k,t in enumerate(snaps):
        cue = next(c for c in cues() if c[3]<=t*RATE<c[4])
        cmd=FF+['-ss',str(t),'-i',MOVIE,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-']
        img = Image.frombytes('RGB',(1920,1080),sp.check_output(cmd))
        label = Image.fromarray(titles(cue[-1]))
        img.paste(label,(X,Y),label)
        board.paste(img.resize((544,306),Image.Resampling.LANCZOS),((k%2)*544,(k//2)*306))
    board.save(WORK/'layout.jpg',quality=94)


def build():
    OUT.mkdir()
    (OUT/'字幕素材').mkdir()
    with (OUT/'字幕素材'/(MOVIE.stem+'.ja.srt')).open('x',encoding='utf-8') as srt, (OUT/'字幕時刻_歌唱版_v02.csv').open('x',encoding='utf-8-sig') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow('番 音番号 開始秒_拍基準 開始f 終了f除外 フェードインf フェードアウトf 字幕'.split())
        for i,c in enumerate(cues(),1):
            w.writerow(c)
            srt.write(f'{i}\n{stamp(c[3])} --> {stamp(c[4])}\n{c[-1]}\n\n')
    for source in [Path(__file__),SOURCE/'場面表_v08.csv',SOURCE/'歌唱時刻_歌唱版_v01.csv']:
        shutil.copyfile(source,OUT/source.name)
    cmd = FF+['-threads','4','-i',MOVIE,'-f','rawvideo','-pixel_format','rgba','-video_size',
              f'{WIDTH}x{HEIGHT}','-framerate','24','-i','pipe:0','-filter_complex',
              f'[0:v][1:v]overlay=x={X}:y={Y}:format=yuv420:shortest=1[v]',
              '-map','[v]','-frames:v',str(SPLIT),'-c:v','libx264','-threads','6',
              '-preset','veryfast','-crf','14','-pix_fmt','yuv420p','-colorspace','bt709',
              '-color_range','tv','-video_track_timescale','12288',WORK/'part1.mp4']
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for frame in frames():
            p.stdin.write(frame)
        p.stdin.close()
        assert p.wait()==0
    sp.run(FF+['-ss','125','-i',MOVIE,'-map','0:v:0','-c:v','copy',WORK/'part2.mp4'],check=True)
    listing=WORK/'parts.txt'
    listing.write_text("file 'part1.mp4'\nduration 125\nfile 'part2.mp4'\n")
    sp.run(FF+['-f','concat','-i',listing,'-i',MOVIE,'-map','0:v:0','-map','1:a:0',
               '-map_metadata','1','-c','copy','-movflags','+faststart',OUT/(STEM+'.mp4')],check=True)


if __name__ == '__main__':
    {'preview':preview,'build':build}[sys.argv[1]]()
