"""第1話 v07 令和版の3場面。v06と同じ環境で実行する。"""
import argparse, json, subprocess as sp, tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from build_v06 import ROOT, B, N, FPS, T, shots, v, draw, ff, check, render_block, write_once

assert T==json.loads((ROOT/'timeline_v06.json').read_text())
updates={
    'V28': ('V28_駅のスマホ',[1.0,1.035],[.62,.06],'みずいろ駅のホームでスマホの下り2番線・18時32分の星印を見る'),
    'V34': ('V34_編みかけの袖',[1.06,1.0],[.46,.38],'編みかけの赤い片袖と画面の消えたスマホ'),
    'V43': ('V43_春の時刻表',[1.015,1.125],[.65,.48],'スマホの下の春の時刻表。折り目と18時32分の赤丸に寄る'),
}
for s in shots:
    if s['id'] in updates:
        stem,zoom,anchor,desc=updates[s['id']]
        src='絵_差し替え/令和版C案_試作01/'+stem+'.png'
        assert (ROOT/src).is_file() and s['era']=='令和'
        s.update(img=stem,source=src,description=desc,zoom=zoom,anchor=anchor)
T.update(subtitle='字幕_v07.srt',base_timeline='timeline_v06.json',revision='v07',
         render_script='build_v07.py',audio_copy='build/二番線の約束_編集版_v06.mp4')
v.artwork.cache_clear()

def table():
    write_once(ROOT/'timeline_v07.json',(json.dumps(T,ensure_ascii=False,indent=2)+'\n').encode())
    write_once(ROOT/T['subtitle'],(ROOT/'字幕_v06.srt').read_bytes())

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--notext',action='store_true')
    p.add_argument('--table',action='store_true')
    p.add_argument('--out')
    opt=p.parse_args()
    table()
    if opt.table: return
    suffix='_字幕なし' if opt.notext else ''
    src=B/f'二番線の約束_編集版_v06{suffix}.mp4'
    name=opt.out or f'二番線の約束_編集版_v07{suffix}.mp4'
    if Path(name).name!=name or not name.endswith('.mp4'): raise ValueError(name)
    dst=B/name
    if dst.exists(): raise FileExistsError(dst)
    check(src,N)
    # 変更したカットとその前のディゾルブを含む最短のキーフレーム区間。
    parts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'packet=pts_time,flags','-of','csv=p=0',str(src)],text=True)
    keys=[round(float(row.split(',')[0])*FPS) for row in parts.splitlines() if ',K' in row]+[N]
    changed=[(s['first']-14,s['stop']) for s in shots if s['id'] in updates]
    groups=[]
    for a,b in zip(keys,keys[1:]):
        need=any(a<hi and b>lo for lo,hi in changed)
        if groups and groups[-1][2]==need: groups[-1][1]=b
        else: groups.append([a,b,need])
    print(name,groups,flush=True)
    with tempfile.TemporaryDirectory(prefix='episode01_v07_') as tempdir:
        assemble(groups,src,dst,opt.notext,Path(tempdir))

def assemble(groups,src,dst,notext,work):
    sp.run(ff+['-i',str(src),'-map','0:v:0','-c','copy','-f','segment','-segment_frames',
        ','.join(str(a) for a,_,_ in groups[1:]),'-reset_timestamps','1','-avoid_negative_ts',
        'disabled',str(work/'source%02d.mp4')],check=True)
    jobs=[]; files=[]
    for j,(a,b,needed) in enumerate(groups):
        path=work/f'source{j:02d}.mp4'
        check(path,b-a)
        if needed:
            path=work/f'cut{j:02d}.mp4'
            jobs.append((a,b,not notext,path))
        files.append(path)
    with ProcessPoolExecutor(3) as pool:
        for path in pool.map(render_block,jobs): print(path.name,flush=True)
    lines=[]
    for path,(a,b,_) in zip(files,groups):
        check(path,b-a)
        lines.append(f"file '{path}'\nduration {(b-a)/FPS:.6f}\n")
    lst=work/'files.txt'
    lst.write_text(''.join(lines))
    sp.run(ff+['-f','concat','-safe','0','-i',str(lst),'-i',str(src),'-map','0:v:0',
               '-map','1:a:0','-c','copy','-movflags','+faststart',str(dst)],check=True)
    check(dst,N)
    print(dst,flush=True)

if __name__=='__main__': main()
