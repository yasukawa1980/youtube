"""Share EP021 review artifacts through a private draft and verify downloaded bytes."""
from pathlib import Path
import argparse
import wom17_delivery as delivery
from wom21_voice import ROOT, read, sha

VERSION = 'v01'
TAG = f'quiet-origins-ep021-{VERSION}-20261210'
RECORD = ROOT/'records/sharing.json'


def draft():
    endpoint = delivery.ENDPOINT
    if RECORD.exists():
        release = delivery.api([f"{endpoint}/{read(RECORD)['release_id']}"])
    else:
        releases = delivery.api([f'{endpoint}?per_page=100'])
        release = next((item for item in releases if item['tag_name'] == TAG), None)
        if release is None:
            release = delivery.api(['--method','POST',endpoint,'--input','-'], {
                'tag_name': TAG, 'target_commitish':'bgm/production','draft':True,
                'name':f'Quiet Origins 第21話「クリスマスツリーは、どこから来たのか」確認版{VERSION}',
                'body':'制作確認用。添付の内容・検証状況は制作ブランチの第21話取得案内に記録。'})
    assert release['draft'] is True and release['tag_name'] == TAG
    delivery.assert_anonymous_hidden(f"{endpoint}/{release['id']}")
    return release


def share(paths):
    delivery.TAG = TAG
    delivery.RECORD = RECORD
    delivery.draft = draft
    for p in paths:
        assert p.is_file() and ROOT in p.resolve().parents and p.name.startswith('EP021_')
    delivery.share(paths, final=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', choices=['v01','v02','v03'], default='v01')
    VERSION = parser.parse_args().version
    if VERSION != 'v01':
        ROOT = ROOT.with_name(f'確認版_{VERSION}_20261210')
        TAG = f'quiet-origins-ep021-{VERSION}-20261210'
        RECORD = ROOT/'records/sharing.json'
    manifest=read(ROOT/'records/final_manifest.json')
    assert len(manifest)==8 and len({item['name'] for item in manifest})==8
    paths=[]
    for item in manifest:
        path=ROOT/'deliverables'/item['name']
        assert path.parent==ROOT/'deliverables' and path.stat().st_size==item['bytes'] and sha(path)==item['sha256']
        paths.append(path)
    share(paths)
