"""Finite shot checkpoints followed by a single raw-frame master assembly."""
import json,math,sys,subprocess
from pathlib import Path
from PIL import Image
from wom19_voice import ROOT,HERE,EPISODE,OP,END,read,save,sha
from wom19_art import orig,cameras,inset,PAGE,panel,badge,opening_tags
from wom19_graphics import board,credits
from wom15_boards import PAPER
FF=['ffmpeg','-y','-nostdin','-v','error','-filter_threads','2','-filter_complex_threads','2','-threads','1']
def enc():return ['-c:v','libx264','-preset','veryfast','-crf','16','-threads:v','2','-x264-params','rc-lookahead=5:sync-lookahead=0','-profile:v','high','-pix_fmt','yuv420p','-g','60','-bf','2','-video_track_timescale','15360']
def run(args,**kw):return subprocess.run(list(map(str,args)),check=True,**kw)
def jpg(im,path):im.save(path,quality=96,subsampling=0)
def stages(sh,ev,s,folder):
    a=sh['start'];b=sh['end'];k=sh['key'];events={key:n for key,n in ev.items() if a<=n<b}
    if k=='D_card_langying':events.update(source=a,sum=a,answer2=a-8)
    if k=='J07-B':events={'answer2':a}
    records=[];frames={a}
    if k.startswith('D_'):
        for n in events.values():frames.update(range(n,min(b,n+9)))
        times=sorted(set(events.values())); prior=None;cache={}
        def state(u):
            keys=tuple(sorted(key for key,n in events.items() if n<=u))
            if keys not in cache:
                cache.clear();cache[keys]=board(k,s,set(keys))
            return cache[keys]
    elif k in PAGE:
        # Two seconds on the full page. The move lasts 1.6 seconds at 30 fps.
        frames.update(range(a+60,a+109))
        if k=='J03-A':frames.add(ev['marks'])
        fixed=panel(k,s);cams=cameras(k,s)
        if k=='J07-B':frames.update(range(a,a+9))
    for f in sorted(frames):
        if not a<=f<b:continue
        if k.startswith('D_'):
            t=max((t for t in times if t<=f),default=a-20)
            p=state(t);metrics=p.metrics
            if 0<=f-t<8:
                cur=p.im;old=state(t-1).im
                im=Image.blend(old,cur,min(1,(f-t)/7.5))
            else:im=p.im
        elif k=='credits':
            p=credits(s);im=p.im;metrics=p.metrics
        else:
            u=max(0,min(1,(f-a-60)/48));im=fixed.im.copy();metrics=fixed.metrics
            im.paste(inset(k,s,u,cams,k=='J03-A' and f>=ev['marks']),(690*s,0))
            if k=='J07-B':
                tag=badge(s,k);x=40*s;y=38*s
                im.paste(Image.blend(im.crop((x,y,x+tag.width,y+tag.height)),tag,min(1,(f-a)/7.5)),(x,y))
        path=folder/f'{f:06d}.jpg';jpg(im,path);records.append(dict(frame=f,file=str(path),text=metrics))
    return records
def stage_args(st,b,folder):
    if len(st)==1:return ['-framerate','30','-i',st[0]['file'],'-vf',f"loop=loop={b-st[0]['frame']-1}:size=1:start=0,setpts=N/(30*TB),format=yuv420p"]
    lines=['ffconcat version 1.0']
    for item,end in zip(st,[r['frame'] for r in st[1:]]+[b]):
        lines.extend(["file '"+item['file']+"'","option framerate 30",f"duration {(end-item['frame'])/30:.9f}"])
    lines.extend(["file '"+st[-1]['file']+"'","option framerate 30"])
    fn=folder/'stages.ffconcat';fn.write_text('\n'.join(lines)+'\n')
    return ['-safe','0','-f','concat','-i',fn,'-vf','fps=30,format=yuv420p']
def moving(sh,s,ev,folder):
    k=sh['key'];n=sh['frames'];op=k=='J01-D'
    w=(1920 if op else 1230)*s;h=1080*s;cams=cameras(k,s)
    args=[]
    def still(name,im):
        path=folder/(name+'.png')
        im.save(path,compress_level=1)
        args.extend(['-threads','1','-framerate','30','-i',path])
    if op and s==2:
        im=orig(k);scale=w/im.width
        im=im.resize((w,round(im.height*scale)),Image.Resampling.LANCZOS)
        y0=round(cams[0][1]*scale);y1=round(cams[1][1]*scale)
        # An integer source step per frame keeps the vertical pan even.
        travel=min(n-1,im.height-h)
        y0=max(0,min(im.height-h-travel,round((y0+y1-travel)/2)))
        cams=[[0,y0/scale,w/scale,h/scale],[0,(y0+travel)/scale,w/scale,h/scale]]
        still('source',im)
        camera=f"format=yuv444p,crop={w}:{h}:0:'{y0}+round(n*{travel}/{n-1})':exact=1"
    else:
        left=min(x[0] for x in cams);top=min(x[1] for x in cams)
        width=max(x[0]+x[2] for x in cams)-left;height=max(x[1]+x[3] for x in cams)-top
        scale=max(w/x[2] for x in cams)
        W=math.ceil(width*scale/2)*2;H=math.ceil(height*scale/2)*2
        photo=orig(k).transform((W,H),Image.Transform.AFFINE,(width/W,0,left,0,height/H,top),Image.Resampling.BICUBIC,fillcolor=PAPER)
        still('source',photo)
        pts=[]
        for i,(right,bot) in enumerate([(0,0),(1,0),(0,1),(1,1)]):
            for axis,dim,c0,span,offset,outer in [('x',0,right,2,left,W/width),('y',1,bot,3,top,H/height)]:
                vals=[(c[dim]+c0*c[span]-offset)*outer for c in cams]
                pts.append(f"{axis}{i}='{vals[0]:.8f}+({vals[1]-vals[0]:.8f})*on/{n-1}'")
        camera='perspective='+':'.join(pts)+f':sense=source:eval=frame:interpolation=cubic,scale={w}:{h}:flags=lanczos,setsar=1'
    graph=f'[0:v]loop=loop={n-1}:size=1:start=0,setpts=N/(30*TB),{camera}[art];'
    metrics=[]
    if op:
        tag,title=opening_tags(s);still('tag',tag);still('title',title)
        graph+=f"[art][1:v]overlay=0:0[caption];[caption][2:v]overlay=(W-w)/2:(H-h)/2:enable='lt(n,{ev['title_off']})',format=yuv420p"
    else:
        p=panel(k,s);metrics=p.metrics
        still('margin',p.im.crop((0,0,690*s,h)))
        # The camera stream supplies the time base. The left margin is a single image.
        graph+=f'[art]pad={1920*s}:{h}:{690*s}:0[full];[full][1:v]overlay=0:0'
        if k=='J05-A':
            still('answer',badge(s,k))
            graph+=f'[margin];[2:v]loop=loop=8:size=1:start=0,setpts=N/(30*TB),format=rgba,fade=t=in:st=0:d=0.25:alpha=1[tag];[margin][tag]overlay={40*s}:{38*s}'
        graph+=',format=yuv420p'
    return [*args,'-filter_complex',graph],cams,metrics
def render(lang,s):
    base=ROOT/lang;folder=base/('_work/render'+str(s));folder.mkdir(parents=True,exist_ok=True)
    shots=read(base/'records/shot_plan.json');events=read(base/'records/phrase_events.json');ev={v['key']:v['frame'] for v in events}
    version=''.join(sha(HERE/name) for name in ['wom19_graphics.py','wom19_art.py','wom19_render.py'])
    for sh in shots:
        k=sh['key'];n=sh['frames'];dst=folder/(k+'.mp4')
        if k in ('opening','endcard'):
            sh['file']=str(OP if k=='opening' else END);continue
        info=dst.with_suffix('.json');sig=[version,sh.copy(),events,s]
        if info.exists() and dst.exists() and read(info)['signature']==sig:
            sh.update(read(info)['render']);continue
        sub=folder/k;sub.mkdir(exist_ok=True)
        detail={'file':str(dst)}
        if k in ('J01-D','J05-A','J08-B','J11-B'):
            args,cams,metrics=moving(sh,s,ev,sub);detail.update(cameras=cams,text=metrics)
        else:
            st=stages(sh,ev,s,sub);args=stage_args(st,sh['end'],sub);detail.update(stages=st)
            if k in PAGE:detail['cameras']=cameras(k,s)
        tmp=dst.with_suffix('.part.mp4');run([*FF,*args,'-an','-frames:v',n,*enc(),tmp])
        stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','json',tmp]))['streams'][0]
        count=int(stream['nb_frames'])
        assert count==n,(k,count,n)
        tmp.replace(dst);save(info,dict(signature=sig,render=detail));sh.update(detail)
        print(lang,s,k,n,flush=True)
    save(base/f'records/render_shots_{s}.json',shots)
    audio=base/f'deliverables/EP019_audio_{lang}.m4a'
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
