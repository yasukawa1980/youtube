"""DOYO11 v04. Correct the indoor streamer shadow without altering the flight."""
import csv, hashlib, json, sys, subprocess as sp
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import DOYO11_映画版_v03 as prev
from DOYO11_映画版_v03 import BASE,V3,ROOT,film,old,draw,probe,sha,F,N,W,H,FF,JP,IVORY,GOLD
from DOYO11_映画版_v02 import redpaper
WORK=ROOT/'_work/仕上げ_v04'
OUT=WORK/'仕上がり'
OUT.mkdir(parents=True,exist_ok=True)
prev.ASSETS=V3
SRC=V3/'お正月_映画版_v03.mp4'
NAME='お正月_映画版_v04'
MAIN=OUT/(NAME+'.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
TABLE='場面表_v04.csv'
REF='f7fe6889eb43d91f31436cc3160f19b57c4815e4b9d7ada5ef712bf75cd3d9e1'
original_strip=film.strip
audit=[]
def translate_shadow(sh):
    shifted=np.zeros_like(sh)
    shifted[5:,3:]=sh[:-5,:-3]
    if audit_enabled:
        wrapped=np.roll(sh,(5,3),axis=(0,1))
        assert not shifted[:5].any() and not shifted[:,:3].any()
        assert np.array_equal(shifted[5:,3:],wrapped[5:,3:])
        audit.append(int(np.count_nonzero(wrapped[:,:3]>=3)))
    return shifted

audit_enabled=False
def strip(dst,x,y,width,shade,casts=False):
    if not casts:return original_strip(dst,x,y,width,shade,casts)
    # Ribbon cross-sections follow an inextensible centreline. Separate contact shadow.
    d=np.stack([np.gradient(x),np.gradient(y)],1)
    v=np.stack([-d[:,1],d[:,0]],1)
    v*=width[:,None]*.5/np.maximum(.01,np.linalg.norm(v,axis=1)[:,None])
    c=np.stack([x,y],1)
    a,b=c+v,c-v
    xy=np.vstack([a,b[::-1]])
    x0,y0=np.maximum(0,np.floor(xy.min(axis=0)).astype(int)-22)
    x1,y1=np.minimum([W,H],np.ceil(xy.max(axis=0)).astype(int)+22)
    if x1<=x0 or y1<=y0:return
    roi=dst[y0:y1,x0:x1]
    offset=np.array([x0,y0])
    mask=np.zeros(roi.shape[:2],'uint8')
    cv.fillPoly(mask,[np.int32((xy-offset)*16)],255,cv.LINE_AA,4)
    if casts:
        sh=cv.GaussianBlur(mask,(0,0),4.5)
        # Translate without wrapping off-screen shadows to the opposite edge.
        sh=translate_shadow(sh)
        cv.multiply(roi,cv.merge([255-(sh//3)]*3),dst=roi,scale=1/255)
    colour=np.full_like(roi,(33,45,172))
    rim=np.array([17.,23.,22.])
    for j in range(len(c)-1):
        lit=np.minimum(249.,np.array([35.,48.,175.])*shade[j])
        for p,q,k in ((a,c,0.34),(c,b,-.27)):
            poly=np.array([p[j],p[j+1],q[j+1],q[j]])
            cv.fillConvexPoly(colour,np.int32((poly-offset)*16),tuple(lit+rim*k),cv.LINE_AA,4)
    yy,xx=np.nonzero(mask)
    colour[yy,xx]=np.clip(colour[yy,xx].astype('f')+redpaper()[yy%200,xx%210,None],0,255)
    # Soften the edges only, without blurring a moving rectangle into the background.
    alpha=cv.GaussianBlur(mask,(0,0),1.25 if casts else .62)
    cv.GaussianBlur(colour,(3,3),.74,dst=colour)
    cv.blendLinear(roi,colour,(255-alpha).astype('f'),alpha.astype('f'),dst=roi)

def write_table():
    with (V3/'場面表_v03.csv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.DictReader(fp))
    for r in rows:
        for key in ('元絵','補助素材'):
            if r[key].startswith('元絵/'):r[key]='../'+V3.name+'/'+r[key]
        if int(r['ID']) in (10,11,12):r['動きと文字']+='。尾の影の端をゼロ埋め'
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

film.strip=strip
film.write_table=write_table
film.OUT,film.WORK,film.SRC,film.MAIN,film.PRE=OUT,WORK,SRC,MAIN,PRE
if __name__=='__main__' and sys.argv[1]=='build':
    assert sha(SRC)==REF
    film.export()

def table_path(p):
    assert p.startswith('../')
    return BASE/p[3:]
def verify():
    table=list(csv.DictReader((OUT/TABLE).open(encoding='utf-8-sig')))
    assert len(table)==24
    for i,row in enumerate(table):
        assert int(row['開始F'])==old.st[i] and int(row['終了F除外'])==old.st[i+1]
        assert int(row['描画開始F'])==old.st[i]-old.half[i]
        assert int(row['描画終了F除外'])==old.st[i+1]+old.half[i+1]
        assert table_path(row['元絵']).samefile(prev.source(old.ids[i]))
        if row['補助素材']:assert table_path(row['補助素材']).is_file()
    global audit_enabled
    audit_enabled=True
    for n in range(1496,1950):
        before=len(audit)
        film.indoor(np.zeros((H,W,3),np.uint8),10 if n<1656 else 11 if n<1800 else 12,n/F)
        if len(audit)==before:audit.append(0)
    audit_enabled=False
    assert len(audit)==454
    results={'shadow_frames':len(audit),'previous_left_edge_wrap_frames':sum(v>0 for v in audit),'fixed_left_edge_wrap_frames':0}
    for path in [SRC,MAIN,PRE]:
        v,a=probe(path,['-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels'])['streams']
        assert int(v['nb_frames'])==N and v['avg_frame_rate']=='24/1'
        assert float(v['duration'])==float(a['duration'])==N/F
        assert (v['width'],v['height'])==((960,540) if path==PRE else (W,H))
        pts=sorted([(p['pts'],p['duration']) for p in probe(path,['-select_streams','v:0','-show_entries','packet=pts,duration'])['packets']])
        aac=probe(path,['-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256'])['packets']
        assert all(p['data_hash'].startswith('SHA256:') for p in aac)
        if path==SRC:
            assert sha(path)==REF
            v0,a0,pts0,aac0=v,a,pts,aac
        assert v0['time_base']==v['time_base'] and pts0==pts and a==a0 and aac==aac0
        assert pts==[(i*512,512) for i in range(N)]
        sp.run(FF+['-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
        results[path.name]=dict(sha256=sha(path),size=path.stat().st_size,video=v,audio=a,decode='OK',video_pts_match=len(pts),aac_packets_match=len(aac),aac_packet_table=hashlib.sha256(json.dumps(aac).encode()).hexdigest())
        print(path.name,len(pts),len(aac),sha(path),flush=True)
    cap=cv.VideoCapture(str(MAIN))
    mids=[(old.st[i]+old.st[i+1])//2 for i in range(24)]
    details=[130,482,564,600,680,755,822,930,937,965,1012,1017,1020,1025,1028,1032,1090,1330,1495,1496,1512,1640,1700,2310,2700,2755,2756,2778,2880,2910,3648,3850]
    details=list(range(1668,1696,4))+list(range(1732,1796,8))+[1800]
    samples=set(range(0,N,24))|set(mids+details+[N-1])
    edges={i for n in old.st[1:-1] for i in (n-1,n,n+1)}
    cache={};err=[]
    for n in range(N):
        assert cap.grab()
        if n in samples or n in edges:
            ok,img=cap.retrieve()
            assert ok
            if n in edges:
                error=cv.absdiff(img,draw(n)).mean()
                assert error<7,(n,error)
                err.append(float(error))
            cache[n]=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
    cap.release()
    def sheet2(keys,p,width=384,cols=4):
        data=[cache[n] if width==384 else cv.resize(cache[n],(width,width*9//16),interpolation=cv.INTER_AREA) for n in keys]
        while len(data)%cols:data.append(np.zeros_like(data[0]))
        assert cv.imwrite(str(p),np.vstack([np.hstack(data[j:j+cols]) for j in range(0,len(data),cols)]))
    sheet2(mids,OUT/'全24場面_v04.jpg')
    sheet2(details,WORK/'切替確認_確定.jpg')
    for i in range(4):sheet2([24*j for j in range(42*i,42*(i+1))],WORK/f'確定秒{42*i}.jpg',192,6)
    results['boundary_frames']=len(err)
    results['maximum_mean_absolute_error_8bit']=max(err)
    results['scene_source_sha256']={p:sha(table_path(p)) for p in sorted(set(r['元絵'] for r in table))}
    results['asset_sha256']={p.name:sha(p) for p in sorted((V3/'元絵').glob('*.png'))}
    (OUT/'検査結果_v04.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print('cuts',len(err),max(err),flush=True)
if __name__=='__main__' and sys.argv[1]=='verify':verify()


if __name__=='__main__' and sys.argv[1]=='compare':
    dest=OUT/'赤い紐_拡大比較_無音.mp4'
    args=FF+['-f','rawvideo','-s','1200x800','-pix_fmt','bgr24','-r','24','-i','-','-an',
             '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
             '-color_trc','bt709','-c:v','libx264','-crf','14','-movflags','+faststart',str(dest)]
    inputs=[cv.VideoCapture(str(f)) for f in [SRC,MAIN]]
    panel=Image.new('RGB',(1200,800),(21,25,34))
    d=ImageDraw.Draw(panel)
    font=ImageFont.truetype(str(JP),32,index=2)
    for y,text,col in [(0,'v03　修正前',IVORY),(400,'v04　修正後',GOLD)]:
        d.text((25,y+32),text,font=font,fill=col,anchor='lm')
    frame=cv.cvtColor(np.asarray(panel),cv.COLOR_RGB2BGR)
    for c in inputs:assert c.set(cv.CAP_PROP_POS_FRAMES,68*24)
    with sp.Popen(args,stdin=sp.PIPE) as proc:
        for n in range(68*24,75*24):
            for c,y in zip(inputs,[68,468]):
                ok,img=c.read()
                assert ok and round(c.get(cv.CAP_PROP_POS_FRAMES))==n+1
                frame[y:y+332]=img[700:1032,720:]
            proc.stdin.write(memoryview(frame))
        proc.stdin.close()
        assert proc.wait()==0
    for c in inputs:c.release()
    sp.run(FF+['-i',str(dest),'-f','null','-'],check=True)
