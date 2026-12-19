"""Render and splice only the three approved EP022 shot replacements."""

import argparse
import json
import math
import re
import shutil
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageDraw

import wom22_art as art
import wom22_render as render
from wom14_subcheck import STYLE
from wom22_graphics import plate
from wom22_voice import EPISODE, ROOT as V01, read, save, sha

ROOT = V01.with_name(V01.name.replace('v01', 'v02'))
OUT = ROOT / 'deliverables'
WORK = ROOT / '_work'
RECORDS = ROOT / 'records'
PAGE = (1945, 595, 3338, 2585)
DETAIL = (2220, 1379, 3338, 2209)
COLOR = ['-color_range', 'tv', '-colorspace', 'bt709',
         '-color_primaries', 'bt709', '-color_trc', 'bt709']
FF = render.FF
VARIANTS = [('en', 1, False), ('ja', 1, False), ('en', 2, False),
            ('en', 1, True), ('ja', 1, True)]


def movie(lang, scale, burned, version):
    size = 'subtitled_review_1080' if burned else str(1080 * scale)
    return f'{EPISODE}_{lang}_{version}_{size}p30.mp4'


def probe(path, *options):
    return json.loads(subprocess.check_output(
        ['ffprobe', '-v', 'error', *options, '-of', 'json', path]))


def prepared_plan(lang):
    source = V01 / lang / 'records'
    plan = read(source / 'shot_plan.json')
    events = read(source / 'phrase_events.json')
    master = read(source / 'master_timeline.json')
    cue = next(c for s in master['segments'] if s['id'] == 'P10'
               for c in s['cues'] if c['id'] == 'P10-02')
    phrase = 'In Vietnam today' if lang == 'en' else 'いまのベトナムでは'
    assert cue['text'].startswith(phrase)
    wav = V01 / cue['audio_file']
    assert sha(wav) == cue['audio_sha256']
    result = subprocess.run(
        [*FF, '-v', 'info', '-i', wav, '-t', '0.5',
         '-af', 'silencedetect=n=-48dB:d=0.015', '-f', 'null', '-'],
        check=True, capture_output=True, text=True)
    onset = float(re.search(r'silence_end: ([\d.]+)', result.stderr)[1])
    cut = round((cue['start'] + onset) * 30)
    lookup = {shot['key']: shot for shot in plan}
    kitten, card = (lookup[key] for key in ('Z01-B', 'D_card_vietnam'))
    old_cut = card['start']
    kitten.update(end=cut, frames=cut - kitten['start'])
    card.update(start=cut, frames=card['end'] - cut)
    event = next(e for e in events if e['key'] == 'vietnam')
    event.update(frame=cut, seconds=cut / 30, words=phrase)
    dest = RECORDS / lang
    dest.mkdir(exist_ok=True)
    save(dest / 'shot_plan.json', plan)
    save(dest / 'phrase_events.json', events)
    save(dest / 'vietnam_onset.json',
         dict(cue_start=cue['start'], leading_silence=onset, measured_onset=cue['start'] + onset,
              original_cut=old_cut, new_cut=cut, frame_rate=30, threshold_db=-48))
    for name in ('content.json', 'content_en.json', 'master_timeline.json',
                 f'subtitle_cues_{lang}.json'):
        shutil.copyfile(source / name, dest / name)
    return lookup, events


def page_frames(shot, scale, fire):
    path = Path(art.ASSETS['Z07-B']['original_path'])
    assert sha(path) == art.ASSETS['Z07-B']['sha256']
    with Image.open(path) as source:
        leaf = source.crop(PAGE).convert('RGB')
    base = plate('Z07-B', scale, set()).im
    for frame in range(shot['start'], shot['end']):
        progress = min(1, max(0, (frame - fire) / 48))
        weight = progress ** 2 * (3 - 2 * progress)
        box = [a + weight * (b - a) for a, b in zip(PAGE, DETAIL)]
        x, y, right, bottom = box
        width, height = right - x, bottom - y
        zoom = min(750 * scale / height, 1)
        w, h = math.floor(width * zoom), math.floor(height * zoom)
        bitmap = leaf.transform(
            (w, h), Image.Transform.AFFINE,
            (width / w, 0, x - PAGE[0], 0, height / h, y - PAGE[1]),
            Image.Resampling.BICUBIC)
        marks = art.MARKS['fire' if frame >= fire else 'horse_rat']
        for left, top, right, bottom in marks:
            rect = ((left-x)*w/width, (top-y)*h/height,
                    (right-x)*w/width, (bottom-y)*h/height)
            assert 0 <= rect[0] < rect[2] < w and 0 <= rect[1] < rect[3] < h
            ImageDraw.Draw(bitmap).rectangle(rect, outline=art.MARK, width=2*scale)
        im = base.copy()
        im.paste(bitmap, ((1920 * scale - w) // 2, 520 * scale - h // 2))
        yield im


def render_page(shot, scale, fire, target):
    cmd = [*FF, '-f', 'rawvideo', '-pixel_format', 'rgb24',
           '-video_size', f'{1920 * scale}x{1080 * scale}', '-framerate', '30',
           '-i', 'pipe:0', '-an', *render.enc(), target]
    with subprocess.Popen(list(map(str, cmd)), stdin=subprocess.PIPE) as process:
        for frame in page_frames(shot, scale, fire):
            process.stdin.write(frame.tobytes())
        process.stdin.close()
        assert process.wait() == 0


def render_card(shot, scale, events, target):
    folder = target.with_suffix('')
    folder.mkdir(exist_ok=True)
    stages = []
    for frame, im, _ in render.states(shot, scale, events):
        if frame == shot['start']:
            im = plate(shot['key'], scale, {'vietnam'}).im
        elif frame < shot['start'] + 9:
            continue
        path = folder / f'{frame}.png'
        im.save(path, compress_level=1)
        stages.append(dict(frame=frame, file=str(path)))
    render.run([*FF, *render.stage_args(stages, shot['end'], folder),
                '-an', '-frames:v', shot['frames'], *render.enc(), target])


def encode_clip(src, target, start, srt=None):
    video_filter = ('scale=iw:ih:flags=lanczos:in_range=auto:out_range=tv:'
                    'out_color_matrix=bt709,format=yuv420p')
    ff = FF
    color = COLOR
    if srt:
        ff = [imageio_ffmpeg.get_ffmpeg_exe(), *FF[1:]]
        video_filter = (f'settb=1/15360,setpts=PTS+{start * 512},'
                        f"subtitles='{srt}':original_size=1920x1080:force_style='{STYLE}',"
                        'setpts=PTS-STARTPTS')
        color = []  # libass review inherits the source color metadata, as in v01.
    render.run([*ff, '-i', src, '-an', '-vf', video_filter, *render.enc(), *color, target])


def render_variant(lang, scale, lookup, events, work, burned):
    options = {}
    fire = next(e['frame'] for e in events if e['key'] == 'fire')
    for key in ('Z07-B', 'Z01-B', 'D_card_vietnam'):
        shot = lookup[key]
        checkpoint = work / f'{key}.mp4'
        normal = work / f'{key}-main.mp4'
        if not normal.exists():
            print(lang, scale, key, 'render', flush=True)
            if key == 'Z07-B':
                render_page(shot, scale, fire, checkpoint)
            elif key == 'Z01-B':
                camera = art.geometry(key, scale, shot, {})
                if scale == 2:
                    idx, (x, y, w, h) = camera[0]
                    # Preserve the final 1:1 crop and spread the move across the whole shot.
                    factor = 1.20
                    camera[0] = (idx, [x-w*(factor-1)/2, y-h*(factor-1)/2,
                                       w*factor, h*factor])
                render.picture(shot, scale, {}, [], checkpoint, camera_nodes=camera)
                save(work / 'kitten_camera.json', camera)
            else:
                render_card(shot, scale, events, checkpoint)
            temp = normal.with_suffix('.part.mp4')
            encode_clip(checkpoint, temp, shot['start'])
            temp.replace(normal)
        target = normal
        if burned:
            target = work / f'{key}-sub.mp4'
            if not target.exists():
                srt = OUT / f'{EPISODE}_{lang}_v02_1080p30.srt'
                temp = target.with_suffix('.part.mp4')
                encode_clip(normal, temp, shot['start'], srt)
                temp.replace(target)
        stream, = probe(target, '-select_streams', 'v', '-show_streams')['streams']
        assert int(stream['nb_frames']) == shot['frames']
        assert stream['time_base'] == '1/15360' and stream['start_pts'] == 0
        options[key] = target
    return options


def splice(lang, scale, burned, lookup, replacements, folder):
    old = V01 / 'deliverables' / movie(lang, scale, burned, 'v01')
    dest = OUT / movie(lang, scale, burned, 'v02')
    if dest.exists():
        return
    packets = probe(old, '-select_streams', 'v', '-show_packets',
                    '-show_entries', 'packet=pts,dts,flags')['packets']
    keyframes = {p['pts'] // 512 for p in packets if 'K' in p['flags']}
    boundaries = [0, lookup['Z07-B']['start'], lookup['Z07-B']['end'],
                  lookup['Z01-B']['start'], lookup['D_card_vietnam']['end'], len(packets)]
    assert set(boundaries[:-1]) <= keyframes, boundaries
    segment_list = []
    for a, b in zip(boundaries, boundaries[1:]):
        if a == lookup['Z07-B']['start']:
            segment_list.append((replacements['Z07-B'], b-a))
        elif a == lookup['Z01-B']['start']:
            for key in ('Z01-B', 'D_card_vietnam'):
                segment_list.append((replacements[key], lookup[key]['frames']))
        else:
            path = folder / f'v01-{a}-{b}.mp4'
            seek = math.floor(a * 1_000_000 / 30) / 1_000_000
            render.run([*FF, '-ss', f'{seek:.6f}', '-i', old, '-map', '0:v:0',
                        '-frames:v', b-a, '-c', 'copy', '-video_track_timescale', 15360, path])
            segment_list.append((path, b-a))
    concat = folder / 'segments.ffconcat'
    concat.write_text('ffconcat version 1.0\n' + ''.join(
        f"file '{path}'\nduration {frames / 30:.9f}\n" for path, frames in segment_list))
    temp = dest.with_suffix('.part.mp4')
    render.run([*FF, '-f', 'concat', '-safe', '0', '-i', concat, '-i', old,
                '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy',
                '-video_track_timescale', 15360, '-movie_timescale', 48000,
                '-movflags', '+faststart', temp])
    temp.replace(dest)
    print('Exported', dest.name, flush=True)


def assets():
    original = V01 / 'deliverables'
    for pattern in ('*.srt', '*.jpg', '*.md', '*.wav', '*.m4a', '*.txt'):
        for path in original.glob(pattern):
            name = path.name.replace('_v01_', '_v02_')
            target = OUT / name
            raw = path.read_bytes()
            if path.name == 'EP022_upload_info_en.md':
                jp = 'Public Domain（同一所蔵巻）'.encode()
                assert raw.count(jp) == 1
                raw = raw.replace(jp, b'Public Domain (as marked on the same volume)')
            target.write_bytes(raw)
            assert target.read_bytes() == raw
    # The kitten retains the v01 native crop and its brightness correction.
    native = WORK / 'native'
    native.mkdir(exist_ok=True)
    shutil.copyfile(V01 / '_work/native/Z01-B.jpg', native / 'Z01-B.jpg')
    art.ROOT = ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--only', choices=('en1', 'ja1', 'en2', 'en-sub', 'ja-sub'))
    selection = parser.parse_args().only
    assert V01.parents[2].is_mount() and V01.is_dir()
    for folder in (OUT, RECORDS, WORK):
        folder.mkdir(parents=True, exist_ok=True)
    assets()
    for lang, scale, burned in VARIANTS:
        if selection and selection != (f'{lang}-sub' if burned else f'{lang}{scale}'):
            continue
        lookup, events = prepared_plan(lang)
        work = WORK / f'{lang}{scale}'
        work.mkdir(exist_ok=True)
        clips = render_variant(lang, scale, lookup, events, work, burned)
        assembly = work / ('assembly-sub' if burned else 'assembly-main')
        assembly.mkdir(exist_ok=True)
        splice(lang, scale, burned, lookup, clips, assembly)


if __name__ == '__main__':
    main()
