"""DOYO14 v04。S19のみ変更。映像の該当GOP以外と全編の音声をコピーする。"""
import csv,json,shutil,sys,subprocess as sp
from pathlib import Path
import cv2 as cv
import numpy as np
import DOYO14_映画版_v02 as v
from DOYO14_映画版_v02 import ROOT,film,sha,probe,sheet
WORK=ROOT/'_work/仕上げ_v04'
OUT=WORK/'仕上がり'
MAC=v.V1.parent
SSD=Path('/Volumes/ESD-02')/MAC.relative_to('/Users/ryo/Desktop')
PREV=MAC/'映画版_v03_20270101'
M2=MAC/'映画版_v02_20270101'
MOV='動画素材/S19_Relax_v04.mp4'
STILL='元絵/15_v04.png'
SHORT=OUT/'祖母の歩み_12秒_音付き.mp4'
OLD=json.loads((ROOT/'保存照合_v03.json').read_text())['SHA256']
START,END=2380,2430
LO,HI=49,99
FF=['ffmpeg','-v','error','-xerror','-n']
def path(k,original=False):
    assert k in (19,20)
    return OUT/MOV if k==19 else M2/'動画素材/S20_Relax_v02.mp4'
v.path=path
v.CUTS[19]=(LO,HI)
v.ZOOMS[19]=(1.125,1.125,.05,.50)
def segment(tag,stop,original):
    # 元版で確認したキーフレームを使う。変更後の終了位置は両版で同じ。
    if not (WORK/f'{tag}-0.mp4').exists():
        sp.run(FF+['-i',str(original),'-map','0:v','-c:v','copy','-f','segment',
            '-segment_frames',f'{START},{stop}','-reset_timestamps','1','-segment_format_options',
            'video_track_timescale=12288',str(WORK/f'{tag}-%d.mp4')],check=True)
    for i,frames in enumerate((START,stop-START,3960-stop)):
        p=WORK/f'{tag}-{i}.mp4'
        assert int(stream(p)['nb_frames'])==frames
def stream(p):
    return probe(p,['-select_streams','v:0','-show_entries','stream=width,height,nb_frames,duration,start_time,avg_frame_rate,extradata','-show_data'])['streams'][0]
def encode(tag,stop):
    p=WORK/f'{tag}-new.mp4'
    if tag=='main':
        # S20の先頭46Fは同一GOPにかかるため、元と同じ画像処理で元素材から再描画する。
        cmd=FF+['-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-an',
            '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709',
            '-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast',
            '-crf','15','-threads','5','-g','48','-video_track_timescale','12288',str(p)]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for n in range(START,stop):
                proc.stdin.write(memoryview(film.draw(n)))
            proc.stdin.close()
            assert proc.wait()==0
    else:
        sp.run(FF+['-i',str(WORK/'main-new.mp4'),'-frames:v','50','-vf','scale=960:540:flags=lanczos',
            '-c:v','libx264','-preset','veryfast','-crf','19','-an','-video_track_timescale','12288',str(p)],check=True)
    assert int(stream(p)['nb_frames'])==stop-START
    assert stream(p)['extradata']==stream(WORK/f'{tag}-0.mp4')['extradata'],stream(p)
def mux(tag,stop,original,dest):
    listing=WORK/f'{tag}.txt'
    listing.write_text(f'file {tag}-0.mp4\nduration {START/24:.6f}\nfile {tag}-new.mp4\nduration {(stop-START)/24:.6f}\nfile {tag}-2.mp4\n')
    sp.run(FF+['-f','concat','-safe','0','-auto_convert','0','-i',str(listing),
        '-i',str(original),'-map','0:v','-map','1:a','-c','copy','-movflags','+faststart',str(dest)],check=True)
def rows(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def table():
    for title,idx in [('場面表','ID'),('採用区間','場面')]:
        data=rows(PREV/f'{title}_v03.csv')
        for r in data:
            k=int(r[idx])
            for key in ['元絵','動画','素材']:
                if r.get(key) and not r[key].startswith('../'):r[key]='../'+PREV.name+'/'+r[key]
            if k==19:
                r.update(素材開始F=LO,素材終了F除外=HI)
                r.update(zip(('寄り始','寄り終','基準x','基準y'),v.ZOOMS[k]))
                if idx=='ID':
                    r.update(元絵=STILL,動画=MOV,内容='祖母が歩いて止まる',動きと文字='短い歩幅でゆっくり右へ。夕景の色補正。低い箏に合わせて足元へ。')
                else:r.update(素材=MOV,処理=v.timing(50,LO,HI),意図='女の子が後ろを歩く。祖母の後ろ足がそろう前に足袋の寄りへ')
            if '動きと文字' in r:r['動きと文字']=r['動きと文字'].replace('採用区間_v03','採用区間_v04')
        with (OUT/f'{title}_v04.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=data[0].keys(),lineterminator='\n')
            w.writeheader();w.writerows(data)
def versions():
    for tag,stop,suffix in [('main',2476,''),('phone',2430,'_スマホ試写')]:
        yield tag,stop,PREV/f'朧月夜_映画版_v03{suffix}.mp4',OUT/f'朧月夜_映画版_v04{suffix}.mp4'
def build():
    table()
    assert HI<=int(stream(OUT/MOV)['nb_frames'])
    for tag,stop,original,dest in versions():
        assert sha(original)==OLD[original.name]
        segment(tag,stop,original)
        encode(tag,stop)
        mux(tag,stop,original,dest)
    sp.run(FF+['-ss','95','-i',str(OUT/'朧月夜_映画版_v04.mp4'),'-t','12','-vf','format=yuv420p',
        '-c:v','libx264','-crf','15','-preset','veryfast','-af','afade=t=in:d=0.10,afade=t=out:st=11.8:d=0.20',
        '-c:a','aac','-b:a','256k','-movflags','+faststart',str(SHORT)],check=True)
def packets(p,track):
    return probe(p,['-select_streams',track,'-show_packets','-show_data_hash','sha256',
                    '-show_entries','packet=pts,dts,duration,data_hash'])['packets']
def decode(p):
    sp.run(FF+['-i',str(p),'-map','0','-f','null','-'],check=True)
    return probe(p,['-show_entries','stream=width,height,avg_frame_rate,codec_name,sample_rate,channels,duration,start_time,nb_frames'])['streams']
def verify():
    report={}
    for tag,stop,orig,dest in versions():
        assert sha(orig)==OLD[orig.name]
        assert decode(orig)==decode(dest)
        a,b=packets(orig,'v'),packets(dest,'v')
        assert len(a)==len(b)==3960
        assert sorted(i['pts'] for i in b)==[n*512 for n in range(3960)]
        assert [i['dts'] for i in a]==[i['dts'] for i in b]
        assert a[:START]==b[:START] and a[stop:]==b[stop:]
        audio=packets(dest,'a')
        assert audio==packets(orig,'a') and len(audio)==7736
        report[dest.name]=dict(bytes=dest.stat().st_size,sha256=sha(dest),decoded=True,frames=len(b),
            identical_audio=len(audio),copied_video=len(b)-stop+START,encoded=[START,stop])
        print(tag,report[dest.name],flush=True)
    vshort,ashort=decode(SHORT)
    assert int(vshort['nb_frames'])==288 and float(ashort['duration'])==float(vshort['duration'])==12
    report[SHORT.name]=[vshort,ashort]
    report[MOV]=decode(OUT/MOV)
    main=list(versions())[0]
    def frames(p,start,length):
        args=FF+['-ss',str(start),'-i',str(p),'-frames:v',str(length),'-an','-vf',
                 'scale=in_color_matrix=bt709:out_range=full,format=bgr24,scale=320:180:flags=area','-f','rawvideo','-']
        return np.frombuffer(sp.check_output(args),np.uint8).reshape(length,180,320,3)
    clip=frames(main[3],95,288)
    cut=frames(SHORT,0,288)
    before=frames(main[2],95,288)
    err=lambda a,b:float(cv.absdiff(a,b).mean())
    excerpt=max(err(a,b) for a,b in zip(clip,cut))
    drawn=max(err(clip[n-2280],cv.resize(film.draw(n),(320,180),interpolation=cv.INTER_AREA)) for n in range(START,2476))
    feet=max(err(clip[n-2280],before[n-2280]) for n in range(END,2476))
    assert excerpt<4 and drawn<5 and feet<4
    report['max_mae']={'excerpt':excerpt,'redraw':drawn,'feet_v03':feet}
    print(report['max_mae'])
    sheet([clip[n-2280] for n in (2379,2380,2391,2404,2416,2428,2429,2430,2433,2438,2499,2500)],OUT/'歩行と着地_v04.jpg',3)
    (OUT/'検査結果_v04.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    for name in ['場面表_v04.csv','採用区間_v04.csv','検査結果_v04.json']:
        shutil.copy2(OUT/name,ROOT/name)
    for p in [ROOT/'生成記録_v04.json',Path(__file__)]:
        shutil.copy2(p,OUT/p.name)
    files=sorted(p for p in OUT.rglob('*') if p.is_file() and not p.name.startswith('.'))
    record={str(p.relative_to(OUT)):sha(p) for p in files}
    (ROOT/'保存照合_v04.json').write_text(json.dumps(dict(SHA256=record,bytes=sum(p.stat().st_size for p in files)),ensure_ascii=False,indent=2)+'\n')
def copies():
    info=json.loads((ROOT/'保存照合_v04.json').read_text())
    for base in [MAC,SSD]:
        folder=base/'映画版_v04_20270101'
        for name,digest in info['SHA256'].items():
            assert sha(folder/name)==digest,name
        for name in ['場面表','採用区間']:
            for row in rows(folder/f'{name}_v04.csv'):
                for key in ['元絵','動画','素材']:
                    if row.get(key):assert (folder/row[key]).is_file(),row[key]
        print(folder,len(info['SHA256']),info['bytes'])
if __name__=='__main__':
    for mode in sys.argv[1:]:
        {'build':build,'verify':verify,'copies':copies}[mode]()
