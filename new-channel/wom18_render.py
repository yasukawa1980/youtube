"""Finite 30-fps shot checkpoints, then individual decoders feeding one master encoder."""
from pathlib import Path
import subprocess,sys,hashlib
from PIL import Image
from wom17_render import FF,encoder,run
from wom18_voice import ROOT,HERE,EPISODE,OP,END,read,save,sha
from wom18_art import FOCUS,PAGES,panel,opening_layer,credits,original
from wom18_graphics import CHRONO,TOP,board

def zoom_filter(z):
    x=f'((W-W/({z}))/2)';y=f'((H-H/({z}))/2)'
    return f"perspective=x0='{x}':y0='{y}':x1='{x}+W/({z})':y1='{y}':x2='{x}':y2='{y}+H/({z})':x3='{x}+W/({z})':y3='{y}+H/({z})':sense=source:eval=frame:interpolation=cubic"
def opening(s,sh,ev,folder):
    n=sh['frames'];im=original('H12-A');w,h=1920*s,1080*s
    opening_layer(s,folder)
    if s==2:
        full=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
        travel=min(n-1,full.height-h)
        top=(full.height-h-travel)//2
        vf=f"format=yuv444p,crop={w}:{h}:0:'{top}+round(n*{travel}/{n-1})':exact=1"
        geometry=dict(scale=w/im.width,motion='vertical',travel_px=travel,initial_y=top)
    else:
        full=im.resize((w,round(im.height*w/im.width)),Image.Resampling.LANCZOS)
        y=(full.height-h)//2;full=full.crop((0,y,w,y+h))
        vf=zoom_filter(f'1.10-.10*on/{n-1}')
        geometry=dict(scale=w/im.width*1.1,end_scale=w/im.width,motion='pullback')
    full.save(folder/'coast.jpg',quality=98,subsampling=0)
    args=[]
    for file in ['coast.jpg','tag.png','title.png']:args.extend(['-threads','1','-framerate','30','-i',folder/file])
    vf=f"[0:v]loop=loop={n-1}:size=1:start=0,setpts=N/(30*TB),{vf}[cam];[cam][1:v]overlay=0:0[tag];[tag][2:v]overlay=(W-w)/2:(H-h)/2:enable='lt(n,{ev['title_off']})',format=yuv420p"
    return args,['-filter_complex',vf],geometry
def design(k,s,sh,ev,folder):
    a,b=sh['start'],sh['end'];frames={a};stages=[]
    if k.startswith('D_'):
        for event in set(CHRONO+TOP.get(k,[])+(['added'] if k=='D_tl_all' else [])):
            t=ev[event]
            if a<=t<b:frames.update(range(t,min(b,t+9)))
    elif k in FOCUS:
        frames.update(range(a+60,min(b,a+85)))
        mark={'H11-A':'whitecross','H10-A':'gauls','H08-H':'poem'}.get(k)
        mark_at=ev[mark] if mark else a+84
        frames.add(max(a+84,mark_at))
    for f in sorted(frames):
        if f>=b:continue
        geo=None
        if k.startswith('D_'):p=board(k,s,f,ev)
        elif k=='credits':p=credits(s)
        else:
            u=min(1,max(0,(f-a-59)/25));marked=k in FOCUS and f>=max(a+84,mark_at)
            p,geo=panel(k,s,u,marked)
        file=folder/f'{f:06}.jpg';p.im.save(file,quality=96,subsampling=0)
        stages.append(dict(frame=f,file=str(file),geometry=geo,text=p.metrics))
    return stages
def render(lang,s,only=None):
    base=ROOT/lang;suffix='_4k' if s==2 else ''
    folder=base/('_work/render'+suffix);folder.mkdir(parents=True,exist_ok=True)
    plan=read(base/'records/shot_plan.json');events=read(base/'records/phrase_events.json')
    ev={e['key']:e['frame'] for e in events}
    version=hashlib.sha256(''.join(sha(HERE/p) for p in ('wom18_render.py','wom18_graphics.py','wom18_art.py','wom18_制作依頼_20261204.md')).encode()).hexdigest()
    prior={}
    if only:
        recorded=read(base/f'records/render_shots{suffix}.json')
        hashes=read(folder/'assembly.json')['shots']
        prior={sh['key']:(sh,digest) for sh,digest in zip(recorded,hashes,strict=True)}
        assert set(only)<=set(prior)
    for sh in plan:
        k=sh['key'];n=sh['frames']
        if only and k not in only:
            old,digest=prior[k]
            assert all(sh[field]==old[field] for field in ('start','end','frames','segment'))
            assert sha(Path(old['file']))==digest
            sh.update(old);continue
        if k in ('opening','endcard'):
            sh['file']=str(OP if k=='opening' else END);continue
        clip=folder/(k+'.mp4');stamp=folder/(k+'.json')
        ident=dict(version=version,shot=sh.copy(),events=events)
        if stamp.exists() and clip.exists() and read(stamp)['identity']==ident:
            sh.update(read(stamp)['render']);continue
        plates=folder/k;plates.mkdir(exist_ok=True)
        rec={'file':str(clip),'stages':[],'motion':None}
        if k=='H12-A':
            args,filters,geo=opening(s,sh,ev,plates);rec.update(geometry=geo,motion=geo['motion'])
        else:
            stages=design(k,s,sh,ev,plates);rec['stages']=stages
            if len(stages)==1:
                args=['-framerate','30','-i',stages[0]['file']]
                vf=f'loop=loop={n-1}:size=1:start=0,setpts=N/(30*TB),format=yuv420p'
            else:
                lines=['ffconcat version 1.0']
                for stage,end in zip(stages,[v['frame'] for v in stages[1:]]+[sh['end']]):
                    lines.extend(["file '"+stage['file']+"'","option framerate 30",f"duration {(end-stage['frame'])/30:.9f}"])
                lines+=["file '"+stages[-1]['file']+"'","option framerate 30"]
                lst=plates/'stages.ffconcat';lst.write_text('\n'.join(lines)+'\n')
                args=['-safe','0','-f','concat','-i',lst];vf='fps=30,format=yuv420p'
            if k in ('H08-D','H12-B','H13-C'):
                z=f'1.09-.09*on/{n-1}';pan=zoom_filter(z)
                vf+=f',split[base][raw];[raw]crop={1230*s}:{1080*s}:{690*s}:0,{pan}[im];[base][im]overlay={690*s}:0'
                rec['motion']='panel_pullback'
            filters=['-vf',vf]
        temp=clip.with_suffix('.part.mp4')
        run([*FF,*args,*filters,'-an','-frames:v',n,*encoder(s),temp])
        frames=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=nb_frames','-of','csv=p=0',temp]))
        assert frames==n,(k,frames,n)
        temp.replace(clip);save(stamp,{'identity':ident,'render':rec});sh.update(rec)
        print(lang,1080*s,k,n,flush=True)
    save(base/f'records/render_shots{suffix}.json',plan)
    assemble(lang,s,plan,folder)

def assemble(lang,s,plan,r):
 dst=ROOT/lang;suffix='_4k' if s==2 else ''
 r=dst/('_work/render'+suffix);size=f'{1920*s}x{1080*s}'
 out=dst/f'deliverables/{EPISODE}_{lang}_v01_{1080*s}p30.mp4';aud=dst/f'deliverables/EP018_audio_{lang}.m4a'
 state=r/'assembly.json';sig=dict(shots=[sha(Path(x['file'])) for x in plan],audio=sha(aud),color='bt709-limited')
 if out.exists() and state.exists() and read(state)==sig:return
 tmp=out.with_suffix('.part.mp4')
 enc=subprocess.Popen([str(a) for a in [*FF,'-f','rawvideo','-pix_fmt','yuv420p','-s',size,'-framerate','30','-i','pipe:0','-i',aud,'-map','0:v','-map','1:a','-c:a','copy',*encoder(s),'-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-metadata:s:a:0','language='+('eng' if lang=='en' else 'jpn'),'-movie_timescale','48000','-movflags','+faststart',tmp]],stdin=subprocess.PIPE)
 try:
  for sh in plan:
   # JPEG checkpoints can carry full-range BT.601. Raw frames do not retain those tags.
   scale=['-vf',f'scale={1920*s}:{1080*s}:flags=lanczos:in_range=auto:out_range=tv:out_color_matrix=bt709,format=yuv420p']
   run([*FF,'-i',sh['file'],'-map','0:v','-an',*scale,'-frames:v',sh['frames'],'-threads:v','1','-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','pipe:1'],stdout=enc.stdin)
  enc.stdin.close();assert enc.wait()==0
 except BaseException:enc.kill();enc.wait();raise
 tmp.replace(out);save(state,sig)

if __name__=='__main__':
 if sys.argv[1]=='en':
    for cid in ('P09-03','P10-06'):
        phones=read(ROOT/f'audio/en/sentences/{cid}.json')['phonemes']
        assert ' ˈɛs ' not in phones, 'Correct detached possessive s before encoding'
 render(sys.argv[1],int(sys.argv[2]),sys.argv[3:] or None)
