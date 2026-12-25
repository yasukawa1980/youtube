"""第1話 v06。v05の素材と描画を再利用し、変更区間のみ作る。
/usr/bin/python3 -B build_v06.py [--table | --notext] [--out 別名.mp4]
"""
import argparse, json, subprocess as sp, tempfile
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import build_v05 as v

ROOT, B, N, FPS = v.ROOT, v.B, v.N, v.FPS
cv2=v.cv2
T=json.loads((ROOT/'timeline_v05.json').read_text())
assert T==v.table
shots=T['shots']
index={s['id']:s for s in shots}
art='絵_差し替え/v06/'
for key,z,anchor in [
    ('V15',[1.04,1.17],[.83,.73]),
    ('V28',[1.22,1.16],[.92,.75]),
    ('V34',[1.23,1.13],[.13,.35]),
    ('V43',[1.49,1.64],[.93,.74])]:
    index[key].update(img='knit_station',source=art+'knit_station.png',zoom=z,anchor=anchor)
# 1:09 と 1:12 の言葉の切れ目を利用し、釣り銭→吐息→視線。
coin=index['V09']
warm=dict(coin,id='V09b',first=1656,stop=1728,img='warm',source=art+'warm.png',
          description='指がかじかむ。口元に両手を寄せて温める',zoom=[1,1.045],anchor=[.43,.21])
glance=dict(index['V06'],id='V09c',first=1728,stop=coin['stop'],
            description='線路にふと目を上げる',zoom=[1.24,1.155],anchor=[.55,.22])
coin.update(stop=1656,description='釣り銭を数える指先')
i=shots.index(coin)
shots[i+1:i+1]=[warm,glance]
# 視線が合う位置に子どもと乗客を置き、0.5秒早く見せる。
index['V40']['stop']=6578
index['V41'].update(first=6578,crop_xywh=[539,246,792,445.5],
                    description='改札奥で黄色い服の子どもが紺の乗客に駆け寄る')
for i,s in enumerate(shots):
    assert s['first']==(0 if not i else shots[i-1]['stop']) and s['stop']>s['first']
    assert (ROOT/s['source']).is_file()
    s.update(start=s['first']/FPS,end=s['stop']/FPS)
    if i+1<len(shots): s['dissolve_start']=s['stop']-14
assert len(shots)==51 and shots[-1]['stop']==N
next_title=next(e for e in T['text'] if e['text'].startswith('次回'))
next_title.update(end=330.75,fade_out_seconds=1.0)
shots[-1]['fade_to_black']=[330.75,334.0]
T.update(subtitle='字幕_v06.srt',base_timeline='timeline_v05.json',revision='v06',
         render_script='build_v06.py',audio_copy='build/二番線の約束_編集版_v05.mp4')
v.shots=shots
v.text=T['text']
v.artwork.cache_clear()
v.layer.cache_clear()

def draw(i,k,burn):
    if shots[i]['id']!='V49':
        return v.render(i,k,burn)
    # 形はv05のまま、予告文字を静かに消してから3.25秒の暗転。
    t=k/FPS
    if t < next_title['end']-1:
        return v.render(i,k,burn)
    frame=v.picture(i,k)
    if burn and t<next_title['end']:
        x,y,color,a=v.layer(v.text.index(next_title))
        h,w=a.shape
        roi=frame[y:y+h,x:x+w]
        mask=cv2.convertScaleAbs(a,alpha=v.ease(next_title['end']-t))
        m=cv2.merge([mask]*3)
        cv2.add(cv2.multiply(color,m,scale=1/255),cv2.multiply(roi,cv2.bitwise_not(m),scale=1/255),dst=roi)
    if t>=next_title['end']:
        cv2.convertScaleAbs(frame,dst=frame,alpha=v.ease((N-1-k)/(N-1-330.75*FPS)))
    return frame

def write_once(path,data):
    if path.is_file() and path.read_bytes()==data: return
    with path.open('xb') as f: f.write(data)

def table():
    write_once(ROOT/'timeline_v06.json',(json.dumps(T,ensure_ascii=False,indent=2)+'\n').encode())
    write_once(ROOT/T['subtitle'],(ROOT/'字幕_v05.srt').read_bytes())

ff=['ffmpeg','-v','error','-n','-nostdin']
def render_block(job):
    a,b,burn,dst=job
    cmd=ff+['-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-framerate','24','-i','pipe:0',
            '-an','-filter_threads','1','-c:v','libx264','-preset','veryfast','-crf','18',
            '-threads:v','2','-pix_fmt','yuv420p',str(dst)]
    with sp.Popen(cmd,stdin=sp.PIPE) as enc:
        for i,s in enumerate(shots):
            for k in range(max(a,s['first']),min(b,s['stop'])):
                enc.stdin.write(memoryview(draw(i,k,burn)))
        enc.stdin.close()
        if enc.wait(): raise RuntimeError(str(dst))
    return dst

def check(path,n):
    d=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'stream=width,height,start_time,r_frame_rate,nb_frames,duration','-of','json',str(path)]))['streams'][0]
    assert (d['width'],d['height'],d['r_frame_rate'],int(d['nb_frames']))==(1920,1080,'24/1',n),d
    assert abs(float(d['start_time']))<.0001 and abs(float(d['duration'])-n/FPS)<.001,d

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--notext',action='store_true')
    p.add_argument('--table',action='store_true')
    p.add_argument('--out')
    opt=p.parse_args()
    table()
    if opt.table: return
    suffix='_字幕なし' if opt.notext else ''
    src=B/f'二番線の約束_編集版_v05{suffix}.mp4'
    name=opt.out or f'二番線の約束_編集版_v06{suffix}.mp4'
    if Path(name).name!=name or not name.endswith('.mp4'): raise ValueError(name)
    dst=B/name
    if dst.exists(): raise FileExistsError(dst)
    check(src,N)
    # 変更したカットとその前のディゾルブを含む最短のキーフレーム区間。
    parts=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
        'packet=pts_time,flags','-of','csv=p=0',str(src)],text=True)
    keys=[round(float(row.split(',')[0])*FPS) for row in parts.splitlines() if ',K' in row]+[N]
    changed=[(s['first']-14,s['stop']) for s in shots if s['id'] in
        ('V09','V09b','V09c','V15','V28','V34','V40','V41','V43')]+[(7844,N)]
    groups=[]
    for a,b in zip(keys,keys[1:]):
        need=any(a<hi and b>lo for lo,hi in changed)
        if groups and groups[-1][2]==need: groups[-1][1]=b
        else: groups.append([a,b,need])
    print(name,groups,flush=True)
    work=Path(tempfile.mkdtemp(prefix='v06_',dir=B))
    sp.run(ff+['-i',str(src),'-map','0:v:0','-c','copy','-f','segment','-segment_frames',
        ','.join(str(a) for a,_,_ in groups[1:]),'-reset_timestamps','1','-avoid_negative_ts',
        'disabled',str(work/'source%02d.mp4')],check=True)
    jobs=[]; files=[]
    for j,(a,b,needed) in enumerate(groups):
        path=work/f'source{j:02d}.mp4'
        check(path,b-a)
        if needed:
            path=work/f'cut{j:02d}.mp4'
            jobs.append((a,b,not opt.notext,path))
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
