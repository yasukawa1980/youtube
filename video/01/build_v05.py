"""第1話・日本語 v05。/usr/bin/python3 -B build_v05.py [--table|--notext] [--out=別名.mp4]
既存ファイルは上書きしない。正本のフレーム境界と歌詞を直接読む。
"""
import argparse
from functools import lru_cache
import json
from pathlib import Path
import re
import subprocess as sp
import wave

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
B = ROOT / 'build'
AUDIO = 'audio/v05_全体音声_案.wav'
SPEC = 'Codexへの依頼_v05_C1組み込み.md'
FONT = '/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
W,H,FPS,N = 1920,1080,24,8016
cv2.setNumThreads(1)
old = json.loads((ROOT/'timeline_v04.json').read_text())
spec = (ROOT/SPEC).read_text()
src = {s['img']:s['source'] for s in old['shots']}
for key in 'S1 S2 S3 S4 S5 R1 R2 R3 R4 R5 R6 R7 R8'.split():
    src[key] = '絵_差し替え/v05/' + ('R6_v02' if key=='R6' else key) + '.png'

# 開始倍率、終了倍率、固定点。V18からV19は同じ位置で夕暮れから夜に。
camera = [
 (1.24,1.265,.58,.215),(1.035,1,.50,.76),(1,1.06,.72,.45),
 (1.02,1.064,.48,.4),(1.06,1,.55,.4),(1,1.055,.55,.4),
 (1.10,1.06,.3,.45),(1,1.10,.76,.45),(1.027,1,.50,.5),
 (1,1.065,.5,.48),(1.09,1,.55,.4),(1,1.07,.39,.36),
 (1.055,1,.68,.46),(1,1.085,.33,.5),(1.035,1.115,.8,.46),
 (1,1.045,.51,.65),(1.09,1,.76,.43),(1,1.06,.70,.44),
 (1.06,1.01,.70,.44),(1,1.055,.35,.4),(1,1.032,.76,.42),
 (1.018,1,.5,.5),(1,1.032,.5,.5),(1.05,1.01,.5,.45),
 (1,1.046,.40,.4),(1.043,1,.68,.45),(1,1.04,.54,.36),
 (1.04,1.09,.30,.30),(1,1.032,.52,.7),(1.06,1.015,.7,.44),
 (1.068,1,.55,.5),(1,1.045,.45,.32),(1,1.06,.53,.43),
 (1.105,1.06,.30,.30),(1.74,1.81,.015,.015),(1,1.025,.43,.88),
 (1.03,1.072,.60,.40),(1,1.051,.60,.32),(1.30,1.34,.47,.01),
 (1,1.045,.54,.36),(1,1,.5,.5),(1,1.045,.62,.38),
 (1.55,1.66,.97,.55),(1.21,1.254,.58,.035),(1,1.072,.50,.45),
 (1.32,1.29,.25,.01),(1.26,1.30,.48,.012),(1.06,1,.67,.46),
 (1,1.10,.67,.46)]
shots = []
rows = [r for r in spec.splitlines() if re.match(r'^\| V\d\d \|',r)]
assert len(rows)==len(camera)==49
for i,row in enumerate(rows,1):
    sid,a,b,_,key,era,desc = (v.strip() for v in row.strip('|').split('|'))
    key = key.lstrip('★').split()[0]
    first,stop = int(a),int(b)
    assert sid==f'V{i:02d}' and first==(shots[-1]['stop'] if shots else 0) and stop>first
    z1,z2,x,y = camera[i-1]
    s = dict(id=sid,first=first,stop=stop,start=first/FPS,end=stop/FPS,img=key,
             source=src[key],era=era,description=desc,zoom=[z1,z2],anchor=[x,y],
             look='showa' if era=='昭和' else 'dusk_to_night' if i==18 else 'plain' if i==49 else 'reiwa',
             fx=None)
    if i<49: s['dissolve_start']=stop-14
    if i==18: s['color_change']=[154.5,164.5]
    if i==41: s['crop_xywh']=[440,175,1000,562.5]
    assert (ROOT/src[key]).is_file()
    shots.append(s)
assert shots[-1]['stop']==N and shots[28]['source'].endswith('/R6_v02.png')
assert len({s['source'] for s in shots if '/v05/' in s['source']})==13

text=[]
def caption(start,end,txt,style):
    e=dict(start=start,end=end,text=txt,style=style)
    for j,v in enumerate(old['text']):
        if (txt,style)==(v['text'],v['style']):
            e['layer']=f'build/t{j}.png'
            break
    text.append(e)

def shift(indices,offset):
    for j in indices:
        v=old['text'][j]
        caption(round(v['start']+offset,2),round(v['end']+offset,2),v['text'],v['style'])

caption(.65,15.15,'同じ約束を、\nふたつの時代で歌う。','title')
shift([1,2,3,4,5,6,7],.5)
caption(49.65,55.85,'二番線の約束\n昭和版','title')
shift([20,21,22],-24.3)
caption(165.7,172.0,'二番線の約束\n令和版','title')
shift([40,41,42],-23.8)
for row in spec.split('## 字幕（')[1].split('## 題字')[0].splitlines():
    if not re.search(r'\d+\.\d+–\d+',row): continue
    lyric,sh,rw=(v.strip() for v in row.strip('|').split('|'))
    for times in (sh,rw):
        if times!='—':
            a,b=map(float,times.split('–'))
            caption(a,b,lyric,'lyric')
# 冒頭は顎の下、喫茶店は手首の下まで下げる。
for e in text:
    if e["start"]==.65: e["dy"]=28
    if e["start"] in (252.2,256.2): e.update(dx=264,dy=48)
text.sort(key=lambda e:e['start'])
subs=[e for e in text if e['style'] in ('tell','lyric')]
assert len(subs)==42 and sum(e['style']=='lyric' for e in subs)==31
assert all(e['end']<=f['start'] for e,f in zip(subs,subs[1:]))
table=dict(fps=FPS,width=W,height=H,frames=N,length=334,shots=shots,text=text,
           dissolve_seconds=.6,petals=False,subtitle='字幕_v05.srt',
           audio=dict(source=AUDIO,rate=48000,first_sample=0,stop_sample=16032000,codec='alac'),
           source_document=SPEC)
def tc(t):
    m,ms=divmod(round(t*1000),60000)
    return f'00:{m:02d}:{ms//1000:02d},{ms%1000:03d}'
def save_table():
    for file,body in [('timeline_v05.json',json.dumps(table,ensure_ascii=False,indent=2)+'\n'),
                      ('字幕_v05.srt','\n'.join(f"{i}\n{tc(e['start'])} --> {tc(e['end'])}\n{e['text']}\n" for i,e in enumerate(subs,1)))]:
        p=ROOT/file
        if p.exists() and p.read_text()==body: continue
        with p.open('x',encoding='utf-8') as f: f.write(body)

# v04 と同一の色変換、粒子パターン、周辺減光。粒子は1chずつ保存。
SEP=np.float32([[.62,.22,.08],[.12,.74,.14],[.10,.26,.72]])
rng=np.random.default_rng(1)
grain=[cv2.resize(rng.normal(0,5,(H//2+20,W//2+20)).astype('f'),(W,H)).astype('int8') for _ in range(6)]
yy,xx=np.ogrid[-1:1:2/H,-1:1:2/W]
vg=cv2.merge([(1-.42*np.clip(np.hypot(xx,yy)-.45,0,1)).astype('f')]*3)
@lru_cache(maxsize=2)
def artwork(index):
    s=shots[index]
    im=cv2.imread(str(ROOT/s['source']))
    if im is None: raise FileNotFoundError(s['source'])
    if s['look']=='showa':
        im=np.clip(cv2.transform(im.astype('f'),SEP)*.93+12,0,255).astype('uint8')
    if s['look']=='dusk_to_night':
        # 夜景の明るさと色温度を変え、画面形状は固定する。
        light=np.arange(256,dtype='f')/255
        lut=np.stack([light**.90*207+7,light**.79*230+12,light**.70*255+25],axis=1)
        return im,cv2.LUT(im,np.clip(lut,0,255).astype('uint8').reshape(256,1,3))
    return im,None

def ease(t):
    u=min(1,max(0,t))
    return u*u*(3-2*u)
def picture(index,k):
    s=shots[index]
    im,dusk=artwork(index)
    u=ease((k-s['first'])/(s['stop']-s['first']))
    if dusk is not None:
        a,b=s['color_change']
        w=ease((k/FPS-a)/(b-a))
        im=cv2.addWeighted(dusk,1-w,im,w,0)
    h,w=im.shape[:2]
    left,top,w,h=s.get('crop_xywh',(0,0,w,h))
    a,b=s['zoom']
    z=max(W/w,H/h)*(a+(b-a)*u)
    x,y=s['anchor']
    M=np.float32([[z,0,(W-w*z)*x-left*z],[0,z,(H-h*z)*y-top*z]])
    f=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
    if s['look']=='showa':
        g=grain[k//2%6]
        cv2.add(f,cv2.merge([g,g,g]),dst=f,dtype=cv2.CV_8U)
        cv2.multiply(f,vg,dst=f,dtype=cv2.CV_8U)
    return f

def typeset(e):
    title=e['style']=='title'
    size=108 if title else 76
    font=ImageFont.truetype(FONT,size,index=2)
    assert font.getname()==('Hiragino Mincho ProN','W6')
    canvas=Image.new('RGBA',(W,H))
    d=ImageDraw.Draw(canvas)
    for i,line in enumerate(e['text'].splitlines()):
        advances=[font.getlength(c)+size*.06 for c in line]
        x=(W-sum(advances))/2
        y=(812+i*139 if title else 932)
        for ch,adv in zip(line,advances):
            d.text((round(x),y),ch,font=font,anchor='lm',fill='white',stroke_width=7,stroke_fill='#140d12')
            x+=adv
    return canvas

@lru_cache(maxsize=3)
def layer(j):
    e=text[j]
    im=Image.open(ROOT/e['layer']).convert('RGBA') if 'layer' in e else typeset(e)
    x,y,r,b=im.getbbox()
    q=np.array(im.crop((x,y,r,b)))
    if 'layer' not in e:
        y=(1004 if e['style']=='title' else 978)-(b-y)
    y+=e.get('dy',0)
    x+=e.get('dx',0)
    assert x>=0 and y>=0 and x+q.shape[1]<=W and y+q.shape[0]<=H
    return x,y,cv2.cvtColor(q,cv2.COLOR_RGBA2BGR),q[:,:,3].copy()

def render(index,k,burn):
    s=shots[index]
    f=picture(index,k)
    if k>=s.get('dissolve_start',N):
        w=(s['stop']-k)/(.6*FPS)
        f=cv2.addWeighted(f,w,picture(index+1,k),1-w,0)
    t=k/FPS
    if burn:
        for j,e in enumerate(text):
            if not e['start']<=t<e['end']: continue
            x,y,color,alpha=layer(j)
            h,w=alpha.shape
            fade=.10 if e['style']=='lyric' else .4
            opacity=min(1,(t-e['start'])/fade,(e['end']-t)/fade)
            roi=f[y:y+h,x:x+w]
            m=cv2.convertScaleAbs(alpha,alpha=opacity)
            m=cv2.merge([m,m,m])
            cv2.add(cv2.multiply(color,m,scale=1/255),cv2.multiply(roi,cv2.bitwise_not(m),scale=1/255),dst=roi)
    if N-k<36:
        cv2.convertScaleAbs(f,dst=f,alpha=(N-k)/36)
    return f

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--table',action='store_true')
    p.add_argument('--notext',action='store_true')
    p.add_argument('--out')
    args=p.parse_args()
    with wave.open(str(ROOT/AUDIO)) as wav:
        assert wav.getparams()[:3]==(2,2,48000) and wav.getnframes()>=16032000
    save_table()
    if args.table: return
    name=args.out or '二番線の約束_編集版_v05'+('_字幕なし' if args.notext else '')+'.mp4'
    if Path(name).name!=name or not name.endswith('.mp4'): raise ValueError(name)
    out=B/name
    if out.exists(): raise FileExistsError(out)
    cmd=['ffmpeg','-n','-v','error','-filter_threads','1','-threads','1','-f','rawvideo','-pix_fmt','bgr24',
         '-s','1920x1080','-framerate','24','-i','pipe:0','-threads','1','-i',str(ROOT/AUDIO),
         '-map','0:v:0','-map','1:a:0','-af','atrim=end_sample=16032000','-c:a','alac','-threads:a','1',
         '-c:v','libx264','-preset','veryfast','-crf','18','-threads:v','2','-pix_fmt','yuv420p',
         '-movflags','+faststart',str(out)]
    with sp.Popen(cmd,stdin=sp.PIPE) as ff:
        for i,s in enumerate(shots):
            print(name,s['id'],s['first'],flush=True)
            for k in range(s['first'],s['stop']):
                ff.stdin.write(memoryview(render(i,k,not args.notext)))
        ff.stdin.close()
        if ff.wait(): raise RuntimeError(out)

if __name__=='__main__': main()
