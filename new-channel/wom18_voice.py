"""EP018 local speech, using EP017's models, pacing and first-pass archive."""
from pathlib import Path
import shutil
import sys

import wom17_voice as voice
from wom14_produce import OP, END, read, save, sha

HERE = Path(__file__).resolve().parent
EPISODE = 'EP018_HornedHelmets'
ROOT = Path('/Volumes/ESD-02/新チャンネル') / EPISODE / '確認版_v01_20261204'
voice.ROOT = ROOT
APPROVED = {'H02-A','H08-A','H08-C','H08-D','H08-H','H09-X','H10-A','H11-A','H12-A','H12-B','H13-C'}
LEDGER = read(HERE/'research/wom18_素材台帳_20261204.json')
ASSETS = {a['id']:a for a in LEDGER['assets'] if a['id'] in APPROVED}


def prepare():
    assert ROOT.parents[2].is_mount()
    assert set(ASSETS) == APPROVED
    for lang in ('en','ja'):
        (ROOT/'audio'/lang/'sentences').mkdir(parents=True, exist_ok=True)
    for folder in ('records','deliverables','_work'):
        (ROOT/folder).mkdir(exist_ok=True)
    for name in ('content.json','content_en.json'):
        src = HERE/'episodes'/EPISODE/'records'/name
        dest = ROOT/'records'/name
        if dest.exists():
            assert sha(src) == sha(dest)
        else:
            shutil.copy2(src, dest)
        assert {k for s in read(src)['segments'] for k in s['visuals'] if k.startswith('H')} == APPROVED
    for a in ASSETS.values():
        p = Path(a['ssd_path'])
        assert p.parent == ROOT.parent/'素材' and sha(p) == a['sha256'], p
    save(ROOT/'records/source_assets.json', list(ASSETS.values()))
    save(ROOT/'records/common_media.json', {p.name:sha(p) for p in (OP, END, OP.parent/'QO_THEME_A02.wav')})


if __name__ == '__main__':
    prepare()
    if sys.argv[1] == 'first':
        for lang in ('en','ja'):
            voice.narrate(lang)
        voice.freeze()
    elif sys.argv[1] == 'correct':
        voice.CORRECT_READINGS = True
        voice.REPLACEMENTS = read(ROOT/'records/approved_reading_corrections.json')
        voice.PHONEMES = read(ROOT/'records/english_phoneme_corrections.json')
        for lang in ('en','ja'):
            voice.narrate(lang)
