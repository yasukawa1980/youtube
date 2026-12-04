"""Frame-by-frame checks of finished normal and burnt-in MP4s against v01."""
import json
import re
import subprocess
import sys
from itertools import groupby
import numpy as np
from PIL import Image, ImageColor
from wom18_v02_layout import ROOT,V1,WORK,OUT,RECORD,SHOTS
from wom18_render import FF
from wom18_voice import read,save,sha
from wom18_qc import decoded_frame,luminance,validate
from wom18_v02_render import CUE

def checksums(file,media):
    ext='framehash' if media=='v' else 'packets'
    target=WORK/(file.stem+'.'+ext)
    if not target.exists() or target.stat().st_mtime_ns<file.stat().st_mtime_ns:
        tmp=target.with_name(target.name+'.partial')
        args=['ffmpeg','-nostdin','-v','warning','-xerror','-threads','2','-i',file,'-map',f'0:{media}']
        args+=['-c','copy'] if media=='a' else ['-fps_mode','passthrough','-threads:v','1','-pix_fmt','+yuv420p']
        res=subprocess.run([*args,'-f','framehash','-hash','sha256','-'],stdout=tmp.open('wb'),stderr=subprocess.PIPE,check=True)
        assert not res.stderr,res.stderr[-1000:]
        tmp.replace(target)
    return target

def hashes(path):
    return [line.split(',') for line in path.read_text().splitlines() if not line.startswith('#')]

def colors(rgb):
    return luminance('#%02x%02x%02x'%tuple(rgb.astype(int)))

def proof(file,lang,s,shots,review):
    folder=ROOT/'review'/file.stem
    folder.mkdir(parents=True,exist_ok=True)
    top=read(V1/lang/'records/subtitle_layout_validation.json')['minimum_top']*s
    layouts=[]
    for sh in shots:
        k=sh['key']
        if k not in SHOTS:continue
        a,b=sh['start'],sh['end']
        for name,f in [('first',a),('middle',(a+b-1)//2),('last',b-1)]:
            actual=decoded_frame(file,f,s)
            img=Image.fromarray(actual)
            img.thumbnail((1280,720),Image.Resampling.LANCZOS)
            img.save(folder/f'{k}_{name}_f{f}.jpg',quality=90)
        if k=='H08-A':
            frame=CUE[lang]
            rect=read(RECORD/(file.stem+'_splice.json'))['horn_box']
            x,y,r,z=rect
            delta=6*s
            for at in (frame-1,frame):
                pic=Image.fromarray(decoded_frame(file,at,s))
                pic.crop((x-delta,y-delta,r+delta,z+delta)).save(folder/f'horns_f{at}.png')
            continue
        if review:continue
        rec=read(RECORD/f'{lang}_{s}_{k}.json')
        plate=np.asarray(Image.open(rec['last_plate']))
        bg=colors(np.median(actual[907*s:920*s,65*s:140*s],axis=(0,1)))
        rule=colors(np.median(actual[850*s:852*s,90*s:215*s],axis=(0,1)))
        line=(bg+.05)/(rule+.05)
        ratios=[]
        for row in rec['rows']:
            l,t,r,bottom=row['ink_box']
            tile=plate[t:bottom,l:r].astype(np.int16)
            mask=np.max(abs(tile-ImageColor.getrgb(row['color'])),axis=2)<12
            if mask.any():
                fg=colors(np.median(actual[t:bottom,l:r][mask],axis=0))
                ratios.append((bg+.05)/(fg+.05))
        gap=top-max(852*s,max(t['ink_box'][3] for t in rec['rows']))
        rows=[t for t in rec['rows'] if 'padding' in t]
        pads=np.min([row['padding'] for row in rows],axis=0).tolist()
        def height(group):
            return min((r['ink_box'][3]-r['ink_box'][1] for r in rows if r['major'] and r['group']==group),default=None)
        assert min(pads)>=24*s and gap>=40*s and min(ratios)>=4.5 and line>=4.5
        assert height('timeline')>=32*s and (height('upper') or 40*s)>=40*s
        layouts.append(dict(key=k,padding=pads,upper=height('upper'),timeline=height('timeline'),
                        gap=gap,contrast=round(min(ratios),3),line=round(line,3)))
    return layouts

def qc(lang,s,review):
    suffix='_subtitled_review' if review else ''
    old=next((V1/'deliverables').glob(f'*_{lang}_v01{suffix}_{1080*s}p30.mp4'))
    new=OUT/old.name.replace('v01','v02')
    shots=read(V1/lang/'records/shot_plan.json')
    n=shots[-1]['end']
    # Probe each coded frame's format, geometry and display timestamp as well as the track header.
    v=validate(new,1920*s,n)
    assert v['time_base']=='1/15360'
    meta=subprocess.run(['ffprobe','-v','warning','-threads','2','-select_streams','v','-show_frames','-show_entries',
        'frame=pts,width,height,pix_fmt','-of','json',new],capture_output=True,check=True)
    assert not meta.stderr
    frames=json.loads(meta.stdout)['frames']
    assert len(frames)==n and all((f['pts'],f['width'],f['height'],f['pix_fmt'])==(i*512,1920*s,1080*s,'yuv420p') for i,f in enumerate(frames))
    h1,h2=[hashes(checksums(f,'v')) for f in (old,new)]
    assert len(h1)==len(h2)==n
    diff=[]
    allowed={i for sh in shots if sh['key'] in SHOTS for i in range(CUE[lang] if sh['key']=='H08-A' else sh['start'],sh['end'])}
    for i,(a,b) in enumerate(zip(h1,h2)):
        assert a[:-1]==b[:-1] and int(a[2])==i and int(a[4])==1920*1080*s*s*3//2
        if a[-1]!=b[-1]:diff.append(i)
    ranges=[(g[0],g[-1]) for _,rows in groupby(enumerate(diff),lambda t:t[1]-t[0]) for g in [[t[1] for t in rows]]]
    assert set(diff)==allowed,(ranges,'unexpected',sorted(set(diff)-allowed)[:20],'missing',sorted(allowed-set(diff))[:20])
    oldaudio,newaudio=[checksums(f,'a') for f in (old,new)]
    assert oldaudio.read_bytes()==newaudio.read_bytes()
    audio=subprocess.run([*FF,'-v','info','-xerror','-i',new,'-map','0:a','-af','loudnorm=I=-16:TP=-3:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
    level=json.loads(re.findall(r'\{\s*"input_i".*?\}',audio.stderr,re.S)[-1])
    assert abs(float(level['input_i'])+16)<.5
    layouts=proof(new,lang,s,shots,review)
    other=sum(x['frames'] for x in shots if x['key'] not in SHOTS)
    data=dict(file=new.name,frames=n,changed=len(diff),same=n-len(diff),outside_shots=other,
              differing_ranges_inclusive=ranges,warnings=0,lufs=level['input_i'],dbtp=level['input_tp'],
              audio_packet_manifest_sha256=sha(newaudio),audio_packets=len(hashes(newaudio)),layouts=layouts,sha256=sha(new))
    save(RECORD/(new.stem+'_qc.json'),data)
    print(new.name,n,len(diff),ranges,flush=True)

if __name__=='__main__':qc(sys.argv[1],int(sys.argv[2]),'sub' in sys.argv[3:])
