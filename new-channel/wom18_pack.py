"""Copy validated masters, package the review and record independent remote status."""
from pathlib import Path
import shutil,sys,zipfile
from wom18_voice import ROOT,HERE,read,save,sha
from wom18_report import REPORT,GUIDE,table
from wom18_delivery import share,draft
OUT=ROOT/'deliverables'
def archive(name,members):
    dest=OUT/f'EP018_{name}_v01.zip';tmp=dest.with_suffix('.part.zip')
    with zipfile.ZipFile(tmp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for file,label in sorted(members,key=lambda pair:pair[1]):z.write(file,label)
    with zipfile.ZipFile(tmp) as z:assert z.testzip() is None
    tmp.replace(dest)
    return dest
def videos():
    files=[]
    for lang,kind in [('en','technical_qc'),('en','technical_qc_4k'),('ja','technical_qc'),('en','subtitled_review'),('ja','subtitled_review')]:
        qc=read(ROOT/lang/f'records/{kind}.json');src=ROOT/lang/'deliverables'/qc['file'];dest=OUT/src.name
        assert sha(src)==qc['sha256']
        if 'motion' in qc:assert all(m['ratio'] and m['ratio']<=2.5 for m in qc['motion']),[(m['key'],m['ratio']) for m in qc['motion']]
        if not dest.exists() or sha(dest)!=qc['sha256']:
            tmp=dest.with_suffix('.copying');shutil.copy2(src,tmp);assert sha(tmp)==qc['sha256'];tmp.replace(dest)
        files.append(dest)
    return files
def pack():
    files=videos()
    for name,patterns,total in [('audio_and_subtitles',['*.srt','*.m4a','*.wav','*.txt'],9),('thumbnails_and_metadata',['*.jpg','*.md'],5)]:
        members=[(f,f.name) for pattern in patterns for f in OUT.glob(pattern)]
        assert len(members)==total,(name,members)
        files.append(archive(name,members))
    checks=[(ROOT/'records/technical_review.md','technical_review.md')]
    for lang in ('en','ja'):
        for folder,pattern in [('review','*.jpg'),('records','*.json')]:
            for f in (ROOT/lang/folder).glob(pattern):checks.append((f,str(f.relative_to(ROOT))))
    for f in (ROOT/'records').glob('*.json'):
        if f.name not in ['sharing.json','final_manifest.json']:checks.append((f,str(f.relative_to(ROOT))))
    proof=ROOT/'review/EP018_H11-A_citation.jpg';checks.append((proof,proof.name))
    files.append(archive('QA_records',checks))
    assert len(files)==8 and len(set(files))==8
    save(ROOT/'records/final_manifest.json',[dict(name=f.name,bytes=f.stat().st_size,sha256=sha(f)) for f in files])
    for pattern in ['EP018*.txt','EP018*.srt','EP018*.md']:
        for f in OUT.glob(pattern):shutil.copy2(f,GUIDE.parent/f.name)
def share_final():
    items=read(ROOT/'records/final_manifest.json')
    files=[OUT/i['name'] for i in items]
    share(files)
    remote=draft()
    rec=read(ROOT/'records/sharing.json')
    ids={x['asset_id'] for x in rec['assets'] if x['rest_download_verified']}
    assert {x['id'] for x in remote['assets']}==ids
    assert {x['name'] for x in remote['assets']} >= {f.name for f in files}
    rec['status']='verified';save(ROOT/'records/sharing.json',rec)
def guide():
    items=read(ROOT/'records/final_manifest.json');remote=read(ROOT/'records/sharing.json')
    cached={e['name']:e for e in remote['assets'] if e['rest_download_verified']}
    count=sum(i['name'] in cached and cached[i['name']]['sha256']==i['sha256'] for i in items)
    summary=f"完成8件のうち、Release IDを指定したREST再取得で照合済みは{count}件。"
    if count!=8:summary+=' この実行環境からGitHubに接続できず、完成分はSSDに保存。前回照合済みの添付は引用箇所と置換前音声の2件。'
    text=f"""# Quiet Origins 第18話 確認版v01 取得案内

完成ファイルの保存先　`{OUT}`。

本人試聴は `subtitled_review_1080p30.mp4` の英語版・日本語版。字幕なしの通常版は英語1080p・英語4K・日本語1080p。音声ZIPには各版に同期するSRT・WAV・M4A、固有名と年代の試聴時刻を収録。サムネA、英語版の章時刻を使った英日投稿情報、出典はメタデータZIPに収録。

[非公開Draft Release]({remote['release_url']})　ID `{remote['release_id']}`。{summary}

"""+table(['完成ファイル','バイト数','SHA-256','確認済みasset ID'],[(i['name'],i['bytes'],i['sha256'],cached.get(i['name'],{}).get('asset_id','SSDのみ')) for i in items])+f"\n\n[制作結果・検品表](../{REPORT.name})。\n"
    if count!=8:
        text+='\nGitの引き継ぎ用ファイルはSSDの `records/EP018_production_commits.bundle`。必要な基点は `797dda0a`、収録対象は第18話の今回の制作コミット。完成8件の一覧は `records/final_manifest.json`。接続回復後は既存DraftのID・非公開状態を確認し、同名の添付を二重登録せずREST再取得で照合する。\n'
    GUIDE.write_text(text);shutil.copy2(GUIDE,ROOT/'README.md')
if __name__=='__main__':{'pack':pack,'share':share_final,'guide':guide}[sys.argv[1]]()
