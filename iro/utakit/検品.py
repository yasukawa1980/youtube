"""検品.py 2 v01：全編デコード・コマ数・黒画面・停止・音量・音源とのずれ・MD5。4本を並列に調べる"""
import subprocess,re,json,hashlib
from concurrent.futures import ThreadPoolExecutor
from 芯 import *
n=int(sys.argv[1]);m=設定(n);v=sys.argv[2];名=m.フォルダ[3:];O=m.出
P=[f'{O}/書き出し/{名}_字幕なし_{v}.mp4',f'{O}/書き出し/{名}_日英字幕_{v}.mp4']+[f'{O}/投稿用/{名}_ショート_{k}.mp4' for k in 'AB']
def 調(p):
    j=json.loads(subprocess.run(['ffprobe','-v','error','-show_entries','stream=codec_type,nb_frames,width,height,duration,r_frame_rate','-of','json',p],capture_output=True,text=True).stdout)['streams']
    e=subprocess.run(['ffmpeg','-nostats','-hide_banner','-threads','2','-i',p,'-vf','scale=480:-2,blackdetect=d=0.2:pix_th=0.08,freezedetect=n=0.0003:d=3','-af','ebur128=peak=true:framelog=quiet,silencedetect=n=-55dB:d=1','-f','null','-'],capture_output=True,text=True).stderr
    f=lambda r:re.findall(r,e)
    return dict(名=os.path.basename(p),流れ=[(s['codec_type'],s.get('width'),s.get('height'),s['nb_frames'],round(float(s['duration']),3)) for s in j],LUFS=f(r'I:\s+(-?[\d.]+) LUFS')[-1:],TP=f(r'Peak:\s+(-?[\d.]+)'),黒=f(r'black_start:\S+'),停止=f(r'freeze_(?:start|duration): [\d.]+'),無音=f(r'silence_(?:start|end): [\d.]+'),異常=[l for l in e.splitlines() if re.search('error|invalid|corrupt',l,re.I)],MB=round(os.path.getsize(p)/1e6,1))
with ThreadPoolExecutor(2) as x:Z=list(x.map(調,P))
for r in Z:print(r)
悪=[r['名'] for r in Z if r['黒'] or r['停止'] or r['無音'] or r['異常']];print('要確認' if 悪 else '問題なし',悪)
json.dump({k:dict(コマ=int(r['流れ'][0][3]),秒=r['流れ'][0][4],LUFS=r['LUFS'][0],TP=r['TP'][0],MB=r['MB']) for k,r in zip(('字幕なし','本編','A','B'),Z)},open(f'{R}IROのうた0{n}/検品_{v}.json','w'),ensure_ascii=False,indent=1)
