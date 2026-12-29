"""DOYO11 お正月 v05. Four DomoAI shots. 24 fps, zero-based exclusive ends."""
import csv,sys,json,subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from DOYO11_映画版_v02 import JP,IVORY,GOLD
import DOYO11_映画版_v04 as prev
from DOYO11_映画版_v04 import BASE,ROOT,film,old,draw,probe,sha,F,N,W,H,FF

WORK=ROOT/'_work/仕上げ_v05'
OUT=WORK/'仕上がり'
OUT.mkdir(exist_ok=True,parents=True)
V4=BASE/'映画版_v04_20261229'
V5=BASE/'映画版_v05_20261230'
SRC=V4/'お正月_映画版_v04.mp4'
REF='d0d8a15b4540b8f74af7b5144b0891ea6bace86d7379c70eb2a5fbf8b4cf3c94'
MAIN=OUT/'お正月_映画版_v05.mp4'
PRE=OUT/'お正月_映画版_v05_スマホ試写.mp4'
TABLE='場面表_v05.csv'
CUTS={4:(0,187),13:(0,174),15:(0,76),20:(0,144)}
TITLES={4:'父娘の約束',13:'柱からのぞく娘',15:'凧を見せる父',20:'空を見上げる娘'}
with (V4/'場面表_v04.csv').open(encoding='utf-8-sig') as f:
    cues={int(r['ID']):r for r in csv.DictReader(f)}
for k,values in {4:(1.0,1.024,.54,.04),13:(1.02,1.10,.74,.32),
                 15:(1.0,1.025,.48,.06),20:(1.0,1.043,.34,.12)}.items():
    cues[k].update(zip(('寄り始','寄り終','基準x','基準y'),values))

def span(k):
    return tuple(int(cues[k][key]) for key in ('描画開始F','描画終了F除外'))

def path(k):
    filename=f'人物素材/S{k:02d}_Relax_v01.mp4'
    return (OUT if (OUT/filename).is_file() else V5)/filename

def validate(k):
    p=path(k)
    streams=probe(p,['-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration,color_space'])['streams']
    v=streams[0]
    assert v['codec_type']=='video' and v['avg_frame_rate']=='24/1'
    assert v['width']==1280 and v['height']==720 and 0<=CUTS[k][0]<CUTS[k][1]<=int(v['nb_frames'])
    a,b=span(k)
    assert len(streams)==1 and int(v['nb_frames'])==241
    assert k==15 or CUTS[k][1]-CUTS[k][0]==b-a
    sp.run(FF+['-i',str(p),'-f','null','-'],check=True)
    return dict(streams=streams,sha256=sha(p),source=CUTS[k],timeline=(a,b))

def match():
    """Find local DomoAI exports by their first picture. Never overwrite, move or delete."""
    refs={}
    for k in CUTS:
        src=cv.imread(str(V4/cues[k]['元絵']))
        refs[k]=cv.resize(src,(160,90),interpolation=cv.INTER_AREA)
    found={k:{} for k in CUTS}
    for p in (Path.home()/'Downloads').glob('ai-artwork-video_*.mp4'):
        if p.is_symlink() or p.stat().st_mtime<SRC.stat().st_mtime:continue
        c=cv.VideoCapture(str(p))
        ok,im=c.read()
        c.release()
        if not ok or im.shape[:2]!=(720,1280):continue
        thumb=cv.resize(im,(160,90),interpolation=cv.INTER_AREA)
        (score,k),(second,_)=sorted((cv.absdiff(x,thumb).mean(),j) for j,x in refs.items())[:2]
        if score<12 and second>score+12:
            found[k][sha(p)]=p
    for k,matches in found.items():
        if path(k).exists():continue
        if len(matches)!=1:
            print(k,'matching downloads',len(matches))
            continue
        digest,p=next(iter(matches.items()))
        target=OUT/'人物素材'/path(k).name
        target.parent.mkdir(exist_ok=True)
        with target.open('xb') as f:f.write(p.read_bytes())
        assert sha(target)==digest
        print(k,p.name,target.name,digest)

def sheet(frames,dest,cols=4):
    while len(frames)%cols:frames.append(np.zeros_like(frames[0]))
    assert cv.imwrite(str(dest),np.vstack([np.hstack(frames[j:j+cols]) for j in range(0,len(frames),cols)]))

def inspect():
    for k in CUTS:
        if not path(k).exists():continue
        info=validate(k)
        print(k,info)
        cap=cv.VideoCapture(str(path(k)))
        frames=[]
        for n in range(int(info['streams'][0]['nb_frames'])):
            ok,im=cap.read()
            assert ok
            if n%12==0:
                x=cv.resize(im,(320,180),interpolation=cv.INTER_AREA)
                cv.putText(x,str(n),(5,174),cv.FONT_HERSHEY_SIMPLEX,.5,(40,230,250),1,cv.LINE_AA)
                frames.append(x)
        cap.release()
        sheet(frames,WORK/f'S{k:02d}.jpg')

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
def motion(j):
    x,y=[cv.cvtColor(raw(15,r),cv.COLOR_BGR2GRAY) for r in (j,j+1)]
    alg=cv.DISOpticalFlow_create(cv.DISOPTICAL_FLOW_PRESET_MEDIUM)
    return alg.calc(x,y,None),alg.calc(y,x,None)

@lru_cache(1)
def grid():
    y,x=np.mgrid[:720,:1280].astype('f')
    return cv.merge((x,y))

def father(n,length):
    # Time-stretch the first smile, stopping before his expression changes.
    lo,hi=CUTS[15]
    j,remainder=divmod(n*(hi-1-lo),length-1)
    j+=lo
    if not remainder:return raw(15,j)
    t=remainder/(length-1)
    fwd,back=motion(j)
    def sample(img,flow,w):
        p=grid()-flow*w
        v=cv.remap(flow,p,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
        return cv.remap(img,grid()-v*w,None,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    return cv.addWeighted(sample(raw(15,j),fwd,t),1-t,sample(raw(15,j+1),back,1-t),t,0)

base_camera=film.camera
def camera(i,n):
    k=i+1
    if k not in CUTS:return base_camera(i,n)
    a,b=span(k)
    assert a<=n<b
    im=father(n-a,b-a) if k==15 else raw(k,CUTS[k][0]+n-a)
    u=(n-a)/(b-a)
    z0,z1,cx,cy=[float(cues[k][key]) for key in ('寄り始','寄り終','基準x','基準y')]
    z=z0+(z1-z0)*(.55*u+.45*film.smooth(u))
    s=W/im.shape[1]*z
    M=np.float32([[s,0,-(z-1)*W*cx],[0,s,-(z-1)*H*cy]])
    out=cv.warpAffine(im,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    film.ambient(out,k,n/F)
    return out

def write_table():
    rows=[]
    for k,r in cues.items():
        row=dict(r,人物動画='',素材開始F='',素材終了F除外='')
        if k in CUTS:
            row.update(内容=TITLES[k],人物動画='人物素材/'+path(k).name,素材開始F=CUTS[k][0],素材終了F除外=CUTS[k][1])
            mode='先頭76Fを168Fへ双方向動き補間' if k==15 else '24fps等速'
            row['動きと文字']='。'.join(x for x in (row['動きと文字'].rstrip('。'),'DomoAI 2.5 Relax、'+mode,TITLES[k]) if x)
        rows.append(row)
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

film.camera=camera
film.write_table=write_table
film.OUT,film.WORK,film.SRC,film.MAIN,film.PRE=OUT,WORK,SRC,MAIN,PRE
def build():
    assert sha(SRC)==REF
    for k in CUTS:validate(k)
    film.export()

def verify():
    # Use the same checks for all original cut boundaries, the shadow, AAC packets and clock.
    for name in ['WORK','SRC','REF','MAIN','PRE','TABLE']:setattr(prev,name,globals()[name])
    prev.OUT=WORK/'検証'
    prev.OUT.mkdir(exist_ok=True)
    (prev.OUT/TABLE).write_bytes((OUT/TABLE).read_bytes())
    prev.verify()
    result=json.loads((prev.OUT/'検査結果_v04.json').read_text())
    (OUT/'全24場面_v05.jpg').write_bytes((prev.OUT/'全24場面_v04.jpg').read_bytes())
    result['DomoAI']={path(k).name:validate(k) for k in CUTS}
    with (OUT/TABLE).open(encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            k=int(r['ID'])
            assert bool(r['人物動画'])==(k in CUTS)
            if k in CUTS:
                assert (path(k).parent.parent/r['人物動画']).samefile(path(k))
                assert (int(r['素材開始F']),int(r['素材終了F除外']))==CUTS[k]
    cap=cv.VideoCapture(str(MAIN))
    for k in CUTS:
        a,b=span(k)
        assert cap.set(cv.CAP_PROP_POS_FRAMES,a-1)
        frames=[]
        errors=[]
        for n in range(a-1,b+1):
            ok,im=cap.read()
            assert ok
            err=float(cv.absdiff(im,draw(n)).mean())
            assert err<7,(k,n,err)
            errors.append(err)
            if n in (a-1,a,b-1,b) or (n-a)%12==6:
                frames.append(cv.resize(im,(320,180),interpolation=cv.INTER_AREA))
        result['DomoAI'][path(k).name].update(checked_frames=len(errors),max_mae=max(errors))
        sheet(frames,WORK/f'本編{k:02d}.jpg')
    cap.release()
    (OUT/'検査結果_v05.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print('4 scenes OK')

# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def comparison():
    sections=[(TITLES[k],int(cues[k]['開始F']),int(cues[k]['終了F除外'])) for k in CUTS]
    dest=OUT/'人物4場面_上下比較_無音.mp4'
    args=FF+['-f','rawvideo','-s','960x1224','-pix_fmt','bgr24','-r','24','-i','-','-an',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
             '-color_trc','bt709','-c:v','libx264','-crf','18','-threads','4','-preset','veryfast','-movflags','+faststart',str(dest)]
    inputs=[cv.VideoCapture(str(x)) for x in (SRC,MAIN)]
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for title,lo,hi in sections:
            panel=Image.new('RGB',(960,1224),(17,22,32))
            d=ImageDraw.Draw(panel)
            font=ImageFont.truetype(str(JP),34,index=2)
            info=f'{lo//1440}:{lo//24%60:02d}   {title}'
            for text,y,colour in [('v04　元の映像',0,IVORY),('v05　人物の動き',612,GOLD)]:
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
    record=OUT/'検査結果_v05.json'
    data=json.loads(record.read_text())
    data[dest.name]=dict(sha256=sha(dest),video=meta['streams'][0],decode='OK',sections=sections)
    record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    {'compare':comparison,'match':match,'inspect':inspect,'build':build,'verify':verify,'table':write_table}[sys.argv[1]]()
