"""Validate complete decodes and extract frame-accurate review evidence."""
import json
import math
import re
import shutil
import subprocess
import sys

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from wom01_subtitles import to_srt
from wom14_subcheck import STYLE
from wom18_qc import balanced, luminance
from wom22_art import CROPS, MARKS, MARK, viewport
from wom22_graphics import CARDS, PAPER, TABLE, plate
from wom22_metadata import file_stem
from wom22_render import FF, at, enc, run
from wom22_voice import ROOT, read, save, sha

LIB = imageio_ffmpeg.get_ffmpeg_exe()
FONT = '/System/Library/Fonts/Supplemental/Arial.ttf'


def subtitle_filter(srt):
    return f"subtitles='{srt}':original_size=1920x1080:force_style='{STYLE}'"


def subtitles(lang):
    base = ROOT / lang
    cues = read(base / 'records' / f'subtitle_cues_{lang}.json')['cues']
    test = base / '_work/sub_bounds.srt'
    test.write_text(to_srt([dict(text=c['text'], start=i, end=i+.99) for i, c in enumerate(cues)]))
    cmd = [LIB, *FF[1:], '-f', 'lavfi', '-i', f'color=c=0x00fa50:s=1920x1080:r=1:d={len(cues)}',
           '-vf', subtitle_filter(test), '-threads:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    bounds = []
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        for c in cues:
            frame = np.frombuffer(proc.stdout.read(1920*1080*3), np.uint8).reshape(1080,1920,3)
            y, x = np.where(np.abs(frame.astype(np.int16)-frame[0,0].astype(np.int16)).max(axis=2)>16)
            bounds.append(dict(start=c['start'], end=c['end'], box=[int(x.min()),int(y.min()),int(x.max()+1),int(y.max()+1)]))
        assert proc.wait() == 0
    top = min(row['box'][1] for row in bounds)
    assert top > 895, top
    save(base / 'records/subtitle_layout_validation.json', dict(style=STYLE, minimum_top=top, rows=bounds))
    src = base / 'deliverables' / (file_stem(lang)+'.mp4')
    out = src.with_name(src.name.replace('1080p30','subtitled_review_1080p30'))
    tmp = out.with_suffix('.part.mp4')
    run([LIB, *FF[1:], '-i', src, '-vf', subtitle_filter(src.with_suffix('.srt')), *enc(),
         '-c:a', 'copy', '-movie_timescale', '48000', '-movflags', '+faststart', tmp])
    tmp.replace(out)


def streams(src, scale, count):
    info = json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',src]))
    v, a = info['streams']
    size = (1920*scale, 1080*scale)
    assert (v['codec_name'], v['profile'], v['pix_fmt'], v['width'], v['height'],
            v['r_frame_rate'], v['avg_frame_rate'], int(v['nb_frames'])) == (
                'h264', 'High', 'yuv420p', *size, '30/1', '30/1', count), v
    assert a['codec_name'] == 'aac' and abs(float(info['format']['duration']) - count/30) <= .002
    return v, a


def spot_frames(src, scale, shots, frames, folder):
    proc = run([*FF, '-v', 'level+info', '-xerror', '-i', src, '-an', '-vf',
                'showinfo=checksum=0,select='+balanced(frames)+',scale=1280:720', '-fps_mode',
                'passthrough', '-threads:v', 1, '-q:v', 2, folder/'%03d.jpg'],
               capture_output=True, text=True)
    warnings = re.findall(r'^.*\[(?:warning|error|fatal)\].*$', proc.stderr, re.MULTILINE)
    logs = re.findall(r'\bn:\s*(\d+)\s+pts:\s*(-?\d+).*?fmt:(\w+).*?\bs:(\d+x\d+)', proc.stderr)
    count = shots[-1]['end']
    assert not warnings and len(logs) == count, (len(logs), count, warnings)
    assert all((int(i), int(pts), fmt, size) == (j,j*512,'yuv420p',f'{1920*scale}x{1080*scale}')
               for j,(i,pts,fmt,size) in enumerate(logs))
    return {f: folder / f'{i:03d}.jpg' for i,f in enumerate(frames,1)}


def camera_report(shot, scale):
    key = shot['key']
    nodes = shot['camera_nodes']
    w = shot['viewport']
    largest = max(w/camera[2] for _,camera in nodes)
    assert largest <= 1.0000001
    l,t,r,bottom = CROPS[key]
    used = {}
    for name, frame in (('start',shot['start']), ('middle',(shot['start']+shot['end']-1)//2),
                        ('end',shot['end']-1)):
        x,y,cw,ch = at(nodes,frame)
        used[name] = dict(frame=frame, rect=[round(v,3) for v in (max(l,x),max(t,y),min(r,x+cw),min(bottom,y+ch))],
                          scale=round(w/cw,6))
    motion = []
    for (a, start),(b, end) in zip(nodes,nodes[1:]):
        if a == b or start == end:
            continue
        transform = []
        for frame in range(a,b+1):
            x,y,cw,ch = at(nodes,frame)
            z = w/cw
            transform.append([[z*(ox-x), z*(oy-y)] for ox,oy in [(l,t),(r,t),(l,bottom),(r,bottom)]])
        distances = np.linalg.norm(np.diff(transform,axis=0),axis=-1).mean(axis=1)
        med, p95 = float(np.median(distances)), float(np.percentile(distances,95))
        motion.append(dict(start=a,end=b,median=med,p95=p95,ratio=p95/med))
    return dict(key=key, source_crop=CROPS[key], viewport=viewport(key), samples=used,
                max_scale=largest, motion=motion)


def decoded_motion(src, scale, shots):
    """Measure decoded luma changes in the center of each active camera move."""
    rows = []
    for shot in shots:
        if 'camera_nodes' not in shot:
            continue
        key = shot['key']
        x,y,r,b = viewport(key)
        width, height = 216, 160
        left, top = ((x+r-width)//4)*2, ((y+b-height)//4)*2
        if key == 'Z06-A':
            left, width = 900, 120
        for (a, start), (b, end) in zip(shot['camera_nodes'], shot['camera_nodes'][1:]):
            if b-a < 8 or start == end:
                continue
            a += 1
            b -= 1
            crop = f'crop={width*scale}:{height*scale}:{left*scale}:{top*scale}'
            cmd = [*FF,'-ss',math.floor(a*1e6/30)/1e6,'-i',src,'-an','-frames:v',b-a+1,
                   '-vf',crop+',format=gray','-threads:v',1,'-pix_fmt','gray','-f','rawvideo','pipe:1']
            values, prev = [], None
            with subprocess.Popen(list(map(str,cmd)),stdout=subprocess.PIPE) as proc:
                for _ in range(b-a+1):
                    raw = proc.stdout.read(width*height*scale*scale)
                    sampled = np.frombuffer(raw,np.uint8).astype(np.int16)
                    assert sampled.size == width*height*scale*scale
                    if prev is not None:
                        values.append(float(np.abs(sampled-prev).mean()))
                    prev = sampled
                assert proc.wait()==0
            median,p95 = float(np.median(values)),float(np.percentile(values,95))
            rows.append(dict(key=key, start=a, end=b, roi=[left*scale,top*scale,width*scale,height*scale],
                             median=median,p95=p95,ratio=p95/median if median else None))
    return rows


def review(lang, scale, burned=False):
    base = ROOT / lang
    prefix = file_stem(lang).replace('1080p',f'{1080*scale}p')
    if burned:
        prefix = prefix.replace('1080p30','subtitled_review_1080p30')
    src = base / 'deliverables' / (prefix+'.mp4')
    shots = read(base / 'records' / f'render_shots_{scale}.json')
    assert shots[-1]['key'] == 'endcard' and shots[-1]['frames'] == 300
    count = shots[-1]['end']
    video, audio = streams(src, scale, count)
    tag = str(scale)+('_sub' if burned else '')
    view = base / 'review'
    folder = base / '_work' / ('frame_check_'+tag)
    folder.mkdir(exist_ok=True)
    timing = {ev['key']:ev['frame'] for ev in read(base/'records/phrase_events.json')}
    lookup = {s['key']:s for s in shots}
    extracts = dict(dragon=lookup['Z07-C']['start']+110, horse_rat=lookup['Z07-B']['start']+2,
                    fire=timing['fire']+50, vietnam=lookup['D_card_vietnam']['end']-1)
    wanted = set(extracts.values()) | {0,30,60,90}
    triples = []
    for sh in shots:
        f = [sh['start'], (sh['start']+sh['end']-1)//2, sh['end']-1]
        wanted.update(f)
        triples.append(f)
    images = spot_frames(src, scale, shots, sorted(wanted), folder)
    font = ImageFont.truetype(FONT,18)
    for j in range(0,len(shots),5):
        chosen = shots[j:j+5]
        sheet = Image.new('RGB',(1278,270*len(chosen)),'#29251e')
        draw = ImageDraw.Draw(sheet)
        for i, sh in enumerate(chosen):
            for column,f in enumerate(triples[j+i]):
                x,y = 426*column,270*i
                with Image.open(images[f]) as im:
                    sheet.paste(im.resize((426,240),Image.Resampling.LANCZOS),(x,y+28))
                draw.text((x+5,y+3),f"{sh['key']}   f{f}   {f/30:.3f}s",font=font,fill='white')
        sheet.save(view/f'shots_{tag}_{j//5+1}.jpg',quality=91)
    for key, frame in {**extracts, **{f'opening_{i}':i*30 for i in range(4)}}.items():
        shutil.copyfile(images[frame], view/f'{key}_{tag}.jpg')
    norm = run([*FF,'-v','level+info','-xerror','-i',src,'-vn','-af',
                'silencedetect=n=-60dB:d=1,loudnorm=I=-16:TP=-3:LRA=7:print_format=json',
                '-threads:a',1,'-f','null','-'], capture_output=True,text=True)
    assert not re.search(r'\[(warning|error|fatal)\]|silence_start:', norm.stderr), norm.stderr[-1800:]
    levels = json.loads(re.findall(r'\{\s*"input_i".*?\}', norm.stderr, re.S)[-1])
    assert abs(float(levels['input_i'])+16) <= .2 and float(levels['input_tp']) <= -1
    bounds = read(base/'records/subtitle_layout_validation.json')['minimum_top'] * scale
    layout = []
    for shot in shots:
        k = shot['key']
        if k in ('opening', 'endcard'):
            continue
        active = {event for event,_ in CARDS.get(k,[])}
        active.update({'count','neither',*(event for event,_ in TABLE)})
        if k == 'Z01-A':
            active.add('title_off')
        p = plate(k,scale,active)
        for metric in p.metrics:
            contrast = (luminance(PAPER)+.05)/(luminance(metric['color'])+.05)
            layout.append(dict(key=k, **metric, contrast=contrast, subtitle_gap=bounds-metric['ink_box'][3]))
            assert contrast >= 4.5 and bounds-metric['ink_box'][3]>0
    record = dict(file=src.name, sha256=sha(src), duration=count/30, frames=count, lufs=levels['input_i'],
                  dbtp=levels['input_tp'], video=video, audio=audio, decode_warnings=0, silence_count=0,
                  silence_threshold_db=-60, endcard_start=shots[-1]['start']/30, frames_reviewed=triples, extracts=extracts,
                  layout=layout, cameras=[camera_report(sh,scale) for sh in shots if 'camera_nodes' in sh],
                  jade_rows=lookup['Z03-C']['row_source_crops'],
                  original_marks=MARKS, mark_color=MARK)
    if not burned:
        record['decoded_motion'] = decoded_motion(src,scale,shots)
    save(base/'records'/f'qa_{tag}.json', record)
    shutil.copyfile(src,ROOT/'deliverables'/src.name)
    print(src.name, count/30, record['lufs'], record['dbtp'], flush=True)


if __name__ == '__main__':
    language, action = sys.argv[1:3]
    if action == 'subtitles':
        subtitles(language)
    else:
        review(language, int(action), 'sub' in sys.argv)
