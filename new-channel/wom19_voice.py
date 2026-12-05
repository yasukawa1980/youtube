"""EP019 local synthesis using the EP018 voices and pacing."""
from pathlib import Path
import shutil
import sys
import wom17_voice as voice
from wom14_produce import OP, END, read, save, sha

HERE = Path(__file__).resolve().parent
EPISODE = 'EP019_JoyaNoKane'
ROOT = Path('/Volumes/ESD-02/新チャンネル') / EPISODE / '確認版_v01_20261205'
voice.ROOT = ROOT
LEDGER = read(HERE/'research/wom19_素材台帳_20261205.json')
ASSETS = {a['id']: a for a in LEDGER['assets']}
def prepare():
    assert ROOT.parents[2].is_mount()
    for a in ASSETS.values():
        assert sha(Path(a['original'])) == a['sha256'], a['id']
    for folder in ('records', 'deliverables', '_work', 'review', 'audio/en/sentences', 'audio/ja/sentences'):
        (ROOT/folder).mkdir(parents=True, exist_ok=True)
    for name in ('content.json','content_en.json'):
        src = HERE/'episodes'/EPISODE/'records'/name
        dst = ROOT/'records'/name
        if dst.exists(): assert sha(src) == sha(dst)
        else: shutil.copyfile(src, dst)
    save(ROOT/'records/common_media.json', {p.name:sha(p) for p in (OP,END,OP.parent/'QO_THEME_A02.wav')})
    save(ROOT/'records/source_assets.json', [ASSETS[k] for k in ('J01-D','J03-A','J04-D','J05-A','J07-B','J08-B','J11-B','J01-A2')])

def first():
    prepare()
    for lang in ('en','ja'):
        voice.narrate(lang)
    dest=ROOT/'audio/first_pass_unmodified'
    for lang in ('en','ja'):
        s=read(ROOT/f'records/narration_segments_{lang}.json')['segments']
        assert len(s)==14 and all(not c['replacements'] for p in s for c in p['cues'])
        shutil.copytree(ROOT/'audio'/lang, dest/lang, dirs_exist_ok=True)
        for name in [f'narration_segments_{lang}.json', f'queries_{lang}.json']:
            shutil.copyfile(ROOT/'records'/name, dest/name)
    save(ROOT/'records/first_pass_preserved.json', {'directory':str(dest),'human_listening':False})
if __name__ == '__main__':
    if sys.argv[1]=='first': first()
    elif sys.argv[1]=='correct':
        voice.CORRECT_READINGS=True
        voice.REPLACEMENTS=read(ROOT/'records/approved_reading_corrections.json')
        voice.PHONEMES=read(ROOT/'records/english_phoneme_corrections.json')
        for lang in ('en','ja'): voice.narrate(lang)
