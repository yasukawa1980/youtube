"""喫茶みずいろ v03。/usr/bin/python3 -B video/02/build_v03.py
v02の映像のうち必要なキーフレーム間だけ元絵で再描画。AACは両版ともコピー。
"""
import json,sys,tempfile,subprocess as sp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import build_v01 as v
sys.path.insert(0,str(v.R.parents[1]/'bgm'))
from bgmkit.patch24 import run,preview

BASE='喫茶みずいろ'
CUTS=(4413,5296,6179,6679)
REPL={
 'K37':('v03_令和確認/K37_豆ひき',[1.00,1.055],[.37,.49],'手回しミルで豆をひく手'),
 'K41':('v03_令和確認/K41_角砂糖',[1.055,1.00],[.55,.44],'受け皿に二個目の角砂糖を添える'),
 'K45':('v03_令和確認/K45_青年の電話',[1.00,1.055],[.75,.30],'雪のホームでスマホを耳に当てる青年の背中'),
 'K47':('c07_kire',[1.06,1.75],[.23,.36],'画面の消えたスマホから冷めた珈琲に寄る'),
 'K52':('v03_令和確認/K52_マスターの電話',[1.00,1.075],[.34,.31],'スマホを耳に当てて目を伏せる令和のマスター')
}
def setup():
    data=json.loads((v.R/'timeline_v02.json').read_text())
    assert data['text']==v.E and data['frames']==v.N==7944
    shots=data['shots']
    assert {s['id'] for s in shots[29:58] if s['era']=='昭和'}==set(REPL)
    for s in shots:
        if s['id'] in REPL:
            key,z,xy,desc=REPL[s['id']]
            s.update(source='絵/'+key+'.png',img=Path(key).name,era='令和',zoom=z,anchor=xy,description=desc)
        assert (v.R/s['source']).is_file()
    assert all(s['era']=='令和' for s in shots[29:58])
    v.shots[:]=shots
    data['v03']=dict(replacements=list(REPL),render=[CUTS[0],CUTS[-1]],
        audio_copy='build/喫茶みずいろ_v02.mp4',note='K46、K47は同一原画。K59以降はv02の雪面処理済み映像を維持。')
    return data

def render(job):
    setup()
    return v.part(job)

def join(root,suffix,parts):
    src=v.B/f'{BASE}_v02{suffix}.mp4'
    out=v.B/f'{BASE}_v03{suffix}.mp4'
    pts=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries',
        'packet=pts,flags','-of','csv=p=0',str(src)],text=True)
    keys={int(row.split(',')[0]) for row in pts.splitlines() if ',K' in row}
    a,b=CUTS[0],CUTS[-1]
    assert a*512 in keys and b*512 in keys
    run('-i',src,'-map','0:v','-c:v','copy','-frames:v',a,root/'head.mp4')
    run('-ss',f'{b/24:.9f}','-i',src,'-map','0:v','-c:v','copy',root/'tail.mp4')
    names=['head.mp4']+[x.name for x in parts]+['tail.mp4']
    txt=''.join(f'file {name}\nduration {(y-x)/24:.9f}\n'
        for name,x,y in zip(names,(0,*CUTS),(*CUTS,v.N)))
    (root/'list').write_text(txt)
    run('-f','concat','-i',root/'list','-i',src,'-map','0:v:0','-map','1:a:0',
        '-c','copy','-movflags','+faststart',out)

def main():
    data=setup()
    with (v.R/'timeline_v03.json').open('x') as f:
        json.dump(data,f,ensure_ascii=False,indent=1)
        f.write('\n')
    for suf in ('','_英語'):
        with (v.R/f'字幕_v03{suf}.srt').open('xb') as f:
            f.write((v.R/f'字幕_v02{suf}.srt').read_bytes())
    with ProcessPoolExecutor(3) as pool:
        for suffix in ('','_字幕なし'):
            with tempfile.TemporaryDirectory(dir=v.B,prefix='render03_') as tmp:
                root=Path(tmp)
                jobs=[(a,b,not suffix,root/f'part{i}.mp4') for i,(a,b) in enumerate(zip(CUTS,CUTS[1:]))]
                parts=list(pool.map(render,jobs))
                join(root,suffix,parts)
                print('書き出し完了',suffix or '字幕あり',flush=True)
    src=v.B/f'{BASE}_v03.mp4'
    preview(src,v.B/f'{BASE}_v03_スマホ試写.mp4')

if __name__=='__main__': main()
