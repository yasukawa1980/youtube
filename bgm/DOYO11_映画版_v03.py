"""DOYO11 v03. Reuse the v02 renderer and cue points. Run in a fresh process per task."""
import csv, hashlib, json, sys, subprocess as sp
from functools import lru_cache
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import DOYO11_映画版_v02 as film
from DOYO11_映画版_v02 import (ROOT, BASE, V1, old, smooth, draw, sha, probe, F, N, W, H,
                            FF, JP, IVORY, GOLD)

WORK=ROOT/'_work/仕上げ_v03'
OUT=WORK/'仕上がり'
OUT.mkdir(parents=True,exist_ok=True)
V2=BASE/'映画版_v02_20261229'
V3=BASE/'映画版_v03_20261229'
ASSETS=WORK if (WORK/'元絵').is_dir() else V3
SRC=V2/'お正月_映画版_v02.mp4'
NAME='お正月_映画版_v03'
MAIN=OUT/(NAME+'.mp4')
PRE=OUT/(NAME+'_スマホ試写.mp4')
TABLE='場面表_v03.csv'
REPLACED={'02','04','05','06','07','09','10','15','17'}
def source(name):
    if name in REPLACED:
        return ASSETS/'元絵'/('06logo.png' if name=='06' else name+'.png')
    return V1/'元絵'/(name+'.png')

@lru_cache(9)
def plate(name):
    im=cv.imread(str(source(name)))
    assert im is not None,name
    return im

@lru_cache(1)
def daylight():
    # Sample the new paper between bamboo joints. Correct illumination for daylight on the flying mesh.
    corners=np.float32([[1157,246],[1370,238],[1300,610],[1082,601]])
    matrix=cv.getPerspectiveTransform(corners,np.float32([[0,0],[359,0],[359,493],[0,493]]))
    face=cv.warpPerspective(plate('06'),matrix,(360,494),flags=cv.INTER_CUBIC).astype('f')
    y,x=np.mgrid[:494,:360].astype('f')
    # Estimate paper illumination from unprinted side margins, excluding the crest and frame.
    mask=np.float32(((x<28)|(x>332)|(y<38)|(y>421))&(x>9)&(x<350)&(y>10)&(y<480))
    den=cv.GaussianBlur(mask,(0,0),75)
    light=cv.GaussianBlur(face*mask[:,:,None],(0,0),75)/np.maximum(den[:,:,None],.001)
    paper=face/np.maximum(light,18)*np.float32([195,223,245])
    paper*=.98+.027*np.sin(x[:,:,None]*.031)
    return np.clip(paper,0,255).astype('uint8')

base_camera=film.camera
film.settings[7]=(1.00,1.045,.38,.42)
def camera(i,n):
    if i!=6:
        return base_camera(i,n)
    # Brief dissolve between matching expressions. Keep the same framing throughout.
    u=(n-old.st[i])/(old.st[i+1]+old.half[i+1]-old.st[i])
    z0,z1,cx,cy=film.settings[7]
    z=z0+(z1-z0)*(.55*u+.45*smooth(u))
    b=smooth((n-1012)/16)
    image=cv.addWeighted(plate('09'),1-b,plate('07'),b,0)
    h,w=image.shape[:2]
    s=max(W/w,H/h)*z
    M=np.float32([[s,0,-(s*w-W)*cx],[0,s,-(s*h-H)*cy]])
    return cv.warpAffine(image,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)

def write_table():
    with (V2/'場面表_v02.csv').open(encoding='utf-8-sig') as fp:
        rows=list(csv.DictReader(fp))
    for i,r in enumerate(rows):
        n=i+1
        name=old.ids[i]
        r['元絵']=str(source(name).relative_to(ASSETS)) if name in REPLACED else '../'+V1.name+'/'+r['元絵']
        if n==5:r['動きと文字']='夜の玄関、青い間接光'
        if n==6:r['動きと文字']='仰向けで眠る娘、父の手、行灯の明滅'
        if n==7:
            r['内容']='寝たふりの微笑み'
            r['動きと文字']='09から07へ1012–1028Fで微笑み。07は1012Fから使用'
            r['補助素材区間F']='[936,1028)'
            for key,val in zip(('寄り始','寄り終','基準x','基準y'),film.settings[7]):r[key]=val
        if n==9:r['動きと文字']='仰向けの寝顔。尺八の頭で朝へ直切り'
        if n==10:r['動きと文字']='眠たげに目を細く開ける。'+r['動きと文字']
        if n in (10,11,12,18,19,23,24):r['補助素材']='元絵/06logo.png'
        if n in (2,4,6,15,17,18,19,23,24):
            r['動きと文字']='凧に満月と水面。'+r['動きと文字']
    with (OUT/TABLE).open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

old.plate=plate
film.papertex=daylight
film.camera=camera
film.write_table=write_table
film.OUT,film.WORK,film.SRC,film.MAIN,film.PRE=OUT,WORK,SRC,MAIN,PRE
if __name__=='__main__' and sys.argv[1]=='check':
    film.sheet([6,20,25,34,40,43,56,63,70,98,112,115,117,123,160],'確認.jpg',512,3)
if __name__=='__main__' and sys.argv[1]=='build':
    assert sha(SRC)=='3077070dc98ba21ceff8bac6d4a0e28a0d0dae52fea81e60e1d48b961ca1b77e'
    film.export()

def table_path(p):
    if p.startswith('../'+V1.name+'/'):
        return BASE/p[3:]
    return ASSETS/p

def verify():
    table=list(csv.DictReader((OUT/TABLE).open(encoding='utf-8-sig')))
    assert len(table)==24
    for i,row in enumerate(table):
        assert int(row['開始F'])==old.st[i] and int(row['終了F除外'])==old.st[i+1]
        assert int(row['描画開始F'])==old.st[i]-old.half[i]
        assert int(row['描画終了F除外'])==old.st[i+1]+old.half[i+1]
        assert table_path(row['元絵']).samefile(source(old.ids[i]))
        if row['補助素材']:assert (ASSETS/row['補助素材']).is_file()
    results={}
    for path in [SRC,MAIN,PRE]:
        v,a=probe(path,['-show_entries','stream=codec_name,width,height,nb_frames,avg_frame_rate,time_base,start_time,duration,sample_rate,channels'])['streams']
        assert int(v['nb_frames'])==N and v['avg_frame_rate']=='24/1'
        assert float(v['duration'])==float(a['duration'])==N/F
        assert (v['width'],v['height'])==((960,540) if path==PRE else (W,H))
        pts=sorted([(p['pts'],p['duration']) for p in probe(path,['-select_streams','v:0','-show_entries','packet=pts,duration'])['packets']])
        aac=probe(path,['-select_streams','a:0','-show_packets','-show_entries','packet=pts,dts,duration,data_hash','-show_data_hash','sha256'])['packets']
        assert all(p['data_hash'].startswith('SHA256:') for p in aac)
        if path==SRC:
            assert sha(path)=='3077070dc98ba21ceff8bac6d4a0e28a0d0dae52fea81e60e1d48b961ca1b77e'
            v0,a0,pts0,aac0=v,a,pts,aac
        assert v0['time_base']==v['time_base'] and pts0==pts and a==a0 and aac==aac0
        assert pts==[(i*512,512) for i in range(N)]
        sp.run(FF+['-i',str(path),'-map','0:v','-map','0:a','-f','null','-'],check=True)
        results[path.name]=dict(sha256=sha(path),size=path.stat().st_size,video=v,audio=a,decode='OK',video_pts_match=len(pts),aac_packets_match=len(aac),aac_packet_table=hashlib.sha256(json.dumps(aac).encode()).hexdigest())
        print(path.name,len(pts),len(aac),sha(path),flush=True)
    cap=cv.VideoCapture(str(MAIN))
    mids=[(old.st[i]+old.st[i+1])//2 for i in range(24)]
    details=[130,482,564,600,680,755,822,930,937,965,1012,1017,1020,1025,1028,1032,1090,1330,1495,1496,1512,1640,1700,2310,2700,2755,2756,2778,2880,2910,3648,3850]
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
    sheet2(mids,OUT/'全24場面_v03.jpg')
    sheet2(details,WORK/'切替確認_確定.jpg')
    for i in range(4):sheet2([24*j for j in range(42*i,42*(i+1))],WORK/f'確定秒{42*i}.jpg',192,6)
    results['boundary_frames']=len(err)
    results['maximum_mean_absolute_error_8bit']=max(err)
    results['scene_source_sha256']={p:sha(table_path(p)) for p in sorted(set(r['元絵'] for r in table))}
    results['asset_sha256']={p.name:sha(p) for p in sorted((ASSETS/'元絵').glob('*.png'))}
    (OUT/'検査結果_v03.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    print('cuts',len(err),max(err),flush=True)
if __name__=='__main__' and sys.argv[1]=='verify':verify()

# Vertical, silent before/after reel for phone review. Both panels always use the same frame.
def comparison():
    sections=[('娘と凧',120,192),('夜の玄関',576,672),('寝かしつけ',744,864),('寝たふり',960,1080),('寝起き',1488,1632),('父と凧',2328,2400),('初空へ',2712,2856)]
    dest=OUT/(NAME+'_新旧比較_無音.mp4')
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
            for text,y,colour in [('v02　元の映像',0,IVORY),('v03　今回の映像',612,GOLD)]:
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
    record=OUT/'検査結果_v03.json'
    data=json.loads(record.read_text())
    data[dest.name]=dict(sha256=sha(dest),video=meta['streams'][0],decode='OK',sections=sections)
    record.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__' and sys.argv[1]=='compare':comparison()
