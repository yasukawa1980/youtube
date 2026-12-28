"""DOYO04 portrait edits from the bilingual Merrow master. Times are 24fps, half-open."""
import csv,sys,subprocess as sp, shutil
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
cv.setNumThreads(3)
BASE = Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
V3=BASE/'映画版_v08_歌唱版_v03_めろう_日英字幕_20261229'
SRC=V3/'字幕素材/赤とんぼ_映画版_v08_めろう歌唱版_v03_歌詞字幕なし.mp4'
WAV=BASE/'映画版_v08_歌唱版_v01_めろう_20261229/赤とんぼ_映画版_v08_めろう歌唱版_v01.wav'
WORK=Path(__file__).resolve().parent/'DOYO04_赤とんぼ_映画版/_work/ショート_v01'
OUT=WORK/'完成'
EX=OUT/'編集素材'
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
with (V3/'場面表_v08.csv').open(encoding='utf-8-sig') as f:
    scenes={int(r['場面']):r for r in csv.DictReader(f)}
with (V3/'字幕時刻_歌唱版_v03.csv').open(encoding='utf-8-sig') as f:
    head,*lines=csv.reader(f)
names=['母と歩いた夕焼け','もう会えない母へ','今度は私が母になった']
offsets=[0,1472,2208]
verses=[1,3,4]
dur=[736,736,840]
# scene ID, output in/out, source in/out, framing centre (start, end).
# Stills taken from the clean master retain the v08 composite, with single-axis reframing.
edl=[
 [(6,0,182,10,192,.490,.504),
  (9,166,263,1212,1309,.425,.447),
  (1,249,371,11,133,.465,.456),
  (10,353,541,1343,1453,.231,.246),
  (15,521,736,2239,2386,.519,.522)],
 [(11,0,139,1501,1640,.382,.378),
  (12,125,272,1663,1810,.568,.587),
  (17,254,373,2604,2723,.735,.718),
  (13,351,542,1866,2004,.475,.507),
  (14,520,736,2040,2188,.358,.320)],
 [(19,0,132,2972,3104,.365,.344),
  (20,120,230,3137,3247,.509,.541),
  (21,216,371,3307,3462,.472,.472),
  (22,355,439,3489,3573,.395,.409),
  (16,423,577,2419,2573,.392,.376),
  (22,563,648,3488,3573,.803,.702),
  (23,634,756,3601,3676,.748,.425),
  (24,732,840,3717,3718,.694,.678)]
]
JP = next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))
EN = '/System/Library/Fonts/Supplemental/Georgia.ttf'
CAPS = '/System/Library/Fonts/Supplemental/Baskerville.ttc'
IVORY, GOLD = (255,249,232),(251,216,167)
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


def cues(i):
    for v,n,t,a,b,fi,fo,j,e in lines:
        if int(v)==verses[i]:
            yield int(a)-offsets[i],int(b)-offsets[i],int(fi),int(fo),j,e,n,round(float(t)-offsets[i]/24,6)

@lru_cache(None)
def title(j,e,credit):
    layer=Image.new('RGBA',(940,220))
    for y,txt,font,size,gap,idx,col in [
            (68,j,JP,74 if credit else 68,8 if credit else 4,0 if credit else 2,IVORY),
            (154,e,CAPS if credit else EN,37 if credit else 45,5 if credit else .7,0,GOLD if credit else IVORY)]:
        glyph=type_layer(txt,font,size,gap,idx,col)
        assert glyph.width<=880
        layer.alpha_composite(glyph,((940-glyph.width)//2,y-glyph.height//2))
    x,y,r,b=layer.getbbox()
    assert x and y and r<940 and b<220
    return np.asarray(layer)[:,:,[2,1,0,3]].copy()

def subtitle(pic,i,f):
    for a,b,fi,fo,j,e,*_ in list(cues(i))+([(748,836,18,24,'赤とんぼ','WHISPERS OF JAPAN')] if i==2 else []):
        if a<=f<b:
            g=title(j,e,a==748)
            alpha=g[:,:,3:4].astype('float32')*(smooth(min((f-a+.5)/fi,(b-f-.5)/fo))/255)
            y=958 if a==748 else 1270
            if i==2 and a==174:y=310
            if i==1 and a<361:y=1340
            roi=pic[y:y+220,42:982]
            roi[:]=roi+(g[:,:,:3].astype('float32')-roi)*alpha
            return

def src(s):
    return BASE/scenes[s]['映像素材'] if s==6 else SRC

def position(shot,f):
    s,a,b,p,q,left,right=shot
    t=(f-a)/(b-a-1)
    at=p+t*(q-p-1)
    return at,left+(right-left)*(smooth(t) if s!=23 else t)

def frame(im,cx):
    h,w=im.shape[:2]
    m=h/1920
    return cv.warpAffine(im,np.float64([[m,0,w*cx-540*m],[0,m,0]]),(1080,1920),
                         flags=cv.INTER_CUBIC|cv.WARP_INVERSE_MAP,borderMode=cv.BORDER_REPLICATE)

def blend(i,f,get):
    active=[s for s in edl[i] if s[1]<=f<s[2]]
    img=get(active[0],f)
    if len(active)==2:
        k=smooth((f-active[1][1]+.5)/(active[0][2]-active[1][1]))
        img=cv.addWeighted(img,1-k,get(active[1],f),k,0.)
    if f>=dur[i]-18:
        img=cv.convertScaleAbs(img,alpha=1-.70*smooth((f+1-dur[i]+18)/18))
    return img

def preview():
    readers={}
    def get(shot,f):
        at,cx=position(shot,f)
        path=str(src(shot[0]))
        if path not in readers:readers[path]=cv.VideoCapture(path)
        cap=readers[path]
        cap.set(1,round(at))
        return frame(cap.read()[1],cx)
    for i,fs in enumerate([[12,150,218,315,386,498,574,685],[26,106,200,311,412,492,558,690],
                           [15,108,170,271,347,399,494,576,627,664,717,779]]):
        tiles=[]
        for f in fs:
            pic=blend(i,f,get)
            subtitle(pic,i,f)
            tiles.append(cv.resize(pic,(207,368),interpolation=cv.INTER_AREA))
        cv.imwrite(str(WORK/f'check{i}.jpg'),np.vstack([np.hstack(tiles[k:k+4]) for k in range(0,len(fs),4)]))
        print('preview',i,flush=True)

if __name__=='__main__' and sys.argv[1]=='preview':
    WORK.mkdir(exist_ok=True,parents=True)
    preview()
def decoder(shot):
    s,a,b,p,q,_,_=shot
    w,h=(1280,720) if s==6 else (1920,1080)
    with sp.Popen(FF+['-threads','3','-ss',f'{p/24:.9f}','-i',str(src(s)),'-frames:v',str(q-p),
                      '-an','-vf','scale=in_color_matrix=bt709:in_range=tv,format=bgr24','-threads','2',
                      '-f','rawvideo','pipe:1'],stdout=sp.PIPE) as proc:
        def read():
            raw=proc.stdout.read(w*h*3)
            assert len(raw)==w*h*3,(s,len(raw))
            return np.frombuffer(raw,np.uint8).reshape(h,w,3)
        j=p
        im=read()
        nxt=read() if j+1<q else im
        for f in range(a,b):
            at,x=position(shot,f)
            while j<int(at):
                im=nxt
                j+=1
                nxt=read() if j+1<q else im
            t=at-j
            if t>1.e-6:
                crop=frame(cv.addWeighted(im,1-t,nxt,t,0),x)
            else:crop=frame(im,x)
            if f==b-1:assert proc.wait()==0
            yield crop

def cut_audio(i):
    rate,pcm=wavfile.read(WAV)
    assert rate==48000 and pcm.dtype==np.int32 and pcm.shape==(7750000,2)
    start=offsets[i]*2000
    x=pcm[start:start+736*2000].astype('float64')/(2**31)
    del pcm
    if i:
        x[:8640]*=np.sin(np.linspace(0,np.pi/2,8640))[:,None]**2
    if i==2:
        cross=20*2000
        tail=wavfile.read(WAV)[1][-(104*2000+cross):].astype('float64')/(2**31)
        t=np.linspace(0,np.pi/2,cross)[:,None]
        x[-cross:]=x[-cross:]*np.cos(t)+tail[:cross]*np.sin(t)
        x=np.vstack((x,tail[cross:]))
    else:
        x[-28000:]*=np.cos(np.linspace(0,np.pi/2,28000))[:,None]**2
    assert len(x)==dur[i]*2000 and np.abs(x).max()<1.
    out=EX/f'歌唱_{i+1:02}.wav'
    sp.run(FF+['-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','pcm_s24le',str(out)],
           input=x.astype('<f4').tobytes(),check=True)
    return out

def render(i):
    audio=cut_audio(i)
    name=f'赤とんぼ_ショート{i+1:02}_{names[i]}'
    def enc(out):
        return sp.Popen(FF+['-f','rawvideo','-pix_fmt','bgr24','-s','1080x1920','-framerate','24','-i','pipe:0',
                       '-i',str(audio),'-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p',
                       '-c:v','libx264','-threads','4','-crf','15','-preset','veryfast','-colorspace','bt709',
                       '-color_trc','bt709','-color_primaries','bt709','-color_range','tv',
                       '-video_track_timescale','12288','-c:a','aac','-b:a','256k','-movflags','+faststart',str(out)],
                       stdin=sp.PIPE)
    sources={s:decoder(s) for s in edl[i]}
    with enc(EX/(name+'_文字なし_v01.mp4')) as clean, enc(OUT/(name+'_日英_v01.mp4')) as main:
        for f in range(dur[i]):
            pic=blend(i,f,lambda s,f:next(sources[s]))
            clean.stdin.write(pic)
            subtitle(pic,i,f)
            main.stdin.write(pic)
            if f%240==0: print(i+1,f,flush=True)
        clean.stdin.close()
        main.stdin.close()
        assert main.wait()==clean.wait()==0
    print('done',i+1,flush=True)

if __name__=='__main__' and sys.argv[1]=='build':
    EX.mkdir(exist_ok=False,parents=True)
    for i in range(3):render(i)

def stamp(f):
    m=round(f*1000/24)
    return f'00:00:{m//1000:02},{m%1000:03}'

def metadata():
    with (OUT/'ショート場面表.csv').open('x',encoding='utf-8-sig',newline='') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(['作品','場面ID','映画版場面','開始f','終了f除外','前と重複f','素材','素材開始f','素材終了f除外','中心X開始比率','中心X終了比率','内容','本編元絵'])
        for i,shots in enumerate(edl):
            prev=0
            for j,(s,a,b,p,q,l,r) in enumerate(shots):
                assert a<=prev and b>prev
                table.writerow([i+1,f'{i+1}-{j+1:02}',s,a,b,prev-a,str(src(s).relative_to(BASE)),p,q,l,r,
                                scenes[s]['内容'] if s!=22 else ('二人の視線' if j==3 else '飛び立つ赤とんぼ'),
                                scenes[s]['元絵']])
                prev=b
            assert prev==dur[i]
    with (OUT/'ショート字幕時刻.csv').open('x',encoding='utf-8-sig',newline='') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(['作品','番','音番号','開始秒_拍基準','開始f','終了f除外','フェードインf','フェードアウトf','日本語','英語','日本語中心y','英語中心y'])
        for i in range(3):
            with (EX/f'ショート{i+1:02}.ja-en.srt').open('x',encoding='utf-8') as sub:
                for n,(a,b,fi,fo,j,e,k,t) in enumerate(cues(i),1):
                    y=310 if i==2 and a==174 else (1340 if i==1 and a<361 else 1270)
                    table.writerow([i+1,verses[i],k,t,a,b,fi,fo,j,e,y+68,y+154])
                    sub.write(f'{n}\n{stamp(a)} --> {stamp(b)}\n{j}\n{e}\n'+ ('\n' if n<4 else ''))
    shutil.copy2(__file__,OUT)

if __name__=='__main__' and sys.argv[1] in ('build','metadata'):
    metadata()
