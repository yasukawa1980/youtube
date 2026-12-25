"""第1話 v08 v07の文字すべてに英語を添える。絵・音・時刻はv07のまま。
/usr/bin/python3 -B build_v08.py [--table] [--out 別名.mp4]   字幕なし版はv07と共通。
"""
import argparse, json, subprocess as sp, tempfile
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from build_v07 import ROOT, B, N, FPS, T, shots, v, ff, check, render_block, write_once

assert T==json.loads((ROOT/'timeline_v07.json').read_text())
assert ImageFont.truetype('/System/Library/Fonts/Palatino.ttc',40,index=2).getname()==('Palatino','Bold')
EN=json.loads((ROOT/'字幕_英語案.json').read_text())
EN_FONT='/System/Library/Fonts/Palatino.ttc'
W,H=v.W,v.H
jp_layer=v.layer.__wrapped__      # v07までの日本語の組み（位置はdx・dy込み）
for e in T['text']: e['en']=EN[e['text']]

def layout(e):
    """日本語の倍率・下端・英語の中心y・英語の大きさ"""
    if e['style']=='place': return 1,None,None,40
    if e['start']==.65: return .84,982,1033,44          # 冒頭は顎にかけない
    if e['style']=='title': return .92,950,1010,46
    if e.get('dy')==48: return 1,986,1037,43            # 喫茶店は手首の下
    return 1,960,1011,44

@lru_cache(maxsize=3)
def layer(j):
    e=T['text'][j]
    x,y,bgr,a=jp_layer(j)
    im=Image.fromarray(np.dstack([bgr[:,:,::-1],a]),'RGBA')
    k,bottom,cy,size=layout(e)
    cx=x+im.width/2
    if k!=1: im=im.resize((round(im.width*k),round(im.height*k)),Image.LANCZOS)
    if bottom is None: top,cy=y-24,y-24+im.height+26
    else: top=bottom-im.height
    c=Image.new('RGBA',(W,H))
    c.paste(im,(round(cx-im.width/2),top))
    t=Image.new('RGBA',(W,H))
    ImageDraw.Draw(t).text((cx,cy),e['en'],font=ImageFont.truetype(EN_FONT,size,index=2),
        anchor='mm',fill='white',stroke_width=4,stroke_fill='#140d12')
    c=Image.alpha_composite(c,t)
    l,u,r,b=c.getbbox()
    assert l>=40 and r<=W-40 and u>=0 and b<=H-14,(e['text'],(l,u,r,b))
    q=np.array(c.crop((l,u,r,b)))
    return l,u,q[:,:,2::-1].copy(),q[:,:,3].copy()

v.layer=layer                      # 子プロセスでも読み込み時に差し替わる
T.update(subtitle='字幕_v08.srt',subtitle_en='字幕_v08_英語.srt',base_timeline='timeline_v07.json',
         revision='v08',render_script='build_v08.py',
         audio_copy='build/二番線の約束_編集版_v07.mp4',
         notext='build/二番線の約束_編集版_v07_字幕なし.mp4')

def table():
    write_once(ROOT/'timeline_v08.json',(json.dumps(T,ensure_ascii=False,indent=2)+'\n').encode())
    write_once(ROOT/T['subtitle'],(ROOT/'字幕_v07.srt').read_bytes())
    # 英語は題字も入れる。場所の表示は語りと時刻が重なるので省く。
    es=[e for e in T['text'] if e['style']!='place']
    body='\n'.join(f"{i}\n{v.tc(e['start'])} --> {v.tc(e['end'])}\n{e['en']}\n" for i,e in enumerate(es,1))
    write_once(ROOT/T['subtitle_en'],body.encode())

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--table',action='store_true')
    p.add_argument('--out',default='二番線の約束_編集版_v08.mp4')
    opt=p.parse_args()
    table()
    if opt.table: return
    dst=B/opt.out
    if Path(opt.out).name!=opt.out or dst.exists(): raise FileExistsError(dst)
    src=ROOT/T['audio_copy']
    check(src,N)
    cuts=[round(N*i/12/48)*48 for i in range(12)]+[N]
    with tempfile.TemporaryDirectory(prefix='episode01_v08_') as d:
        jobs=[(a,b,True,Path(d)/f'cut{i:02d}.mp4') for i,(a,b) in enumerate(zip(cuts,cuts[1:]))]
        with ProcessPoolExecutor(3) as pool:
            for path in pool.map(render_block,jobs): print(path.name,flush=True)
        lst=Path(d)/'files.txt'
        lst.write_text(''.join(f"file '{q}'\nduration {(b-a)/FPS:.6f}\n" for a,b,_,q in jobs))
        for a,b,_,q in jobs: check(q,b-a)
        sp.run(ff+['-f','concat','-safe','0','-i',str(lst),'-i',str(src),'-map','0:v:0','-map','1:a:0',
                   '-c','copy','-movflags','+faststart',str(dst)],check=True)
    check(dst,N)
    print(dst,flush=True)

if __name__=='__main__': main()
