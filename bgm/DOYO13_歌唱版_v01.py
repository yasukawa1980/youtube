"""DOYO13「どこかで春が」草川信童謠曲集 第一輯（白眉出版社、1923年）の旋律。映画用の新作詞・英訳。"""
from pathlib import Path
import csv,sys,json,hashlib,shutil,subprocess as sp,xml.etree.ElementTree as ET
import numpy as np
from scipy.io import wavfile
from scipy import signal
B=Path(__file__).resolve().parent
ROOT=B/'童謡_どこかで春が_映画版_v01'
W=ROOT/'_work/歌唱版_v01'
OUT=W/'仕上がり'
A=OUT/'音声素材'
S=OUT/'字幕素材'
for d in (A,S):d.mkdir(parents=True,exist_ok=True)
BASE=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/11_どこかで春が'
V3=BASE/'映画版_v03_20261231'
SRC=V3/'どこかで春が_映画版_v03.mp4'
INST=BASE/'映画版_v01_20261231/音声'
NAME='どこかで春が_映画版_v03_めろう歌唱版_v01'
SCORE=A/'doyo13_merrow_haru.musicxml'
RAW=SCORE.with_suffix('.wav')
MASTER=OUT/(NAME+'.wav')
MAIN=OUT/(NAME+'_日英字幕.mp4')
CLEAN=S/(NAME+'_歌詞字幕なし.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
SR=48000
F=24
N=3600
NS=N*2000
WORDS=[
('どこかで　春が','Somewhere, spring is playing','どこかでえはるが'),
('かくれんぼ','hide-and-seek.','かくれえんぼ'),
('ぽたんと　軒で','Drip! From the eaves,','ぽたんとおのきで'),
('呼んでるよ','it’s calling us.','よんでるうよ'),
('長靴　ふたつ','Two boots for me,','ながぐつうふたつ'),
('きみは　よっつ','four paws for you.','きみわよっつ'),
('ぽたんが　集まる','All those little drops','ぽたんがあつまる'),
('小川だね','meet here in the brook.','おがわだあね'),
('お耳が　ぴんと','Your ears prick up.','おみみがぴいんと'),
('お鼻が　くんくん','Your nose goes sniff, sniff.','おはながくんくん'),
('雪から　ちょこんと','Peeking through the snow,','ゆきからちょこんと'),
('ふきのとう','a butterbur bud!','ふきのおとお'),
('どこかで　春が','Somewhere, spring is playing','どこかでえはるが'),
('かくれんぼ','hide-and-seek.','かくれえんぼ'),
('つぼみが　ひとつ','One little plum bud','つぼみがあひとつ'),
('ほお　染めた','blushes pink.','ほおそめえた'),
('ただいま　ふたり','Home we come,','ただいまあふたり'),
('泥だらけ','both covered in mud.','どろだらあけ'),
('日なたに　しっぽが','A patch of sunshine,','ひなたにしっぽが'),
('ひとつ　ある','and one little tail.','ひとつあある'),
('おなかが　ぽかぽか','A toasty little tummy,','おなかがぽかぽか'),
('おひげも　ぽかぽか','toasty whiskers, too.','おひげもぽかぽか'),
('ここにも　春が','Here’s spring, too,','ここにもおはるが'),
('寝ていたね','fast asleep.','ねていたあね')]
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for x in iter(lambda:f.read(1048576),b''):h.update(x)
    return h.hexdigest()
def table(p,header,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header)
        w.writerows(rows)

import re
def score():
    e=ET.SubElement
    root=ET.Element('score-partwise',version='3.1')
    e(e(e(root,'part-list'),'score-part',id='P1'),'part-name').text='Voice'
    part=e(root,'part',id='P1')
    with (ROOT/'旋律時刻.csv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.DictReader(fp))
    lengths=[8,6,8,6,8,6,8,6,8,8,8,6]*2
    times=[];sub=[];idx=0
    for line,((ja,en,phone),length) in enumerate(zip(WORDS,lengths)):
        chars=re.findall(r'.[ゃゅょ]?',phone)
        assert len(chars)==length,(line,ja,chars,length)
        verse=1+line//12
        begin=float(rows[idx]['開始秒'])
        for kana in chars:
            r=rows[idx]
            assert int(r['周'])==verse
            onset=float(r['開始秒'])
            dur=float(r['音価秒'])
            times.append([verse,1+idx%86,onset,dur,kana,int(r['MIDI'])])
            idx+=1
        sub.append([verse,line+1,begin,round((begin-.20)*F),round((onset+dur+.24)*F),5,6,ja,en])
    for a,b in zip(sub,sub[1:]):
        if a[4]>=b[3]:a[4]=b[3]
    assert idx==len(rows)==172 and len(sub)==24
    # 前奏9拍、間奏6拍。歌唱後の余白を含めて150秒。
    bars=[3,3,3]+[2 if i in [2,6,10,14,22] else 4 for i in range(24)]+[4,2]+[2 if i in [2,6,10,14,22] else 4 for i in range(24)]+[4,3,3,3]
    clock=0
    idx=0
    for i,beats in enumerate(bars):
        m=e(part,'measure',number=str(i+1))
        if not i or beats!=bars[i-1]:
            attr=e(m,'attributes')
            if not i:
                e(attr,'divisions').text='480'
                e(e(attr,'key'),'fifths').text='3'
            time=e(attr,'time')
            e(time,'beats').text=str(beats)
            e(time,'beat-type').text='4'
            if not i:
                clef=e(attr,'clef')
                e(clef,'sign').text='G'
                e(clef,'line').text='2'
                direction=e(m,'direction',placement='above')
                met=e(e(direction,'direction-type'),'metronome')
                e(met,'beat-unit').text='quarter'
                e(met,'per-minute').text='80'
                e(direction,'sound',tempo='80')
        stop=clock+beats*2
        while clock<stop:
            n=e(m,'note')
            kana=None
            if idx>=172 or times[idx][2]>clock*.375:
                d=stop-clock
                e(n,'rest')
            else:
                _,_,t,dur,kana,p=times[idx]
                assert t==clock*.375
                d=round(dur/.375)
                pitch=e(n,'pitch')
                e(pitch,'step').text={1:'C',2:'D',4:'E',6:'F',9:'A',11:'B'}[p%12]
                if p%12 in (1,6):e(pitch,'alter').text='1'
                e(pitch,'octave').text=str(p//12-1)
                idx+=1
            e(n,'duration').text=str(d*240)
            e(n,'type').text={1:'eighth',2:'quarter',3:'quarter',4:'half',6:'half',8:'whole'}[d]
            if d in (3,6):e(n,'dot')
            if kana:e(e(n,'lyric',number='1'),'text').text=kana
            clock+=d
        assert clock==stop
    assert idx==172 and clock==400
    ET.indent(root)
    SCORE.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n'+ET.tostring(root,encoding='utf-8'))
    table(OUT/'歌唱時刻_歌唱版_v01.csv',['番','音番号','開始秒_拍基準','音価秒','発音','MIDI音高'],times)
    table(OUT/'字幕時刻_歌唱版_v01.csv',['番','句','開始秒_拍基準','開始f','終了f除外','フェードインf','フェードアウトf','日本語','英語'],sub)
    print(SCORE,sha(SCORE))
if __name__=='__main__' and sys.argv[1]=='score':score()

def db(a):return np.power(10.,a/20)
def level(x):
    a=sp.run(['ffmpeg','-hide_banner','-nostats','-f','f32le','-ac','2','-ar','48000','-i','-','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],input=x.astype('<f4').tobytes(),stderr=sp.PIPE,check=True).stderr.decode()
    return tuple(float(re.findall(k,a)[-1]) for k in [r'I:\s*([-0-9.]+) LUFS',r'Peak:\s*([-0-9.]+) dBFS'])

def load(p):
    sr,x=wavfile.read(p)
    assert sr==SR and x.dtype.kind=='i'
    return x.astype('f')/np.float32(2**(x.dtype.itemsize*8-1))
def store(p,x):
    assert x.shape==(NS,2) and np.max(np.abs(x))<8388608
    sp.run(FF+['-f','s32le','-ac','2','-ar','48000','-i','-','-c:a','pcm_s24le',p],input=(x.astype('<i4')<<8).tobytes(),check=True)
def smoothstep(t,a,b):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)
def record():
    from scipy.ndimage import uniform_filter1d
    dry=load(RAW)
    assert dry.shape==(NS,)
    x=signal.sosfilt(signal.butter(2,98,fs=SR,btype='highpass',output='sos'),dry)
    power=np.sqrt(np.maximum(uniform_filter1d(x*x,6720),1e-10))
    x*=db(-.46*np.maximum(0,20*np.log10(power)+18.5))
    # Proportional phrase balance. Soften the two high sections and the final cadence.
    rng=np.random.default_rng(1301)
    t=np.arange(len(x))/SR
    x*=db(np.interp(t,[0,14,16.48,17.2,26.98,27.72,38.2,47.4,48.6,59.8,60.7,67.5,70.4,75.6,85.5,86.2,97,107,117.5,129,129.7,136,139.5],
        [0,0,-1.5,.2,-1.,.35,.1,-.7,-1.25,-1.15,.2,-.35,-1.6,.28,-.8,0,.3,-.25,-1.55,-1.45,-.2,-.8,-3.2]))
    def room(early):
        rt=np.arange(round(1.8*SR))/SR
        ir=rng.normal(size=len(rt))*np.exp(-6.91*rt/1.64)*smoothstep(rt,.028,.092)
        ir=signal.sosfilt(signal.butter(2,[240,5900],'bandpass',fs=SR,output='sos'),ir)
        ir*=.145/np.linalg.norm(ir)
        for d,g in early:ir[round(d*SR)]+=g
        return signal.fftconvolve(x,ir)[:NS].astype('f')
    take=x.astype('f')[:,None]+np.column_stack([room([(.021,.078),(.041,.05),(.063,-.032)]),room([(.026,.073),(.036,.044),(.057,-.038)])])
    take*=db(-18.35-level(take)[0])
    return take

def backing():
    lead,back,drops=[load(INST/(s+'.wav')) for s in ['主旋律','伴奏','しずく']]
    t=np.arange(NS)/SR
    def passage(a,b):return smoothstep(t,a-.75,a)*smoothstep(t,b+.8,b)
    sung=passage(6.75,70.50)+passage(75.75,139.50)
    flute=passage(48.75,60.75)+passage(75.75,96.75)+passage(117.75,129.75)
    a=back*db(-1.7*sung[:,None])+lead*db(-8.3*sung[:,None]-2.2*flute[:,None])+drops*.88
    print('Vocal bed',level(a),flush=True)
    return a.astype('f')
START=[6.75,48.75,60.75,75.75,96.75,117.75]
def mix():
    v=record()
    a=backing()
    for i,j in zip([0,*START,139.5],[*START,139.5,N/F]):
        seg=slice(round(i*SR),round(j*SR))
        print(i,j,'accompaniment',level(a[seg]),'mix',level(a[seg]+v[seg]),flush=True)
    # Linked, short peak reduction with a look-ahead and a smooth return.
    from scipy.ndimage import maximum_filter1d,gaussian_filter1d
    peaks=np.max(np.abs(v+a).reshape(-1,48,2),axis=(1,2))
    target=np.minimum(1.,.720/np.maximum(.0001,maximum_filter1d(peaks,97)))
    gain=np.interp(np.arange(NS)/48,np.arange(len(target)),gaussian_filter1d(target,12))
    for track in (a,v):track*=gain[:,None]
    loud,peak=level(v+a)
    delta=min(-16.5-loud,-2.4-peak)
    print('gain',delta,'before',loud,peak)
    v=np.rint(v*(db(delta)*8388608)).astype('i4')
    a=np.rint(a*(db(delta)*8388608)).astype('i4')
    store(A/'歌声_全編.wav',v)
    store(A/'和楽器_全編.wav',a)
    store(MASTER,v+a)
    print('master',level((v+a)/8388608))

if __name__=='__main__' and sys.argv[1]=='mix':mix()

from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import cv2 as cv

import DOYO13_映画版_v02 as film
cv.setNumThreads(2)
JP=next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))
EN='/System/Library/Fonts/Supplemental/Georgia.ttf'
IVORY,GOLD=(255,249,232),(251,216,167)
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

# Keep the original title and end card. Append the vocal and lyric credit below the channel name.
@lru_cache(None)
def credit():
    return np.asarray(type_layer('歌　めろう　　映画版オリジナル歌詞',JP,31,2,0,GOLD))

def endcard(im,n):
    t=n/F
    if 137.5<t<149:
        smooth=film.film.smooth
        amount=smooth((t-137.5)/1.4)*smooth((149-t)/1.15)*smooth((150-t)/2)
        c=credit()
        h,w=c.shape[:2]
        x=459-w//2;y=537-h//2
        roi=im[y:y+h,x:x+w]
        alpha=c[:,:,3:].astype('f')*(amount/255)
        roi[:]=np.rint(roi*(1-alpha)+c[:,:,2::-1]*alpha)
    return im

def original():
    cmd=FF+['-i',SRC,'-map','0:v:0','-vf','scale=in_color_matrix=bt709','-pix_fmt','bgr24','-f','rawvideo','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        for n in range(N):
            yield np.frombuffer(bytearray(proc.stdout.read(1920*1080*3)),dtype=np.uint8).reshape(1080,1920,3)
        assert proc.stdout.read()==b'' and proc.wait()==0

@lru_cache(None)
def cues():
    with (OUT/'字幕時刻_歌唱版_v01.csv').open(encoding='utf-8-sig') as f:
        data=list(csv.reader(f))[1:]
    return [(int(r[3]),int(r[4]),int(r[5]),int(r[6]),r[7],r[8]) for r in data]

def stamp(n):
    sec,ms=divmod(round(n*1000/F),1000)
    return f'00:{sec//60:02}:{sec%60:02},{ms:03}'

def srt(col):
    blocks=[]
    for i,(a,b,fi,fo,ja,en) in enumerate(cues(),1):
        text={'ja':ja,'en':en,'ja-en':ja+'\n'+en}[col]
        blocks.append(f'{i}\n{stamp(a)} --> {stamp(b)}\n{text}\n')
    return '\n'.join(blocks)
def metadata():
    for col in ('ja','en','ja-en'):
        (S/f'歌詞字幕_歌唱版_v01.{col}.srt').write_text(srt(col))
    with (V3/'場面表_v03.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if r['動画'] and not r['動画'].startswith('../'):r['動画']='../'+V3.name+'/'+r['動画']
        r['動きと文字']=r['動きと文字'].replace('採用区間_v03.csv','採用区間_歌唱版_v01.csv')
        if r['ID']=='24':r['動きと文字']+='。歌・映画版オリジナル歌詞を明記'
        r['日英字幕の句番号']=','.join(str(i) for i,(a,b,*_) in enumerate(cues(),1) if int(r['開始F'])<b and int(r['終了F除外'])>a)
    table(OUT/'場面表_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])
    with (V3/'採用区間_v03.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if not r['素材'].startswith('../'):r['素材']='../'+V3.name+'/'+r['素材']
    table(OUT/'採用区間_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])

    lyrics='どこかで春が　春をみつけたのはだれ？　｜　映画版オリジナル歌詞・英訳\n'
    for i in range(0,len(WORDS),2):
        if i%12==0: lyrics+='\n'+str(i//12+1)+'番\n'
        a,b=WORDS[i:i+2]
        lyrics+=a[0]+'　'+b[0]+'\n'+a[1]+' '+b[1]+'\n'
    (OUT/'春をみつけたのはだれ_新作歌詞と英訳.txt').write_text(lyrics)

@lru_cache(64)
def label(text,english):
    x=type_layer(text,EN if english else JP,36 if english else 52,.7 if english else 5,0 if english else 2,IVORY)
    return np.asarray(x)
def caption(frame,n,levels=None):
    for a,b,fi,fo,ja,en in cues():
        if a<=n<b:
            alpha=film.film.smooth((n-a+1)/fi)*film.film.smooth((b-n)/fo)
            for text,c,english in [(ja,953,False),(en,1008,True)]:
                im=label(text,english)
                h,w=im.shape[:2]
                x=(1920-w)//2
                y=c-h//2
                assert 0<x and y+h<1080 and x+w<1920
                roi=frame[y:y+h,x:x+w]
                m=im[:,:,3:4].astype('f')*(alpha/255)
                roi[:]=np.rint(roi*(1-m)+im[:,:,2::-1]*m)
                if levels is not None and alpha>.9999:
                    gray=cv.cvtColor(roi,cv.COLOR_BGR2GRAY)
                    levels.append((n,int(english),float(gray[(im[:,:,3]>244)&(im[:,:,0]>224)].mean()-gray[(im[:,:,3]>175)&(im[:,:,0]<45)].mean())))
            break
    return frame


def check():
    metadata()
    cap=cv.VideoCapture(str(SRC))
    frames=[]
    for n in [168,310,781,1100,1365,1650,1980,2190,2660,3010,3140,3290,3420,3510]:
        cap.set(cv.CAP_PROP_POS_FRAMES,n)
        im=caption(endcard(cap.read()[1],n),n)
        frames.append(cv.resize(im,(512,288),interpolation=cv.INTER_AREA))
    cap.release()
    film.sheet(frames,W/'字幕確認.jpg',2)

def render():
    assert sha(SRC)==json.loads((ROOT/'検査結果_v03.json').read_text())[SRC.name]['sha256']
    metadata()
    track=W/'master.m4a'
    sp.run(FF+['-i',MASTER,'-c:a','aac','-b:a','256k','-movflags','+faststart',track],check=True)
    def enc(path):
        return sp.Popen(FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',track,
            '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
            '-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','12288','-c:v','libx264',
            '-threads','4','-preset','veryfast','-crf','14','-g','48','-c:a','copy','-movflags','+faststart',path],stdin=sp.PIPE)
    levels=[]
    with enc(CLEAN) as clean,enc(MAIN) as marked:
        for n,frame in enumerate(original()):
            if n%240==0:print(n/F,flush=True)
            im=endcard(frame,n)
            clean.stdin.write(memoryview(im))
            marked.stdin.write(memoryview(caption(im,n,levels)))
        clean.stdin.close()
        marked.stdin.close()
        assert clean.wait()==marked.wait()==0
    print('contrast',min(levels,key=lambda q:q[2]))
    (W/'contrast.json').write_text(json.dumps(levels))
    sp.run(FF+['-i',MAIN,'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','copy','-movflags','+faststart',PRE],check=True)
if __name__=='__main__' and sys.argv[1]=='check':check()
if __name__=='__main__' and sys.argv[1]=='build':render()

def verify():
    results={}
    for p in [SRC,MAIN,CLEAN,PRE]:
        v,a=film.probe(p,['-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels'])['streams']
        assert int(v['nb_frames'])==N and v['avg_frame_rate']=='24/1' and v['time_base']=='1/12288'
        assert float(v['duration'])==float(a['duration'])==N/F and float(a['start_time'])==0
        assert (v['width'],v['height'])==((960,540) if p==PRE else (1920,1080))
        assert a['sample_rate']=='48000' and a['channels']==2
        pts=sorted((x['pts'],x['duration']) for x in film.probe(p,['-select_streams','v:0','-show_entries','packet=pts,duration'])['packets'])
        assert pts==[(i*512,512) for i in range(N)]
        ac=film.probe(p,['-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256'])['packets']
        clock=[(x['pts'],x['dts'],x['duration']) for x in ac]
        if p==SRC:original=clock
        if p==MAIN:ref=ac
        assert clock==original and (p==SRC or ac==ref)
        sp.run(FF+['-i',p,'-map','0:v','-map','0:a','-f','null','-'],check=True)
        results[p.name]=dict(video=v,audio=a,sha256=sha(p),decode='OK',pts=len(pts),aac_packets=len(ac),packet_table=hashlib.sha256(json.dumps(ac).encode()).hexdigest())
        print(p.name,len(pts),len(ac),flush=True)
    master=load(MASTER)
    assert master.shape==(NS,2) and np.array_equal(master,load(A/'歌声_全編.wav')+load(A/'和楽器_全編.wav'))
    decoded=np.frombuffer(sp.check_output(FF+['-i',MAIN,'-f','f32le','-ac','2','-ar','48000','-']),dtype='<f4').reshape(-1,2)[:NS]
    lags={}
    for sec in [4,10,33,53,67,81,99,115,126,137,144]:
        i=sec*SR
        corr=signal.correlate(decoded[i-2400:i+SR*3+2400,0],master[i:i+SR*3,0],mode='valid')
        lags[sec]=int(np.argmax(corr))-2400
    print('lags',lags,flush=True)
    assert max(map(abs,lags.values()))<=1
    results['audio_check']=dict(samples=NS,stems_sum_exact=True,lag_samples_by_second=lags,wav_LUFS_dBTP=level(master),aac_LUFS_dBTP=level(decoded),files={p.name:sha(p) for p in [MASTER,*sorted(INST.glob("*.wav")),*sorted(A.glob('*.*'))]})
    rows=list(csv.DictReader((OUT/'場面表_歌唱版_v01.csv').open(encoding='utf-8-sig')))
    assert len(rows)==24 and all((int(r['開始F']),int(r['終了F除外']))==tuple(film.film.st[i:i+2]) for i,r in enumerate(rows))
    levels=np.array(json.loads((W/'contrast.json').read_text()))
    assert np.all(np.isfinite(levels)) and min(levels[:,2])>100
    for col in ('ja','en','ja-en'):assert (S/f'歌詞字幕_歌唱版_v01.{col}.srt').read_text()==srt(col)
    assert len(cues())==len(WORDS)==24
    for i,(a,b,fi,fo,j,e) in enumerate(cues()):
        assert (j,e)==WORDS[i][:2] and (i==0 or a>=cues()[i-1][1]) and 0<a<b<N
    mids=[(a+b)//2 for a,b,*_ in cues()]+[100,3432]
    scenes=[(int(r['開始F'])+int(r['終了F除外']))//2 for r in rows]
    edges=[int(r['開始F'])+d for r in rows[1:] for d in (-1,0,1)]
    details=[38,129,178,235,260,1039,1101,1146,1147,1204,1249,1258,1708,1946,2090,2134,2364,2396,2476,2534,3038,3172,3330,1602,1817,2088,2215,3348,3532,3550,3599]
    samples=set(mids+scenes+edges+details)
    frames={}
    caps=[cv.VideoCapture(str(p)) for p in (SRC,CLEAN,MAIN)]
    diff=[]
    err=[]
    for n in range(N):
        orig,clean,marked=[c.read()[1] for c in caps]
        if n<137.5*F:diff.append(cv.mean(cv.absdiff(cv.resize(orig,(480,270)),cv.resize(clean,(480,270))))[0:3])
        if n in samples:
            frames[n]=cv.resize(marked,(480,270),interpolation=cv.INTER_AREA)
            err.append(float(cv.absdiff(marked,caption(endcard(orig.copy(),n),n)).mean()))
    for c in caps:c.release()
    for key,indices,cols in [('歌詞',mids,3),('場面',scenes,4),('境界',edges,3),('詳細',details,4)]:
        film.sheet([frames[n] for n in indices],W/(key+'.jpg'),cols)
    results['checks']=dict(scenes=len(rows),cuts=len(edges)//3,cues=len(cues()),compared_against_render=len(err),worst_render_mae=max(err),v03_clean_frames=len(diff),v03_clean_mae=float(np.mean(diff)),v03_clean_max=float(np.max(np.mean(diff,axis=1))),min_text_shadow_luma_difference=float(levels[:,2].min()))
    print(results['checks'],results['audio_check'],flush=True)
    assert max(err)<10 and results['checks']['v03_clean_max']<4
    (OUT/'検査結果_歌唱版_v01.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()
