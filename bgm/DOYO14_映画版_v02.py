"""朧月夜　お月さまも、帰り道 v01の指定カットを差し替える。24fps、終了Fを含めない。"""
import csv,sys,json,subprocess as sp, hashlib
from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent/'童謡_朧月夜_映画版_v01'
sys.path.insert(0,str(ROOT))
import 映画 as film
from 映画 import W,H,N,F,draw
WORK=ROOT/'_work/仕上げ_v02'
OUT=WORK/'仕上がり'
if '--ssd' in sys.argv:
    sys.argv.remove('--ssd')
    OUT=Path('/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/12_朧月夜/映画版_v02_20270101')
    assert (OUT/'動画素材').is_dir()
OUT.mkdir(exist_ok=True,parents=True)
V1=Path('/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/12_朧月夜/映画版_v01_20270101')
film.A=V1
SRC=V1/'朧月夜_映画版_v01.mp4'
REF='588c3e651570d5c4d45480d60582a2da15765eaf2311033efd759cfaacd8380a'
MAIN=OUT/'朧月夜_映画版_v02.mp4'
PRE=OUT/'朧月夜_映画版_v02_スマホ試写.mp4'
TABLE='場面表_v02.csv'
FF=['ffmpeg','-y','-v','error','-xerror']
IVORY,GOLD='#fff9e8','#ffe3ae'
TITLES={2:'菜の花に触れる手',4:'月を見つける',9:'女の子の小走り',10:'長靴が止まる',12:'ついてきた',13:'お迎え',18:'目尻の笑み',19:'祖母の小走り',20:'足袋が止まる',21:'月を見上げる',23:'ふたりの笑顔',26:'手をつないで帰る'}
with (ROOT/'場面表.csv').open(encoding='utf-8-sig') as f:
    cues={int(r['ID']):r for r in csv.DictReader(f)}
def span(k):
    return tuple(int(cues[k][key]) for key in ('描画開始F','描画終了F除外'))
CUTS={k:(0,span(k)[1]-span(k)[0]) for k in TITLES}
# 採用区間は原本先頭を0とし終端を含めない。
CUTS.update({4:(0,108),10:(73,121),12:(0,69),18:(141,241),20:(96,121),23:(38,238),26:(0,241)})
CUTS[19]=(45,144)
CUTS[9]=(54,153)
TAKE={9:109,19:119}
ZOOMS={k:(1.,1.,.5,.5) for k in CUTS}
ZOOMS[12]=(1.,1.075,.43,.0)
ZOOMS[18]=(1.255,1.28,1.,.24)
for k,z in ZOOMS.items():
    cues[k].update(zip(('寄り始','寄り終','基準x','基準y'),z))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p,args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(p)]))
def path(k,original=False):
    num=k if original else TAKE.get(k,k)
    return OUT/f'動画素材/S{num:02d}_Relax_v02.mp4'
def validate(k,number=None):
    p=path(k) if number is None else path(number,True)
    streams=probe(p,['-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration,color_space'])['streams']
    v=streams[0]
    assert v['codec_type']=='video' and v['avg_frame_rate']=='24/1'
    assert v['width']==1280 and v['height']==720 and int(v['nb_frames']) in (121,241)
    if p==path(k):
        assert 0<=CUTS[k][0]<CUTS[k][1]<=int(v['nb_frames'])
    sp.run(FF+['-i',str(p),'-f','null','-'],check=True)
    x=cv.VideoCapture(str(p));ok,img=x.read();x.release()
    assert ok
    def small(im):return cv.resize(im,(160,90),interpolation=cv.INTER_AREA)
    scores=sorted((float(cv.absdiff(small(img),small(film.plate(film.ids[j-1]))).mean()),j) for j in TITLES)
    assert scores[0][1]==k and scores[0][0]<25 and scores[0][0]<scores[1][0],scores
    used=p==path(k)
    return dict(streams=streams,sha256=sha(p),source=[[x[1],x[2]] for x in pieces(k)] if used else [],timeline=span(k) if used else [],first_frame_match=scores[:2])
def sheet(frames,dest,cols=4):
    while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
    assert cv.imwrite(str(dest),np.vstack([np.hstack(frames[j:j+cols]) for j in range(0,len(frames),cols)]))

def inspect():
    for number in [*CUTS,109,119]:
        if not path(number,True).exists() or str(number) not in sys.argv[2:] and len(sys.argv)>2:continue
        k=number%100
        info=validate(k,number)
        print(number,info)
        cap=cv.VideoCapture(str(path(number,True)))
        frames=[]
        for n in range(int(info['streams'][0]['nb_frames'])):
            ok,im=cap.read()
            assert ok
            if n%(4 if k in [9,10,19,20] else 12)==0 and n<240:
                x=cv.resize(im,(256,144),interpolation=cv.INTER_AREA)
                cv.putText(x,str(n),(5,139),cv.FONT_HERSHEY_SIMPLEX,.5,(40,230,250),1,cv.LINE_AA)
                frames.append(x)
        cap.release()
        sheet(frames,WORK/f'S{number:02d}.jpg',5)

@lru_cache(4)
def reader(k):
    return cv.VideoCapture(str(path(k)))

@lru_cache(4)
def raw(k,j):
    cap=reader(k)
    if round(cap.get(cv.CAP_PROP_POS_FRAMES))!=j:
        assert cap.set(cv.CAP_PROP_POS_FRAMES,j)
    ok,im=cap.read()
    assert ok and round(cap.get(cv.CAP_PROP_POS_FRAMES))==j+1
    return im

@lru_cache(1)
def motion(k,j):
    x,y=[cv.cvtColor(raw(k,r),cv.COLOR_BGR2GRAY) for r in (j,j+1)]
    alg=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return alg.calc(x,y,None),alg.calc(y,x,None)

@lru_cache(1)
def grid():
    y,x=np.mgrid[:720,:1280].astype('f')
    return cv.merge((x,y))

def stretch(k,n,length,lo,hi):
    # 双方向補間。等速では補間なし。
    j,remainder=divmod(n*(hi-1-lo),length-1)
    j+=lo
    if not remainder:return raw(k,j)
    t=remainder/(length-1)
    fwd,back=motion(k,j)
    def sample(img,flow,w):
        p=grid()-flow*w
        v=cv.remap(flow,p,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return cv.remap(img,grid()-v*w,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    return cv.addWeighted(sample(raw(k,j),fwd,t),1-t,sample(raw(k,j+1),back,1-t),t,0)

# 同じ場面の中で画角と採用範囲が変わる箇所。終端Fは含めない。
# 各項は 本編長、動画開始・終了、寄り始終と基準xy、静止画なら名前、演出。
Z=(1.,1.,.5,.5)
PARTS={26:[(12,0,1,Z,'','ディゾルブ入口'),(241,0,241,Z,'','ふたりの歩み'),(10,240,241,Z,'','ディゾルブ出口')]}
def landing(k):
    lo,hi=CUTS[k]
    left=span(k)[1]-span(k)[0]-(hi-lo)
    PARTS[k]=[(hi-lo,lo,hi,ZOOMS[k],'','最後の一歩と接地'),(left,hi-1,hi,ZOOMS[k],'','次のカットまで足を止める')]
landing(10)
landing(20)
def pieces(k):
    if k in PARTS:return PARTS[k]
    return [(span(k)[1]-span(k)[0],*CUTS[k],ZOOMS[k],'',TITLES[k])]
def timing(length,lo,hi):
    if hi==0:return '静止画'
    if hi-lo==1:return '静止'
    step,rem=divmod(hi-lo-1,length-1)
    if not rem:return '等速' if step==1 else f'{step}倍速・補間なし'
    return '双方向動き補間'
def cuts_table():
    with (OUT/'採用区間_v02.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['場面','本編開始F','本編終了F除外','素材','素材開始F','素材終了F除外','寄り始','寄り終','基準x','基準y','処理','意図'])
        for k in CUTS:
            n,last=span(k)
            for length,lo,hi,z,pic,why in pieces(k):
                file='../映画版_v01_20270101/元絵/'+pic+'.png' if pic else '動画素材/'+path(k).name
                if pic.startswith('S'):file='動画素材/'+path(int(pic[1:])).name
                mode=timing(length,lo,hi)
                writer.writerow([k,n,n+length,file,'' if hi==0 else lo,'' if hi==0 else hi,*z,mode,why])
                n+=length
            assert n==last
base_camera=film.camera
def camera(i,n):
    k=i+1
    if k not in CUTS:return base_camera(i,n)
    a,b=span(k)
    assert a<=n<b
    for length,lo,hi,z,pic,why in pieces(k):
        if n<a+length:break
        a+=length
    source=int(pic[1:]) if pic.startswith('S') else k
    im=film.plate(pic) if hi==0 else stretch(source,n-a,length,lo,hi)
    u=(n-a)/length
    z0,z1,cx,cy=z
    zoom=z0+(z1-z0)*(.55*u+.45*film.smooth(u))
    h,w=im.shape[:2]
    s=max(W/w,H/h)*zoom
    M=np.float32([[s,0,-(s*w-W)*cx],[0,s,-(s*h-H)*cy]])
    img=cv.warpAffine(im,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    if k in film.grades:img=cv.LUT(img,film.grades[k])
    return img

def write_table():
    cuts_table()
    rows=[]
    for k,r in cues.items():
        row=dict(r,動画='',素材開始F='',素材終了F除外='')
        if k in CUTS:
            row.update(内容=TITLES[k],動画='動画素材/'+path(k).name,素材開始F=CUTS[k][0],素材終了F除外=CUTS[k][1])
            mode=timing(span(k)[1]-span(k)[0],*CUTS[k])
            if k in (10,20):row['動きと文字']='箏に合わせて足を止める'
            row['動きと文字']='。'.join(x for x in (row['動きと文字'].rstrip('。'),'DomoAI 2.5 Relax、'+mode,TITLES[k]) if x)
        if k in PARTS:
            row.update(素材開始F='',素材終了F除外='',寄り始='',寄り終='',基準x='',基準y='',動きと文字='採用区間_v02.csvを優先')
        row['元絵']='../映画版_v01_20270101/'+r['元絵']
        rows.append(row)
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

film.camera=camera
# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def excerpt():
    # 2度の小走りをオリジナル音声に合わせて確認する。
    pieces=[]
    for label,lo,hi in [('女の子',46,57),('おばあちゃん',96,107)]:
        clip=WORK/(label+'.mp4')
        sp.run(FF+['-ss',str(lo),'-i',str(MAIN),'-t',str(hi-lo),'-c:v','libx264','-pix_fmt','yuv420p','-crf','16','-preset','veryfast','-an',str(clip)],check=True)
        pieces.append(str(clip))
    dest=OUT/'小走りと足元_22秒_音付き.mp4'
    sp.run(FF+['-i',pieces[0],'-i',pieces[1],'-i',str(MAIN),'-filter_complex',
        '[0:v][1:v]concat=n=2:v=1:a=0[v];[2:a]atrim=start=46:end=57,asetpts=PTS-STARTPTS,afade=t=in:d=0.12,afade=t=out:st=10.8:d=0.2[a];[2:a]atrim=start=96:end=107,asetpts=PTS-STARTPTS,afade=t=in:d=0.12,afade=t=out:st=10.8:d=0.2[b];[a][b]concat=n=2:v=0:a=1[s]',
        '-map','[v]','-map','[s]','-c:v','libx264','-preset','veryfast','-crf','16','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart',str(dest)],check=True)
    sp.run(FF+['-i',str(dest),'-f','null','-'],check=True)
    meta=probe(dest,['-show_entries','stream=nb_frames,duration,width,height'])
    assert int(meta['streams'][0]['nb_frames'])==528 and float(meta['streams'][1]['duration'])==22
    record=OUT/'検査結果_v02.json'
    data=json.loads(record.read_text())
    data[dest.name]=dict(sha256=sha(dest),streams=meta['streams'],decode='OK',sections=[[46,57],[96,107]])
    record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def comparison():
    sections=[(TITLES[k],int(cues[k]['開始F']),int(cues[k]['終了F除外'])) for k in CUTS]
    dest=OUT/'朧月夜_上下比較_無音.mp4'
    args=FF+['-f','rawvideo','-s','960x1224','-pix_fmt','bgr24','-r','24','-i','-','-an',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
             '-color_trc','bt709','-c:v','libx264','-crf','18','-threads','4','-preset','veryfast','-movflags','+faststart',str(dest)]
    inputs=[cv.VideoCapture(str(x)) for x in (SRC,MAIN)]
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for title,lo,hi in sections:
            panel=Image.new('RGB',(960,1224),(17,22,32))
            d=ImageDraw.Draw(panel)
            font=film.font(32,True)
            info=f'{lo//1440}:{lo//24%60:02d}   {title}'
            for text,y,colour in [('v01　元の映像',0,IVORY),('v02　動きを加えた映像',612,GOLD)]:
                d.text((33,y+34),text,font=font,fill=colour,anchor='lm')
                d.text((923,y+34),info,font=font,fill=colour,anchor='rm')
            out=cv.cvtColor(np.asarray(panel),cv.COLOR_RGB2BGR)
            for inp in inputs:assert inp.set(cv.CAP_PROP_POS_FRAMES,lo)
            for n in range(lo,hi):
                for c,inp in enumerate(inputs):
                    ok,frame=inp.read()
                    assert ok and round(inp.get(cv.CAP_PROP_POS_FRAMES))==n+1
                    y=72+c*612
                    cv.resize(frame,(960,540),dst=out[y:y+540],interpolation=cv.INTER_AREA)
                proc.stdin.write(memoryview(out))
        proc.stdin.close()
        assert proc.wait()==0
    for inp in inputs:inp.release()
    count=sum(b-a for _,a,b in sections)
    sp.run(FF+['-i',str(dest),'-f','null','-'],check=True)
    meta=probe(dest,['-show_entries','stream=nb_frames,duration,width,height'])
    assert int(meta['streams'][0]['nb_frames'])==count
    print(meta,count,sha(dest))
    record=OUT/'検査結果_v02.json'
    data=json.loads(record.read_text())
    data[dest.name]=dict(sha256=sha(dest),video=meta['streams'][0],decode='OK',sections=sections)
    record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def build():
    assert sha(SRC)==REF
    assert not MAIN.exists() and not PRE.exists(), '新しい出力先を指定してください'
    for k in CUTS:validate(k)
    write_table()
    cmd=FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',str(SRC),
        '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
        '-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','15',
        '-threads','5','-g','48','-c:a','copy','-movflags','+faststart',str(MAIN)]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for n in range(N):
            if n in film.st:print(n,film.desc[film.st.index(n)],flush=True)
            proc.stdin.write(memoryview(draw(n)))
        proc.stdin.close()
        assert proc.wait()==0
    sp.run(FF+['-i',str(MAIN),'-vf','scale=960:540:flags=lanczos','-c:v','libx264',
        '-preset','veryfast','-crf','19','-c:a','copy','-movflags','+faststart',str(PRE)],check=True)

def verify():
    assert sha(SRC)==REF
    report={'DomoAI':{path(k,True).name:validate(k%100,k) for k in [*CUTS,109,119]}}
    for p in (SRC,MAIN,PRE):
        sp.run(FF+['-i',str(p),'-map','0','-f','null','-'],check=True)
        v,a=probe(p,['-show_entries','stream=width,height,avg_frame_rate,duration,start_time,channels,sample_rate,nb_frames,codec_name'])['streams']
        assert (v['width'],v['height'])==((960,540) if p==PRE else (1920,1080))
        assert v['avg_frame_rate']=='24/1' and int(v['nb_frames'])==N
        assert a['duration']==v['duration'] and float(v['duration'])==N/F and a['start_time']==v['start_time']=='0.000000'
        aud=probe(p,['-select_streams','a:0','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,dts,duration,data_hash'])['packets']
        assert all('data_hash' in x for x in aud)
        if p==SRC:base=aud
        else:assert aud==base
        pts=sorted(float(x['pts_time']) for x in probe(p,['-select_streams','v:0','-show_entries','packet=pts_time'])['packets'])
        assert len(pts)==N and max(abs(np.array(pts)-np.arange(N)/F))<1.e-6
        report[p.name]=dict(sha256=sha(p),bytes=p.stat().st_size,video=v,audio=a,
            audio_packets_identical=len(aud),decoded=True,pts=len(pts))
    with (OUT/TABLE).open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
    assert len(rows)==28
    replaced=set()
    checks=set()
    for k,r in enumerate(rows,1):
        for key in ('開始F','終了F除外','描画開始F','描画終了F除外','入口重なりF'):
            assert r[key]==cues[k][key]
        assert bool(r['動画'])==(k in CUTS)
        if k in CUTS:
            assert (OUT/r['動画']).samefile(path(k))
            if k not in PARTS:assert (int(r['素材開始F']),int(r['素材終了F除外']))==CUTS[k]
            lo,hi=span(k)
            replaced.update(range(lo,hi))
            checks.update(range(lo-1,hi+1))
    boundaries={i+j for i in film.st[1:-1] for j in (-1,0,1)}
    centers={(a+b)//2 for a,b in zip(film.st,film.st[1:])}
    for k in PARTS:
        n=span(k)[0]
        for length,*_ in pieces(k)[:-1]:
            n+=length
            boundaries.update([n-1,n,n+1])
    checks.update(centers|boundaries|{1,N-2})
    # ffmpegでBT.709を明示。検査では256x144の画素平均で旧版・再描画と比較する。
    def frames(p):
        cmd=FF+['-filter_threads','2','-i',str(p),'-vf','scale=in_color_matrix=bt709:out_range=full,format=bgr24,scale=256:144:flags=area','-an','-f','rawvideo','-']
        return sp.Popen(cmd,stdout=sp.PIPE)
    orig,edit=[frames(p) for p in (SRC,MAIN)]
    diffs=[];errs=[];cache={}
    for n in range(N):
        x,y=[np.frombuffer(q.stdout.read(256*144*3),np.uint8).reshape(144,256,3) for q in (orig,edit)]
        if n not in replaced:diffs.append(float(cv.absdiff(x,y).mean()))
        if n in checks:
            err=float(cv.absdiff(cv.resize(draw(n),(256,144),interpolation=cv.INTER_AREA),y).mean())
            assert err<7,(n,err)
            errs.append(err)
            if n in centers|boundaries:cache[n]=cv.resize(y,(256,144),interpolation=cv.INTER_AREA)
    for q in (orig,edit):assert not q.stdout.read(1) and q.wait()==0
    assert max(diffs)<4
    sheet([cache[i] for i in sorted(centers)],OUT/'全28場面_v02.jpg')
    report['全28場面_v02.jpg']=sha(OUT/'全28場面_v02.jpg')
    sheet([cv.resize(cache[i],(192,108),interpolation=cv.INTER_AREA) for i in sorted(boundaries)],WORK/'境界.jpg',6)
    report['checks']=dict(replaced=len(replaced),unchanged=len(diffs),draw_checks=len(errs),
        max_draw_mae=max(errs),max_unchanged_mae=max(diffs),mean_unchanged_mae=np.mean(diffs))
    print(report['checks'],flush=True)
    (OUT/'検査結果_v02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    {'excerpt':excerpt,'build':build,'verify':verify,'compare':comparison,'inspect':inspect,'table':write_table}[sys.argv[1]]()
