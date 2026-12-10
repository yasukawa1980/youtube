"""Rebuild only the 1654 scan shot from the approved v01 checkpoints."""
import argparse
from pathlib import Path
import shutil

import imageio_ffmpeg
from PIL import Image
import wom21_art as art
from wom14_subcheck import STYLE
from wom21_render import FF, picture, assemble, run
from wom21_voice import ROOT as V01, ASSETS, EPISODE, read, save, sha

ROOT = V01.with_name('確認版_v02_20261210')
OUT = ROOT / 'deliverables'
KEY = 'T07-A'
CROP = (0, 0, 1656, 2393)
SETS = [('en', 1), ('ja', 1), ('en', 2)]


def master(lang, scale, base=ROOT):
    version = 'v01' if base == V01 else 'v02'
    return base/'deliverables'/f'{EPISODE}_{lang}_{version}_{1080*scale}p30.mp4'


def assembled(path):
    folder = ROOT/'_work/assembly'
    folder.mkdir(parents=True, exist_ok=True)
    return folder/path.name


def subtitle_path(src):
    return src.with_name(src.name.replace('1080p30', 'subtitled_review_1080p30'))


def setup():
    assert ROOT.parents[2].is_mount()
    OUT.mkdir(parents=True, exist_ok=True)
    for p in (V01/'deliverables').iterdir():
        if p.suffix in ('.m4a', '.wav', '.srt', '.txt', '.md', '.jpg') or p.name.startswith(('EP021_audio_and_', 'EP021_thumbnails_and_')):
            dest = OUT/p.name.replace('_v01', '_v02')
            shutil.copyfile(p, dest)
            assert sha(dest) == sha(p)
    src = Path(ASSETS[KEY]['original'])
    assert sha(src) == ASSETS[KEY]['sha256']
    folder = ROOT/'_work/native'
    folder.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as image:
        assert image.size == (2000, 2393)
        image.crop(CROP).convert('RGB').save(folder/(KEY+'.jpg'), quality=98, subsampling=0)


def build(lang, scale):
    shots = read(V01/lang/f'records/render_shots_{scale}.json')
    events = read(V01/lang/'records/phrase_events.json')
    audio = OUT/f'EP021_audio_{lang}.m4a'
    signature = read(V01/lang/f'_work/render{scale}/assembly.json')
    assert [sha(Path(sh['file'])) for sh in shots]+[sha(audio)] == signature
    art.ROOT = ROOT
    art.CROPS[KEY] = CROP
    art.intermediate.cache_clear()
    target = next(sh for sh in shots if sh['key'] == KEY)
    folder = ROOT/lang/f'_work/render{scale}'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/(KEY+'.mp4')
    tmp = path.with_suffix('.part.mp4')
    detail = picture(target, scale, {e['key']:e['frame'] for e in events}, events, tmp)
    tmp.replace(path)
    target.update(detail, file=str(path))
    save(ROOT/lang/f'records/render_shots_{scale}.json', shots)
    dst = assembled(master(lang, scale))
    tmp = dst.with_suffix('.part.mp4')
    assemble(shots, lang, scale, audio, tmp)
    tmp.replace(dst)
    print('master ready', dst.name, flush=True)


def subtitles(lang):
    title = master(lang, 1)
    burn_subtitles(title, assembled(title), assembled(subtitle_path(title)))


def burn_subtitles(title, src, dst):
    tmp = dst.with_suffix('.part.mp4')
    vf = f"subtitles='{title.with_suffix('.srt')}':original_size=1920x1080:force_style='{STYLE}'"
    run([imageio_ffmpeg.get_ffmpeg_exe(), *FF[1:], '-i', src, '-vf', vf,
         '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'veryfast', '-crf', '18',
         '-threads:v', '2', '-pix_fmt', 'yuv420p', '-fps_mode', 'passthrough', '-c:a', 'copy',
         '-video_track_timescale', '15360', '-movie_timescale', '48000', '-movflags', '+faststart', tmp])
    tmp.replace(dst)
    print('subtitles ready', dst.name, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=['setup','en1','ja1','en2','sub-en','sub-ja'])
    step = parser.parse_args().step
    if step == 'setup':
        setup()
    elif step.startswith('sub-'):
        subtitles(step[-2:])
    else:
        build(step[:2], int(step[2]))
