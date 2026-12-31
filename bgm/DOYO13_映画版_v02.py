"""どこかで春が　春をみつけたのはだれ？ v01の指定カットを差し替える。24fps、終了Fを含めない。"""
import csv,sys,json,subprocess as sp, hashlib
from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent/'童謡_どこかで春が_映画版_v01'
sys.path.insert(0,str(ROOT))
import 映画 as film
from 映画 import W,H,N,F,draw
WORK=ROOT/'_work/仕上げ_v02'
OUT=WORK/'仕上がり'
OUT.mkdir(exist_ok=True,parents=True)
SRC=ROOT/'_work/完成/どこかで春が_映画版_v01.mp4'
REF='190e5b3d734ef0bfcc950041c90bb92b3a71717ec3bb238e820171ebae985a1d'
MAIN=OUT/'どこかで春が_映画版_v02.mp4'
PRE=OUT/'どこかで春が_映画版_v02_スマホ試写.mp4'
TABLE='場面表_v02.csv'
FF=['ffmpeg','-y','-v','error','-xerror']
IVORY,GOLD='#fff9e8','#ffe3ae'
TITLES={3:'軒先の音',8:'田んぼの道へ',9:'雪解けの小川',10:'ふたりで水をのぞく',12:'柴犬の鼻先',14:'ふきのとうのそばで',15:'風に髪が揺れる',17:'梅のつぼみ',21:'日なたの三毛猫',22:'縁側の笑顔'}
with (ROOT/'場面表.csv').open(encoding='utf-8-sig') as f:
    cues={int(r['ID']):r for r in csv.DictReader(f)}
def span(k):
    return tuple(int(cues[k][key]) for key in ('描画開始F','描画終了F除外'))
CUTS={k:(0,span(k)[1]-span(k)[0]) for k in TITLES}
# 採用区間は原本先頭を0とし終端を含めない。
CUTS.update({3:(145,241),8:(0,189),9:(8,161),10:(19,199),12:(0,144),14:(0,184),15:(152,241),17:(0,182),22:(0,96)})
ZOOMS={3:(1.,1.026,.4,.38),8:(1.,1.,.5,.5),9:(1.,1.047,.52,.66),
       10:(1.03,1.,.5,.6),12:(1.,1.06,.46,.59),14:(1.,1.038,.5,.65),
       15:(1.,1.03,.5,.42),17:(1.04,1.,.5,.45),21:(1.055,1.,.5,.6),22:(1.,1.038,.5,.55)}
for k,z in ZOOMS.items():
    cues[k].update(zip(('寄り始','寄り終','基準x','基準y'),z))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def probe(p,args):
    return json.loads(sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(p)]))
def path(k):
    return OUT/f'動画素材/S{k:02d}_Relax_v02.mp4'
def validate(k):
    p=path(k)
    streams=probe(p,['-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration,color_space'])['streams']
    v=streams[0]
    assert v['codec_type']=='video' and v['avg_frame_rate']=='24/1'
    assert v['width']==1280 and v['height']==720 and 0<=CUTS[k][0]<CUTS[k][1]<=int(v['nb_frames'])
    sp.run(FF+['-i',str(p),'-f','null','-'],check=True)
    x=cv.VideoCapture(str(p));ok,img=x.read();x.release()
    assert ok
    def small(im):return cv.resize(im,(160,90),interpolation=cv.INTER_AREA)
    scores=sorted((float(cv.absdiff(small(img),small(film.plate(film.ids[j-1]))).mean()),j) for j in TITLES)
    assert scores[0][1]==k and scores[0][0]<25 and scores[0][0]+12<scores[1][0],scores
    return dict(streams=streams,sha256=sha(p),source=[[x[1],x[2]] for scene in CUTS for x in pieces(scene) if (not x[4] and scene==k) or x[4]==f'S{k:02d}'],timeline=span(k),first_frame_match=scores[:2])
def sheet(frames,dest,cols=4):
    while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
    assert cv.imwrite(str(dest),np.vstack([np.hstack(frames[j:j+cols]) for j in range(0,len(frames),cols)]))

def inspect():
    for k in CUTS:
        if not path(k).exists() or str(k) not in sys.argv[2:] and len(sys.argv)>2:continue
        info=validate(k)
        print(k,info)
        cap=cv.VideoCapture(str(path(k)))
        frames=[]
        for n in range(int(info['streams'][0]['nb_frames'])):
            ok,im=cap.read()
            assert ok
            if n%12==0 and n<240:
                x=cv.resize(im,(256,144),interpolation=cv.INTER_AREA)
                cv.putText(x,str(n),(5,139),cv.FONT_HERSHEY_SIMPLEX,.5,(40,230,250),1,cv.LINE_AA)
                frames.append(x)
        cap.release()
        sheet(frames,WORK/f'S{k:02d}.jpg',5)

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
PARTS={
 22:[(78,0,60,(1.,1.035,.5,.52),'','顔を寄せてのぞく'),
     (66,126,192,(1.72,1.85,.28,.53),'S21','猫の寝息と前足'),
     (36,60,96,(1.025,1.,.51,.52),'','笑って柴犬に寄り添う')],
 14:[(84,0,68,(1.,1.03,.48,.61),'','芽と同じ高さへ'),
     (48,0,0,(1.40,1.50,.54,.6),'09','顔を寄せた先の芽'),
     (84,119,184,(1.045,1.,.48,.6),'','笑みと白い息')],
 17:[(48,0,19,(1.,1.02,.55,.4),'','梅へ向ける目'),
     (60,19,54,(2.09,2.04,.98,.99),'','柴犬の鼻先へ'),
     (108,123,182,(1.045,1.,.54,.42),'','ふたりへ戻る')]}
def pieces(k):
    if k in PARTS:return PARTS[k]
    return [(span(k)[1]-span(k)[0],*CUTS[k],ZOOMS[k],'',TITLES[k])]
def cuts_table():
    with (OUT/'採用区間_v02.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['場面','本編開始F','本編終了F除外','素材','素材開始F','素材終了F除外','寄り始','寄り終','基準x','基準y','処理','意図'])
        for k in CUTS:
            n,last=span(k)
            for length,lo,hi,z,pic,why in pieces(k):
                file='../映画版_v01_20261231/元絵/'+pic+'.png' if pic else '動画素材/'+path(k).name
                if pic.startswith('S'):file='動画素材/'+path(int(pic[1:])).name
                mode='静止画' if hi==0 else '等速' if hi-lo==length else '双方向動き補間'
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
    return cv.warpAffine(im,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)

def write_table():
    cuts_table()
    rows=[]
    for k,r in cues.items():
        row=dict(r,動画='',素材開始F='',素材終了F除外='')
        if k in CUTS:
            row.update(内容=TITLES[k],動画='動画素材/'+path(k).name,素材開始F=CUTS[k][0],素材終了F除外=CUTS[k][1])
            mode='双方向動き補間' if CUTS[k][1]-CUTS[k][0]!=span(k)[1]-span(k)[0] else '24fps等速'
            if k in (9,10):row['動きと文字']='水面は生成映像のみ'
            row['動きと文字']='。'.join(x for x in (row['動きと文字'].rstrip('。'),'DomoAI 2.5 Relax、'+mode,TITLES[k]) if x)
        if k in PARTS:
            row.update(素材開始F='',素材終了F除外='',寄り始='',寄り終='',基準x='',基準y='',動きと文字='3カット。採用区間_v02.csvを優先')
        row['元絵']='../映画版_v01_20261231/'+r['元絵']
        rows.append(row)
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

film.camera=camera
# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def comparison():
    sections=[(TITLES[k],int(cues[k]['開始F']),int(cues[k]['終了F除外'])) for k in CUTS]
    dest=OUT/'春の動き_上下比較_無音.mp4'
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
    report={'DomoAI':{path(k).name:validate(k) for k in CUTS}}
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
    assert len(rows)==24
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
    orig,edit=[cv.VideoCapture(str(p)) for p in (SRC,MAIN)]
    diffs=[];errs=[];cache={}
    for n in range(N):
        ok,x=orig.read();ok2,y=edit.read()
        assert ok and ok2
        if n not in replaced:diffs.append(float(cv.absdiff(x,y).mean()))
        if n in checks:
            err=float(cv.absdiff(draw(n),y).mean())
            assert err<7,(n,err)
            errs.append(err)
            if n in centers|boundaries:cache[n]=cv.resize(y,(256,144),interpolation=cv.INTER_AREA)
    orig.release();edit.release()
    assert max(diffs)<4
    sheet([cache[i] for i in sorted(centers)],OUT/'全24場面_v02.jpg')
    sheet([cv.resize(cache[i],(192,108),interpolation=cv.INTER_AREA) for i in sorted(boundaries)],WORK/'境界.jpg',6)
    report['checks']=dict(replaced=len(replaced),unchanged=len(diffs),draw_checks=len(errs),
        max_draw_mae=max(errs),max_unchanged_mae=max(diffs),mean_unchanged_mae=np.mean(diffs))
    print(report['checks'],flush=True)
    (OUT/'検査結果_v02.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    {'build':build,'verify':verify,'compare':comparison,'inspect':inspect,'table':write_table}[sys.argv[1]]()
