"""v03の試写用抜粋と検品。/usr/bin/python3 -B video/02/check_v03.py"""
import json,subprocess as sp,sys
from pathlib import Path
from build_v03 import BASE,REPL,CUTS,v,run

def probe(f,*opts):
    return json.loads(sp.check_output(['ffprobe','-v','error',*opts,'-of','json',str(f)]))
def sound(f):
    return sp.check_output(['ffmpeg','-v','error','-i',str(f),'-map','0:a','-c','copy','-f','hash','-']).strip()
def video(f):
    rows=probe(f,'-select_streams','v','-show_packets','-show_entries','packet=pts,data_hash',
               '-show_data_hash','sha256')['packets']
    index={int(p['pts']):p['data_hash'] for p in rows}
    assert len(rows)==v.N and set(index)==set(range(0,v.N*512,512))
    return [index[k*512] for k in range(v.N)]
def sample(f):
    dst=v.B/f'{BASE}_v03_修正箇所のみ.mp4'
    args=[]; fx=[]; streams=''
    for i,(a,b) in enumerate([(186,197),(207,218),(228,248),(265,274)]):
        args+=['-ss',a,'-t',b-a,'-i',f]
        fx.append(f'[{i}:v]setpts=PTS-STARTPTS[v{i}];[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={b-a-.1}:d=0.1[a{i}];')
        streams+=f'[v{i}][a{i}]'
    run(*args,'-filter_complex',''.join(fx)+streams+'concat=n=4:v=1:a=1[v][a]','-map','[v]','-map','[a]',
        '-c:v','libx264','-preset','veryfast','-threads','4','-crf','17','-c:a','aac','-b:a','320k','-movflags','+faststart',dst)
def verify(suf):
    orig=v.B/f'{BASE}_v02.mp4'
    f=v.B/f'{BASE}_v03{suf}.mp4'
    seconds=51 if suf=='_修正箇所のみ' else 331
    width=960 if suf=='_スマホ試写' else 1920
    s,a=probe(f,'-show_streams')['streams']
    assert (s['width'],s['height'],s['avg_frame_rate'],int(s['nb_frames']))==(width,width*9//16,'24/1',seconds*24)
    assert all(float(x['start_time'])==0 and float(x['duration'])==seconds for x in (s,a))
    assert a['sample_rate']=='48000' and a['channels']==2
    sp.run(['ffmpeg','-v','error','-xerror','-i',str(f),'-f','null','-'],check=True)
    print(f.name,'全編正常',s['width'],s['nb_frames'],s['duration'],flush=True)
    if seconds==331:
        assert sound(orig)==sound(f)
        print('AAC一致',sound(f),flush=True)
    if seconds==331 and width==1920:
        before=video(v.B/f'{BASE}_v02{suf}.mp4')
        after=video(f)
        diff=[i for i,(a,b) in enumerate(zip(before,after)) if a!=b]
        assert min(diff)>=CUTS[0] and max(diff)<CUTS[-1]
        print('パケット差分',len(diff),min(diff),max(diff),flush=True)
def tables():
    a,b=[json.loads((v.R/f'timeline_v0{i}.json').read_text()) for i in (2,3)]
    assert a['text']==b['text'] and len(a['shots'])==len(b['shots'])==62
    changed=set()
    for p,q in zip(a['shots'],b['shots']):
        assert all(p[k]==q[k] for k in ['id','first','stop','dissolve','start','end'])
        assert (v.R/q['source']).is_file()
        if p!=q: changed.add(q['id'])
    assert changed==set(REPL)
    for suffix in ('','_英語'):
        assert (v.R/f'字幕_v02{suffix}.srt').read_bytes()==(v.R/f'字幕_v03{suffix}.srt').read_bytes()
    print('字幕・時刻・絵の実在確認済み',sorted(changed),flush=True)
if __name__=='__main__':
    tables()
    if '--sample' in sys.argv: sample(v.B/f'{BASE}_v03.mp4')
    else:
        for suf in ('','_字幕なし','_スマホ試写','_修正箇所のみ'): verify(suf)
