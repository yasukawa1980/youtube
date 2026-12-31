"""朧月夜 映画版v03。初版の描画器とv02の素材を使い、指定された6カットを修正。"""
import sys,csv,json,subprocess as sp,shutil
from pathlib import Path
from functools import lru_cache
import cv2 as cv
import numpy as np
import DOYO14_映画版_v02 as v
from DOYO14_映画版_v02 import film,ROOT,FF,N,F,draw,probe,sha,sheet,span
WORK=ROOT/'_work/仕上げ_v03'
OUT=WORK/'仕上がり'
M2=v.V1.parent/'映画版_v02_20270101'
SSD2=Path('/Volumes/ESD-02')/M2.relative_to('/Users/ryo/Desktop')
SRC=SSD2/'朧月夜_映画版_v02.mp4'
MAIN=OUT/'朧月夜_映画版_v03.mp4'
PRE=OUT/'朧月夜_映画版_v03_スマホ試写.mp4'
SHORT=OUT/'朧月夜_修正5点_音付き.mp4'
TABLE='場面表_v03.csv'
PART='採用区間_v03.csv'
REPORT='検査結果_v03.json'
CHANGED=(12,14,19,23,24,26)
IMAGES={12:'07_v03',14:'10_v03',23:'18b_v03',24:'10_v03',26:'19_v03'}
NEW=(12,23,26)
OLD=json.loads((ROOT/'保存照合_v02.json').read_text())['SHA256']
def filepath(k,original=False):
    if k in NEW:return OUT/f'動画素材/S{k:02d}_Relax_v03.mp4'
    return M2/f'動画素材/S{v.TAKE.get(k,k):02d}_Relax_v02.mp4'
def relative(k):
    return ('../'+M2.name+'/' if k not in NEW else '')+'動画素材/'+filepath(k).name
v.path=filepath
v.CUTS.update({12:(0,101),19:(74,144),23:(0,161),26:(0,241)})
v.ZOOMS.update({12:(1.57,1.63,.41,.30),23:(1.107,1.085,.5,0.)})
v.TITLES.update({12:'横顔で月を見上げる',19:'歩幅を小さくして止まる',23:'離れたまま笑い合う',26:'髪を結った祖母と歩く'})
for k in (14,24):
    film.ids[k-1]=IMAGES[k]
    entry=list(film.edl[k-1])
    entry[2:6]=(1.06,1,.50,.56) if k==14 else (1.115,1.035,.50,.60)
    film.edl[k-1]=tuple(entry)
oldplate=film.plate
@lru_cache(2)
def plate(name):
    if name not in IMAGES.values():return oldplate(name)
    x=cv.imread(str(OUT/'元絵'/(name+'.png')))
    assert x is not None
    return x
film.plate=plate
def readcsv(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def writecsv(p,data):
    with p.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=data[0].keys(),lineterminator='\n')
        w.writeheader();w.writerows(data)
def table():
    rows=readcsv(ROOT/'場面表_v02.csv')
    cuts=[]
    for row in rows:
        k=int(row['ID'])
        if k in IMAGES:row['元絵']='元絵/'+IMAGES[k]+'.png'
        if k in (14,24):
            row.update(zip(('寄り始','寄り終','基準x','基準y'),film.edl[k-1][2:6]))
            row['動きと文字']='引き気味の構図で掌を合わせる'+('。夕景の色補正' if k==24 else '')
        if k not in v.CUTS:continue
        row['動画']=relative(k)
        if k in v.PARTS:row['動きと文字']='採用区間_v03.csvを参照'
        elif k in CHANGED:
            row.update(内容=v.TITLES[k],素材開始F=v.CUTS[k][0],素材終了F除外=v.CUTS[k][1])
            row.update(zip(('寄り始','寄り終','基準x','基準y'),v.ZOOMS[k]))
            row['動きと文字']='低音の箏。夕景の色補正。双方向補間、速度比69/49' if k==19 else 'DomoAI 2.5 Relax、等速'
            if k==12:row['動きと文字']='横顔。双方向補間、速度比100/139'
            if k==23:row['動きと文字']='笑い合う。双方向補間、速度比160/199'
        if k==26:row['内容']=v.TITLES[k]
        a,b=span(k)
        for length,lo,hi,z,pic,why in v.pieces(k):
            assert not pic
            cuts.append(dict(場面=k,本編開始F=a,本編終了F除外=a+length,素材=relative(k),素材開始F=lo,
                素材終了F除外=hi,寄り始=z[0],寄り終=z[1],基準x=z[2],基準y=z[3],処理=v.timing(length,lo,hi),意図=why))
            a+=length
        assert a==b
    writecsv(OUT/TABLE,rows);writecsv(OUT/PART,cuts)
def source_checks():
    assert sha(SRC)==OLD[SRC.name]
    report={}
    for k in v.CUTS:
        p=filepath(k)
        if k not in NEW:
            assert sha(p)==OLD['動画素材/'+p.name]
            continue
        streams=probe(p,['-show_entries','stream=width,height,avg_frame_rate,codec_type,nb_frames,duration'])['streams']
        assert len(streams)==1
        s=streams[0]
        assert (s['width'],s['height'],s['avg_frame_rate'])==(1280,720,'24/1')
        assert v.CUTS[k][1]<=int(s['nb_frames'])
        sp.run(FF+['-i',str(p),'-f','null','-'],check=True)
        def thumb(x):return cv.resize(x,(160,90),interpolation=cv.INTER_AREA)
        first=thumb(v.raw(k,0))
        match=sorted((float(cv.absdiff(first,thumb(plate(IMAGES[j]))).mean()),j) for j in NEW)
        assert match[0][1]==k and match[0][0]<25
        report[p.name]=dict(stream=s,sha256=sha(p),first_frame=match[0],decode='OK')
    return report
def build():
    assert not any(p.exists() for p in (MAIN,PRE,SHORT))
    source_checks();table()
    ff=FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',str(SRC),
        '-map','0:v','-map','1:a','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
        '-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','15',
        '-threads','5','-g','48','-c:a','copy','-movflags','+faststart',str(MAIN)]
    with sp.Popen(ff,stdin=sp.PIPE) as proc:
        for n in range(N):
            if n in film.st:print(n,flush=True)
            proc.stdin.write(memoryview(draw(n)))
        proc.stdin.close()
        assert proc.wait()==0
    sp.run(FF+['-i',str(MAIN),'-vf','scale=960:540:flags=lanczos','-c:v','libx264',
        '-preset','veryfast','-crf','19','-c:a','copy','-movflags','+faststart',str(PRE)],check=True)
    excerpt()
# 5点を順に試写。後半の手つなぎも含む。
SECTIONS=[(58,66),(71,76),(97,105),(113,127),(131,142)]
def excerpt():
    cmd=FF.copy();parts=[];maps=''
    for i,(a,b) in enumerate(SECTIONS):
        cmd.extend(['-ss',str(a),'-t',str(b-a),'-i',str(MAIN)])
        parts+= [f'[{i}:v]setpts=PTS-STARTPTS[v{i}]',
            f'[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.10,afade=t=out:st={b-a-.14}:d=0.14[a{i}]']
        maps+=f'[v{i}][a{i}]'
    parts.append(maps+'concat=n=5:v=1:a=1[v][a]')
    sp.run(cmd+['-filter_complex',';'.join(parts),'-map','[v]','-map','[a]','-c:v','libx264','-crf','16',
        '-preset','veryfast','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-c:a','aac','-b:a','256k','-movflags','+faststart',str(SHORT)],check=True)

def verify():
    report={'DomoAI':source_checks(),'sections':SECTIONS}
    for p in (SRC,MAIN,PRE,SHORT):
        dur=sum(b-a for a,b in SECTIONS) if p==SHORT else 165
        sp.run(FF+['-i',str(p),'-map','0','-f','null','-'],check=True)
        video,audio=probe(p,['-show_entries','stream=width,height,avg_frame_rate,duration,start_time,channels,sample_rate,nb_frames,codec_name'])['streams']
        assert (video['width'],video['height'])==((960,540) if p==PRE else (1920,1080))
        assert video['avg_frame_rate']=='24/1' and int(video['nb_frames'])==dur*F
        assert audio['duration']==video['duration'] and float(video['duration'])==dur
        assert audio['start_time']==video['start_time']=='0.000000'
        pts=sorted(float(x['pts_time']) for x in probe(p,['-select_streams','v:0','-show_entries','packet=pts_time'])['packets'])
        assert len(pts)==dur*F and max(abs(np.array(pts)-np.arange(dur*F)/F))<1.e-6
        if p!=SHORT:
            packets=probe(p,['-select_streams','a:0','-show_packets','-show_data_hash','sha256','-show_entries','packet=pts,dts,duration,data_hash'])['packets']
            assert all('data_hash' in q for q in packets)
            if p==SRC:base=packets
            else:assert base==packets
        report[p.name]=dict(sha256=sha(p),bytes=p.stat().st_size,video=video,audio=audio,decode='OK',
            identical_audio_packets=len(base) if p!=SHORT else None)
        print('decode',p.name,flush=True)
    rows=readcsv(OUT/TABLE)
    assert len(rows)==28
    for row,old in zip(rows,readcsv(ROOT/'場面表_v02.csv')):
        for key in ('ID','開始F','終了F除外','描画開始F','描画終了F除外','入口重なりF'):
            assert row[key]==old[key]
    cuts=readcsv(OUT/PART)
    for k in v.CUTS:
        start,end=span(k)
        for row in cuts:
            if int(row['場面'])==k:
                assert int(row['本編開始F'])==start
                start=int(row['本編終了F除外'])
                assert relative(k)==row['素材']
        assert start==end
    def reader(p):
        return sp.Popen(FF+['-filter_threads','2','-i',str(p),'-vf',
            'scale=in_color_matrix=bt709:out_range=full,format=bgr24,scale=256:144:flags=area',
            '-an','-f','rawvideo','-'],stdout=sp.PIPE)
    def get(q):
        return np.frombuffer(q.stdout.read(256*144*3),np.uint8).reshape(144,256,3)
    original,edit,short=map(reader,(SRC,MAIN,SHORT))
    changed={j for k in CHANGED for j in range(*span(k))}
    edges={n+x for n in film.st[1:-1] for x in [-1,0,1]}
    for k in CHANGED:
        a,b=span(k)
        edges.update([a-1,a,a+1,b-1,b,b+1])
    middle={(a+b)//2 for a,b in zip(film.st,film.st[1:])}
    preview={j for a,b in SECTIONS for j in range(a*F,b*F)}
    samples={};same=[];errs=[];checkshort=[]
    for n in range(N):
        x,y=get(original),get(edit)
        if n not in changed:same.append(float(cv.absdiff(x,y).mean()))
        if n in preview:checkshort.append(float(cv.absdiff(get(short),y).mean()))
        if n in middle|edges:samples[n]=y
        if n in changed|middle|edges:
            intended=cv.resize(draw(n),(256,144),interpolation=cv.INTER_AREA)
            errs.append(float(cv.absdiff(intended,y).mean()))
    for q in (original,edit,short):assert not q.stdout.read(1) and q.wait()==0
    sheet([samples[n] for n in sorted(middle)],OUT/'全28場面_v03.jpg')
    sheet([cv.resize(samples[n],(160,90)) for n in sorted(edges)],WORK/'境界_v03.jpg',6)
    report['checks']=dict(redraw_count=len(errs),max_redraw=max(errs),unchanged=len(same),max_unchanged=max(same),
        changed=len(changed),excerpt_frames=len(checkshort),max_excerpt=max(checkshort))
    print(report['checks'],flush=True)
    assert max(errs)<5 and max(same)<4 and max(checkshort)<4
    (OUT/REPORT).write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for name in (TABLE,PART,REPORT):shutil.copy2(OUT/name,ROOT/name)
    for p in [ROOT/'生成記録_v03.json',ROOT.parent/'DOYO14_映画版_v03.py']:shutil.copy2(p,OUT/p.name)
    items=sorted(p for p in OUT.rglob('*') if p.is_file() and not p.name.startswith('.'))
    record={str(p.relative_to(OUT)):sha(p) for p in items}
    (ROOT/'保存照合_v03.json').write_text(json.dumps(dict(SHA256=record,bytes=sum(p.stat().st_size for p in items)),ensure_ascii=False,indent=2)+'\n')
def copies():
    record=json.loads((ROOT/'保存照合_v03.json').read_text())
    for root in [M2,SSD2]:
        dest=root.with_name('映画版_v03_20270101')
        for rel,digest in record['SHA256'].items():assert sha(dest/rel)==digest,rel
        for row in readcsv(dest/TABLE):
            for key in ('元絵','動画'):
                if row[key]:assert (dest/row[key]).is_file(),row[key]
        for row in readcsv(dest/PART):assert (dest/row['素材']).is_file()
        print(dest,len(record['SHA256']),record['bytes'])
if __name__=='__main__':
    for mode in sys.argv[1:]:
        {'build':build,'verify':verify,'copies':copies,'excerpt':excerpt,'table':table}[mode]()
