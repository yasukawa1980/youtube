"""DOYO14「朧月夜」文部省『尋常小學唱歌』第6學年用（1914年）8頁。映画版v04の歌唱版。"""
from pathlib import Path
import csv,sys,json,hashlib,shutil,subprocess as sp,xml.etree.ElementTree as ET
import numpy as np
from scipy.io import wavfile
from scipy import signal
B=Path(__file__).resolve().parent
ROOT=B/'童謡_朧月夜_映画版_v01'
MAC=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/12_朧月夜'
BASE=Path('/Volumes/ESD-02')/MAC.relative_to(Path.home()/'Desktop')
V4=BASE/'映画版_v04_20270101'
SRC=V4/'朧月夜_映画版_v04.mp4'
INST=BASE/'映画版_v01_20270101/音声'
NAME='朧月夜_映画版_v04_めろう歌唱版_v01'
OUT=BASE/'映画版_v04_歌唱版_v01_めろう_日英字幕_20270101'
W=OUT/'_work'
A=OUT/'音声素材'
S=OUT/'字幕素材'
assert SRC.is_file()
SCORE=A/'doyo14_merrow_oboro.musicxml'
if __name__=='__main__':
    for d in (W,A,S):d.mkdir(parents=True,exist_ok=True)
RAW=SCORE.with_suffix('.wav')
MASTER=OUT/(NAME+'_本編用.wav')
MAIN=OUT/(NAME+'_日英字幕.mp4')
CLEAN=S/(NAME+'_歌詞字幕なし.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
SR=48000
F=24
N=3960
NS=N*2000
WORDS=[
('菜の花畑に','Over fields of yellow blossoms,','なのはなばたけえに'),
('入り日薄れ','the setting sun grows dim.','いりひうすれ'),
('見わたす山の端','The distant ridges','みわたすやまのおは'),
('霞深し','fade into the mist.','かすみふかし'),
('春風そよ吹く','A soft spring breeze stirs.','はるかぜそよふうく'),
('空を見れば','I look up at the sky.','そおらおみれば'),
('夕月かかりて','The evening moon hangs there,','ゆうずきかかりいて'),
('におい淡し','its glow so faint.','においあわし'),
('里わの火影も','The lights of the village,','さとわのほかげえも'),
('森の色も','the colors of the woods,','もりのいろも'),
('田中の小道を','the people walking home','たなかのこみちいお'),
('たどる人も','along the path through the fields,','たどるひとも'),
('蛙の鳴く音も','the calls of frogs,','かわずのなくねえも'),
('鐘の音も','the tolling of a bell…','かあねのおとも'),
('さながら霞める','all are veiled in mist','さながらかすめえる'),
('朧月夜','on this hazy moonlit night.','おぼろずきよ')]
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
    times=[];sub=[]
    for line,(ja,en,phone) in enumerate(WORDS):
        verse=1+line//8
        section=[r for r in rows if int(r['周'])==2*verse-1 and int(r['原譜の段'])==line%8//2+1]
        phrase=section[9:] if line%2 else section[:9]
        chars=re.findall(r'.[ゃゅょ]?',phone)
        assert len(chars)==len(phrase),(line,ja,chars,len(phrase))
        for kana,r in zip(chars,phrase):
            times.append([verse,1+len(times)%61,float(r['開始秒']),float(r['音価秒']),kana,int(r['MIDI'])])
        begin=int(phrase[0]['開始F'])
        end=int(phrase[-1]['開始F'])+int(phrase[-1]['音価F'])
        sub.append([verse,line+1,round(begin/F,6),begin-5,end+5,5,6,ja,en])
    for a,b in zip(sub,sub[1:]):
        if a[4]>=b[3]:a[4]=b[3]
    assert len(times)==122 and len(sub)==16
    # 前奏を含む全66小節。第2周は和楽器の間奏。
    bars=[3]*66
    clock=0
    idx=0
    for i,beats in enumerate(bars):
        m=e(part,'measure',number=str(i+1))
        if not i or beats!=bars[i-1]:
            attr=e(m,'attributes')
            if not i:
                e(attr,'divisions').text='480'
                e(e(attr,'key'),'fifths').text='2'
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
                e(met,'per-minute').text='72'
                e(direction,'sound',tempo='72')
        stop=clock+beats*2
        while clock<stop:
            n=e(m,'note')
            kana=None
            if idx>=len(times) or round(times[idx][2]*F)>clock*10:
                d=min(stop,round(times[idx][2]*F/10) if idx<len(times) else stop)-clock
                e(n,'rest')
            else:
                _,_,t,dur,kana,p=times[idx]
                assert round(t*F)==clock*10
                d=round(dur*F/10)
                pitch=e(n,'pitch')
                e(pitch,'step').text={1:'C',2:'D',4:'E',6:'F',7:'G',9:'A',11:'B'}[p%12]
                if p%12 in (1,6):e(pitch,'alter').text='1'
                e(pitch,'octave').text=str(p//12-1)
                idx+=1
            e(n,'duration').text=str(d*240)
            e(n,'type').text={1:'eighth',2:'quarter',3:'quarter',4:'half',6:'half',8:'whole'}[d]
            if d in (3,6):e(n,'dot')
            if kana:e(e(n,'lyric',number='1'),'text').text=kana
            clock+=d
        assert clock==stop
    assert idx==122 and clock==396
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
    rng=np.random.default_rng(1401)
    t=np.arange(len(x))/SR
    for start in [0,100]:
        x*=db(np.interp(t-start,[8,10,17.5,19,21.9,23.6,25.8,28.6,29.4,30,33,34.5,38.8,40.2,43,44.5,48.6,49.4,51],
            [0,.45,-.2,.15,-1.1,-1.5,0,-.4,.2,-1.2,-1.45,-.2,-.4,.3,-.65,-.05,-1.1,-2.,0]))
    # 連続歌唱の切れ目。次の子音を避けて直前の母音に短い減衰をかけ、残響は残す。
    for center in [19.04,29.065,39.115,119.045,129.035,139.015]:
        i=round(center*SR)
        local=t[i-14400:i+2880]-center
        x[i-14400:i+2880]*=1-.986*smoothstep(local,-.30,-.085)*smoothstep(local,.06,-.005)
    for center in [14.14,44.10,114.055,144.14]:
        i=round(center*SR)
        local=t[i-9600:i+3360]-center
        x[i-9600:i+3360]*=1-.72*smoothstep(local,-.20,-.035)*smoothstep(local,.07,0)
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
    lead,back,sho=[load(INST/(s+'.wav')) for s in ['主旋律','箏伴奏','笙']]
    t=np.arange(NS)/SR
    def passage(a,b):return smoothstep(t,a-.75,a)*smoothstep(t,b+.8,b)
    sung=passage(220/F,1180/F)+passage(2620/F,3580/F)
    flute=passage(700/F,940/F)+passage(3100/F,3580/F)
    a=(back+sho)*db(-1.5*sung[:,None])+lead*db(-8.3*sung[:,None]-2.2*flute[:,None])
    a*=db(-1.6*passage(1420/F,2380/F))[:,None]
    print('Vocal bed',level(a),flush=True)
    return a.astype('f')
START=[220/F,700/F,940/F,1180/F,1420/F,2380/F,2620/F,3100/F]
def mix():
    v=record()
    a=backing()
    for i,j in zip([0,*START,3580/F],[*START,3580/F,N/F]):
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
    store(A/'歌声_全編_本編用.wav',v)
    store(A/'和楽器_全編_本編用.wav',a)
    store(MASTER,v+a)
    print('master',level((v+a)/8388608))

if __name__=='__main__' and sys.argv[1]=='mix':mix()

from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw,ImageFilter
import cv2 as cv

def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)
def probe(p,args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(p)]))
def sheet(frames,dest,cols=4):
    while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
    assert cv.imwrite(str(dest),np.vstack([np.hstack(frames[j:j+cols]) for j in range(0,len(frames),cols)]))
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

# Keep the original title and end card. Place the vocal credit between the authors and the channel name.
@lru_cache(None)
def credit():
    return np.asarray(type_layer('歌　めろう',JP,31,2,0,GOLD))

def endcard(im,n):
    t=n/F
    if 152<t<164:
        amount=smooth((t-152)/1.4)*smooth((164-t)/1.15)*smooth((165-t)/2)
        c=credit()
        h,w=c.shape[:2]
        x=495-w//2;y=564-h//2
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
    with (V4/'場面表_v04.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        for key in ('元絵','動画'):
            if r[key] and not r[key].startswith('../'):r[key]='../'+V4.name+'/'+r[key]
            if r[key]:assert (OUT/r[key]).exists(),r[key]
        r['動きと文字']=r['動きと文字'].replace('採用区間_v04.csv','採用区間_歌唱版_v01.csv')
        if r['ID']=='28':r['動きと文字']+='。歌　めろうを追記'
        r['日英字幕の句番号']=','.join(str(i) for i,(a,b,*_) in enumerate(cues(),1) if int(r['開始F'])<b and int(r['終了F除外'])>a)
    table(OUT/'場面表_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])
    with (V4/'採用区間_v04.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if not r['素材'].startswith('../'):r['素材']='../'+V4.name+'/'+r['素材']
    table(OUT/'採用区間_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])

    lyrics='朧月夜　お月さまも、帰り道　｜　原詩（表記を一部改めた）・映画版英訳\n'
    for i in range(0,len(WORDS),2):
        if i%8==0: lyrics+='\n'+str(i//8+1)+'番\n'
        a,b=WORDS[i:i+2]
        lyrics+=a[0]+'　'+b[0]+'\n'+a[1]+' '+b[1]+'\n'
    (OUT/'朧月夜_原詩と英訳.txt').write_text(lyrics)

@lru_cache(64)
def label(text,english):
    x=type_layer(text,EN if english else JP,36 if english else 52,.7 if english else 5,0 if english else 2,IVORY)
    return np.asarray(x)
def caption(frame,n,levels=None):
    for a,b,fi,fo,ja,en in cues():
        if a<=n<b:
            alpha=smooth((n-a+1)/fi)*smooth((b-n)/fo)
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
    for n in [120]+[(a+b)//2 for a,b,*_ in cues()]+[3800]:
        cap.set(cv.CAP_PROP_POS_FRAMES,n)
        im=caption(endcard(cap.read()[1],n),n)
        frames.append(cv.resize(im,(512,288),interpolation=cv.INTER_AREA))
    cap.release()
    sheet(frames,W/'字幕確認.jpg',2)

def render():
    assert sha(SRC)==json.loads((ROOT/'検査結果_v04.json').read_text())[SRC.name]['sha256']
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
        v,a=probe(p,['-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels'])['streams']
        assert int(v['nb_frames'])==N and v['avg_frame_rate']=='24/1' and v['time_base']=='1/12288'
        assert float(v['duration'])==float(a['duration'])==N/F and float(a['start_time'])==0
        assert (v['width'],v['height'])==((960,540) if p==PRE else (1920,1080))
        assert a['sample_rate']=='48000' and a['channels']==2
        pts=sorted((x['pts'],x['duration']) for x in probe(p,['-select_streams','v:0','-show_entries','packet=pts,duration'])['packets'])
        assert pts==[(i*512,512) for i in range(N)]
        ac=probe(p,['-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256'])['packets']
        clock=[(x['pts'],x['dts'],x['duration']) for x in ac]
        if p==SRC:original=clock
        if p==MAIN:ref=ac
        assert clock==original and (p==SRC or ac==ref)
        sp.run(FF+['-i',p,'-map','0:v','-map','0:a','-f','null','-'],check=True)
        results[p.name]=dict(video=v,audio=a,sha256=sha(p),decode='OK',pts=len(pts),aac_packets=len(ac),packet_table=hashlib.sha256(json.dumps(ac).encode()).hexdigest())
        print(p.name,len(pts),len(ac),flush=True)
    master=load(MASTER)
    assert master.shape==(NS,2) and np.array_equal(master,load(A/'歌声_全編_本編用.wav')+load(A/'和楽器_全編_本編用.wav'))
    decoded=np.frombuffer(sp.check_output(FF+['-i',MAIN,'-f','f32le','-ac','2','-ar','48000','-']),dtype='<f4').reshape(-1,2)[:NS]
    lags={}
    for sec in [4,10,22,33,44,53,67,81,99,110,115,126,137,144,151,158]:
        i=sec*SR
        corr=signal.correlate(decoded[i-2400:i+SR*3+2400,0],master[i:i+SR*3,0],mode='valid')
        lags[sec]=int(np.argmax(corr))-2400
    print('lags',lags,flush=True)
    assert max(map(abs,lags.values()))<=1
    results['audio_check']=dict(samples=NS,stems_sum_exact=True,lag_samples_by_second=lags,wav_LUFS_dBTP=level(master),aac_LUFS_dBTP=level(decoded),files={p.name:sha(p) for p in [MASTER,*sorted(INST.glob("*.wav")),*sorted(A.glob('*.*'))]})
    rows=list(csv.DictReader((OUT/'場面表_歌唱版_v01.csv').open(encoding='utf-8-sig')))
    assert len(rows)==28 and [int(r['開始F']) for r in rows]+[N]==[0]+[int(r['終了F除外']) for r in rows]
    levels=np.array(json.loads((W/'contrast.json').read_text()))
    assert np.all(np.isfinite(levels)) and min(levels[:,2])>100
    for col in ('ja','en','ja-en'):assert (S/f'歌詞字幕_歌唱版_v01.{col}.srt').read_text()==srt(col)
    assert len(cues())==len(WORDS)==16
    for i,(a,b,fi,fo,j,e) in enumerate(cues()):
        assert (j,e)==WORDS[i][:2] and (i==0 or a>=cues()[i-1][1]) and 0<a<b<N
    mids=[(a+b)//2 for a,b,*_ in cues()]+[100,3780]
    scenes=[(int(r['開始F'])+int(r['終了F除外']))//2 for r in rows]
    edges=[int(r['開始F'])+d for r in rows[1:] for d in (-1,0,1)]
    details=[24,194,215,220,224,451,460,1174,1179,1181,1230,1420,1480,1730,2380,2399,2429,2430,2615,2620,2625,2760,2950,3170,3430,3580,3584,3660,3900,3935,3959]
    samples=set(mids+scenes+edges+details)
    frames={}
    caps=[cv.VideoCapture(str(p)) for p in (SRC,CLEAN,MAIN)]
    diff=[]
    err=[]
    for n in range(N):
        orig,clean,marked=[c.read()[1] for c in caps]
        if n<152*F:diff.append(cv.mean(cv.absdiff(cv.resize(orig,(480,270)),cv.resize(clean,(480,270))))[0:3])
        if n in samples:
            frames[n]=cv.resize(marked,(480,270),interpolation=cv.INTER_AREA)
            err.append(float(cv.absdiff(marked,caption(endcard(orig.copy(),n),n)).mean()))
    for c in caps:c.release()
    for key,indices,cols in [('歌詞',mids,3),('場面',scenes,4),('境界',edges,3),('詳細',details,4)]:
        sheet([frames[n] for n in indices],W/(key+'.jpg'),cols)
    results['checks']=dict(scenes=len(rows),cuts=len(edges)//3,cues=len(cues()),compared_against_render=len(err),worst_render_mae=max(err),v04_clean_frames=len(diff),v04_clean_mae=float(np.mean(diff)),v04_clean_max=float(np.max(np.mean(diff,axis=1))),min_text_shadow_luma_difference=float(levels[:,2].min()))
    print(results['checks'],results['audio_check'],flush=True)
    assert max(err)<10 and results['checks']['v04_clean_max']<4
    (OUT/'検査結果_歌唱版_v01.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()
