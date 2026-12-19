"""Verify frame and audio preservation and inspect decoded EP022 v02 cards."""

import math
import re
import subprocess

import numpy as np
from PIL import Image, ImageDraw

from wom22_graphics import CARDS, plate
from wom22_v02 import FF, OUT, RECORDS, ROOT, V01, VARIANTS, movie, probe, read, save, sha

REVIEW = ROOT / 'review'
WIDTH, HEIGHT = 480, 270
CHANGED = ('Z07-B', 'Z01-B', 'D_card_vietnam')
CARD_KEYS = ('D_card_tomb', 'D_card_rat', 'D_card_ox', 'D_table', 'D_card_vietnam', 'credits')


def video_info(path):
    streams = probe(path, '-show_streams', '-show_format')
    video, audio = streams['streams']
    common = ('codec_name', 'time_base', 'start_pts', 'duration_ts', 'nb_frames')
    flags = ('width', 'height', 'pix_fmt', 'avg_frame_rate', 'r_frame_rate',
             'color_range', 'color_space', 'color_primaries', 'color_transfer')
    audio_flags = ('sample_rate', 'channels', 'channel_layout', 'profile')
    return dict(duration=streams['format']['duration'],
                video={k: video.get(k) for k in common + flags},
                audio={k: audio[k] for k in common + audio_flags})


def packets(path, stream):
    return probe(path, '-select_streams', stream, '-show_packets',
                 '-show_entries', 'packet=pts,dts,duration,size,flags,data_hash:packet_side_data',
                 '-show_data_hash', 'sha256')['packets']


def decode(path, expected):
    proc = subprocess.run([*FF, '-v', 'level+info', '-xerror', '-i', path,
                           '-map', '0:v:0', '-map', '0:a:0',
                           '-vf', 'blackdetect=d=1:pix_th=0.10:pic_th=0.98',
                           '-threads:v', '1', '-threads:a', '1',
                           '-fps_mode', 'passthrough', '-f', 'framecrc', '-'],
                          check=True, capture_output=True, text=True)
    warnings = [line for line in proc.stderr.splitlines()
                if re.search(r'\[(warning|error|fatal)\]', line)]
    black = [line for line in proc.stderr.splitlines() if 'black_start:' in line]
    assert not warnings and not black, (path.name, warnings, black)
    assert '#tb 0: 1/30' in proc.stdout
    video = {}
    audio = []
    for line in proc.stdout.splitlines():
        if line.startswith('#'):
            continue
        idx, _, pts, duration, size, checksum, *_ = line.split(',')
        if int(idx) == 0:
            assert int(duration) == 1
            video[int(pts)] = checksum.strip()
        else:
            audio.append((int(pts), int(duration), int(size), checksum.strip()))
    assert sorted(video) == list(range(expected)), path
    return video, audio, len(warnings)


def make_sheet(images, path):
    sheet = Image.new('RGB', (WIDTH * 2, (HEIGHT + 24) * ((len(images)+1)//2)), 'white')
    draw = ImageDraw.Draw(sheet)
    for i, (name, frame, im) in enumerate(images):
        x, y = i % 2 * WIDTH, i // 2 * (HEIGHT + 24)
        draw.text((x+5, y+4), f'{name} | {frame} | {frame/30:.3f}s', fill='black')
        sheet.paste(im.convert('RGB'), (x, y+24))
    sheet.save(path, quality=91)


def text_mask(key):
    if key == 'D_table':
        return (220, 226, 1640, 339)
    if key == 'credits':
        return (90, 78, 1830, 197)
    events = {event for event, _ in CARDS[key]}
    en, ja = plate(key, 1, events).metrics[:2]
    left = min(en['ink_box'][0], ja['ink_box'][0])
    right = max(en['ink_box'][2], ja['ink_box'][2])
    return left, en['ink_box'][1], right, ja['ink_box'][3]


def inspect(path, plan, fire, events):
    shots = {s['key']: s for s in plan}
    snapshots = {}
    for key in (*CHANGED, *CARD_KEYS):
        a, b = (shots[key][k] for k in ('start', 'end'))
        for label, n in [('first', a), ('mid', (a+b-1)//2), ('last', b-1)]:
            snapshots[n] = f'{key} {label}'
    for frame, label in [(fire-1, 'Z07-B old marks'), (fire, 'Z07-B fire onset'),
                         (fire+48, 'Z07-B detail')]:
        snapshots[frame] = label
    for name in ('dictionary', 'sound', 'theory'):
        frame = events[name]
        snapshots[frame] = f'D_card_vietnam {name} onset'
        snapshots[frame+8] = f'D_card_vietnam {name} full'

    masks = {key: tuple(q//4 for q in text_mask(key)) for key in CARD_KEYS}
    card_frames = {n: key for key in CARD_KEYS
                   for n in range(shots[key]['start'], shots[key]['end'])}
    frames = sorted(set(card_frames) | set(snapshots))
    spans = []
    for frame in frames:
        if spans and spans[-1][1] + 1 == frame:
            spans[-1] = spans[-1][0], frame
        else:
            spans.append((frame, frame))
    select = '+'.join(f'between(n,{a},{b})' for a, b in spans)
    cmd = [*FF, '-xerror', '-i', path, '-an', '-vf',
           f"select='{select}',scale={WIDTH}:{HEIGHT},format=rgb24",
           '-fps_mode', 'passthrough', '-threads:v', 1, '-f', 'rawvideo', '-']
    streak = dict.fromkeys(CARD_KEYS, 0)
    worst = streak.copy()
    minimum = dict.fromkeys(CARD_KEYS, WIDTH * HEIGHT)
    imgs = []
    vietnam_rows = {}
    with subprocess.Popen(list(map(str, cmd)), stdout=subprocess.PIPE) as proc:
        for n in frames:
            raw = proc.stdout.read(WIDTH * HEIGHT * 3)
            assert len(raw) == WIDTH * HEIGHT * 3, (path, n)
            im = Image.frombytes('RGB', (WIDTH, HEIGHT), raw)
            if n in snapshots:
                imgs.append((snapshots[n], n, im))
            arr = np.asarray(im)
            if n in card_frames:
                key = card_frames[n]
                x, y, r, b = masks[key]
                dark = int(np.count_nonzero(arr[y:b, x:r, 0] < 145))
                minimum[key] = min(minimum[key], dark)
                streak[key] = streak[key] + 1 if dark < 15 else 0
                worst[key] = max(worst[key], streak[key])
            if card_frames.get(n) == 'D_card_vietnam':
                vietnam_rows[n] = [int(np.count_nonzero(arr[(156+155*i)//4:(281+155*i)//4,
                                                         60:419, 0] < 200))
                                    for i in range(4)]
        assert not proc.stdout.read(1) and proc.wait() == 0
    assert max(worst.values()) < 30, worst
    start = shots['D_card_vietnam']['start']
    assert vietnam_rows[start][0] > 100
    lights = {}
    for i, name in enumerate(('dictionary', 'sound', 'theory'), 1):
        frame = events[name]
        at = [vietnam_rows[n][i] for n in range(frame-1, frame+9)]
        assert at[0] < 15 and at[1] < 15 and at[-1] > 100, (name, at)
        lights[name] = {'frame': frame, 'dark_pixels_from_frame_minus_one_to_plus_eight': at}
    make_sheet(imgs, REVIEW / f'{path.stem}.jpg')
    return dict(minimum_dark_pixels=minimum, max_empty_frames=worst,
                vietnam_line_1_first_frame_dark_pixels=vietnam_rows[start][0],
                vietnam_later_lines=lights)


def qc(lang, scale, burned):
    old = V01 / 'deliverables' / movie(lang, scale, burned, 'v01')
    new = OUT / movie(lang, scale, burned, 'v02')
    info = video_info(new)
    assert video_info(old) == info, new.name
    count = int(info['video']['nb_frames'])
    plan = read(RECORDS / lang / 'shot_plan.json')
    old_plan = read(V01 / lang / 'records/shot_plan.json')
    ranges = {s['key']: range(s['start'], s['end']) for s in plan}
    allowed = {n for s in old_plan if s['key'] in CHANGED
               for n in range(s['start'], s['end'])}
    for s, prior in zip(plan, old_plan, strict=True):
        if s['key'] not in CHANGED:
            assert s == prior
    p_old, p_new = (packets(p, 'v:0') for p in (old, new))
    old_unaffected = {p['pts']: p['data_hash'] for p in p_old if p['pts']//512 not in allowed}
    new_unaffected = {p['pts']: p['data_hash'] for p in p_new if p['pts']//512 not in allowed}
    # The concat demuxer prepends the existing H.264 parameter sets to copied IDRs.
    # Compare the other compressed packets, and all unchanged decoded frames below.
    keyframes = {p['pts'] for p in p_old if 'K' in p['flags']}
    assert old_unaffected.keys() == new_unaffected.keys()
    assert all(h == new_unaffected[pts] for pts, h in old_unaffected.items() if pts not in keyframes)
    assert [p['dts'] for p in p_new] == list(range(-1024, (count-2)*512, 512))
    assert sorted(p['pts'] for p in p_new) == list(range(0, count*512, 512))
    assert packets(old, 'a:0') == packets(new, 'a:0'), 'AAC packets/timestamps'
    print(new.name, 'decode v01', flush=True)
    first, audio_old, _ = decode(old, count)
    print(new.name, 'decode v02', flush=True)
    second, audio_new, warnings = decode(new, count)
    assert audio_old == audio_new, 'Decoded PCM'
    changed = {n for n in first if first[n] != second[n]}
    assert changed and changed <= allowed, sorted(changed - allowed)[:20]
    changes = {key: len(changed.intersection(ranges[key])) for key in CHANGED}
    assert all(changes.values()), changes
    events = {e['key']: e['frame'] for e in read(RECORDS / lang / 'phrase_events.json')}
    prior_events = {e['key']: e['frame'] for e in read(V01 / lang / 'records/phrase_events.json')}
    assert {k: v for k, v in events.items() if k != 'vietnam'} == {
        k: v for k, v in prior_events.items() if k != 'vietnam'}
    qc_cards = inspect(new, plan, events['fire'], events)
    audio_qc = read(V01 / lang / 'records' /
                    f'qa_{scale}{"_sub" if burned else ""}.json')
    result = dict(file=new.name, sha256=sha(new), **info, decode_warnings=warnings,
                  unchanged_shots=len(plan)-len(CHANGED), unchanged_frames=count-len(allowed),
                  changed_pixels_by_shot=changes, audio_packets_and_pcm='identical',
                  lufs=audio_qc['lufs'], dbtp=audio_qc['dbtp'], cards=qc_cards)
    save(RECORDS / f'{new.stem}.json', result)
    return result


def subtitle_mask(path, start, end):
    width, height = 480, 40
    seek = math.floor(start * 1_000_000 / 30) / 1_000_000
    cmd = [*FF, '-xerror', '-ss', f'{seek:.6f}', '-i', path, '-an',
           '-frames:v', end-start, '-vf', 'crop=1920:160:0:920,scale=480:40,format=gray',
           '-threads:v', 1, '-f', 'rawvideo', '-']
    raw = subprocess.check_output(list(map(str, cmd)))
    frames = np.frombuffer(raw, dtype=np.uint8).reshape(end-start, height, width)
    return frames < 110

def compare_burned_subtitles():
    results = {}
    for lang in ('en', 'ja'):
        old = V01 / 'deliverables' / movie(lang, 1, True, 'v01')
        new = OUT / movie(lang, 1, True, 'v02')
        original = {s['key']:s for s in read(V01 / lang / 'records/shot_plan.json')}
        spans = [('P07',original['Z07-B']['start'], original['Z07-B']['end']),
                 ('P09-P10', original['Z01-B']['start'], original['D_card_vietnam']['end'])]
        results[lang] = {}
        for key, start, end in spans:
            a = subtitle_mask(old, start, end)
            b = subtitle_mask(new, start, end)
            presence_a = a.sum(axis=(1,2)) > 15
            presence_b = b.sum(axis=(1,2)) > 15
            assert np.array_equal(presence_a, presence_b)
            intersection = (a[presence_a] & b[presence_b]).sum(axis=(1,2))
            union = (a[presence_a] | b[presence_b]).sum(axis=(1,2))
            iou = intersection/union
            print(lang, key, len(a), len(iou), float(iou.min()), float(np.median(iou)), flush=True)
            assert iou.min() > .90
            results[lang][key] = dict(frames_scanned=len(a), subtitle_frames=len(iou),
                                      subtitle_presence_mismatches=0,
                                      min_intersection_over_union=float(iou.min()),
                                      median_intersection_over_union=float(np.median(iou)))
    save(RECORDS / 'burned_subtitle_comparison.json', results)


def main():
    REVIEW.mkdir(exist_ok=True)
    assets = {}
    for source in (V01 / 'deliverables').iterdir():
        if source.suffix in {'.srt', '.jpg', '.wav', '.m4a', '.txt', '.md'}:
            dest = OUT / source.name.replace('_v01_', '_v02_')
            if source.name == 'EP022_upload_info_en.md':
                assert source.read_bytes().replace('Public Domain（同一所蔵巻）'.encode(),
                    b'Public Domain (as marked on the same volume)') == dest.read_bytes()
                continue
            assert sha(source) == sha(dest), source.name
            assets[source.name] = sha(dest)
    for lang in ('en', 'ja'):
        for name in ('content.json', 'content_en.json', 'master_timeline.json',
                     f'subtitle_cues_{lang}.json'):
            dest = RECORDS / lang / name
            assert sha(V01 / lang / 'records' / name) == sha(dest)
            assets[f'{lang}/{name}'] = sha(dest)
    save(RECORDS / 'unchanged_assets.json', assets)
    save(RECORDS / 'technical_review.json', [qc(*variant) for variant in VARIANTS])
    compare_burned_subtitles()


if __name__ == '__main__':
    main()
