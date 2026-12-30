"""雪 v04。前版から2場面を変更。区間は24fps、0起点、終端を含めない。"""
import csv, sys, json, subprocess as sp
from functools import lru_cache
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw
import DOYO12_映画版_v03 as prev
from DOYO12_映画版_v02 import (ROOT, W,H,N,F, film, draw, FF, IVORY,GOLD,
                              grid,span,sha,probe,sheet)

WORK=ROOT/'_work/仕上げ_v04'
OUT=WORK/'仕上がり'
OUT.mkdir(exist_ok=True,parents=True)
SRC=prev.MAIN
REF='0f4ae3a6d554dd2d54ecd5ccb1dc1d04016c69f1474cc9c2cf7e88fd2150428f'
MAIN=OUT/'雪_映画版_v04.mp4'
PRE=OUT/'雪_映画版_v04_スマホ試写.mp4'
TABLE='場面表_v04.csv'
TITLES={7:'玄関で雪を見る',17:'手袋に積もった雪'}
with (prev.OUT/prev.TABLE).open(encoding='utf-8-sig') as f:
    cues={int(r['ID']):r for r in csv.DictReader(f)}
# v03の静止画区間だけを置換。入口と出口は元のカット割りどおり。
CUTS={7:(1039,1147,8,116),17:(2396,2541,0,53)}
def path(k):
    return OUT/f'動画素材/S{k:02d}_Relax_v04.mp4'

def validate(k):
    p=path(k)
    streams=probe(p,['-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration'])['streams']
    v=streams[0]
    assert len(streams)==1 and v['codec_type']=='video' and v['avg_frame_rate']=='24/1'
    assert v['width']==1280 and v['height']==720 and 0<=CUTS[k][2]<CUTS[k][3]<=int(v['nb_frames'])
    sp.run(FF+['-i',str(p),'-f','null','-'],check=True)
    def small(im):return cv.resize(im,(160,90),interpolation=cv.INTER_AREA)
    scores=sorted((float(cv.absdiff(small(raw(k,0)),small(prev.plate(j))).mean()),j) for j in CUTS)
    assert scores[0][1]==k and scores[0][0]<25 and scores[0][0]+12<scores[1][0],scores
    return dict(streams=streams,sha256=sha(p),first_frame_match=scores,source_sha256=sha(prev.art(k)))

def inspect():
    for k in CUTS:
        if not path(k).exists():continue
        info=validate(k)
        print(k,info)
        frames=[]
        for n in range(0,int(info['streams'][0]['nb_frames']),12):
            x=cv.resize(raw(k,n),(288,162),interpolation=cv.INTER_AREA)
            cv.putText(x,str(n),(5,155),cv.FONT_HERSHEY_SIMPLEX,.5,(40,230,250),1,cv.LINE_AA)
            frames.append(x)
        sheet(frames,WORK/f'S{k:02d}.jpg',4)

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



def camera(i,n):
    k=i+1
    if k not in CUTS or not CUTS[k][0]<=n<CUTS[k][1]:
        return prev.camera(i,n)
    a,b,lo,hi=CUTS[k]
    im=stretch(k,n-a,b-a,lo,hi)
    z0,z1,cx,cy=prev.ZOOMS[k]
    u=(n-a)/(b-a-1)
    z=z0+(z1-z0)*(.55*u+.45*film.smooth(u))
    h,w=im.shape[:2]
    width=w/z
    return prev.crop(im,(w-width)*cx,(h-width*H/W)*cy,width)

def write_table():
    rows=[]
    with (prev.OUT/'採用区間_v03.csv').open(encoding='utf-8-sig') as f:
        detail=list(csv.DictReader(f))
    for k,r in cues.items():
        row=dict(r)
        if k in CUTS:
            a,b,lo,hi=CUTS[k]
            row['元絵']='../映画版_v03_20261230/'+r['元絵']
            row.update(動画='動画素材/'+path(k).name,素材開始F=lo,素材終了F除外=hi)
            target,=[e for e in detail if int(e['開始F'])==a and int(e['終了F除外'])==b]
            assert target['素材']==r['元絵']
            target.update(素材=row['動画'],素材開始F=lo,素材終了F除外=hi,内容=TITLES[k]+'。DomoAI 2.5 Relax。'+('等速' if b-a==hi-lo else '双方向動き補間'))
        if k in prev.CUTS:
            row['動きと文字']='。'.join(e['内容'] for e in detail if int(e['ID'])==k)+'。詳細は採用区間_v04.csv'
        rows.append(row)
    for name,items in [(TABLE,rows),('採用区間_v04.csv',detail)]:
        with (OUT/name).open('w',encoding='utf-8-sig',newline='') as fp:
            w=csv.DictWriter(fp,fieldnames=items[0].keys(),lineterminator='\n')
            w.writeheader()
            w.writerows(items)

film.camera=camera
# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def comparison():
    sections=[(TITLES[k],int(cues[k]['開始F']),int(cues[k]['終了F除外'])) for k in CUTS]
    dest=OUT/'玄関と手袋_2場面_上下比較_無音.mp4'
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
            for text,y,colour in [('v03　修正前',0,IVORY),('v04　動画化',612,GOLD)]:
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
    record=OUT/'検査結果_v04.json'
    data=json.loads(record.read_text())
    data[dest.name]=dict(sha256=sha(dest),video=meta['streams'][0],decode='OK',sections=sections)
    record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')

def build():
    assert sha(SRC)==REF
    for k in CUTS:
        validate(k)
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
    report={'DomoAI':{path(k).name:validate(k) for k in CUTS},'cuts':CUTS}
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
        assert bool(r['動画'])==bool(cues[k]["動画"])
        if k in CUTS:
            assert r['動画'].endswith(path(k).name)
            lo,hi,a,b=CUTS[k]
            assert (int(r['素材開始F']),int(r['素材終了F除外']))==(a,b)
            replaced.update(range(lo,hi))
            checks.update(range(lo-1,hi+1))
    boundaries={i+j for i in film.st[1:-1] for j in (-1,0,1)}
    centers={(a+b)//2 for a,b in zip(film.st,film.st[1:])}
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
            if n in centers|boundaries:cache[n]=cv.resize(y,(320,180),interpolation=cv.INTER_AREA)
    orig.release();edit.release()
    assert max(diffs)<4
    sheet([cache[i] for i in sorted(centers)],OUT/'全24場面_v04.jpg')
    sheet([cv.resize(cache[i],(192,108),interpolation=cv.INTER_AREA) for i in sorted(boundaries)],WORK/'境界.jpg',6)
    report['checks']=dict(replaced=len(replaced),unchanged=len(diffs),draw_checks=len(errs),
        max_draw_mae=max(errs),max_unchanged_mae=max(diffs),mean_unchanged_mae=np.mean(diffs))
    print(report['checks'],flush=True)
    (OUT/'検査結果_v04.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__':
    {'build':build,'verify':verify,'compare':comparison,'table':write_table,'inspect':inspect}[sys.argv[1]]()
