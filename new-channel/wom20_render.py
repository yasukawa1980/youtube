"""Finite, resumable shot encodes followed by one continuous raw-YUV assembly."""
import json,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageColor
from wom19_render import FF,run,enc,stage_args
from wom20_voice import ROOT,HERE,EPISODE,OP,END,read,save,sha
from wom20_art import DRAW,PAGE,MARKS,MARK,orig,panel,opening_tags,cameras,camera,cropbox,draw_header
from wom20_graphics import board,credits,badge,Plate,PAPER

def lerp(a,b,u):
    return [v+(w-v)*max(0,min(1,u)) for v,w in zip(a,b)]

def positions(k,s,sh,ev):
    a,b=sh['start'],sh['end'];first,last=cameras(k,s)
    if k not in PAGE:return [(a,first),(b-1,last)]
    # Travel before the next spoken highlight, keeping the previous word readable.
    if k=='M03-A':
        house=camera(k,s,min(1,.9*s),.24,.716)
        return [(a,first),(a+60,first),(min(a+108,ev['magi']),last),(ev['house']-42,last),(ev['house'],house),(b-1,house)]
    return [(a,first),(a+60,first),(min(a+108,b-1),last),(b-1,last)]

def at(nodes,f):
    for (i,a),(j,b) in zip(nodes,nodes[1:]):
        if f<=j:return lerp(a,b,(f-i)/max(1,j-i))
    return nodes[-1][1]

def card_stages(sh,s,ev,folder):
    k=sh['key'];a,b=sh['start'],sh['end']
    if k=='credits':
        p=credits(s);path=folder/'credits.png';p.im.save(path)
        return [dict(frame=a,file=str(path),text=p.metrics)]
    relevant={
        'D_check_intro':('checklist','three','kings','names'),
        'D_card_count':('check1','roman','syriac','numbers'),
        'D_card_verses':('check2','psalm','isaiah','sheba','tertullian'),
        'D_card_names':('check3','latin','mosaic','writer'),
        'D_check_all':('questions','first','second','later','stable')
    }[k]
    onsets={key:(a if key in ('roman','syriac') else ev[key]) for key in relevant}
    points=sorted({a,*[f for n in onsets.values() for f in range(n,n+9) if a<=f<b]})
    times=sorted(set(onsets.values()))
    out=[];prev_t=None
    for f in points:
        t=max(n for n in times if n<=f)
        if t!=prev_t:
            old=board(k,s,{key for key,n in onsets.items() if n<t})
            new=board(k,s,{key for key,n in onsets.items() if n<=t})
            prev_t=t
        im=Image.blend(old.im,new.im,min(1,(f-t)/7.5)) if f-t<8 else new.im
        path=folder/f'{f:06d}.png';im.save(path,compress_level=1)
        out.append(dict(frame=f,file=str(path),text=new.metrics))
    return out

def artwork(sh,s,ev,dst):
    k=sh['key'];a,b=sh['start'],sh['end'];nodes=positions(k,s,sh,ev)
    assert all(x[0]<=y[0] for x,y in zip(nodes,nodes[1:])),(k,nodes)
    iw,ih=1920*s,1080*s
    full=k in DRAW or k=='M01-B'
    w=iw if full else 1230*s;left=iw-w
    labels=None
    if k=='M01-B':
        base=Plate(s);tag,title=opening_tags(s)
    elif k in DRAW:
        base=draw_header(k,s);height=(305 if k!='M09-A' else 186)*s
        labels=base.im.crop((0,0,iw,height))
    else:base=panel(k,s)
    board_im=base.im
    side=board_im.crop((0,0,left,ih)) if left else None
    check='check1' if sh['segment']=='P05' else 'check2' if sh['segment']=='P06' else None
    if check:
        p=Plate(s);badge(p,check)
        tagrect=(42*s,47*s,651*s,149*s);tagimage=p.im.crop(tagrect);base.metrics+=p.metrics
    src=orig(k);l,t,r,bt=cropbox(k)
    # Prepare a downsampled intermediate once, avoiding repeated large TIFF reads.
    zoom=min(1,max(w/v[2] for _,v in nodes)*1.12)
    sw=max(1,round(src.width*zoom));hh=max(1,round(src.height*zoom))
    img=src.resize((sw,hh),Image.Resampling.LANCZOS) if src.size!=(sw,hh) else src
    zx=sw/src.width;zy=hh/src.height
    cmd=[*FF,'-f','rawvideo','-pixel_format','rgb24','-video_size',f'{iw}x{ih}','-framerate',30,'-i','pipe:0','-an','-frames:v',b-a,*enc(),dst]
    last_signature=None
    with subprocess.Popen(list(map(str,cmd)),stdin=subprocess.PIPE) as proc:
        for f in range(a,b):
            x,y,W,H=at(nodes,f);marks=[]
            if k=='M03-A':
                if f>=ev['house']:marks=MARKS['house']
                elif f>=ev['magi'] and f<ev['house']-42:marks=MARKS['magi']
            elif k=='M03-B':marks=MARKS['way' if f>=ev['way'] else 'myrrh']
            phase=min(1,max(0,(f-ev[check])/7.5)) if check else 0
            title_on=k=='M01-B' and f<ev['title_off']
            signature=(x,y,W,H,str(marks),phase,title_on)
            if signature!=last_signature:
                picture=img.transform((w,ih),Image.Transform.AFFINE,(W/w*zx,0,(x-l)*zx,0,H/ih*zy,(y-t)*zy),Image.Resampling.BILINEAR,fillcolor=PAPER)
                if marks:
                    d=ImageDraw.Draw(picture)
                    for L,T,R,B in marks:
                        d.rectangle(((L-x)*w/W,(T-y)*ih/H,(R-x)*w/W,(B-y)*ih/H),outline=MARK,width=2*s)
                if side:
                    im=Image.new('RGB',(iw,ih));im.paste(side,(0,0));im.paste(picture,(left,0))
                else:im=picture
                if labels:im.paste(labels,(0,0))
                if check and phase:
                    im.paste(Image.blend(im.crop(tagrect),tagimage,phase*.90),tagrect[:2])
                if k=='M01-B':
                    im.paste(tag,(0,0))
                    if title_on:im.paste(title,((iw-title.width)//2,(ih-title.height)//2))
                data=im.tobytes()
                last_signature=signature
            proc.stdin.write(data)
        proc.stdin.close()
        if proc.wait():raise RuntimeError(k)
    return dict(cameras=[nodes[0][1],nodes[-1][1]],camera_nodes=nodes,source_crop=[l,t,r,bt],viewport=w,text=base.metrics)

def render(lang,s):
    base=ROOT/lang;folder=base/f'_work/render{s}';folder.mkdir(parents=True,exist_ok=True)
    shots=read(base/'records/shot_plan.json');events=read(base/'records/phrase_events.json');ev={r['key']:r['frame'] for r in events}
    version=[sha(HERE/name) for name in ('wom20_art.py','wom20_render.py','wom20_graphics.py')]
    for sh in shots:
        k=sh['key'];n=sh['frames'];dst=folder/(k+'.mp4')
        if k in ('opening','endcard'):
            sh['file']=str(OP if k=='opening' else END);continue
        info=dst.with_suffix('.json');sig=[version,sh.copy(),events,s]
        if info.exists() and dst.exists() and read(info)['signature']==sig:
            sh.update(read(info)['render']);continue
        sub=folder/k;sub.mkdir(exist_ok=True);tmp=dst.with_suffix('.part.mp4')
        if k.startswith('M'):detail=artwork(sh,s,ev,tmp)
        else:
            st=card_stages(sh,s,ev,sub);args=stage_args(st,sh['end'],sub)
            run([*FF,*args,'-an','-frames:v',n,*enc(),tmp]);detail=dict(stages=st)
        count=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',tmp]))
        assert count==n,(k,n,count)
        tmp.replace(dst);detail['file']=str(dst);save(info,dict(signature=sig,render=detail));sh.update(detail)
        print(lang,s,k,n,flush=True)
    save(base/f'records/render_shots_{s}.json',shots)
    audio=base/f'deliverables/EP020_audio_{lang}.m4a'
    out=base/f'deliverables/{EPISODE}_{lang}_v01_{1080*s}p30.mp4';tmp=out.with_suffix('.part.mp4')
    sig=[sha(Path(sh['file'])) for sh in shots]+[sha(audio)]
    state=folder/'assembly.json'
    if state.exists() and out.exists() and read(state)==sig:return
    proc=subprocess.Popen(list(map(str,[*FF,'-f','rawvideo','-pix_fmt','yuv420p','-s',f'{1920*s}x{1080*s}','-framerate',30,'-i','pipe:0','-i',audio,'-map','0:v','-map','1:a','-c:a','copy',*enc(),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-metadata:s:a:0','language='+('eng' if lang=='en' else 'jpn'),'-movie_timescale',48000,'-movflags','+faststart',tmp])),stdin=subprocess.PIPE)
    try:
        for sh in shots:
            vf=f'scale={1920*s}:{1080*s}:flags=lanczos:in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p'
            run([*FF,'-i',sh['file'],'-an','-vf',vf,'-frames:v',sh['frames'],'-threads:v',1,'-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=proc.stdin)
        proc.stdin.close();assert proc.wait()==0
    except BaseException:
        proc.kill();proc.wait();raise
    tmp.replace(out);save(state,sig)
if __name__=='__main__':render(sys.argv[1],int(sys.argv[2]))
