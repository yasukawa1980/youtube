"""Package and re-download the final eight artifacts from a private draft."""
import sys
import zipfile

import wom17_delivery as delivery
from wom22_art import CROPS, MARKS
from wom22_voice import ROOT, read, save, sha

OUT = ROOT / 'deliverables'
TAG = 'quiet-origins-ep022-v01-20261219'
RECORD = ROOT / 'records/sharing.json'


def draft():
    endpoint = delivery.ENDPOINT
    if RECORD.exists():
        release = delivery.api([f"{endpoint}/{read(RECORD)['release_id']}"])
    else:
        releases = delivery.api([f'{endpoint}?per_page=100'])
        release = next((item for item in releases if item['tag_name'] == TAG), None)
        if release is None:
            release = delivery.api(['--method','POST',endpoint,'--input','-'], {
                'tag_name': TAG, 'target_commitish': 'bgm/production', 'draft': True,
                'name': 'Quiet Origins 第22話「十二支に、なぜ猫がいないのか」確認版v01',
                'body': '制作確認用。英語1080p・4K、日本語1080p、字幕入り確認版、音声・字幕・サムネイル・投稿情報・検品記録。'})
    assert release['draft'] is True and release['tag_name'] == TAG
    delivery.assert_anonymous_hidden(f"{endpoint}/{release['id']}")
    return release


def pack():
    groups = {
        'audio_and_subtitles': [p for pattern in ('*.wav','*.m4a','*.srt','*.txt') for p in OUT.glob(pattern)],
        'thumbnails_and_metadata': [p for pattern in ('*.jpg','*.md') for p in OUT.glob(pattern)],
        'QA_records': [*ROOT.glob('*/records/*.json'), *ROOT.glob('*/review/*.jpg'),
                       *ROOT.glob('review/native_crops_*.jpg'),
                       *(p for p in (ROOT/'records').glob('*.json') if p.name not in {'sharing.json','final_manifest.json'})],
    }
    assert len(groups['audio_and_subtitles']) == 10
    assert len(groups['thumbnails_and_metadata']) == 5
    paths = []
    for lang, tag in [('en','1'),('en','2'),('en','1_sub'),('ja','1'),('ja','1_sub')]:
        record = read(ROOT/lang/'records'/f'qa_{tag}.json')
        assert record['decode_warnings'] == record['silence_count'] == 0
        source = next(shot for shot in record['cameras'] if shot['key']=='Z07-B')
        assert source['source_crop'] == list(CROPS['Z07-B'])
        assert record['original_marks']['horse_rat'] == [list(box) for box in MARKS['horse_rat']]
        movie = OUT/record['file']
        assert sha(movie) == record['sha256']
        paths.append(movie)
    assert len(set(paths)) == 5
    for lang, tag in [('en','1'),('en','2'),('ja','1')]:
        pixels = read(ROOT/lang/'records'/f'decoded_contrast_{tag}.json')
        assert min(r['contrast'] for r in pixels) >= 4.5
    assert read(ROOT/'records/visual_inspection.json')['final_review_complete'] is True
    for label, files in groups.items():
        name = OUT / f'EP022_{label}_v01.zip'
        tmp = name.with_suffix('.part.zip')
        with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            for p in sorted(files):
                z.write(p, p.name if p.parent==OUT else p.relative_to(ROOT))
        with zipfile.ZipFile(tmp) as z:
            assert z.testzip() is None
        tmp.replace(name)
        paths.append(name)
    manifest = [dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in paths]
    save(ROOT/'records/final_manifest.json',manifest)


def share():
    delivery.TAG, delivery.RECORD, delivery.draft = TAG, RECORD, draft
    manifest = read(ROOT/'records/final_manifest.json')
    assert len(manifest) == 8
    paths = []
    for item in manifest:
        p = OUT / item['name']
        assert p.parent == OUT and p.stat().st_size == item['bytes'] and sha(p) == item['sha256']
        paths.append(p)
    delivery.share(paths, final=True)


if __name__ == '__main__':
    {'pack': pack, 'share': share}[sys.argv[1]]()
