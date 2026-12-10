"""Compare every decoded v01/v02 frame and verify audio, durations and P07 evidence."""
import argparse
import json
import re
import os
from tempfile import TemporaryFile
import subprocess
import hashlib
from fractions import Fraction
from PIL import Image
from wom18_qc import decoded_frame
from wom21_art import MARKS, viewport
from wom21_render import at
from wom21_revision_v02 import V01, ROOT, KEY, CROP, master, subtitle_path
from wom21_voice import read, save, sha

RECORD = ROOT/'records'


def frame_hashes(src, root=ROOT):
    dst = root/'_work/framehash'/(src.stem+'.txt')
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not dst.exists() or dst.stat().st_mtime_ns < src.stat().st_mtime_ns:
        temp = dst.with_suffix(f'.{os.getpid()}.part')
        # Decode both video and audio continuously. Each video frame and its
        # timestamp are recorded; the audio decoder's output goes to null.
        probe = json.loads(subprocess.check_output([
            'ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_streams',
            '-show_entries','stream=width,height,pix_fmt,time_base:packet=pts,duration','-of','json',src]))
        stream, = probe['streams']
        assert stream['time_base']=='1/15360' and stream['pix_fmt']=='yuv420p'
        packets = sorted((int(p['pts']),int(p['duration'])) for p in probe['packets'])
        assert all((pts,duration)==(i*512,512) for i,(pts,duration) in enumerate(packets))
        buf = bytearray(stream['width']*stream['height']*3//2)
        cmd = ['ffmpeg','-nostdin','-v','warning','-xerror','-threads','2','-y','-i',src,
               '-map','0:v:0','-threads:v','1','-c:v','rawvideo','-pix_fmt','+yuv420p',
               '-fps_mode','passthrough','-f','rawvideo','pipe:1',
               '-map','0:a:0','-f','null',os.devnull]
        with TemporaryFile() as log, temp.open('w') as out:
            with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log) as proc:
                for i in range(len(packets)):
                    assert proc.stdout.readinto(buf)==len(buf), (src,i)
                    digest=hashlib.sha256(buf).hexdigest()
                    out.write(f"0,{i},{i},1,{len(buf)},{digest}\n")
                assert not proc.stdout.read(1) and proc.wait()==0
            log.seek(0)
            warnings=log.read()
            assert not warnings.strip(), warnings[-2000:]
        temp.replace(dst)
    frames = [line.split(',') for line in dst.read_text().splitlines() if not line.startswith('#')]
    assert all(int(row[2]) == i and int(row[3]) == 1 for i,row in enumerate(frames))
    return [row[-1].strip() for row in frames]


def stream_info(src):
    data = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams',
                          '-show_format','-of','json',src]))
    video, audio = data['streams']
    keys = ('codec_name','profile','width','height','pix_fmt','time_base','start_pts','duration_ts',
            'nb_frames','r_frame_rate','avg_frame_rate','color_space','color_primaries','color_transfer')
    return {'video':{k: video.get(k) for k in keys}, 'duration':data['format']['duration'],
            'audio':{k:audio[k] for k in ('codec_name','sample_rate','channels','time_base','duration_ts','nb_frames')}}


def audio_fingerprint(src):
    cmd = ['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_data_hash','sha256',
           '-show_entries','packet=pts,dts,duration,size,data_hash,side_data_list','-of','compact',src]
    return hashlib.sha256(subprocess.check_output(cmd)).hexdigest()


def evidence(src, lang, scale, target, root=ROOT):
    events = {r['key']:r['frame'] for r in read(V01/lang/'records/phrase_events.json')}
    folder = root/'review'/f'{lang}_{1080*scale}p'
    folder.mkdir(parents=True, exist_ok=True)
    a,b = target['start'],target['end']
    for name,f in [('first',a),('middle',(a+b-1)//2),('last',b-1),
                   ('tree',events['tree']+2),('play',events['play']+2)]:
        im = Image.fromarray(decoded_frame(src,f,scale))
        if name in MARKS:
            x,y,X,Y = viewport(KEY)
            cx,cy,cw,ch = at(target['camera_nodes'],f)
            L,T,R,B = MARKS[name]
            factor = (X-x)*scale/cw
            assert abs(factor-(Y-y)*scale/ch)<1e-8 and factor<=1
            im = im.crop((int(x*scale+(L-cx)*factor-18*scale),int(y*scale+(T-cy)*factor-14*scale),
                          int(x*scale+(R-cx)*factor+18*scale),int(y*scale+(B-cy)*factor+14*scale)))
        im.save(folder/f'{name}_f{f}.png')


def verify(lang,scale,sub=False):
    prev,cur = master(lang,scale,V01),master(lang,scale)
    if sub:
        prev,cur = subtitle_path(prev),subtitle_path(cur)
    compare(prev, cur, lang, scale, sub, ROOT, CROP)


def compare(prev, cur, lang, scale, sub, root, crop):
    shots = read(root/lang/f'records/render_shots_{scale}.json')
    old,new = frame_hashes(prev,root),frame_hashes(cur,root)
    assert len(old) == len(new) == shots[-1]['end']
    differences = {s['key']: sum(x!=y for x,y in zip(old[s['start']:s['end']],new[s['start']:s['end']])) for s in shots}
    print(cur.name, differences,flush=True)
    assert differences[KEY] and not any(n for k,n in differences.items() if k!=KEY), differences
    target = next(s for s in shots if s['key']==KEY)
    info = stream_info(cur)
    assert info == stream_info(prev)
    assert Fraction(info['video']['time_base'])*info['video']['duration_ts']==Fraction(len(new),30)
    fingerprint = audio_fingerprint(cur)
    assert fingerprint == audio_fingerprint(prev)
    proc = subprocess.run(['ffmpeg','-nostdin','-hide_banner','-v','info','-xerror','-i',cur,'-vn',
                           '-af','loudnorm=I=-16:TP=-3:LRA=7:print_format=json','-f','null','-'],
                          capture_output=True,text=True,check=True)
    levels = json.loads(re.search(r'\{\s*"input_i".*?\}',proc.stderr,re.S)[0])
    base = read(V01/lang/f'records/technical_qc_{scale}.json')['levels']
    assert [levels[k] for k in ('input_i','input_tp')] == [base[k] for k in ('input_i','input_tp')]
    assert shots[-1]['key']=='endcard' and shots[-1]['frames']==300
    if not sub:
        evidence(cur,lang,scale,target,root)
    rows = [dict(shot=s['key'],start=s['start'],end=s['end'],frames=s['frames'],
                 equal=s['frames']-differences[s['key']]) for s in shots]
    save(root/'records'/(cur.stem+'.json'),dict(file=cur.name,sha256=sha(cur),stream_info=info,frames=len(new),
         decode_warnings=0,shots=rows,endcard_frame=shots[-1]['start'],audio_packet_sha256=fingerprint,
         LUFS=levels['input_i'],dBTP=levels['input_tp'],crop=crop,marks=MARKS))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['baseline','check'])
    p.add_argument('lang',choices=['en','ja'])
    p.add_argument('scale',type=int,choices=[1,2])
    p.add_argument('--sub',action='store_true')
    a = p.parse_args()
    if a.mode=='baseline':
        path = master(a.lang,a.scale,V01)
        frame_hashes(subtitle_path(path) if a.sub else path)
    else:
        verify(a.lang,a.scale,a.sub)
