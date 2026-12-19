"""Package EP022 v02 and place it in its own verified, unpublished draft."""

import argparse
import zipfile

import wom17_delivery as delivery
from wom22_v02 import OUT, RECORDS, ROOT, read, save, sha

TAG = 'quiet-origins-ep022-v02-20261219'
SHARING = RECORDS / 'sharing.json'


def draft():
    endpoint = delivery.ENDPOINT
    if SHARING.exists():
        item = delivery.api([f"{endpoint}/{read(SHARING)['release_id']}"])
    else:
        matches = delivery.api(['--paginate', '--slurp', f'{endpoint}?per_page=100'])
        item = next((release for page in matches for release in page
                     if release['tag_name'] == TAG), None)
        if item is None:
            item = delivery.api(['--method', 'POST', endpoint, '--input', '-'], {
                'tag_name': TAG, 'target_commitish': 'bgm/production', 'draft': True,
                'name': 'Quiet Origins 第22話「十二支に、なぜ猫がいないのか」確認版v02',
                'body': '制作確認用。英語1080p・4K、日本語1080p、字幕入り英日、音声・字幕・サムネイル・投稿情報・検品記録。'})
    assert item['draft'] is True and item['tag_name'] == TAG and item['id'] != 488786605
    delivery.assert_anonymous_hidden(f"{endpoint}/{item['id']}")
    return item


def pack():
    videos = read(RECORDS / 'technical_review.json')
    assert read(RECORDS / 'visual_inspection.json')['passed']
    assert len(videos) == 5 and all(v['decode_warnings'] == 0 for v in videos)
    files = [OUT / item['file'] for item in videos]
    assert all(sha(p) == v['sha256'] for p, v in zip(files, videos, strict=True))
    groups = {
        'audio_and_subtitles': [p for pattern in ('*.wav', '*.m4a', '*.srt', '*.txt')
                                for p in OUT.glob(pattern)],
        'thumbnails_and_metadata': [*OUT.glob('*.jpg'), *OUT.glob('*.md')],
        'QA_records': [*RECORDS.glob('**/*.json'), *(ROOT / 'review').glob('*.jpg')],
    }
    groups['QA_records'] = [p for p in groups['QA_records']
                            if p.name not in {'sharing.json', 'final_manifest.json'}]
    for label, members in groups.items():
        path = OUT / f'EP022_{label}_v02.zip'
        temp = path.with_suffix('.part.zip')
        with zipfile.ZipFile(temp, 'w', zipfile.ZIP_DEFLATED, compresslevel=3) as bundle:
            for p in sorted(members):
                bundle.write(p, p.name if p.parent == OUT else p.relative_to(ROOT))
        with zipfile.ZipFile(temp) as bundle:
            assert bundle.testzip() is None
        temp.replace(path)
        files.append(path)
    save(RECORDS / 'final_manifest.json',
         [dict(name=p.name, bytes=p.stat().st_size, sha256=sha(p)) for p in files])


def share():
    delivery.TAG, delivery.RECORD, delivery.draft = TAG, SHARING, draft
    manifest = read(RECORDS / 'final_manifest.json')
    paths = [OUT / item['name'] for item in manifest]
    for path, item in zip(paths, manifest, strict=True):
        assert path.parent == OUT and path.stat().st_size == item['bytes']
        assert sha(path) == item['sha256']
    delivery.share(paths, final=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('step', choices=('pack', 'share'))
    {'pack': pack, 'share': share}[parser.parse_args().step]()
