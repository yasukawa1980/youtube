"""EP020 local synthesis using the EP019 voices and pacing."""
from pathlib import Path
import shutil
import sys
import wom17_voice as voice
from wom14_produce import OP, END, read, save, sha

HERE = Path(__file__).resolve().parent
EPISODE = 'EP020_ThreeKings'
ROOT = Path('/Volumes/ESD-02/新チャンネル') / EPISODE / '確認版_v01_20261207'
voice.ROOT = ROOT
LEDGER = read(HERE/'research/wom20_素材台帳_20261206.json')
ASSETS = {a['id']: a for a in LEDGER['assets']}
def prepare():
    assert ROOT.parents[2].is_mount()
    verified=[]
    for a in ASSETS.values():
        actual=sha(Path(a['original']))
        assert actual==a['sha256'],a['id']
        verified.append({'id':a['id'],'sha256':actual,'bytes':Path(a['original']).stat().st_size})
    for folder in ('records', 'deliverables', '_work', 'review', 'audio/en/sentences', 'audio/ja/sentences'):
        (ROOT/folder).mkdir(parents=True, exist_ok=True)
    for name in ('content.json','content_en.json'):
        src = HERE/'episodes'/EPISODE/'records'/name
        dst = ROOT/'records'/name
        if dst.exists(): assert sha(src) == sha(dst)
        else: shutil.copyfile(src, dst)
    save(ROOT/'records/source_hash_check.json',verified)
    save(ROOT/'records/common_media.json', {p.name:sha(p) for p in (OP,END,OP.parent/'QO_THEME_A02.wav')})
    save(ROOT/'records/source_assets.json', [ASSETS[k] for k in ('M01-B','M03-A','M03-B','M04-A','M05-A','M05-B','M06-A','M07-A','M09-A','M10-A','M11-A','M12-B','M01-C')])

def first():
    prepare()
    if (ROOT/'records/first_pass_preserved.json').exists():return
    for lang in ('en','ja'):
        voice.narrate(lang)
    dest=ROOT/'audio/first_pass_unmodified'
    for lang in ('en','ja'):
        s=read(ROOT/f'records/narration_segments_{lang}.json')['segments']
        assert len(s)==12 and all(not c['replacements'] for p in s for c in p['cues'])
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
