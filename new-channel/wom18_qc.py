"""Decode and measure EP018 deliverables, source excerpts, board clearance and artwork motion."""
import re,sys,subprocess,math
import numpy as np
from PIL import Image, ImageDraw, ImageFont,ImageColor
import imageio_ffmpeg
from wom14_produce import probe,measure
from wom18_render import ROOT,read,save,sha,FF,run,Path,EPISODE
from wom18_art import ASSETS,FOCUS,PAGES
from wom15_boards import PAPER,INK,SOFT,VERMILION,RULE
from wom14_subcheck import STYLE
def subs(lang):
 from wom01_subtitles import to_srt
 dst=ROOT/lang
 cues=read(dst/f'records/subtitle_cues_{lang}.json')['cues']
 sr=dst/'_work/sub_bounds.srt'
 sr.write_text(to_srt([dict(text=c['text'],start=i,end=i+.99) for i,c in enumerate(cues)]))
 vf=f"subtitles='{sr}':original_size=1920x1080:force_style='{STYLE}'"
 cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-filter_threads','2','-threads','1','-f','lavfi','-i',f'color=c=0x00fa50:s=1920x1080:r=1:d={len(cues)}','-vf',vf,'-threads:v','1','-pix_fmt','rgb24','-f','rawvideo','-']
 rows=[]
 with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
  for i,c in enumerate(cues):
   a=np.frombuffer(proc.stdout.read(1920*1080*3),np.uint8).reshape(1080,1920,3)
   mask=np.abs(a.astype(np.int16)-a[0,0].astype(np.int16)).max(axis=2)>16
   yy,xx=np.where(mask);assert len(yy)
   rows.append(dict(cue=i+1,start=c['start'],end=c['end'],bbox=[int(xx.min()),int(yy.min()),int(xx.max()+1),int(yy.max()+1)]))
  assert proc.wait()==0
 top=min(r['bbox'][1] for r in rows);assert top>905
 save(dst/'records/subtitle_layout_validation.json',dict(minimum_top=top,rows=rows,style=STYLE))
 src=dst/f'deliverables/EP018_HornedHelmets_{lang}_v01_1080p30.mp4'
 out=src.with_name(src.name.replace('_1080p30','_subtitled_review_1080p30'))
 vf=f"subtitles='{src.with_suffix('.srt')}':original_size=1920x1080:force_style='{STYLE}'"
 run([imageio_ffmpeg.get_ffmpeg_exe(),'-y','-nostdin','-v','error','-threads','2','-i',src,'-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','veryfast','-threads','2','-crf','18','-pix_fmt','yuv420p','-fps_mode','passthrough','-c:a','copy','-video_track_timescale','15360','-movie_timescale','48000','-movflags','+faststart',out])
 validate(out,1920,read(dst/'records/shot_plan.json')[-1]['end'])
 r=subprocess.run([*FF,'-v','warning','-xerror','-i',out,'-f','null','-'],capture_output=True,text=True,check=True)
 assert not r.stderr.strip(),r.stderr[-1000:]
 review=dst/'review';review.mkdir(exist_ok=True)
 shots=read(dst/'records/shot_plan.json');timeline=read(dst/'records/master_timeline.json')
 for key in ('D_tl_all','D_card_three','H11-A','credits'):
  cut=next(sh for sh in shots if sh['key']==key)
  cue=next(c for seg in timeline['segments'] for c in seg['cues'] if c['start']>=cut['start']/30 and c['end']<cut['end']/30)
  run([*FF,'-ss',(cue['start']+cue['end'])/2,'-i',out,'-frames:v','1','-vf','scale=1280:720','-threads:v','1','-q:v','2',review/f'subtitle_{lang}_{key}.jpg'])
 save(dst/'records/subtitled_review.json',dict(file=out.name,sha256=sha(out),continuous_decode_warnings=0))
def validate(src,w,n):
 v=next(x for x in probe(src)['streams'] if x['codec_type']=='video')
 assert (v['profile'],v['pix_fmt'],v['width'],v['height'],v['avg_frame_rate'],int(v['nb_frames']))==('High','yuv420p',w,w*9//16,'30/1',n),v
 assert abs(float(probe(src)['format']['duration'])-n/30)<.002
 return v
def luminance(col):
 c=np.array(ImageColor.getrgb(col))/255
 return float(np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722]))
def balanced(frames):
 if len(frames)==1:return f'eq(n\\,{frames[0]})'
 mid=len(frames)//2;return '('+balanced(frames[:mid])+'+'+balanced(frames[mid:])+')'
def decoded_frame(src,f,s):
 cmd=[*FF,'-ss',math.floor(f*1e6/30)/1e6,'-i',src,'-an','-frames:v',1,'-threads:v',1,'-pix_fmt','rgb24','-f','rawvideo','pipe:1']
 buf=subprocess.check_output(list(map(str,cmd)))
 return np.frombuffer(buf,np.uint8).reshape(1080*s,1920*s,3)
def motion_rows(src,s,shots):
 rows=[]
 for sh in shots:
    k=sh['key']
    if not sh.get('motion') and k not in FOCUS:continue
    if k in FOCUS:a=sh['start']+60;n=25
    else:a=sh['start'];n=sh['frames']
    # Stay inside the source image throughout the move, off type, title and subtitle bands.
    x,y,w,h=(855,220,390,110) if k=='H12-A' else (1170,210,250,400)
    cmd=[*FF,'-ss',math.floor(a*1e6/30)/1e6,'-i',src,'-an','-frames:v',n,'-vf',f'crop={w*s}:{h*s}:{x*s}:{y*s},format=gray','-threads:v','1','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    dif=[];prev=None
    with subprocess.Popen(list(map(str,cmd)),stdout=subprocess.PIPE) as proc:
        for _ in range(n):
            raw=proc.stdout.read(h*w*s*s);assert len(raw)==h*w*s*s
            cur=np.frombuffer(raw,np.uint8).astype(np.int16)
            if prev is not None:dif.append(float(np.abs(cur-prev).mean()))
            prev=cur
        assert proc.wait()==0
    med=float(np.median(dif));p95=float(np.percentile(dif,95))
    rows.append(dict(key=k,first=a,frames=n,median=med,p95=p95,ratio=p95/med if med else None))
 return rows
def check(lang,s):
 import json
 dst=ROOT/lang;sf='_4k' if s==2 else '';shots=read(dst/f'records/render_shots{sf}.json')
 src=dst/f'deliverables/{EPISODE}_{lang}_v01_{1080*s}p30.mp4';n=shots[-1]['end'];review=dst/'review';review.mkdir(exist_ok=True)
 v=validate(src,1920*s,n);assert shots[-1]['frames']==300
 top=read(dst/'records/subtitle_layout_validation.json')['minimum_top']*s
 triples=[];wanted={0,30,60,90};focus=[];layouts=[];scales={};comparisons=[]
 for sh in shots:
    a,b,k=sh['start'],sh['end'],sh['key'];tri=[a,(a+b-1)//2,b-1];triples.append(tri);wanted.update(tri)
    if k=='H12-A':scales[k]=sh['geometry']['scale']
    stages=sh.get('stages',[])
    with_motion=sh.get('motion')=='panel_pullback'
    if k in FOCUS:
        stage=stages[-1];box=stage['geometry']['output_box'];assert box
        focus.append((k,b-1,box))
    for st in stages:
        geo=st['geometry']
        if geo:scales[k]=max(scales.get(k,0),geo['scale']*(1.09 if with_motion else 1))
    if not stages:continue
    stage=stages[-1]
    if k.startswith('D_') or k=='credits':
        comparisons.append((k,b-1,stage['file']))
    for row in stage['text']:
        box=row['ink_box'];pad=row.get('padding')
        ratio=(luminance(PAPER)+.05)/(luminance(row['color'])+.05)
        layouts.append(dict(key=k,text=row['text'],ink_height=box[3]-box[1],font_px=row['font_px'],padding=pad,
                            gap=top-box[3],contrast=ratio))
        assert box[3]<top and ratio>=4.5,(k,row,top,ratio)
 assert set(scales)==set(ASSETS)
 for k,value in scales.items():assert value<=(1.024001 if k=='H12-A' and s==2 else 1.000001),(k,value)
 frames=sorted(wanted);folder=dst/('_work/check_frames'+sf);folder.mkdir(exist_ok=True)
 cmd=[*FF,'-v','level+info','-xerror','-i',src,'-an','-vf','showinfo=checksum=0,select='+balanced(frames)+',scale=1280:720','-fps_mode','passthrough','-threads:v','1','-q:v','2',folder/'%03d.jpg']
 log=subprocess.run(list(map(str,cmd)),capture_output=True,text=True,check=True).stderr
 assert not re.search(r'\[(warning|error|fatal)\]',log)
 rows=re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+).*?fmt:(\w+).*?\bs:(\d+x\d+)',log)
 assert len(rows)==n and all((int(i),int(pts),pix,size)==(j,j*512,'yuv420p',f'{1920*s}x{1080*s}') for j,(i,pts,pix,size) in enumerate(rows))
 def img(f):return Image.open(folder/f'{frames.index(f)+1:03}.jpg')
 for j,f in enumerate((0,30,60,90)):img(f).save(review/f'opening_{lang}{sf}_{j}.jpg',quality=93)
 font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',18)
 for ix in range(0,len(shots),5):
    group=shots[ix:ix+5];sheet=Image.new('RGB',(1280,274*len(group)),'#211f1a');d=ImageDraw.Draw(sheet)
    for j,sh in enumerate(group):
        for col,f in enumerate(triples[ix+j]):
            tile=img(f).resize((426,240),Image.Resampling.LANCZOS);sheet.paste(tile,(426*col,274*j+30))
            d.text((426*col+5,274*j+3),f"{sh['segment']}  {sh['key']}  f{f}",font=font,fill='white')
    sheet.save(review/f'continuous_{lang}{sf}_{ix//5+1:02}.jpg',quality=91)
 for k,f,rect in focus:
    a=decoded_frame(src,f,s);x,y,r,b=rect;crop=Image.fromarray(a[max(y-8,0):b+8,max(0,x-8):r+8]);crop.thumbnail((1360,920));crop.save(review/f'focus_{k}_{lang}{sf}.jpg',quality=95)
 errors=[]
 for k,f,path in comparisons:
    with Image.open(path) as plate:ref=np.asarray(plate.resize((1280,720),Image.Resampling.LANCZOS),dtype=np.int16)
    err=float(np.abs(ref-np.asarray(img(f),dtype=np.int16)).mean());assert err<6,(k,err)
    errors.append(dict(key=k,frame=f,mean_abs_difference=err))
 decoded=[];line_checks=[];timeline_bottom=0
 for sh in [x for x in shots if x['key'].startswith('D_')]:
    st=sh['stages'][-1];actual=decoded_frame(src,sh['end']-1,s)
    bg=np.median(actual[907*s:920*s,65*s:140*s],axis=(0,1)).astype(int)
    def lum(x):return luminance('#%02x%02x%02x'%tuple(x))
    rule=np.median(actual[850*s:852*s,90*s:215*s],axis=(0,1)).astype(int)
    line_ratio=(lum(bg)+.05)/(lum(rule)+.05)
    assert line_ratio>=4.5,(sh['key'],line_ratio)
    line_checks.append(dict(key=sh['key'],contrast=round(line_ratio,3)))
    timeline_bottom=max(timeline_bottom,852*s,max(t['ink_box'][3] for t in st['text']))
    with Image.open(st['file']) as ref:
        for row in st['text']:
            l,t,r,b=row['ink_box'];tile=np.asarray(ref.crop((l,t,r,b)),dtype=np.int16)
            mask=np.max(abs(tile-ImageColor.getrgb(row['color'])),axis=2)<12
            if not mask.any():continue
            fg=np.median(actual[t:b,l:r][mask],axis=0).astype(int)
            ratio=(lum(bg)+.05)/(lum(fg)+.05)
            assert ratio>=4.5,(sh['key'],row['text'],ratio)
            decoded.append(dict(key=sh['key'],text=row['text'],contrast=round(ratio,3)))
 motion=motion_rows(src,s,shots)
 aud=subprocess.run([*FF,'-v','info','-hide_banner','-i',str(src),'-vn','-af','loudnorm=I=-16:TP=-3:LRA=7:print_format=json','-f','null','-'],capture_output=True,text=True,check=True)
 q=json.loads(re.findall(r'\{\s*"input_i".*?\}',aud.stderr,re.S)[-1]);assert abs(float(q['input_i'])+16)<.5 and float(q['input_tp'])<=-1
 sil=subprocess.run([*FF,'-v','info','-hide_banner','-i',str(src),'-vn','-af','silencedetect=noise=-60dB:d=1','-f','null','-'],capture_output=True,text=True,check=True).stderr
 assert 'silence_start' not in sil
 save(dst/f'records/technical_qc{sf}.json',dict(file=src.name,sha256=sha(src),decoded_frames=n,profile=v['profile'],pixel_format=v['pix_fmt'],fps=v['avg_frame_rate'],decode_warnings=0,endcard_seconds=10,loudness=q,silences_over_one_second=0,motion=motion,layout=layouts,scales=scales,decoded_contrast=decoded,decoded_plates=errors,line_checks=line_checks,timeline_subtitle_clearance=top-timeline_bottom))
 print('QC',lang,s,[(m['key'],round(m['ratio'],3) if m['ratio'] else None) for m in motion],flush=True)
if __name__=='__main__':
 if sys.argv[1]=='subtitles':subs(sys.argv[2])
 else:check(sys.argv[2],int(sys.argv[3]))
