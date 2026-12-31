"""完成MP4を通しでデコードしてフレームPTS・音声・場面表・素材を照合。"""
from pathlib import Path
import subprocess as sp,hashlib,csv,json,re,os
import numpy as np
os.chdir(Path(__file__).resolve().parent)
root=Path('_work');base='どこかで春が_映画版_v01'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(*args):
    return sp.check_output([str(x) for x in args])
def mono(p):
    return np.frombuffer(read('ffmpeg','-v','error','-i',p,'-vn','-ar','48000','-ac','1','-f','f32le','-'),dtype='<f4')
r=list(csv.DictReader(open('場面表.csv',encoding='utf-8-sig')))
assert len(r)==24 and int(r[0]['開始F'])==0 and int(r[-1]['終了F除外'])==3600
for i,row in enumerate(r):
    assert (root/row['元絵']).is_file()
    if i:assert row['開始F']==r[i-1]['終了F除外'] and int(r[i-1]['描画終了F除外'])-int(row['描画開始F'])==int(row['入口重なりF'])
summary={'scenes':len(r),'sources':len(set(row['元絵'] for row in r))}
master=mono(root/'音声'/(base+'.wav'))
assert len(master)==7200000
audios=set()
for suffix in ('','_スマホ試写'):
    p=root/'完成'/(base+suffix+'.mp4')
    probe=json.loads(read('ffprobe','-v','error','-show_entries','stream=codec_name,width,height,avg_frame_rate,duration,nb_frames,sample_rate,channels,start_time','-of','json',p))['streams']
    v,a=probe
    assert v['avg_frame_rate']=='24/1' and v['nb_frames']=='3600'
    assert float(a['duration'])==float(v['duration'])==150.0
    stamps=read('ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',p)
    pts=np.sort([float(t) for t in stamps.splitlines()])
    assert len(pts)==3600 and abs(pts-np.arange(3600)/24).max()<.000001
    sp.run(['ffmpeg','-xerror','-v','error','-i',str(p),'-map','0','-f','null','-'],check=True)
    h=hashlib.sha256(read('ffmpeg','-v','error','-i',p,'-vn','-c:a','copy','-f','adts','-')).hexdigest()
    audios.add(h)
    z=mono(p)[:len(master)]
    scores=[]
    for sec in (0,6.75,10,16,27.75,48.75,75.75,86.25,112.5,117.75,143):
        t=int(sec*48000)
        x=master[t:t+4*48000]; y=z[t:t+4*48000]
        scores.append(round(float(np.dot(x,y)/np.linalg.norm(x)/np.linalg.norm(y)),6))
    assert min(scores)>.97
    loud=sp.run(['ffmpeg','-hide_banner','-nostats','-i',str(p),'-vn','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True,check=True).stderr.split('Summary:')[-1]
    summary[p.name]=dict(sha256=sha(p),bytes=p.stat().st_size,streams=probe,decoded='OK',pts='3600/3600',audio_adts_sha256=h,correlation=scores,LUFS=float(re.search(r'I:\s*([-0-9.]+) LUFS',loud)[1]),LRA=float(re.search(r'LRA:\s*([0-9.]+) LU',loud)[1]),peak_dBTP=float(re.search(r'Peak:\s*([-0-9.]+)',loud)[1]))
assert len(audios)==1
summary['materials']={str(p.relative_to(root)):sha(p) for d in ('音声','元絵','完成') for p in sorted((root/d).iterdir()) if p.suffix in ('.wav','.png','.jpg')}
Path('検査結果.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in summary.items() if k!='materials'},indent=2,ensure_ascii=False))
from scipy.signal import correlate
from scipy.io import wavfile
def samples(name):
    sr,data=wavfile.read(root/'音声'/(name+'.wav'))
    assert sr==48000 and data.shape==(7200000,2)
    return data.astype(np.int64)//256
diff=samples(base)
for name in ['主旋律','伴奏','しずく']:diff-=samples(name)
summary['最大差_分離和とマスター_24bit']=int(abs(diff).max())
assert abs(diff).max()<=3
lags=[]
for sec in (1,10,16,27,48,60,75,86,112,117,140):
    i=48000*sec
    c=correlate(z[i:i+96000],master[i:i+96000],mode='full',method='fft')
    lags.append(int(np.argmax(c))-95999)
assert max(map(abs,lags))==0
summary['ずれ_スマホAACとマスター_サンプル']=lags
Path('検査結果.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
print(lags,abs(diff).max())
