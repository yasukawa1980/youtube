"""第1話 v09。v08から英訳・喫茶店付近の字幕位置・V43の重なりだけを変更。
/usr/bin/python3 -B build_v09.py [--table | --notext | --upload] [--out 別名.mp4]
"""
import argparse, json, subprocess as sp, tempfile
from pathlib import Path
import build_v08 as base
from build_v08 import ROOT, B, T, shots, v, N, FPS, ff, check, write_once
from build_v07 import assemble, draw
assert T==json.loads((ROOT/'timeline_v08.json').read_text())
cv2=v.cv2
changes={
    16.05:'A young woman named Sumiko worked at a little station kiosk.',
    16.5:'Autumn 1972, Mizuiro Station (fictional)',
    271.7:"I watch him walk away. It isn't you.",
    281.9:"I still can't tear out that page of spring.",
}
for e in T['text']:
    if e['start'] in changes: e['en']=changes[e['start']]
    if e['start'] in (252.2,256.2):
        e.update(layout_shift_y=-26)
layout08=base.layout
def layout09(e):
    scale,bottom,center,size=layout08(e)
    if 'layout_shift_y' in e:
        shift=e['layout_shift_y']
        return scale,bottom+shift,center+shift,size
    return scale,bottom,center,size
base.layout=layout09
base.layer.cache_clear()

cut=next(s for s in shots if s['id']=='V43')
old_start=cut['dissolve_start']
cut.update(dissolve_seconds=.30,dissolve_start=cut['stop']-int(.30*FPS))
render08=v.render
def render09(i,k,burn):
    if shots[i]['id']!='V43' or k<cut['dissolve_start']:
        return render08(i,k,burn)
    # 明暗の違う絵を0.30秒でなめらかに切り替える。字幕の濃さと時刻は元のまま。
    w=v.ease((cut['stop']-k)/(FPS*cut['dissolve_seconds']))
    frame=cv2.addWeighted(v.picture(i,k),w,v.picture(i+1,k),1-w,0)
    if burn:
        for j,e in enumerate(T['text']):
            if e['start']<=k/FPS<e['end']:
                assert e['start']==281.9 and e['end']-k/FPS>.1
                x,y,color,a=v.layer(j)
                h,width=a.shape
                roi=frame[y:y+h,x:x+width]
                m=cv2.merge([a]*3)
                cv2.add(cv2.multiply(color,m,scale=1/255),cv2.multiply(roi,cv2.bitwise_not(m),scale=1/255),dst=roi)
    return frame
v.render=render09
T.update(subtitle='字幕_v09.srt',subtitle_en='字幕_v09_英語.srt',base_timeline='timeline_v08.json',
         revision='v09',render_script='build_v09.py',audio_copy='build/二番線の約束_編集版_v08.mp4',
         notext='build/二番線の約束_編集版_v09_字幕なし.mp4',
         upload='build/二番線の約束_投稿用_v09.mp4',upload_audio_copy='build/二番線の約束_投稿用_v08.mp4')
def table():
    for file,obj in [('timeline_v09.json',T),('字幕_英語案_v09.json',{e['text']:e['en'] for e in T['text']})]:
        write_once(ROOT/file,(json.dumps(obj,ensure_ascii=False,indent=2)+'\n').encode())
    write_once(ROOT/T['subtitle'],(ROOT/'字幕_v08.srt').read_bytes())
    es=[e for e in T['text'] if e['style']!='place']
    body='\n'.join(f"{i}\n{v.tc(e['start'])} --> {v.tc(e['end'])}\n{e['en']}\n" for i,e in enumerate(es,1))
    write_once(ROOT/T['subtitle_en'],body.encode())

def main():
    p=argparse.ArgumentParser()
    group=p.add_mutually_exclusive_group()
    for op in ('notext','table','upload'): group.add_argument('--'+op,action='store_true')
    p.add_argument('--out')
    opt=p.parse_args()
    table()
    if opt.table:return
    master='二番線の約束_編集版_v09.mp4'
    name=opt.out or (Path(T['upload']).name if opt.upload else Path(T['notext']).name if opt.notext else master)
    if Path(name).name!=name or not name.endswith('.mp4'):raise ValueError(name)
    dst=B/name
    if dst.exists():raise FileExistsError(dst)
    if opt.upload:
        check(B/master,N)
        sp.run(ff+['-i',str(B/master),'-i',str(ROOT/T['upload_audio_copy']),'-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',str(dst)],check=True)
        check(dst,N)
        print(dst)
        return
    src=ROOT/('build/二番線の約束_編集版_v07_字幕なし.mp4' if opt.notext else T['audio_copy'])
    check(src,N)
    spans=[(old_start,cut['stop'])]
    if not opt.notext:
        spans.extend((int(e['start']*FPS),int(e['end']*FPS)+1) for e in T['text']
                     if e['start'] in changes or 'layout_shift_y' in e)
    parts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'packet=pts_time,flags','-of','csv=p=0',str(src)],text=True)
    keys=[round(float(row.split(',')[0])*FPS) for row in parts.splitlines() if ',K' in row]+[N]
    groups=[]
    for a,b in zip(keys,keys[1:]):
        need=any(a<hi and b>lo for lo,hi in spans)
        if groups and groups[-1][2]==need:groups[-1][1]=b
        else:groups.append([a,b,need])
    print(name,groups,flush=True)
    with tempfile.TemporaryDirectory(prefix='episode01_v09_') as d:
        assemble(groups,src,dst,opt.notext,Path(d))
if __name__=='__main__':main()
