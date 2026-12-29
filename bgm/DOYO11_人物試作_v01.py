"""Compare v04 with DomoAI motion candidates at original speed, preserving v04."""
from pathlib import Path
import subprocess as sp
import csv,sys,json,hashlib
import cv2 as cv
from PIL import Image,ImageFont,ImageDraw
import numpy as np

base=Path.home()/'Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月'
src=base/'映画版_v04_20261229'
work=Path(__file__).resolve().parent/'童謡_お正月_映画版_v01/_work/仕上げ_v04'
out=work/'人物試作'
out.mkdir(parents=True,exist_ok=True)
original=src/'お正月_映画版_v04.mp4'
inputs=out/'素材'
if not inputs.is_dir():inputs=base/'DomoAI試作_v01_20261229/素材'
ff=['ffmpeg','-v','error','-nostdin','-xerror','-n']
def check(p):
    sp.run(ff+['-i',str(p),'-f','null','-'],check=True)
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries',
        'stream=codec_type,codec_name,width,height,avg_frame_rate,duration,nb_frames','-of','json',str(p)]))
    info['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    return info
def contact(p,k):
    cap=cv.VideoCapture(str(p))
    buf=[]
    for n in range(int(cap.get(cv.CAP_PROP_FRAME_COUNT))):
        ok,im=cap.read()
        assert ok
        if n%12==0:buf.append(cv.resize(im,(320,180),interpolation=cv.INTER_AREA))
    cap.release()
    while len(buf)%4:buf.append(np.zeros_like(buf[0]))
    cv.imwrite(str(work/(k+'.jpg')),np.vstack([np.hstack(buf[j:j+4]) for j in range(0,len(buf),4)]))
with (src/'場面表_v04.csv').open(encoding='utf-8-sig') as f:
    cues={int(r['ID']):r for r in csv.DictReader(f)}
scenes={4:'父娘の約束',13:'廊下からのぞく娘',22:'背伸び'}
paths={i:inputs/f'S{i:02d}_Relax_v01.mp4' for i in scenes}
if sys.argv[1]=='inspect':
    for i,p in paths.items():
        if p.exists():
            print(i,check(p))
            contact(p,f's{i:02d}')
    sys.exit()

assert hashlib.sha256(original.read_bytes()).hexdigest()=='d0d8a15b4540b8f74af7b5144b0891ea6bace86d7379c70eb2a5fbf8b4cf3c94'
report={}
duration=0
for i,p in paths.items():
    info=check(p)
    st=info['streams']
    assert len(st)==1 and st[0]['codec_type']=='video' and st[0]['avg_frame_rate']=='24/1'
    assert (st[0]['width'],st[0]['height'])==(1280,720)
    report[p.name]=info
    duration+=int(st[0]['nb_frames'])
dest=out/'お正月_人物3場面_試写_無音.mp4'
args=ff+['-f','rawvideo','-s','1280x800','-pix_fmt','bgr24','-r','24','-i','-','-an',
         '-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709',
         '-color_trc','bt709','-c:v','libx264','-crf','15','-preset','veryfast','-movflags','+faststart',str(dest)]
font=ImageFont.truetype(str(next(Path('/System/Library/Fonts').glob('*明朝*ProN.ttc'))),35,index=2)
with sp.Popen(args,stdin=sp.PIPE) as enc:
    for i,p in paths.items():
        sec=int(float(cues[i]['開始秒']))
        banner=Image.new('RGB',(1280,80),(20,26,38))
        text=ImageDraw.Draw(banner)
        text.text((36,40),f'{sec//60}:{sec%60:02d}　{scenes[i]}',font=font,fill=(255,247,230),anchor='lm')
        text.text((1240,40),'お正月　あとひと晩',font=font,fill=(241,205,146),anchor='rm')
        frame=np.zeros((800,1280,3),np.uint8)
        frame[:80]=cv.cvtColor(np.asarray(banner),cv.COLOR_RGB2BGR)
        cap=cv.VideoCapture(str(p))
        for n in range(int(report[p.name]['streams'][0]['nb_frames'])):
            ok,image=cap.read()
            assert ok
            frame[80:]=image
            enc.stdin.write(memoryview(frame))
        cap.release()
    enc.stdin.close()
    assert enc.wait()==0
report[dest.name]=check(dest)
assert int(report[dest.name]['streams'][0]['nb_frames'])==duration
(out/'試作検査_v01.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(duration,duration/24)
