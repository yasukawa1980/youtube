"""Decode the final masters, measure camera motion, caption clearance and contrast."""
import json,math,re,subprocess,sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont,ImageColor
import imageio_ffmpeg
from wom18_qc import validate, balanced, luminance, decoded_frame
from wom14_subcheck import STYLE
from wom21_art import CROPS, MARKS, MARK, viewport
from wom21_graphics import plate,PAPER
from wom21_voice import ROOT,EPISODE,read,save,sha
from wom21_render import FF,run,enc
from wom01_subtitles import to_srt

def streams(path):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',path]))
    assert sorted(v['codec_type'] for v in data['streams'])==['audio','video']
    video=next(v for v in data['streams'] if v['codec_type']=='video')
    assert video['codec_name']=='h264' and video['r_frame_rate']==video['avg_frame_rate']=='30/1'
    return [(v['codec_type'],v['codec_name']) for v in data['streams']]

def subtitles(lang):
    dst=ROOT/lang;cues=read(dst/f'records/subtitle_cues_{lang}.json')['cues']
    check=dst/'_work/sub_bounds.srt';check.write_text(to_srt([dict(text=c['text'],start=i,end=i+.99) for i,c in enumerate(cues)]))
    def vf(p):return f"subtitles='{p}':original_size=1920x1080:force_style='{STYLE}'"
    lib=imageio_ffmpeg.get_ffmpeg_exe()
    cmd=[lib,'-nostdin','-v','error','-threads','1','-filter_threads','2','-f','lavfi','-i',f'color=c=0x00fa50:s=1920x1080:r=1:d={len(cues)}','-vf',vf(check),'-threads:v','1','-pix_fmt','rgb24','-f','rawvideo','-']
    bounds=[]
    with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
        for c in cues:
            frame=np.frombuffer(proc.stdout.read(1920*1080*3),np.uint8).reshape(1080,1920,3)
            mask=np.abs(frame.astype(np.int16)-frame[0,0].astype(np.int16)).max(axis=2)>16
            y,x=np.where(mask);bounds.append([int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)])
        assert proc.wait()==0
    top=min(b[1] for b in bounds);assert top>905
    save(dst/'records/subtitle_layout_validation.json',dict(minimum_top=top,bounds=bounds,style=STYLE))
    src=dst/f'deliverables/{EPISODE}_{lang}_v01_1080p30.mp4'
    out=src.with_name(src.name.replace('1080p30','subtitled_review_1080p30'));tmp=out.with_suffix('.part.mp4')
    run([lib,*FF[1:],'-i',src,'-vf',vf(src.with_suffix('.srt')),'-c:v','libx264','-profile:v','high','-preset','veryfast','-crf','18','-threads:v','2','-pix_fmt','yuv420p','-fps_mode','passthrough','-c:a','copy','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',tmp])
    streams(tmp)
    validate(tmp,1920,read(dst/'records/shot_plan.json')[-1]['end'])
    res=run([*FF,'-v','warning','-xerror','-i',tmp,'-threads','1','-f','null','-'],capture_output=True,text=True);assert not res.stderr.strip(),res.stderr
    tmp.replace(out);save(dst/'records/subtitled_review.json',dict(file=out.name,sha256=sha(out),decode_warnings=0))
    for key in ('godeys','selestat','T07-A','credits'):
        sh=next(sh for sh in read(dst/'records/shot_plan.json') if sh['key']==key)
        c=next(c for c in reversed(cues) if c['end']<sh['end']/30 and c['start']>=sh['start']/30)
        run([*FF,'-ss',(c['start']+c['end'])/2,'-i',out,'-frames:v',1,'-vf','scale=1280:720','-threads:v',1,'-q:v',2,dst/f'review/subtitle_{key}.jpg'])
def motion(src,s,sh,leg=None):
    k=sh['key']; nodes=sh['camera_nodes']
    x,y,w,h=(1220,300,460,470) if k=='T03-B' else (745,290,430,320)
    if k=='T01-A':x,y,w,h=730,632,470,170
    if k=='T08-A':x,y,w,h=805,470,310,160
    if k=='T07-A':x,y,w,h=790,415,300,130
    start=nodes[leg-1][0];n=nodes[leg][0]-start+1
    cmd=[*FF,'-ss',math.floor(start*1e6/30)/1e6,'-i',src,'-an','-frames:v',n,'-vf',f'crop={w*s}:{h*s}:{x*s}:{y*s},format=gray','-threads:v',1,'-fps_mode','passthrough','-f','rawvideo','pipe:1']
    vals=[];last=None
    with subprocess.Popen(list(map(str,cmd)),stdout=subprocess.PIPE) as proc:
        for _ in range(n):
            a=np.frombuffer(proc.stdout.read(w*h*s*s),np.uint8).astype(np.int16)
            assert a.size==w*h*s*s
            if last is not None:vals.append(float(np.abs(a-last).mean()))
            last=a
        assert proc.wait()==0
    med=float(np.median(vals));p95=float(np.percentile(vals,95));return dict(key=k if leg is None else f"{k} / f{start}",start=start,frames=n,roi=[x*s,y*s,w*s,h*s],median=med,p95=p95,ratio=p95/med if med else None)
def collect(lang,s):
    dst=ROOT/lang;shots=read(dst/f'records/render_shots_{s}.json');n=shots[-1]['end']
    src=dst/f'deliverables/{EPISODE}_{lang}_v01_{1080*s}p30.mp4';v=validate(src,1920*s,n)
    media_streams=streams(src)
    assert shots[-1]['key']=='endcard' and shots[-1]['frames']==300
    top=read(dst/'records/subtitle_layout_validation.json')['minimum_top']*s
    review=dst/'review';folder=dst/f'_work/check_{s}';folder.mkdir(exist_ok=True)
    wanted={0,30,60,90};rows=[]
    for sh in shots:
        tri=[sh['start'],(sh['start']+sh['end']-1)//2,sh['end']-1];wanted.update(tri);rows.append(tri)
    frames=sorted(wanted)
    r=run([*FF,'-v','level+info','-xerror','-i',src,'-an','-vf','showinfo=checksum=0,select='+balanced(frames)+',scale=1280:720','-fps_mode','passthrough','-threads:v',1,'-q:v',2,folder/'%03d.jpg'],capture_output=True,text=True)
    assert not re.search(r'\[(warning|error|fatal)\]',r.stderr)
    logs=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+).*?fmt:(\w+).*?\bs:(\d+x\d+)',r.stderr)
    assert len(logs)==n and all((int(i),int(pts),fmt,sz)==(j,j*512,'yuv420p',f'{1920*s}x{1080*s}') for j,(i,pts,fmt,sz) in enumerate(logs))
    def image(f):return Image.open(folder/f'{frames.index(f)+1:03}.jpg')
    font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',18)
    for j in range(0,len(shots),5):
        group=shots[j:j+5];sheet=Image.new('RGB',(1280,270*len(group)),'#29251e');d=ImageDraw.Draw(sheet)
        for i,sh in enumerate(group):
            for col,f in enumerate(rows[j+i]):
                sheet.paste(image(f).resize((426,240),Image.Resampling.LANCZOS),(426*col,270*i+28))
                d.text((426*col+5,270*i+3),f"{sh['segment']}  {sh['key']}  f{f}",font=font,fill='white')
        sheet.save(review/f'continuous_{s}_{j//5+1}.jpg',quality=92)
    for j,f in enumerate((0,30,60,90)):image(f).save(review/f'opening_{s}_{j}.jpg',quality=94)
    mov=[];layout=[];geo=[];bands=[]
    def lum(rgb):return luminance('#%02x%02x%02x'%tuple(rgb))
    for sh in shots:
        k=sh['key'];f=sh['end']-1
        if 'cameras' in sh:
            a,b=sh['cameras'];w=sh['viewport']
            factor=max(w/c[2] for _,c in sh['camera_nodes'])
            assert factor<=1+1e-8
            geo.append(dict(key=k,start=a,end=b,scale=factor,crop=sh['source_crop']))
            image(f).save(review/f'focus_{s}_{k}.jpg',quality=93)
            if k=='T07-A':
                from wom21_render import at
                offsets={row['key']:row['frame'] for row in read(dst/'records/phrase_events.json')}
                for name,(L,T,R,B) in MARKS.items():
                    frame=min(sh['end']-1,offsets[name]+2)
                    rgb=decoded_frame(src,frame,s)
                    cx,cy,cw,ch=at(sh['camera_nodes'],frame)
                    x,y,_,_=viewport(k);factor=w/cw
                    left=max(0,int(x*s+(L-cx)*factor-20*s));right=min(1920*s,int(x*s+(R-cx)*factor+20*s))
                    up=max(0,int(y*s+(T-cy)*factor-15*s));bottom=min(1080*s,int(y*s+(B-cy)*factor+15*s))
                    Image.fromarray(rgb[up:bottom,left:right]).save(review/f'T07-A_{name}_{s}.jpg',quality=97)
            nodes=sh['camera_nodes']
            for leg in range(1,len(nodes)):
                if nodes[leg-1][1]!=nodes[leg][1] and nodes[leg][0]>nodes[leg-1][0]:
                    mov.append(motion(src,s,sh,leg))
        if k not in ('opening','endcard'):
            active={e['key'] for e in read(dst/'records/phrase_events.json') if e['frame']<=f}
            reference=plate(k,s,active)
            actual=decoded_frame(src,f,s)
            bg=np.median(actual[911*s:915*s,30*s:125*s],axis=(0,1)).astype(int)
            for row in reference.metrics:
                l,t,r,b=row['ink_box']
                ref=np.asarray(reference.im.crop((l,t,r,b)),dtype=np.int16)
                color=row.get('outline',row['color'])
                mask=np.max(abs(ref-ImageColor.getrgb(color)),axis=2)<20
                if not mask.any():raise ValueError((k,row))
                fg=np.median(actual[t:b,l:r][mask],axis=0).astype(int)
                contrast=(lum(bg)+.05)/(lum(fg)+.05)
                layout.append(dict(key=k,text=row['text'],height=b-t,font_px=row['font_px'],padding=row.get('padding'),gap=top-b,contrast=round(contrast,3)))
                if k=='intro' or (b<=100*s and k in ('selestat','T04-B','T06-B','T07-A','T08-A','T09-A','london','godeys','T12-A')):
                    x0=(80 if k=='intro' else 206)*s
                    col=(1872*s-x0)/7
                    if r<=x0:left,right=0,x0
                    else:
                        index=int(((l+r)/2-x0)//col)
                        left=x0+index*col;right=left+col
                    bands.append(dict(key=k,text=row['text'],font_px=row['font_px'],ink_height=b-t,
                                      side_padding=round(min(l-left,right-r),1),contrast=round(contrast,3),
                                      subtitle_gap=top-b))
    assert min(row['contrast'] for row in layout)>=4.5
    assert all(row['side_padding']>=0 for row in bands)
    audio=run([*FF,'-v','info','-hide_banner','-xerror','-i',src,'-vn','-af','silencedetect=noise=-60dB:d=1,loudnorm=I=-16:TP=-3:LRA=7:print_format=json','-threads',1,'-f','null','-'],capture_output=True,text=True)
    assert 'silence_start' not in audio.stderr
    q=json.loads(re.findall(r'\{\s*"input_i".*?\}',audio.stderr,re.S)[-1]);assert abs(float(q['input_i'])+16)<.5 and float(q['input_tp'])<=-1
    assert min(t['gap'] for t in layout)>0
    result=dict(file=src.name,sha256=sha(src),frames=n,seconds=n/30,streams=media_streams,format=[v['codec_name'],v['profile'],v['pix_fmt'],v['avg_frame_rate']],decode_warnings=0,silences_over_one_second=0,endcard_start=(n-300)/30,levels=q,motion=mov,layout=layout,band=bands,geometry=geo,subtitle_top=top)
    save(dst/f'records/technical_qc_{s}.json',result)
    failed=[(m['key'],m['ratio']) for m in mov if m['ratio'] is None or m['ratio']>2.5];assert not failed,failed
if __name__=='__main__':
    if sys.argv[1]=='subs':subtitles(sys.argv[2])
    else:collect(sys.argv[2],int(sys.argv[3]))
