"""DOYO12 いちばんの足あと. New words, project melody and existing v04 edit."""
from pathlib import Path
import csv,sys,json,hashlib,shutil,subprocess as sp,xml.etree.ElementTree as ET
import numpy as np
from scipy.io import wavfile
from scipy import signal
B=Path(__file__).resolve().parent
W=B/'童謡_雪_映画版_v01/_work/歌唱版_v01'
OUT=W/'仕上がり'
A=OUT/'音声素材'
S=OUT/'字幕素材'
for d in (A,S):d.mkdir(parents=True,exist_ok=True)
BASE=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/10_雪'
V4=BASE/'映画版_v04_20261230'
SRC=V4/'雪_映画版_v04.mp4'
INST=BASE/'映画版_v01_20261230/音声/雪_映画版_v01.wav'
NAME='雪_映画版_v04_めろう歌唱版_v01'
SCORE=A/'doyo12_merrow_firsttracks.musicxml'
RAW=SCORE.with_suffix('.wav')
MASTER=OUT/(NAME+'.wav')
MAIN=OUT/(NAME+'_日英字幕.mp4')
CLEAN=S/(NAME+'_歌詞字幕なし.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
SR=48000
F=24
N=3738
NS=N*2000
DATA=BASE/'映画版_v04_歌唱版_v01_めろう_日英字幕_20261231/制作資料'
if not (B/'doyokit/engine.py').exists():sys.path.insert(0,str(DATA))
from doyokit import notation,engine
if (B/'DOYO02_冬の童謡/songs.py').exists():
    from DOYO02_冬の童謡.songs import YUKI,YUKI_CH
else:
    YUKI,YUKI_CH=json.loads((DATA/'雪_既存旋律と和音.json').read_text())
notes,bars=notation.parse(YUKI,2)
song=notation.song('雪',notes,notation.chords(YUKI_CH,2),2,bars*2)
beat,period=engine.timeline(song,56)
START=[.62+period-beat(28)+i*(period+.9) for i in range(4)]
WORDS=[
('ねえ　起きてる？','Psst… are you awake?','ね え お き て る'),
('雪だよ　ほら','Look, it’s snowing!','ゆ き だ よ ほ ら'),
('靴をそろえ','My boots, side by side,','く つ お そ ろ え'),
('足をそろえ','your paws, side by side.','あ し お そ ろ え'),
('いちばん　はじめに','Who’ll be the very first','い ち ば ん は じ め に'),
('雪を踏むのは','to step in the snow?','ゆ き お ふ む の わ'),
('きみと　わたしの','Will it be you','き み と わ た し の'),
('どっちかな','or will it be me?','ど っ ち か な'),
('用意はいい？','Ready?','よ お い わ い い'),
('「せーの」の前','Before I can say “Go!”','せ え の の ま え'),
('ぴょんと　きみが','with one big hop,','ぴょ ん と き み が'),
('飛んでいった','off you go!','と ん で い っ た'),
('ずるいよ　と言えば','“No fair!” I call.','ず る い よ と い え ば'),
('振り向くきみの','You turn to look at me.','ふ り む く き み の'),
('足あとの横','Right beside your tracks,','あ し あ と の よ こ'),
('そっと踏む','I take a gentle step.','そ っ と ふ む'),
('鼻の先に','On the tip of your nose,','は な の さ き に'),
('小さな雪','a little bit of snow.','ち い さ な ゆ き'),
('笑いながら','We laugh as we run,','わ ら い な が ら'),
('走る　走る','on and on.','は し る は し る'),
('今度は　わたしの','Now it’s my turn.','こ ん ど わ わ た し の'),
('赤い手袋','Snow on my red mitten!','あ か い て ぶ く ろ'),
('ふたり並んで','Side by side,','ふ た り な ら ん で'),
('帰ろうね','let’s go home.','か え ろ お ね'),
('ねむったふり','Who’s only pretending','ね む っ た ふ り'),
('してるの　だれ？','to be asleep?','し て る の だ れ')]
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

def tempo(i):return 43 if i%4==3 else 56
def xmltime(bar):return sum(120/tempo(i) for i in range(bar))
def score():
    assert bars==16 and len(notes)==51
    e=ET.SubElement
    root=ET.Element('score-partwise',version='3.1')
    e(e(e(root,'part-list'),'score-part',id='P1'),'part-name').text='Voice'
    part=e(root,'part',id='P1')
    times=[];cues=[]
    last=None
    for bar in range(-2,54):
        verse=max(0,bar)//16
        i=bar%16
        rest=bar<0 or bar>=52
        bpm=56 if rest else tempo(i)
        m=e(part,'measure',number=str(bar+3))
        if bar==-2:
            attr=e(m,'attributes')
            e(attr,'divisions').text='480'
            e(e(attr,'key'),'fifths').text='2'
            time=e(attr,'time')
            e(time,'beats').text='2'
            e(time,'beat-type').text='4'
            clef=e(attr,'clef')
            e(clef,'sign').text='G'
            e(clef,'line').text='2'
        if bpm!=last:
            direction=e(m,'direction',placement='above')
            met=e(e(direction,'direction-type'),'metronome')
            e(met,'beat-unit').text='quarter'
            e(met,'per-minute').text=str(bpm)
            e(direction,'sound',tempo=str(bpm))
            last=bpm
        if rest:
            n=e(m,'note')
            e(n,'rest',measure='yes')
            e(n,'duration').text='960'
            continue
        if i==0:seq=0
        if i%2==0:
            ja,en,phones=WORDS[bar//2]
            line=iter(phones.split())
            on=START[verse]+beat(i*2)
        def event(ticks,p=None,kana=None):
            n=e(m,'note')
            if p is None:e(n,'rest')
            else:
                pitch=e(n,'pitch')
                e(pitch,'step').text={2:'D',4:'E',6:'F',7:'G',9:'A',11:'B'}[p%12]
                if p%12==6:e(pitch,'alter').text='1'
                e(pitch,'octave').text=str(p//12-1)
            e(n,'duration').text=str(ticks)
            e(n,'type').text={120:'16th',240:'eighth',360:'eighth',480:'quarter'}[ticks]
            if ticks==360:e(n,'dot')
            if kana:e(e(n,'lyric',number='1'),'text').text=kana
        end=0
        for b,d,base in notes:
            if int(b//2)!=i:continue
            tick=round((b-2*i)*480)
            assert tick>=end
            if tick>end:event(tick-end)
            kana=next(line)
            seq+=1
            p=base+2
            event(round(d*480),p,kana)
            end=tick+round(d*480)
            off=START[verse]+beat(b+d)
            times.append([verse+1,seq,round(START[verse]+beat(b),6),round(beat(b+d)-beat(b),6),kana,p])
        if end<960:event(960-end)
        assert sum(int(v.text) for v in m.findall('note/duration'))==960
        if i%2==1:
            assert next(line,None) is None
            cues.append([verse+1,len(cues)+1,round(on,6),round((on-.20)*F),round((off+.23)*F),5,6,ja,en])
    for a,b in zip(cues,cues[1:]):a[4]=min(a[4],b[3]-1)
    assert len(cues)==26 and len(times)==165
    ET.indent(root)
    SCORE.write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE score-partwise PUBLIC "-//Recordare//DTD MusicXML 3.1 Partwise//EN" "http://www.musicxml.org/dtds/partwise.dtd">\n'+ET.tostring(root,encoding='utf-8'))
    table(OUT/'歌唱時刻_歌唱版_v01.csv',['番','音番号','開始秒_拍基準','音価秒','発音','MIDI音高'],times)
    table(OUT/'字幕時刻_歌唱版_v01.csv',['番','句','開始秒_拍基準','開始f','終了f除外','フェードインf','フェードアウトf','日本語','英語'],cues)
    print(SCORE)
if __name__=='__main__' and sys.argv[1]=='score':score()

import re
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
    dry=load(RAW)
    assert dry.shape==(6164160,)
    voice=np.zeros((NS,2),'f')
    rng=np.random.default_rng(1201)
    for i,on in enumerate(START):
        # One measure of rest before singing, joined in the rests between verses.
        begin=round((240/56+xmltime(i*16)-.5)*SR)
        size=round((36.86 if i<3 else 11.25)*SR)
        t=np.arange(size)/SR-.5
        x=dry[begin:begin+size]
        assert len(x)==size
        x=signal.sosfilt(signal.butter(2,98,fs=SR,btype='highpass',output='sos'),x)
        # Soft knee for sustained vowels. Leave the leading consonants intact.
        from scipy.ndimage import uniform_filter1d
        power=np.sqrt(np.maximum(uniform_filter1d(x*x,6720),1e-10))
        x*=db(-.43*np.maximum(0,20*np.log10(power)+18.5))
        energy=np.interp(t,[0,1,3.4,4.25,6.7,8.55,9.14,12.8,13.4,17.95,18.42,22.5,23.2,26.95,27.7,31,32.1,34.0,35.6],
            [0,.3,-.7,0,-.2,-2.,.15,-.45,.05,-2.3,.25,0,.25,-1.8,.1,-.65,.4,-.1,-3.6])
        x*=db(energy)*smoothstep(t,-.5,-.32)*smoothstep(t,t[-1],t[-1]-.35)
        def room(early):
            rt=np.arange(round(1.72*SR))/SR
            ir=rng.normal(size=len(rt))*np.exp(-6.91*rt/1.61)*smoothstep(rt,.028,.092)
            ir=signal.sosfilt(signal.butter(2,[240,5900],'bandpass',fs=SR,output='sos'),ir)
            ir*=.14/np.linalg.norm(ir)
            for d,g in early:ir[round(d*SR)]+=g
            return signal.fftconvolve(x,ir)[:size]
        take=x[:,None]+np.column_stack([room([(.021,.078),(.041,.05),(.063,-.032)]),room([(.026,.073),(.036,.044),(.057,-.038)])])
        take*=db([-18.8,-17.9,-18.15,-20.2][i]-level(take)[0])
        j=round((on-.5)*SR)
        voice[j:j+size]=take
    return voice

def backing():
    from doyokit import synth
    mx=engine.Mix(40)
    engine.place_pass(mx,.5,song,56,2,None)
    pad=np.column_stack([synth.reverb(z,rt=3.6+.18*i,mix=.29) for i,z in enumerate([mx.L,mx.R])])
    pad=signal.sosfilt(signal.butter(3,54,fs=SR,btype="highpass",output="sos"),pad,axis=0).astype("f")
    pad*=db(-23.5-level(pad)[0])
    x=load(INST)
    assert x.shape==(NS,2)
    t=np.arange(NS,dtype='f')/SR
    # Preserve the existing intro and final koto passage under the silent cat sequence.
    f=np.interp(t,[0,3.7,5.45,25,41,43.15,63,78.5,80.98,99,114,118.5,124.6,128.2,155.75],
                 [-.8,-.8,-10,-10,-9,-9.8,-9,-10.5,-16,-15.5,-15.8,-9,-9,-.8,-.8])
    x*=db(f[:,None])
    for i,on in enumerate(START):
        j=round((on-.5)*SR)
        r=np.arange(len(pad))/SR
        g=smoothstep(r,38.14 if i<3 else 10.1,36.5 if i<3 else 8.25)
        length=min(len(pad),len(x)-j)
        x[j:j+length]+=pad[:length]*(g[:length]*db([-1.4,-.7,.4,-2.][i]))[:,None]
    return x

def mix():
    v=record()
    a=backing()
    for i,j in zip([0,*START,128.1],[*START,128.1,N/F]):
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
import DOYO12_映画版_v04 as film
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
    return np.asarray(type_layer('歌　めろう　　映画版オリジナル歌詞',JP,34,2,0,GOLD))
def draw(n):
    im=film.draw(n)
    t=n/F
    if 147.8<t<154.85:
        smooth=film.film.smooth
        amount=smooth((t-147.8)/1.4)*smooth((154.85-t)/1.15)*smooth((N/F-t)/2)
        c=credit()
        h,w=c.shape[:2]
        x=474-w//2;y=548-h//2
        roi=im[y:y+h,x:x+w]
        alpha=c[:,:,3:].astype('f')*(amount/255)
        roi[:]=np.rint(roi*(1-alpha)+c[:,:,2::-1]*alpha)
    return im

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
    with (V4/'場面表_v04.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if r['動画'] and not r['動画'].startswith('../'):r['動画']='../'+V4.name+'/'+r['動画']
        r['動きと文字']=r['動きと文字'].replace('採用区間_v04.csv','採用区間_歌唱版_v01.csv')
        if r['ID']=='24':r['動きと文字']+='。歌・映画版オリジナル歌詞を明記'
        r['日英字幕の句番号']=','.join(str(i) for i,(a,b,*_) in enumerate(cues(),1) if int(r['開始F'])<b and int(r['終了F除外'])>a)
    table(OUT/'場面表_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])
    with (V4/'採用区間_v04.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if not r['素材'].startswith('../'):r['素材']='../'+V4.name+'/'+r['素材']
    table(OUT/'採用区間_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])
    (OUT/'いちばんの足あと_新作歌詞.txt').write_text('雪　いちばんの足あと　｜　映画版オリジナル歌詞\n\n'+'\n'.join(('\n' if i in (8,16,24) else '')+WORDS[i][0]+'　'+WORDS[i+1][0] for i in range(0,len(WORDS),2))+'\n')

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
    samples=[176,264,480,1100,1265,1480,1770,1999,2465,2670,3030,3620]
    film.sheet([cv.resize(caption(draw(n),n),(640,360),interpolation=cv.INTER_AREA) for n in samples],W/'字幕確認.jpg',2)

def render():
    assert sha(SRC)=='93557566e85dc275cac41c183d93741134b4be484429bba957b50640a832f491'
    stats=json.loads((V4/'検査結果_v04.json').read_text())
    for k in film.CUTS:assert sha(film.path(k))==stats['DomoAI'][film.path(k).name]['sha256']
    metadata()
    track=W/'master.m4a'
    sp.run(FF+['-i',MASTER,'-c:a','aac','-b:a','256k','-movflags','+faststart',track],check=True)
    def enc(path):
        return sp.Popen(FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',track,
            '-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
            '-color_trc','bt709','-color_primaries','bt709','-video_track_timescale','12288','-c:v','libx264',
            '-threads','4','-preset','veryfast','-crf','15','-g','48','-c:a','copy','-movflags','+faststart',path],stdin=sp.PIPE)
    levels=[]
    with enc(CLEAN) as clean,enc(MAIN) as marked:
        for n in range(N):
            if n%240==0:print(n/F,flush=True)
            im=draw(n)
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
    for sec in [4,10,43,63,81,99,115,126,146,152]:
        i=sec*SR
        corr=signal.correlate(decoded[i-2400:i+SR*3+2400,0],master[i:i+SR*3,0],mode='valid')
        lags[sec]=int(np.argmax(corr))-2400
    print('lags',lags,flush=True)
    assert max(map(abs,lags.values()))<=1
    results['audio_check']=dict(samples=NS,stems_sum_exact=True,lag_samples_by_second=lags,wav_LUFS_dBTP=level(master),aac_LUFS_dBTP=level(decoded),files={p.name:sha(p) for p in [MASTER,INST,*sorted(A.glob('*.*'))]})
    rows=list(csv.DictReader((OUT/'場面表_歌唱版_v01.csv').open(encoding='utf-8-sig')))
    assert len(rows)==24 and all((int(r['開始F']),int(r['終了F除外']))==tuple(film.film.st[i:i+2]) for i,r in enumerate(rows))
    levels=np.array(json.loads((W/'contrast.json').read_text()))
    assert np.all(np.isfinite(levels)) and min(levels[:,2])>100
    for col in ('ja','en','ja-en'):assert (S/f'歌詞字幕_歌唱版_v01.{col}.srt').read_text()==srt(col)
    assert len(cues())==len(WORDS)==26
    for i,(a,b,fi,fo,j,e) in enumerate(cues()):
        assert (j,e)==WORDS[i][:2] and (i==0 or a>cues()[i-1][1]) and 0<a<b<N
    mids=[(a+b)//2 for a,b,*_ in cues()]+[100,3624]
    scenes=[(int(r['開始F'])+int(r['終了F除外']))//2 for r in rows]
    edges=[int(r['開始F'])+d for r in rows[1:] for d in (-1,0,1)]
    details=[38,129,178,235,260,1039,1101,1146,1147,1204,1249,1258,1708,1946,2090,2134,2364,2396,2476,2534,3038,3172,3330,3532,3550,3620,3708,3737]
    samples=set(mids+scenes+edges+details)
    frames={}
    caps=[cv.VideoCapture(str(p)) for p in (SRC,CLEAN,MAIN)]
    diff=[]
    err=[]
    for n in range(N):
        orig,clean,marked=[c.read()[1] for c in caps]
        if n<147.8*F:diff.append(cv.mean(cv.absdiff(orig,clean))[0:3])
        if n in samples:
            frames[n]=cv.resize(marked,(480,270),interpolation=cv.INTER_AREA)
            err.append(float(cv.absdiff(marked,caption(draw(n),n)).mean()))
    for c in caps:c.release()
    for key,indices,cols in [('歌詞',mids,3),('場面',scenes,4),('境界',edges,3),('詳細',details,4)]:
        film.sheet([frames[n] for n in indices],W/(key+'.jpg'),cols)
    results['checks']=dict(scenes=len(rows),cuts=len(edges)//3,cues=len(cues()),compared_against_render=len(err),worst_render_mae=max(err),v04_clean_frames=len(diff),v04_clean_mae=float(np.mean(diff)),v04_clean_max=float(np.max(np.mean(diff,axis=1))),min_text_shadow_luma_difference=float(levels[:,2].min()))
    print(results['checks'],results['audio_check'],flush=True)
    assert max(err)<7 and results['checks']['v04_clean_max']<4
    (OUT/'検査結果_歌唱版_v01.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()
