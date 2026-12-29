"""DOYO11 あとひと晩. New words, project melody and existing v05 edit."""
from pathlib import Path
import csv,sys,json,hashlib,shutil,subprocess as sp,xml.etree.ElementTree as ET
import numpy as np
from scipy.io import wavfile
from scipy import signal
B=Path(__file__).resolve().parent
W=B/'童謡_お正月_映画版_v01/_work/歌唱版_v01'
OUT=W/'仕上がり'
A=OUT/'音声素材'
S=OUT/'字幕素材'
for d in (A,S):d.mkdir(parents=True,exist_ok=True)
BASE=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月'
V5=BASE/'映画版_v05_20261230'
SRC=V5/'お正月_映画版_v05.mp4'
INST=BASE/'映画版_v01_20261228/音声/お正月_映画版_v01.wav'
NAME='お正月_映画版_v05_めろう歌唱版_v01'
SCORE=A/'doyo11_merrow_atohitoban.musicxml'
RAW=SCORE.with_suffix('.wav')
MASTER=OUT/(NAME+'.wav')
MAIN=OUT/(NAME+'_日英字幕.mp4')
CLEAN=S/(NAME+'_歌詞字幕なし.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
SR=48000
F=24
N=4014
NS=N*2000
START=[9.82,62.32,114.82]
# Original text. Two or one bars per cue.
WORDS=[
('「凧も寝るの」と','“Do kites sleep too?”','た こ も ね る の と'),
('聞いてみた','I asked.','き い て み た'),
('枕の横に','I laid mine down','ま く ら の よ こ に'),
('並べたら','beside my pillow.','な ら べ た ら'),
('赤いしっぽが','Its little red tail','あ か い し っ ぽ が'),
('はみ出した','peeked out.','は み だ し た'),
('閉じた目の中で','Behind my closed eyes,','と じ た め の な か で'),
('凧が飛ぶ','my kite takes flight.','た こ が と ぶ'),
('赤いしっぽが','That little red tail','あ か い し っ ぽ が'),
('逃げていく','is getting away!','に げ て い く'),
('そっと廊下を','I tiptoe down the hall','そ っ と ろ お か お'),
('曲がったら','and turn the corner.','ま が っ た ら'),
('わたしの草履','There are my sandals,','わ た し の ぞ お り'),
('その隣','and right beside them…','そ の と な り'),
('今日の一番は','Who’s ready first today?','きょ お の い ち ば ん わ'),
('父さんだ','It’s Dad!','と お さ ん だ'),
('青いお空に','High in the blue sky,','あ お い お そ ら に'),
('金の月','a golden moon.','き ん の つ き'),
('わたしの隣','Right beside me,','わ た し の と な り'),
('父さんも','Dad rises up too.','と お さ ん も'),
('凧といっしょに','As our kite climbs,','た こ と い っ しょ に'),
('背伸びした','we stand on tiptoe.','せ の び し た')]
def music():
    data=BASE/'映画版_v05_歌唱版_v01_めろう_日英字幕_20261230/制作資料'
    if not (B/'doyokit/engine.py').exists():sys.path.insert(0,str(data))
    from doyokit import notation
    if (B/'DOYO02_冬の童謡/songs.py').exists():
        from DOYO02_冬の童謡.songs import SHOGATSU,SHOGATSU_CH
    else:
        SHOGATSU,SHOGATSU_CH=json.loads((data/'お正月_既存旋律と和音.json').read_text())
    notes,_=notation.parse(SHOGATSU,4)
    assert len(notes)==49
    return notes,notation.chords(SHOGATSU_CH,4)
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

def score():
    notes,_=music()
    e=ET.SubElement
    root=ET.Element('score-partwise',version='3.1')
    e(e(e(root,'part-list'),'score-part',id='P1'),'part-name').text='Voice'
    part=e(root,'part',id='P1')
    times=[]
    cues=[]
    cursor=0
    last=None
    for bar in range(-1,33):
        verse=max(bar,0)//12
        i=bar%12
        rest=bar in (-1,32)
        tempo=60 if rest or i%4!=3 else 46
        m=e(part,'measure',number=str(bar+2))
        if bar==-1:
            attr=e(m,'attributes')
            e(attr,'divisions').text='480'
            e(e(attr,'key'),'fifths').text='-1'
            time=e(attr,'time')
            e(time,'beats').text='4'
            e(time,'beat-type').text='4'
            clef=e(attr,'clef')
            e(clef,'sign').text='G'
            e(clef,'line').text='2'
        if tempo!=last:
            direction=e(m,'direction',placement='above')
            met=e(e(direction,'direction-type'),'metronome')
            e(met,'beat-unit').text='quarter'
            e(met,'per-minute').text=str(tempo)
            e(direction,'sound',tempo=str(tempo))
            last=tempo
        if rest:
            n=e(m,'note')
            e(n,'rest',measure='yes')
            e(n,'duration').text='1920'
            continue
        if i==0:
            seq=0
            elapsed=0.
        if i in (0,2,4,5,6,7,8,10):
            ja,en,phones=WORDS[cursor]
            line=iter(phones.split())
            on=START[verse]+elapsed
        ticks=0
        for b,d,p in notes:
            if int(b//4)!=i:continue
            assert abs(4*i+ticks/480-b)<1.e-5
            kana=next(line)
            # End the held notes early enough for a quiet breath.
            if i in (5,7) and d==2:d=1.5
            if i in (1,9) and b%4==2 and d==2:d=1.5
            if i==9 and b%4==3:d=.75
            if d==3:d=2.5
            seq+=1
            times.append([verse+1,seq,round(START[verse]+elapsed+ticks/480*60/tempo,6),round(d*60/tempo,6),kana,p])
            n=e(m,'note')
            pitch=e(n,'pitch')
            e(pitch,'step').text={0:'C',2:'D',5:'F',7:'G',9:'A'}[p%12]
            e(pitch,'octave').text=str(p//12-1)
            dur=round(d*480)
            e(n,'duration').text=str(960 if dur==1200 else dur)
            if dur==1200:e(n,'tie',type='start')
            e(n,'type').text={240:'eighth',360:'eighth',480:'quarter',720:'quarter',960:'half',1200:'half'}[dur]
            if dur in (360,720):e(n,'dot')
            if dur==1200:e(e(n,'notations'),'tied',type='start')
            e(e(n,'lyric',number='1'),'text').text=kana
            if dur==1200:
                n=e(m,'note')
                n.append(ET.fromstring(ET.tostring(pitch)))
                e(n,'duration').text='240'
                e(n,'tie',type='stop')
                e(n,'type').text='eighth'
                e(e(n,'notations'),'tied',type='stop')
            ticks+=dur
        if ticks<1920:
            n=e(m,'note')
            e(n,'rest')
            e(n,'duration').text=str(1920-ticks)
            e(n,'type').text={120:'16th',240:'eighth',720:'quarter'}[1920-ticks]
            if ticks==1200:e(n,'dot')
        assert ticks<=1920
        if i in (1,3,4,5,6,7,9,11):
            cursor+=1
            assert next(line,None) is None
            off=START[verse]+elapsed+ticks/480*60/tempo
            cues.append([verse+1,cursor,round(on,6),round((on-.2)*F),round((off+.18)*F),6,7,ja,en])
        elapsed+=240/tempo
    for a,b in zip(cues,cues[1:]):a[4]=min(a[4],b[3]-1)
    assert len(cues)==22 and len(times)==134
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
    assert dry.shape==(6995520,)
    voice=np.zeros((NS,2),'f')
    rng=np.random.default_rng(1101)
    for i,on in enumerate(START):
        # One measure of rest before singing, joined in the rests between verses.
        begin=round((4+i*3*(12+240/46)-.5)*SR)
        size=round([51.5,51.5,36.2][i]*SR)
        t=np.arange(size)/SR-.5
        x=dry[begin:begin+size]
        assert len(x)==size
        x=signal.sosfilt(signal.butter(2,98,fs=SR,btype='highpass',output='sos'),x)
        # Soft knee for sustained vowels. Leave the leading consonants intact.
        from scipy.ndimage import uniform_filter1d
        power=np.sqrt(np.maximum(uniform_filter1d(x*x,6720),1e-10))
        x*=db(-.43*np.maximum(0,20*np.log10(power)+18.5))
        energy=np.interp(t,[0,1.7,5.1,7.45,8.05,12,14.25,15.27,17.25,20.2,22.6,24.8,25.3,28.4,30.35,31.92,33.75,34.5,38,41.7,42.5,46.55,48.4,49.8],
             [0,.3,-.55,-1.8,.4,0,-1.6,-4.3,.6,.3,-.4,-1.7,.35,0,-.2,-1.1,-4.7,0,-.35,-1.95,.5,.15,-.6,-4])
        x*=db(energy)*smoothstep(t,-.5,-.32)*smoothstep(t,t[-1],t[-1]-.35)
        def room(early):
            rt=np.arange(round(1.72*SR))/SR
            ir=rng.normal(size=len(rt))*np.exp(-6.91*rt/1.61)*smoothstep(rt,.028,.092)
            ir=signal.sosfilt(signal.butter(2,[240,5900],'bandpass',fs=SR,output='sos'),ir)
            ir*=.14/np.linalg.norm(ir)
            for d,g in early:ir[round(d*SR)]+=g
            return signal.fftconvolve(x,ir)[:size]
        take=x[:,None]+np.column_stack([room([(.021,.078),(.041,.05),(.063,-.032)]),room([(.026,.073),(.036,.044),(.057,-.038)])])
        take*=db([-18.35,-17.9,-17.85][i]-level(take)[0])
        j=round((on-.5)*SR)
        voice[j:j+size]=take
    return voice

def backing():
    notes,chords=music()
    from doyokit import engine,synth
    from doyokit import notation
    song=notation.song('お正月',notes,chords,4,48)
    mx=engine.Mix(56)
    engine.place_pass(mx,.5,song,60,0,None)
    pad=np.column_stack([synth.reverb(z,rt=3.6+.18*i,mix=.29) for i,z in enumerate([mx.L,mx.R])])
    pad=signal.sosfilt(signal.butter(3,54,fs=SR,btype="highpass",output="sos"),pad,axis=0).astype("f")
    pad*=db(-23.5-level(pad)[0])
    x=load(INST)
    assert x.shape==(NS,2)
    t=np.arange(NS,dtype='f')/SR
    # Preserve the original pickup and the instrumental close. Soften the shakuhachi in verse 2.
    f=np.interp(t,[0,7.4,9.64,30,58.8,61.99,87,110,114.54,130,145.7,149.35,158.5,167.25],[-.5,-.5,-10.4,-10,-10,-15.8,-15,-15,-10,-9,-8.2,-.9,-.2,-.2])
    x*=db(f[:,None])
    for i,on in enumerate(START):
        j=round((on-.5)*SR)
        r=np.arange(len(pad))/SR
        g=smoothstep(r,52.98 if i!=2 else 35.0,50.65 if i!=2 else 31.65)
        length=min(len(pad),len(x)-j)
        x[j:j+length]+=pad[:length]*(g[:length]*db([-1.,1.,-1.5][i]))[:,None]
    return x

def mix():
    v=record()
    a=backing()
    for i,j in [(0,9.82),(9.82,62.32),(62.32,114.82),(114.82,149.22),(149.22,167.25)]:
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
import cv2 as cv
import DOYO11_映画版_v05 as film
from DOYO11_映画版_v02 import JP,EN,IVORY,type_layer
film.film.CARDS[4]=(960,810,35,2,JP,0,IVORY,'作曲　瀧廉太郎　　歌　めろう　　映画版オリジナル歌詞',159.,166.25,.85,.92)
film.path=lambda k: V5/'人物素材'/f'S{k:02d}_Relax_v01.mp4'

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
    with (V5/'場面表_v05.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    for r in rows:
        if r['人物動画']:r['人物動画']='../'+V5.name+'/'+r['人物動画']
        if r['ID']=='24':r['動きと文字']+='。作曲・歌・映画版オリジナル歌詞を明記'
        r['日英字幕の句番号']=','.join(str(i) for i,(a,b,*_) in enumerate(cues(),1) if int(r['開始F'])<b and int(r['終了F除外'])>a)
    table(OUT/'場面表_歌唱版_v01.csv',rows[0].keys(),[r.values() for r in rows])
    (OUT/'あとひと晩_新作歌詞.txt').write_text('お正月　あとひと晩　｜　映画版オリジナル歌詞\n\n'+'\n'.join(('\n' if i in (8,16) else '')+WORDS[i][0]+'　'+WORDS[i+1][0] for i in range(0,22,2))+'\n')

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
    frames=[]
    for n in [294,482,777,1018,1678,2015,2240,2392,2790,3140,3502,3898]:
        frames.append(cv.resize(caption(film.draw(n),n),(640,360),interpolation=cv.INTER_AREA))
    film.sheet(frames,W/'字幕確認.jpg',2)
    print('cues',len(cues()),'labels',len(WORDS))

def render():
    assert sha(SRC)=='eed3882978ce64f1d257c20dab2847072bd71d8e2fbb831b580068b8a9ee99aa'
    stats=json.loads((V5/'検査結果_v05.json').read_text())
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
            im=film.draw(n)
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
    for sec in [4,10,45,63,95,115,128,146,159]:
        i=sec*SR
        corr=signal.correlate(decoded[i-2400:i+SR*3+2400,0],master[i:i+SR*3,0],mode='valid')
        lags[sec]=int(np.argmax(corr))-2400
    print('lags',lags,flush=True)
    assert max(map(abs,lags.values()))<=1
    results['audio_check']=dict(samples=NS,stems_sum_exact=True,lag_samples_by_second=lags,wav_LUFS_dBTP=level(master),aac_LUFS_dBTP=level(decoded),files={p.name:sha(p) for p in [MASTER,INST,*sorted(A.glob('*.*'))]})
    rows=list(csv.DictReader((OUT/'場面表_歌唱版_v01.csv').open(encoding='utf-8-sig')))
    assert len(rows)==24 and all((int(r['開始F']),int(r['終了F除外']))==tuple(film.old.st[i:i+2]) for i,r in enumerate(rows))
    levels=np.array(json.loads((W/'contrast.json').read_text()))
    assert np.all(np.isfinite(levels)) and min(levels[:,2])>100
    for col in ('ja','en','ja-en'):assert (S/f'歌詞字幕_歌唱版_v01.{col}.srt').read_text()==srt(col)
    assert len(cues())==len(WORDS)==22
    for i,(a,b,fi,fo,j,e) in enumerate(cues()):
        assert (j,e)==WORDS[i][:2] and (i==0 or a>cues()[i-1][1]) and 0<a<b<N
    mids=[(a+b)//2 for a,b,*_ in cues()]+[3648,3898]
    scenes=[(int(r['開始F'])+int(r['終了F除外']))//2 for r in rows]
    edges=[int(r['開始F'])+d for r in rows[1:] for d in (-1,0,1)]
    details=[230,236,255,412,420,550,1498,1676,1680,1688,1744,1944,2279,2290,2447,2756,3082,3215,3470,3571,3816,3850,3960,4013]
    samples=set(mids+scenes+edges+details)
    frames={}
    caps=[cv.VideoCapture(str(p)) for p in (SRC,CLEAN,MAIN)]
    diff=[]
    err=[]
    for n in range(N):
        orig,clean,marked=[c.read()[1] for c in caps]
        if n<159*F:diff.append(cv.mean(cv.absdiff(orig,clean))[0:3])
        if n in samples:
            frames[n]=cv.resize(marked,(480,270),interpolation=cv.INTER_AREA)
            err.append(float(cv.absdiff(marked,caption(film.draw(n),n)).mean()))
    for c in caps:c.release()
    for key,indices,cols in [('歌詞',mids,3),('場面',scenes,4),('境界',edges,3),('詳細',details,4)]:
        film.sheet([frames[n] for n in indices],W/(key+'.jpg'),cols)
    results['checks']=dict(scenes=len(rows),cuts=len(edges)//3,cues=len(cues()),compared_against_render=len(err),worst_render_mae=max(err),v05_clean_frames=len(diff),v05_clean_mae=float(np.mean(diff)),v05_clean_max=float(np.max(np.mean(diff,axis=1))),min_text_shadow_luma_difference=float(levels[:,2].min()))
    print(results['checks'],results['audio_check'],flush=True)
    assert max(err)<7 and results['checks']['v05_clean_max']<4
    (OUT/'検査結果_歌唱版_v01.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()
