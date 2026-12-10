"""Compare the five release masters directly with v02 and package the review evidence."""
import argparse
from zipfile import ZipFile, ZIP_DEFLATED
from wom21_revision_v03 import V02, ROOT, OUT, CROP, KEY, master, subtitle_path
from wom21_revision_v02 import SETS
from wom21_v02_qc import compare, frame_hashes
from wom21_v02_package import timecode
from wom21_voice import read, save, sha

RECORD = ROOT / 'records'


def video_pairs():
    for lang, scale in SETS:
        for sub in ([False, True] if scale == 1 else [False]):
            prev, cur = master(lang, scale, V02), master(lang, scale)
            if sub:
                prev, cur = subtitle_path(prev), subtitle_path(cur)
            yield lang, scale, sub, prev, cur


def pack():
    files = []
    lines = ['# Quiet Origins 第21話 確認版v03', '',
             'P07の1654年刊本（T07-A、p.649）は、原寸2000×2393 pxの左上を原点として、'
             '横0〜1655、縦0〜2231の範囲を使用した。v02と同じ右344 pxと、下161 pxを除いた。'
             '下の切断位置は印刷枠より下にある紙の余白内に置いた。', '',
             'v02のカメラの軌道と表示時刻を使用。元画像上の囲み（左、上、右、下）は '
             'Weyhnacht-Baum oder Tannen-Baum が (608, 1469, 1314, 1522)、'
             'Kinderspiel が (527, 1603, 727, 1654)。', '',
             '## 照合結果', '',
             '| 完成版 | 総尺 | フレーム | P07以外の16ショットの全画素一致 | LUFS | dBTP | ED開始 | 復号警告 |',
             '|---|---:|---:|---:|---:|---:|---:|---:|']
    records = []
    for lang, scale, sub, prev, cur in video_pairs():
        q = read(RECORD / (cur.stem + '.json'))
        assert q['sha256'] == sha(cur)
        other = [s for s in q['shots'] if s['shot'] != KEY]
        assert len(other) == 16 and all(s['equal'] == s['frames'] for s in other)
        n = sum(s['equal'] for s in other)
        label = f"{'英語' if lang == 'en' else '日本語'} {1080*scale}p" + (' 字幕入り' if sub else '')
        lines.append(f"| {label} | {timecode(q['frames'])} | {q['frames']} | {n}/{n} | "
                     f"{q['LUFS']} | {q['dBTP']} | {timecode(q['endcard_frame'])} | {q['decode_warnings']} |")
        records.append((label, q))
        files.append(cur)
    lines += ['', '同じ時刻の復号フレームをY・Cb・Cr全画素のSHA-256で照合。'
              '全5本で音声AACの全パケット（内容・時刻・長さ）、総尺、ストリーム情報がv02と一致。'
              '英日とも字幕、単体音声、サムネ、投稿情報はv02からバイト単位で照合した。', '',
              '| ショット | ' + ' | '.join(label for label, _ in records) + ' |',
              '|---|' + '---:|' * len(records)]
    for group in zip(*(q['shots'] for _, q in records), strict=True):
        assert len({s['shot'] for s in group}) == 1
        lines.append('| ' + group[0]['shot'] + ' | ' + ' | '.join(
            f"{s['equal']}/{s['frames']}" for s in group) + ' |')
    lines += ['', '## 紙面の確認', '']
    for lang, scale in SETS:
        filename = f'records/render_shots_{scale}.json'
        shot, = [s for s in read(ROOT / lang / filename) if s['key'] == KEY]
        old, = [s for s in read(V02 / lang / filename) if s['key'] == KEY]
        assert shot['camera_nodes'] == old['camera_nodes'] and tuple(shot['source_crop']) == CROP
        factor = max(shot['viewport'] / cam[2] for _, cam in shot['camera_nodes'])
        assert factor <= 1
        lines.append(f"- {lang} {1080*scale}p の対象はフレーム {shot['start']}〜{shot['end']-1}。最大倍率 {factor:.4f} 倍。")
    lines += ['', 'QA ZIPの review/ に、完成動画から抽出した先頭・中央・末尾と2つの囲みの画像を英日1080p・英4K別に収録。'
              'records/ に各版のショット別フレーム比較と音声の照合値を収録。', '']
    summary = RECORD / 'technical_review.md'
    summary.write_text('\n'.join(lines))
    for group in ('audio_and_subtitles', 'thumbnails_and_metadata'):
        bundle = OUT / f'EP021_{group}_v03.zip'
        assert sha(bundle) == sha(V02 / 'deliverables' / bundle.name.replace('_v03', '_v02'))
        files.append(bundle)
    qa = OUT / 'EP021_QA_records_v03.zip'
    images = sorted((ROOT / 'review').rglob('*.png'))
    assert len(images) == 15
    with ZipFile(qa, 'w', ZIP_DEFLATED, compresslevel=3) as z:
        for path in [summary, *sorted(RECORD.glob('EP021_*.json')), *images]:
            z.write(path, path.relative_to(ROOT))
    with ZipFile(qa) as z:
        assert z.testzip() is None
    files.append(qa)
    save(RECORD / 'final_manifest.json', [dict(name=p.name, bytes=p.stat().st_size, sha256=sha(p)) for p in files])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['baseline', 'check', 'pack'])
    parser.add_argument('lang', nargs='?', choices=['en', 'ja'])
    parser.add_argument('scale', nargs='?', type=int, choices=[1, 2])
    args = parser.parse_args()
    if args.mode == 'pack':
        pack()
    else:
        assert args.lang and args.scale
        for lang, scale, sub, prev, cur in video_pairs():
            if (lang, scale) == (args.lang, args.scale):
                if args.mode == 'baseline':
                    frame_hashes(prev, ROOT)
                else:
                    compare(prev, cur, lang, scale, sub, ROOT, CROP)
