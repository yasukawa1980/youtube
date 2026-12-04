"""Verify each EP018 v02 asset by private draft release ID."""
import sys
from wom18_v02_layout import OUT,RECORD
from wom18_voice import read
import wom17_delivery as delivery

TAG='quiet-origins-ep018-v02-20261204'
STATE=RECORD/'sharing.json'

def draft():
    ep=delivery.ENDPOINT
    if STATE.exists():
        r=delivery.api([f"{ep}/{read(STATE)['release_id']}"])
    else:
        r=next((r for r in delivery.api([f'{ep}?per_page=100']) if r['tag_name']==TAG),None)
        if r is None:
            r=delivery.api(['--method','POST',ep,'--input','-'],{
                'tag_name':TAG,'target_commitish':'bgm/production','draft':True,
                'name':'Quiet Origins 第18話「バイキングは本当に角のある兜をかぶっていたのか」確認版v02',
                'body':'本人確認用。英日1080p・英語4K・字幕入り英日・検品資料。取得案内は制作ブランチの第18話v02 READMEに記載。'})
    assert r['draft'] and r['tag_name']==TAG
    delivery.assert_anonymous_hidden(f"{ep}/{r['id']}")
    return r

def main():
    delivery.TAG=TAG
    delivery.RECORD=STATE
    delivery.draft=draft
    paths=[OUT/name for name in sys.argv[1:]]
    assert all(p.parent==OUT and p.is_file() and p.name.startswith('EP018_') for p in paths)
    delivery.share(paths,final=len(paths)==8)

if __name__=='__main__':main()
