"""Retain the v02 camera path and remove the library strip before sampling T07-A."""
import argparse
from pathlib import Path
import shutil

from PIL import Image
import wom21_art as art
from wom21_render import assemble, picture
from wom21_revision_v02 import ROOT as V02, V01, KEY, burn_subtitles, subtitle_path
from wom21_v02_preserve import splice_shot
from wom21_voice import ASSETS, EPISODE, read, save, sha

ROOT = V02.with_name('確認版_v03_20261210')
OUT = ROOT / 'deliverables'
CROP = (0, 0, 1656, 2232)


def master(lang, scale, base=ROOT):
    version = {V02: 'v02', ROOT: 'v03'}[base]
    return base / 'deliverables' / f'{EPISODE}_{lang}_{version}_{1080*scale}p30.mp4'


def setup():
    assert ROOT.parents[2].is_mount()
    old = V02 / 'deliverables'
    verified = read(V02 / 'records/sharing.json')
    assert verified['draft'] and verified['status'] == 'verified'
    assert len(verified['assets']) == 8
    for row in verified['assets']:
        assert row['rest_download_verified'] and sha(old / row['name']) == row['sha256']
    OUT.mkdir(parents=True, exist_ok=True)
    for path in old.iterdir():
        if path.suffix == '.mp4' or path.name.startswith('EP021_QA_'):
            continue
        dest = OUT / path.name.replace('_v02', '_v03')
        shutil.copyfile(path, dest)
        assert sha(path) == sha(dest)
    src = Path(ASSETS[KEY]['original'])
    assert sha(src) == ASSETS[KEY]['sha256']
    native = ROOT / '_work/native'
    native.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as page:
        assert page.size == (2000, 2393)
        page.crop(CROP).convert('RGB').save(native / (KEY + '.jpg'), quality=98, subsampling=0)


def build(lang, scale):
    shots = read(V02 / lang / f'records/render_shots_{scale}.json')
    events = read(V01 / lang / 'records/phrase_events.json')
    audio = OUT / f'EP021_audio_{lang}.m4a'
    signature = read(V01 / lang / f'_work/render{scale}/assembly.json')
    assert len(shots) == 17 and sha(audio) == signature[-1]
    for shot, digest in zip(shots, signature):
        if shot['key'] != KEY:
            assert sha(Path(shot['file'])) == digest
    target, = [shot for shot in shots if shot['key'] == KEY]
    art.ROOT = ROOT
    art.CROPS[KEY] = CROP
    art.intermediate.cache_clear()
    folder = ROOT / lang / f'_work/render{scale}'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (KEY + '.mp4')
    temp = path.with_suffix('.part.mp4')
    detail = picture(target, scale, {e['key']: e['frame'] for e in events}, events,
                     temp, camera_nodes=target['camera_nodes'])
    temp.replace(path)
    target.update(detail, file=str(path))
    save(ROOT / lang / f'records/render_shots_{scale}.json', shots)
    src = master(lang, scale, V02)
    out = master(lang, scale)
    raw = folder / out.name
    assemble(shots, lang, scale, audio, raw)
    splice_shot(src, out, raw, target, scale, ROOT, ('v02', 'v03'))
    if scale == 1:
        sub = subtitle_path(out)
        subraw = folder / sub.name
        burn_subtitles(out, raw, subraw)
        splice_shot(subtitle_path(src), sub, subraw, target, scale, ROOT, ('v02', 'v03'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=['setup', 'en1', 'ja1', 'en2'])
    step = parser.parse_args().step
    if step == 'setup':
        setup()
    else:
        build(step[:2], int(step[2]))
