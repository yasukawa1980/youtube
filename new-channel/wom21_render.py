"""Render finite 30 fps shot checkpoints, then feed every decoded shot to one encoder."""
from pathlib import Path
import subprocess
import sys
from PIL import Image,ImageDraw
from wom21_voice import ROOT,HERE,EPISODE,OP,END,read,save,sha
from wom21_art import CROPS,MARKS,MARK,viewport,geometry,prepare,intermediate
from wom21_graphics import plate,Plate,WORDS,PAPER,INK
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


def states(sh,s,events):
    a,b,k=sh['start'],sh['end'],sh['key']
    valid={e['key']:e['frame'] for e in events if e['frame']<b}
    # Preserve earlier years. The central preview uses independent keys.
    changes=sorted({a,*[t for t in valid.values() if a<=t<b]})
    points=sorted({a,*[f for t in changes for f in range(t,min(t+9,b))]})
    prev=None;old=None;new=None
    for f in points:
        t=max(x for x in changes if x<=f)
        if t!=prev:
            old=plate(k,s,{key for key,n in valid.items() if n<t})
            new=plate(k,s,{key for key,n in valid.items() if n<=t})
            prev=t
        yield f,Image.blend(old.im,new.im,min(1,(f-t)/7.5)),new.metrics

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
    title=None
    if k=='T01-A':
        p=Plate(s);p.box((0,0,1670,162),INK)
        en,ja=WORDS['title'].split('｜')
        p.text(en,(18,9,1652,93),65,color=PAPER)
        p.text(ja,(18,98,1652,151),38,'ja',PAPER)
        title=p.im.crop((0,0,1670*s,162*s))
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
            if k=='T07-A' and f>=ev['tree']:
                mark='play' if f>=ev['play'] else 'tree'
                L,T,R,B=MARKS[mark]
                ImageDraw.Draw(art).rectangle(((L-cx)*w/cw,(T-cy)*h/ch,(R-cx)*w/cw,(B-cy)*h/ch),outline=MARK,width=2*s)
            im.paste(art,(x,y))
            if title and f<ev['title_off']:im.paste(title,(125*s,459*s))
            proc.stdin.write(im.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError(k)
    return dict(camera_nodes=nodes,cameras=[nodes[0][1],nodes[-1][1]],viewport=w,source_crop=CROPS[k],text=metrics)

def render(lang,s):
    prepare()
    base=ROOT/lang;folder=base/f'_work/render{s}';folder.mkdir(parents=True,exist_ok=True)
    shots=read(base/'records/shot_plan.json');events=read(base/'records/phrase_events.json');ev={r['key']:r['frame'] for r in events}
    version=[sha(HERE/name) for name in ('wom21_art.py','wom21_render.py','wom21_graphics.py')]
    for sh in shots:
        k=sh['key'];n=sh['frames'];dst=folder/(k+'.mp4')
        if k in ('opening','endcard'):
            sh['file']=str(OP if k=='opening' else END);continue
        info=dst.with_suffix('.json');sig=[version,sh.copy(),events,s]
        if info.exists() and dst.exists() and read(info)['signature']==sig:
            sh.update(read(info)['render']);continue
        sub=folder/k;sub.mkdir(exist_ok=True);tmp=dst.with_suffix('.part.mp4')
        if k in CROPS:detail=picture(sh,s,ev,events,tmp)
        else:
            stages=[]
            for f,im,metrics in states(sh,s,events):
                path=sub/f'{f}.png';im.save(path,compress_level=1)
                stages.append(dict(frame=f,file=str(path),text=metrics))
            run([*FF,*stage_args(stages,sh['end'],sub),'-an','-frames:v',n,*enc(),tmp])
            detail=dict(stages=stages)
        count=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',tmp]))
        assert count==n,(k,n,count)
        tmp.replace(dst);detail['file']=str(dst);save(info,dict(signature=sig,render=detail));sh.update(detail)
        print(lang,s,k,n,flush=True)
    save(base/f'records/render_shots_{s}.json',shots)

    audio=base/f'deliverables/EP021_audio_{lang}.m4a'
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
if __name__=='__main__':render(sys.argv[1],int(sys.argv[2]))
