"""DOYO14 portrait edits from the bilingual Merrow master. Times are 24fps, half-open."""
import csv,sys,subprocess as sp, shutil
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.io import wavfile
cv.setNumThreads(3)
BASE = Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/12_朧月夜'
V=BASE/'映画版_v04_歌唱版_v01_めろう_日英字幕_20270101'
SRC=V/'字幕素材/朧月夜_映画版_v04_めろう歌唱版_v01_歌詞字幕なし.mp4'
WAV=V/'朧月夜_映画版_v04_めろう歌唱版_v01_本編用.wav'
WORK=Path(__file__).resolve().parent/'童謡_朧月夜_映画版_v01/_work/ショート_v01'
OUT=WORK/'仕上がり'
EX=OUT/'編集素材'
FF=['ffmpeg','-nostdin','-v','error','-n','-xerror']
with (V/'場面表_歌唱版_v01.csv').open(encoding='utf-8-sig') as f:
    scenes={int(r['ID']):r for r in csv.DictReader(f)}
with (V/'字幕時刻_歌唱版_v01.csv').open(encoding='utf-8-sig') as f:
    head,*lines=csv.reader(f)
names=['菜の花の道で','お月さまも止まった','おばあちゃんの番']
offsets=[208,689,2304]
dur=[489,727,1416]
kept=[range(1,5),range(5,9),range(9,17)]
# Film scene, first frame of this shot in portrait, start and end in the film, centre X.
def shots(i,*rows):
    result=[]
    for j,(s,a,p,q,l,r) in enumerate(rows):
        b=rows[j+1][1] if j+1<len(rows) else dur[i]
        assert 0<a+1<=b and 0<=p<q<=3960 and min(l,r)>=.1583 and max(l,r)<=.8417
        result.append((s,a,b,p,q,l,r))
    return result
edl=[
 shots(0,(4,0,460,504,.342,.348),
         (2,44,238,305,.455,.441),
         (2,111,305,360,.692,.682),
         (3,166,374,460,.426,.379),
         (4,252,504,600,.357,.303),
         (6,348,820,960,.384,.408)),
 shots(1,(12,0,1420,1491,.372,.369),
         (5,71,754,820,.280,.284),
         (6,137,830,944,.387,.406),
         (7,251,960,1040,.462,.444),
         (8,331,1040,1110,.219,.215),
         (8,401,1090,1180,.814,.816),
         (9,491,1180,1230,.471,.499),
         (10,541,1230,1300,.576,.616),
         (11,611,1300,1360,.436,.459),
         (12,671,1504,1560,.335,.332)),
 shots(2,(16,0,2030,2070,.313,.313),
         (18,40,2344,2380,.450,.460),
         (19,76,2380,2430,.455,.483),
         (20,126,2430,2500,.528,.548),
         (21,196,2500,2556,.638,.639),
         (21,252,2556,2620,.253,.267),
         (22,316,2620,2740,.81,.822),
         (23,436,2740,2792,.168,.159),
         (23,488,2792,2874,.841,.722),
         (23,570,2874,2940,.17,.163),
         (24,636,2940,3040,.482,.492),
         (25,736,3040,3147,.764,.776),
         (26,843,3173,3390,.466,.481),
         (27,1060,3410,3566,.827,.84),
         (28,1216,3594,3794,.805,.815))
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
        if int(n) in kept[i]:
            off=offsets[i]
            yield int(a)-off,int(b)-off,int(fi),int(fo),j,e,int(n),round(float(t)-off/24,6)
def top(k):
    return {1:1340,2:245,3:1320,4:1190,5:1260,6:1230,7:245,8:1220,
            9:1200,10:1260,11:1270,12:1230,13:300,14:300,15:290,16:285}[k]

@lru_cache(None)
def title(j,e,credit):
    layer=Image.new('RGBA',(940,220))
    for y,txt,font,size,gap,idx,col in [
            (68,j,JP,65 if credit else 68,8 if credit else 4,0 if credit else 2,IVORY),
            (154,e,CAPS if credit else EN,37 if credit else 45,5 if credit else .7,0,GOLD if credit else IVORY)]:
        glyph=type_layer(txt,font,size,gap,idx,col)
        assert glyph.width<=880
        layer.alpha_composite(glyph,((940-glyph.width)//2,y-glyph.height//2))
    x,y,r,b=layer.getbbox()
    assert x and y and r<940 and b<220
    return np.asarray(layer)[:,:,[2,1,0,3]].copy()

def subtitle(pic,i,f):
    for a,b,fi,fo,j,e,k,t in list(cues(i))+([(1287,1412,14,22,'朧月夜','WHISPERS OF JAPAN',0,0)] if i==2 else []):
        if a<=f<b:
            g=title(j,e,k==0)
            alpha=g[:,:,3:4].astype('float32')*(smooth(min((f-a+.5)/fi,(b-f-.5)/fo))/255)
            y=408 if not k else top(k)
            roi=pic[y:y+220,42:982]
            roi[:]=roi+(g[:,:,:3].astype('float32')-roi)*alpha
            return

def src(s):return SRC

def position(shot,f):
    s,a,b,p,q,left,right=shot
    t=(f-a)/(b-a-1)
    at=p+t*(q-p-1)
    if s==23 and a==488:
        return at,float(np.interp(t,[0,.19,.38,.65,.84,1],[left,.836,.782,.69,.681,right]))
    if s==9:return at,float(np.interp(t,[0,.27,.60,.84,1],[left,.478,.488,.497,right]))
    return at,left+(right-left)*(smooth(t) if s not in (18,19,11,15) else t)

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
    for i,shots in enumerate(edl):
        tiles=[]
        for shot in shots:
            for f in (shot[1]+3,(shot[1]+shot[2])//2,shot[2]-5):
                pic=blend(i,f,get)
                subtitle(pic,i,f)
                tile=cv.resize(pic,(207,368),interpolation=cv.INTER_AREA)
                cv.putText(tile,str(f),(4,25),0,.5,(0,240,255),1)
                tiles.append(tile)
        while len(tiles)%6:tiles.append(np.zeros_like(tiles[0]))
        cv.imwrite(str(WORK/f'check{i}.jpg'),np.vstack([np.hstack(tiles[k:k+6]) for k in range(0,len(tiles),6)]))
        print('preview',i,flush=True)

if __name__=='__main__' and sys.argv[1]=='preview':
    WORK.mkdir(exist_ok=True,parents=True)
    preview()
def decoder(shot):
    s,a,b,p,q,_,_=shot
    w,h=1920,1080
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
    assert rate==48000 and pcm.dtype==np.int32 and pcm.shape==(7920000,2)
    def part(a,b):return pcm[a*2000:b*2000].astype('float64')/(2**31)
    x=part(offsets[i],offsets[i]+dur[i])
    if i==1:
        # Keep the lead-in from the instrumental stem. Bring the next consonant in after the preceding vowel.
        _,music=wavfile.read(V/'音声素材/和楽器_全編_本編用.wav')
        lead=music[offsets[i]*2000:offsets[i]*2000+18500].astype('float64')/2**31
        env=np.clip((np.arange(len(lead))-15700)/2800,0,1)[:,None]
        x[:len(lead)]=lead+(x[:len(lead)]-lead)*env
    x[:7700]*=np.sin(np.linspace(0,np.pi/2,7700))[:,None]**2
    n=[12400,67000,115000][i]
    x[-n:]*=np.cos(np.linspace(0,np.pi/2,n))[:,None]**(4 if i==2 else 2)
    assert len(x)==dur[i]*2000 and np.abs(x).max()<1.
    out=EX/f'歌唱_{i+1:02}.wav'
    sp.run(FF+['-f','f32le','-ar','48000','-ac','2','-i','pipe:0','-c:a','pcm_s24le',str(out)],
           input=x.astype('<f4').tobytes(),check=True)
    return out

def render(i):
    audio=cut_audio(i)
    name=f'朧月夜_ショート{i+1:02}_{names[i]}'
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

if __name__=='__main__' and sys.argv[1]=='sound':
    (WORK/'試聴').mkdir(exist_ok=True,parents=True)
    EX=WORK/'試聴'
    for i in range(3):cut_audio(i)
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
                                scenes[s]['内容'],
                                str(Path(scenes[s]['元絵']).relative_to('..'))])
                prev=b
            assert prev==dur[i]
    with (OUT/'ショート字幕時刻.csv').open('x',encoding='utf-8-sig',newline='') as f:
        table=csv.writer(f,lineterminator='\n')
        table.writerow(['作品','番','本編の句','開始秒_拍基準','開始f','終了f除外','フェードインf','フェードアウトf','日本語','英語','日本語中心y','英語中心y'])
        for i in range(3):
            with (EX/f'ショート{i+1:02}.ja-en.srt').open('x',encoding='utf-8') as sub:
                for n,(a,b,fi,fo,j,e,k,t) in enumerate(cues(i),1):
                    y=top(k)
                    table.writerow([i+1,lines[k-1][0],k,t,a,b,fi,fo,j,e,y+68,y+154])
                    sub.write(f'{n}\n{stamp(a)} --> {stamp(b)}\n{j}\n{e}\n'+ ('\n' if n<len(kept[i]) else ''))
    shutil.copy2(__file__,OUT)

if __name__=='__main__' and sys.argv[1] in ('build','metadata'):
    metadata()

def verify():
    import hashlib,json,re
    from scipy.signal import correlate
    def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
    stats=json.loads((V/'検査結果_歌唱版_v01.json').read_text())
    assert digest(SRC)==stats[SRC.name]['sha256'] and digest(WAV)==stats['audio_check']['files'][WAV.name]
    results={}
    for row in csv.DictReader((OUT/'ショート場面表.csv').open(encoding='utf-8-sig')):
        for key in ['素材','本編元絵']:assert (BASE/row[key]).is_file()
    for i,n in enumerate(dur):
        name=f'朧月夜_ショート{i+1:02}_{names[i]}'
        wave=EX/f'歌唱_{i+1:02}.wav'
        sr,pcm=wavfile.read(wave)
        assert sr==48000 and pcm.shape==(2000*n,2)
        main=OUT/(name+'_日英_v01.mp4')
        shots=edl[i]
        marks=set(range(0,n,24))|{a for _,a,*_ in shots}|{b-1 for _,a,b,*_ in shots}
        marks.update((a+b)//2 for a,b,*_ in cues(i))
        for path in [main,EX/(name+'_文字なし_v01.mp4')]:
            def probe(*args):return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*args,path]))
            v,a=probe('-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels,color_space')['streams']
            assert (v['width'],v['height'],v['color_space'],v['avg_frame_rate'],int(v['nb_frames']))==(1080,1920,'bt709','24/1',n)
            assert a['channels']==2 and a['sample_rate']=='48000' and float(a['start_time'])==0
            assert abs(float(a['duration'])-n/24)<.001 and v['time_base']=='1/12288'
            pts=probe('-select_streams','v:0','-show_entries','packet=pts,duration')['packets']
            assert sorted((z['pts'],z['duration']) for z in pts)==[(j*512,512) for j in range(n)]
            ac=probe('-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256')['packets']
            if path==main:ref=ac
            assert ac==ref
            sp.run(FF+['-i',path,'-map','0:v','-map','0:a','-f','null','-'],check=True)
            results[path.name]=dict(video=v,audio=a,sha256=digest(path),decode='OK',packet_count=len(ac),packet_table=hashlib.sha256(json.dumps(ac).encode()).hexdigest())
        audio=np.frombuffer(sp.check_output(FF+['-i',main,'-vn','-f','f32le','-']),dtype='<f4').reshape(-1,2)
        lags=[]
        for j in [48000,16*48000,(n-80)*2000]:
            corr=correlate(audio[j-1200:j+96000+1200,0],pcm[j:j+96000,0]/2**31,mode='valid')
            lags.append(int(np.argmax(corr))-1200)
        assert max(map(abs,lags))<=1
        probe_audio=sp.run(['ffmpeg','-hide_banner','-nostats','-i',main,'-vn','-af','ebur128=peak=true:framelog=verbose','-f','null','-'],stderr=sp.PIPE,check=True).stderr.decode()
        loud,peak=[float(re.findall(k,probe_audio)[-1]) for k in [r'I:\s*([-0-9.]+) LUFS',r'Peak:\s*([-0-9.]+) dBFS']]
        blocks=(EX/f'ショート{i+1:02}.ja-en.srt').read_text().strip().split('\n\n')
        assert len(blocks)==len(kept[i])
        for j,(a,b,fi,fo,jp,en,k,t) in enumerate(cues(i)):
            assert 0<=a<b<=n and blocks[j].splitlines()==[str(j+1),stamp(a)+' --> '+stamp(b),jp,en]
            assert [jp,en]==lines[k-1][-2:]
        results[main.name].update(lags_samples=lags,LUFS=loud,dBTP=peak,cues=len(blocks),wav_sha256=digest(wave),frames_for_review=len(marks))
        cap=cv.VideoCapture(str(main))
        tiles=[]
        for f in range(n):
            assert cap.grab()
            if f in marks:
                tile=cv.resize(cap.retrieve()[1],(135,240),interpolation=cv.INTER_AREA)
                cv.putText(tile,str(f),(3,17),0,.42,(0,240,255),1)
                tiles.append(tile)
        cap.release()
        while len(tiles)%8:tiles.append(np.zeros_like(tiles[0]))
        cv.imwrite(str(WORK/f'確認{i+1}.jpg'),np.vstack([np.hstack(tiles[k:k+8]) for k in range(0,len(tiles),8)]))
        print(name,n,len(ac),len(marks),lags,loud,peak,flush=True)
    (OUT/'ショート検査結果.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__' and sys.argv[1]=='verify':verify()
