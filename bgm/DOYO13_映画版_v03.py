"""どこかで春が v03。v02 の独立した3区間を置き換え、残りを無再圧縮でつなぐ。"""
import csv, json, sys, subprocess as sp
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
import DOYO13_映画版_v02 as old

W = old.ROOT/'_work/仕上げ_v03'
OUT = W/'仕上がり'
OUT.mkdir(parents=True, exist_ok=True)
FF = old.FF
MASTER = OUT/'どこかで春が_映画版_v03.mp4'
PHONE = OUT/'どこかで春が_映画版_v03_スマホ試写.mp4'
REEL = OUT/'ふきのとうと梅_修正確認_v03.mp4'
SPLITS = [0,1602,1818,2070,2118,2178,2286,3600]
EDIT = [1,3,5]
REF = json.loads((old.ROOT/'検査結果_v02.json').read_text())
def sources():
    for p in (old.MAIN, old.PRE):
        assert old.sha(p) == REF[p.name]['sha256']
    assert old.sha(old.path(17)) == REF['DomoAI'][old.path(17).name]['sha256']
    assert old.sha(old.ROOT/'_work/元絵/10.png') == 'ba17c880d35548a91d12f6855d50dc4ccb259e8f1219400be63669a39cf8a631'

@lru_cache(2)
def patch(first):
    # 同じテイクの息のない背景を、元のカメラ移動と拡大より前に合成。
    # 境界は逆光の髪の内側から肩の手前まで。目・鼻・口の動きは保つ。
    plate = old.raw(17, 0 if first else 170).copy()
    y,x = np.mgrid[0:720,0:1280]
    edge = np.interp(y,[0,120,210,260,340,375,415,465,550,610],
        [630,621,617,623,616,575,540,485,365,330] if first else
        [545,531,528,532,541,537,494,465,365,330])
    def ease(t):
        u=np.clip(t,0,1)
        return u*u*(3-2*u)
    alpha = (ease((edge+12-x)/24)*ease((610-y)/70)).astype('float32')[:,:,None]
    return plate,alpha

stretch_v02 = old.stretch
def no_mist(k,n,length,lo,hi):
    src=stretch_v02(k,n,length,lo,hi)
    assert k==17 and lo in (0,123)
    bg,a=patch(lo==0)
    return (src+(bg.astype('float32')-src)*a+0.5).astype('uint8')
old.stretch=no_mist

@lru_cache(1)
def still():
    return old.base_camera(13,1602)

def target(f):
    if 1602<=f<1818:
        return still()
    return old.camera(16,f)

def inspect():
    for f in (2088,2108,2178,2215,2238,2285):
        frame=target(f)
        assert cv.imwrite(str(W/f'修正{f}.jpg'),frame[:700,:1060])

def ff(*args):
    sp.run(FF+list(map(str,args)),check=True)

def render(i):
    a,b=SPLITS[i:i+2]
    cmd=FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-',
        '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
        '-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast',
        '-crf','15','-threads','5','-g','48',str(W/f'newHD{i}.mp4')]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for f in range(a,b):
            proc.stdin.write(memoryview(target(f)))
        proc.stdin.close()
        assert proc.wait()==0
    ff('-i',W/f'newHD{i}.mp4','-vf','scale=960:540:flags=lanczos','-c:v','libx264',
       '-preset','veryfast','-crf','19',W/f'newSD{i}.mp4')

def assemble(src,dst,label):
    ff('-i',src,'-map','0:v','-c','copy','-avoid_negative_ts','disabled','-f','segment',
       '-segment_frames',','.join(map(str,SPLITS[1:-1])),'-reset_timestamps',1,W/f'old{label}%d.mp4')
    lines=[]
    for i,(a,b) in enumerate(zip(SPLITS,SPLITS[1:])):
        p=W/(('new' if i in EDIT else 'old')+f'{label}{i}.mp4')
        meta=old.probe(p,['-show_streams','-show_data_hash','sha256'])['streams'][0]
        assert int(meta['nb_frames'])==b-a and float(meta['start_time'])==0
        if not i: header=meta['extradata_hash']
        assert meta['extradata_hash']==header,(i,meta['extradata_hash'],header)
        lines.extend([f'file {p.name}',f'duration {(b-a)/24}'])
    lst=W/f'join{label}.txt'
    lst.write_text('\n'.join(lines)+'\n')
    ff('-f','concat','-safe',0,'-auto_convert',0,'-i',lst,'-i',src,
       '-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',dst)

def tables():
    for base in ('場面表','採用区間'):
        with (old.ROOT/(base+'_v02.csv')).open(encoding='utf-8-sig') as f:
            rows=list(csv.DictReader(f))
        draft=[]
        for r in rows:
            key='動画' if base=='場面表' else '素材'
            if r[key].startswith('動画素材/'):
                r[key]='../映画版_v02_20261231/'+r[key]
            if r.get('ID')=='14':
                r.update(動画='',寄り始=1,寄り終=1,基準x=.54,基準y=.58,動きと文字='10.png 固定。寄り・挿入なし')
            if r.get('場面')=='14':
                if r['本編開始F']!='1602': continue
                r.update(本編終了F除外=1818,素材='../映画版_v01_20261231/元絵/10.png',
                    素材開始F='',素材終了F除外='',寄り始=1,寄り終=1,基準x=.54,基準y=.58,処理='静止画',意図='女の子と芽を同じ画角で固定')
            if r.get('ID')=='17': r['動きと文字']='白い息を除去。採用区間_v03.csvを優先'
            if r.get('場面')=='17' and r['本編開始F'] in ('2070','2178'):
                r['処理']+='、背景に同素材の'+('0' if r['本編開始F']=='2070' else '170')+'Fを合成'
            if '動きと文字' in r:
                r['動きと文字']=r['動きと文字'].replace('区間_v02','区間_v03')
            draft.append(r)
        with (OUT/(base+'_v03.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
            writer.writeheader()
            writer.writerows(draft)

def build():
    sources()
    tables()
    for i in EDIT:
        render(i)
        print(i,'encoded',flush=True)
    assemble(old.MAIN,MASTER,'HD')
    assemble(old.PRE,PHONE,'SD')
    ff('-ss',64,'-i',MASTER,'-t',34,'-c:v','libx264','-preset','veryfast','-crf',16,
       '-c:a','aac','-b:a','256k','-movflags','+faststart',REEL)

if __name__=='__main__':
    if sys.argv[1]=='inspect': inspect()
    if sys.argv[1]=='build': build()

def packets(p,track):
    return old.probe(p,['-select_streams',track,'-show_packets','-show_data_hash','sha256',
        '-show_entries','packet=pts,dts,duration,data_hash'])['packets']

def verify():
    sources()
    changed={f for i in EDIT for f in range(SPLITS[i],SPLITS[i+1])}
    report={'ranges':[[SPLITS[i],SPLITS[i+1]] for i in EDIT],'changed':len(changed)}
    base_audio=packets(old.MAIN,'a:0')
    for src,dst in [(old.MAIN,MASTER),(old.PRE,PHONE),(None,REEL)]:
        ff('-i',dst,'-map',0,'-f','null','-')
        v,a=old.probe(dst,['-show_entries','stream=codec_name,start_time,nb_frames,duration,width,height,avg_frame_rate,time_base,sample_rate,channels'])['streams']
        duration=34 if dst==REEL else 150
        assert float(v['duration'])==float(a['duration'])==duration
        assert float(v['start_time'])==float(a['start_time'])==0
        assert (v['width'],v['height'])==((960,540) if dst==PHONE else (1920,1080))
        assert v['avg_frame_rate']=='24/1' and v['time_base']=='1/12288'
        frames=packets(dst,'v:0')
        assert sorted(x['pts'] for x in frames)==list(range(0,duration*12288,512))
        result=dict(video=v,audio=a,sha256=old.sha(dst),bytes=dst.stat().st_size,decoded=True,pts=len(frames))
        if src:
            assert base_audio==packets(dst,'a:0')
            video={x['pts']:x for x in packets(src,'v:0')}
            same=[x for x in frames if x['pts']//512 not in changed]
            assert all(x==video[x['pts']] for x in same)
            result.update(unchanged_video_packets=len(same),identical_audio_packets=len(base_audio))
        report[dst.name]=result
        print(dst.name,result,flush=True)
    # 符号化後の静止画と元絵、梅の枝周囲と合成後の背景を全差し替えフレームで比較。
    with (OUT/'場面表_v03.csv').open(encoding='utf-8-sig') as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==24
    for i,row in enumerate(rows):
        assert int(row['開始F'])==old.film.st[i] and int(row['終了F除外'])==old.film.st[i+1]
    cap=cv.VideoCapture(str(MASTER))
    frames=[]; errors=[]; haze=[]
    for i in EDIT:
        start,end=SPLITS[i:i+2]
        assert cap.set(cv.CAP_PROP_POS_FRAMES,start-1)
        for n in range(start-1,end+1):
            ok,img=cap.read()
            assert ok and round(cap.get(cv.CAP_PROP_POS_FRAMES))==n+1
            if n in (start-1,start,(start+end)//2,end-1,end):
                frames.append(cv.resize(img,(320,180),interpolation=cv.INTER_AREA))
            if start<=n<end:
                diff=cv.absdiff(img,target(n))
                errors.append(float(diff.mean()))
                if i!=1:
                    # 32pxごとの局所的な明るさの変化を確認
                    tile=diff[:768,:768]
                    haze.append(float(cv.resize(tile,(24,24),interpolation=cv.INTER_AREA).max()))
    cap.release()
    old.sheet(frames,W/'境界_v03.jpg',5)
    assert len(errors)==len(changed) and max(errors)<7
    report['image_checks']=dict(frames=len(errors),max_mean_abs_error=max(errors),
        plum_frames=len(haze),max_tile_mean_abs_error=max(haze))
    print(report['image_checks'],flush=True)
    (OUT/'検査結果_v03.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')

if __name__=='__main__' and sys.argv[1]=='verify':
    verify()
