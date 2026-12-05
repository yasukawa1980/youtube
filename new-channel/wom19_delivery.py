"""Share EP019 review artifacts through a private draft and verify downloaded bytes."""
import sys
from pathlib import Path
import wom17_delivery as delivery
from wom19_voice import ROOT, read, save

TAG = 'quiet-origins-ep019-v01-20261205'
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
                'name':'Quiet Origins 第19話「除夜の鐘は、なぜ108回つくのか」確認版v01',
                'body':'制作確認用。添付の内容・検証状況は制作ブランチの第19話取得案内に記録。'})
    assert release['draft'] is True and release['tag_name'] == TAG
    delivery.assert_anonymous_hidden(f"{endpoint}/{release['id']}")
    return release


def share(paths):
    delivery.TAG = TAG
    delivery.RECORD = RECORD
    delivery.draft = draft
    for p in paths:
        assert p.is_file() and ROOT in p.resolve().parents and p.name.startswith('EP019_')
    delivery.share(paths, final=True)


if __name__ == '__main__':
    share([Path(p) for p in sys.argv[1:]])
