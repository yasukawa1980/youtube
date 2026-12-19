"""EP022 local synthesis using the EP019 voices and pacing."""
from pathlib import Path
import shutil
import sys
import importlib.util
import wom17_voice
from wom14_produce import OP, END, read, save, sha

HERE = Path(__file__).resolve().parent
EPISODE = 'EP022_Zodiac'
ROOT = Path('/Volumes/ESD-02/新チャンネル') / EPISODE / '確認版_v01_20261219'
# Older episode entry points configure wom17_voice.ROOT at import time.
# Keep a separate engine instance so those imports cannot redirect EP022 writes.
spec = importlib.util.spec_from_file_location('wom22_voice_engine', wom17_voice.__file__)
voice = importlib.util.module_from_spec(spec)
spec.loader.exec_module(voice)
voice.ROOT = ROOT
LEDGER = read(HERE/'research/wom22_素材台帳_20261219.json')
ASSETS = {a['id']: a for a in LEDGER['assets']}
def prepare():
    assert ROOT.parents[2].is_mount()
    verified=[]
    for a in ASSETS.values():
        actual=sha(Path(a['original_path']))
        assert actual==a['sha256'],a['id']
        verified.append({'id':a['id'],'sha256':actual,'bytes':Path(a['original_path']).stat().st_size})
    for folder in ('records', 'deliverables', '_work', 'review', 'audio/en/sentences', 'audio/ja/sentences'):
        (ROOT/folder).mkdir(parents=True, exist_ok=True)
    for name in ('content.json','content_en.json'):
        src = HERE/'episodes'/EPISODE/'records'/name
        dst = ROOT/'records'/name
        if dst.exists(): assert sha(src) == sha(dst)
        else: shutil.copyfile(src, dst)
    save(ROOT/'records/source_hash_check.json',verified)
    save(ROOT/'records/common_media.json', {p.name:sha(p) for p in (OP,END,OP.parent/'QO_THEME_A02.wav')})

def first():
    prepare()
    if (ROOT/'records/first_pass_preserved.json').exists():return
    for lang in ('en','ja'):
        voice.narrate(lang)
    dest=ROOT/'audio/first_pass_unmodified'
    for lang in ('en','ja'):
        s=read(ROOT/f'records/narration_segments_{lang}.json')['segments']
        assert len(s)==13 and all(not c['replacements'] for p in s for c in p['cues'])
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
        for lang in (sys.argv[2:] or ('en','ja')):
            assert lang in ('en','ja') and voice.ROOT==ROOT
            voice.narrate(lang)
