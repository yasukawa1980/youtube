"""Render finite 30 fps shot checkpoints, then feed every decoded shot to one encoder."""
from pathlib import Path
import math
import subprocess
import sys
from PIL import Image,ImageDraw
from wom22_voice import ROOT,HERE,EPISODE,OP,END,read,save,sha
from wom22_art import CROPS,JADE_ROWS,MARKS,MARK,viewport,geometry,prepare,intermediate
from wom22_graphics import CARDS, PAPER, plate
from wom19_render import FF,run,enc,stage_args
def at(nodes,frame):
    for (i,v),(j,w) in zip(nodes,nodes[1:]):
        if frame<=j:
            u=max(0,min(1,(frame-i)/max(1,j-i)))
            width=v[2]*(w[2]/v[2])**u
            height=v[3]*(w[3]/v[3])**u
            # Logarithmic zoom gives a constant fractional change in image size.
            # Match translation to that zoom so the chosen focal point stays fixed.
            t=(width-v[2])/(w[2]-v[2]) if w[2]!=v[2] else u
            return [v[0]+t*(w[0]-v[0]),v[1]+t*(w[1]-v[1]),width,height]
    return nodes[-1][1]


def states(sh, s, events):
    a, b, key = sh['start'], sh['end'], sh['key']
    valid = {event['key']: event['frame'] for event in events if a <= event['frame'] < b}
    if key in CARDS and CARDS[key][0][0] == 'start':
        valid['start'] = a
    if key == 'D_table':
        valid.update({f'row_{i}': a+8*i for i in range(3)})
    # The opening question is visible in the very first frame and clears on the cut.
    changes = sorted({a, *valid.values()})
    points = sorted({a, *[f for t in changes for f in range(t, min(t+9,b))]})
    previous = None
    for f in points:
        t = max(v for v in changes if v <= f)
        if t != previous:
            old = plate(key, s, {name for name, n in valid.items() if n < t})
            new = plate(key, s, {name for name, n in valid.items() if n <= t})
            previous = t
        fade = 1 if key == 'Z01-A' else min(1, (f-t)/7.5)
        yield f, Image.blend(old.im, new.im, fade), new.metrics


def picture(sh,s,ev,events,tmp,camera_nodes=None):
    a,b,k=sh['start'],sh['end'],sh['key']
    nodes=geometry(k,s,sh,ev) if camera_nodes is None else camera_nodes
    assert all(i<=j for (i,_),(j,_) in zip(nodes,nodes[1:])),nodes
    x,y,X,Y=[v*s for v in viewport(k)];w,h=X-x,Y-y
    l,t,r,bt=CROPS[k]
    src=intermediate(k);zoom=min(1,max(w/c[2] for _,c in nodes)*1.16)
    size=(min(src.width,max(1,round((r-l)*zoom))),min(src.height,max(1,round((bt-t)*zoom))))
    img=src.resize(size,Image.Resampling.LANCZOS) if size!=src.size else src
    sx,sy=img.width/(r-l),img.height/(bt-t)
    it=iter(states(sh,s,events));step=next(it);metrics=[];seen=set()
    cmd=[*FF,'-f','rawvideo','-pixel_format','rgb24','-video_size',f'{1920*s}x{1080*s}','-framerate',30,'-i','pipe:0','-an','-frames:v',b-a,*enc(),tmp]
    with subprocess.Popen(list(map(str,cmd)),stdin=subprocess.PIPE) as proc:
        for f in range(a,b):
            if step and step[0]==f:
                _,base,layout=step
                for line in layout:
                    if line['text'] not in seen:metrics.append(line);seen.add(line['text'])
                step=next(it,None)
            cx,cy,cw,ch=at(nodes,f)
            im=base.copy()
            art=img.transform((w,h),Image.Transform.AFFINE,(cw/w*sx,0,(cx-l)*sx,0,ch/h*sy,(cy-t)*sy),Image.Resampling.BILINEAR,fillcolor=PAPER)
            marks = []
            if k == 'Z07-C' and f >= a+108:
                marks = MARKS['dragon']
            if k == 'Z07-B':
                marks = MARKS['fire' if f >= ev['fire'] else 'horse_rat']
            for L,T,R,B in marks:
                ImageDraw.Draw(art).rectangle(((L-cx)*w/cw, (T-cy)*h/ch,
                                              (R-cx)*w/cw, (B-cy)*h/ch),
                                             outline=MARK, width=2*s)
            im.paste(art,(x,y))
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError(k)
    return dict(camera_nodes=nodes,cameras=[nodes[0][1],nodes[-1][1]],viewport=w,source_crop=CROPS[k],text=metrics)

def jade_stages(shot, s):
    key = shot['key']
    l, t, _, _ = CROPS[key]
    x, y, X, Y = viewport(key)
    im = intermediate(key)
    for i, (left, top, right, bottom) in enumerate(JADE_ROWS):
        page = plate(key, s, set())
        region = im.crop((left-l, top-t, right-l, bottom-t))
        size = min(1.0, (X-x)*s/region.width, (Y-y)*s/region.height)
        region = region.resize((math.floor(region.width*size), math.floor(region.height*size)), Image.Resampling.LANCZOS)
        page.im.paste(region, (((x+X)*s-region.width)//2, ((y+Y)*s-region.height)//2))
        yield shot['start']+shot['frames']*i//3, page.im, page.metrics


def render(lang,s,replace_shot=None):
    prepare()
    base=ROOT/lang;folder=base/f'_work/render{s}';folder.mkdir(parents=True,exist_ok=True)
    shots=read(base/'records/shot_plan.json');events=read(base/'records/phrase_events.json');ev={r['key']:r['frame'] for r in events}
    version=[sha(HERE/name) for name in ('wom22_art.py','wom22_render.py','wom22_graphics.py')]
    for sh in shots:
        k=sh['key'];n=sh['frames'];dst=folder/(k+'.mp4')
        if k in ('opening','endcard'):
            sh['file']=str(OP if k=='opening' else END);continue
        info=dst.with_suffix('.json');sig=[version,sh.copy(),events,s]
        if info.exists() and dst.exists() and k != replace_shot:
            prior = read(info)
            # A single-shot correction requires the same plan, timings and scale.
            same_schedule = replace_shot is not None and prior['signature'][1:] == sig[1:]
            if prior['signature'] == sig or same_schedule:
                sh.update(prior['render'])
                continue
        if replace_shot is not None and k != replace_shot:
            raise RuntimeError(f'Missing compatible checkpoint for {k}')
        sub=folder/k;sub.mkdir(exist_ok=True);tmp=dst.with_suffix('.part.mp4')
        if k in CROPS and k != 'Z03-C':detail=picture(sh,s,ev,events,tmp)
        else:
            stages=[]
            for f,im,metrics in (jade_stages(sh,s) if k == 'Z03-C' else states(sh,s,events)):
                path=sub/f'{f}.png';im.save(path,compress_level=1)
                stages.append(dict(frame=f,file=str(path),text=metrics))
            run([*FF,*stage_args(stages,sh['end'],sub),'-an','-frames:v',n,*enc(),tmp])
            detail=dict(stages=stages)
            if k == 'Z03-C':detail['row_source_crops']=JADE_ROWS
        count=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',tmp]))
        assert count==n,(k,n,count)
        tmp.replace(dst);detail['file']=str(dst);save(info,dict(signature=sig,render=detail));sh.update(detail)
        print(lang,s,k,n,flush=True)
    save(base/f'records/render_shots_{s}.json',shots)

    audio=base/f'deliverables/EP022_audio_{lang}.m4a'
    out=base/f'deliverables/{EPISODE}_{lang}_v01_{1080*s}p30.mp4';tmp=out.with_suffix('.part.mp4')
    sig=[sha(Path(sh['file'])) for sh in shots]+[sha(audio)]
    state=folder/'assembly.json'
    if state.exists() and out.exists() and read(state)==sig:return
    assemble(shots,lang,s,audio,tmp)
    tmp.replace(out);save(state,sig)

def assemble(shots,lang,s,audio,tmp):
    """Decode each checkpoint separately and pass all frames to one H.264 encoder."""
    proc=subprocess.Popen(list(map(str,[*FF,'-f','rawvideo','-pix_fmt','yuv420p','-s',f'{1920*s}x{1080*s}','-framerate',30,'-i','pipe:0','-i',audio,'-map','0:v','-map','1:a','-c:a','copy',*enc(),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-metadata:s:a:0','language='+('eng' if lang=='en' else 'jpn'),'-movie_timescale',48000,'-movflags','+faststart',tmp])),stdin=subprocess.PIPE)
    try:
        for sh in shots:
            vf=f'scale={1920*s}:{1080*s}:flags=lanczos:in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p'
            run([*FF,'-i',sh['file'],'-an','-vf',vf,'-frames:v',sh['frames'],'-threads:v',1,'-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=proc.stdin)
        proc.stdin.close();assert proc.wait()==0
    except BaseException:
        proc.kill();proc.wait();raise
if __name__=='__main__':render(sys.argv[1],int(sys.argv[2]),*sys.argv[3:])
