"""Write the frame comparison, package v02 QC evidence and index the private draft."""
import argparse
import shutil
from zipfile import ZipFile, ZIP_DEFLATED

from wom21_revision_v02 import V01, ROOT, OUT, KEY, SETS, master, subtitle_path
from wom21_voice import HERE, read, save, sha

REPORT = 'wom21_制作結果_v02_20261210.md'
RECORD = ROOT/'records'
VERSIONS = [('英語1080p',master('en',1)),('英語4K',master('en',2)),
            ('日本語1080p',master('ja',1)),('英語字幕入り',subtitle_path(master('en',1))),
            ('日本語字幕入り',subtitle_path(master('ja',1)))]


def timecode(frame):
    minute,seconds = divmod(frame/30,60)
    return f'{int(minute)}:{seconds:06.3f}'


def report():
    lines = ['# Quiet Origins 第21話「クリスマスツリーは、どこから来たのか」確認版v02','',
             'P07の1654年刊ダンハウアー『カテキズムのミルク』第5部 p.649（T07-A）の右端を修正した。制作ブランチの起点は `f1bce974`。[本人承認済みの修正依頼](https://github.com/yasukawa1980/youtube/blob/f1bce974/new-channel/wom21_修正依頼_v02_20261210.md)','',
             '## 紙面と赤い囲み','',
             '原寸2000×2393 pxの左上を原点とし、切り出しは左0、上0、右1656、下2393（右・下は含まない）。右端344 pxを原寸から落としてから全フレームを描画した。最初の2秒の全頁表示、移動中の画面、寄った後の静止表示に同じ原版を使った。','',
             '英語版は2:33前後、日本語版は2:36前後で寄った画面を確認できる。','',
             '| 該当語 | 原寸の囲み（左・上・右・下） |','|---|---|',
             '| Weyhnacht-Baum oder Tannen-Baum | 608, 1469, 1314, 1522 |',
             '| Kinderspiel | 527, 1603, 727, 1654 |','']
    for lang,scale in SETS:
        shot = next(s for s in read(ROOT/lang/f'records/render_shots_{scale}.json') if s['key']==KEY)
        factor = max(shot['viewport']/cam[2] for _,cam in shot['camera_nodes'])
        assert factor <= 1
        lines.append(f'- {lang} {1080*scale}p はフレーム {shot["start"]}〜{shot["end"]-1}。最大倍率 {factor:.4f} 倍。')
    lines += ['', '英日1080pと英4Kの完成動画から各5枚を抽出。先頭・中央・末尾の全景と、該当語が赤枠に入った等倍の切り出しをQA ZIPの `review/` に収録した。','','## 完成動画の検証','',
              '各言語のv01ショットと音声のSHA-256を組み立て記録と照合し、T07-Aだけを描き直した。通常3版は17ショットを個別に復号し、1つのエンコーダーに順に入力。字幕入り英日はv01の字幕と描画設定で作成した。最終多重化では未修正区間のv01映像サンプルを再利用し、予測参照がカットをまたぐ端数区間は第18話と同じ可逆処理で復元した。','',
              '| 版 | 総尺 | 総フレーム | T07-A以外の全画素一致 | LUFS | dBTP | ED開始 | 全編復号警告 |',
              '|---|---:|---:|---:|---:|---:|---:|---:|']
    qlist=[]
    for label,path in VERSIONS:
        q = read(RECORD/(path.stem+'.json'));qlist.append(q)
        assert q['sha256']==sha(path)
        rest=[s for s in q['shots'] if s['shot']!=KEY]
        assert len(rest)==16 and all(s['equal']==s['frames'] for s in rest)
        n=sum(s['frames'] for s in rest)
        lines.append(f"| {label} | {timecode(q['frames'])} | {q['frames']} | {n}/{n} | {q['LUFS']} | {q['dBTP']} | {timecode(q['endcard_frame'])} | {q['decode_warnings']} |")
    lines += ['', '比較元のv01配布物8点はv01 Draftからの再取得記録とSHA-256が一致。v01とv02を全編復号し、同一時刻の各フレームのY・Cb・Cr全画素をSHA-256で照合した。AACはパケットの内容・時刻・長さが全5本でv01と一致。総尺、フレーム数、LUFS、dBTP、EDの開始フレームも各版で一致した。','',
              '### ショット別の一致フレーム数','',
              '| ショット | '+' | '.join(n for n,_ in VERSIONS)+' |','|---|---:|---:|---:|---:|---:|']
    for rows in zip(*[q['shots'] for q in qlist]):
        assert len({s['shot'] for s in rows})==1
        lines.append('| '+rows[0]['shot']+' | '+' | '.join(f"{s['equal']}/{s['frames']}" for s in rows)+' |')
    lines+=['','音声・字幕のZIPとサムネ・投稿情報のZIPはそれぞれv01とSHA-256が一致。ZIP内部の原ファイル名にはv01表記を保持した。T10-Lは使用していない。','']
    return '\n'.join(lines)


def pack():
    baseline = read(V01/'records/final_manifest.json')
    released = read(V01/'records/sharing.json')
    digests = {r['name']: r['sha256'] for r in released['assets'] if r['rest_download_verified']}
    assert released['status']=='verified' and len(baseline)==len(digests)==8
    for r in baseline:
        path = V01/'deliverables'/r['name']
        assert path.stat().st_size==r['bytes'] and sha(path)==r['sha256']==digests[path.name]
    summary = report()
    (RECORD/'technical_review.md').write_text(summary)
    files=[p for _,p in VERSIONS]
    for group in ('audio_and_subtitles','thumbnails_and_metadata'):
        path = OUT/f'EP021_{group}_v02.zip'
        assert sha(path)==sha(V01/'deliverables'/path.name.replace('v02','v01'))
        files.append(path)
    qa = OUT/'EP021_QA_records_v02.zip'
    with ZipFile(qa,'w',ZIP_DEFLATED,compresslevel=3) as z:
        for p in sorted([RECORD/'technical_review.md',*RECORD.glob('EP021_*.json'),*(ROOT/'review').rglob('*.png')]):
            z.write(p,p.relative_to(ROOT).as_posix())
    with ZipFile(qa) as z:
        assert z.testzip() is None and len([p for p in z.namelist() if p.endswith('.png')])==15
    files.append(qa)
    save(RECORD/'final_manifest.json',[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in files])


def finish():
    state=read(RECORD/'sharing.json')
    files=read(RECORD/'final_manifest.json')
    assert state['draft'] and state['status']=='verified'
    assert {r['name']:r['sha256'] for r in state['assets'] if r['rest_download_verified']}=={r['name']:r['sha256'] for r in files}
    text=(RECORD/'technical_review.md').read_text().replace(
        '英日1080pと英4Kの完成動画から各5枚を抽出。',
        '英日1080pと英4Kで、物差しとグレースケールが最初の全頁表示からショット末尾まで画面に入らず、2つの赤枠が指定語に掛かることを確認した。完成動画から各5枚を抽出。')
    text+='\n## 保存・取得先\n\n共有時は制作中に入った別件の更新を含む `304a24c5` を親とした。\n\n'
    text+=f"ESD-02は `{OUT}`。新規の非公開Draft Release（ID {state['release_id']}）から8点を再取得し、全ファイルのサイズとSHA-256が一致。分割取得には1 MiBごとの連続した範囲を使い、先頭から末尾まで順にハッシュを計算した。認証なしの取得は404。[GitHubで確認版v02を開く]({state['release_url']})\n\n"
    text+='| ファイル | バイト | SHA-256 |\n|---|---:|---|\n'
    for r in files:
        text+=f"| {r['name']} | {r['bytes']} | `{r['sha256']}` |\n"
    (HERE/REPORT).write_text(text)
    shutil.copyfile(HERE/REPORT,ROOT/REPORT)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('step',choices=['pack','finish'])
    {'pack':pack,'finish':finish}[p.parse_args().step]()
