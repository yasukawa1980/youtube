"""IRO29 の投稿文一式を作る（Claude 2026-12-20。iro28 版を写した）。

章は作業と休憩の始まり12か所（IRO01 と同じ）。時刻は扉ムービーの分（長さ＋間）を足して、秒を切り上げる（0:00 は扉から）。
貼り付け用は iro/IRO29_新しいノートの1ページ目_貼り付け用/ と Mac の 投稿用/ に同じものを置く。
★説明文の楽器名は Suno の指定どおり（判定器での確認結果は iro29_テーマ設計.md）。
★効能（集中力が上がる等）は書かない。年始に限らず使えるように「正月」「新年」を書かない。
"""
import math, shutil, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIT = ROOT / 'IRO29_新しいノートの1ページ目_貼り付け用'; KIT.mkdir(exist_ok=True)
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目/投稿用')
spec = importlib.util.spec_from_file_location('door', ROOT.parent / 'bgm/IRO/irokit/扉ムービーを入れる.py'); door = importlib.util.module_from_spec(spec); spec.loader.exec_module(door)
SHIFT = door.dur(door.MOVIE) + door.BREATH        # 本編の 0秒が扉入りで何秒目か
FOCUS, BREAK, BLOCKS = 1500, 300, 6


def ts(s):
    s = int(math.ceil(s)); h, m, x = s // 3600, s % 3600 // 60, s % 60
    return f'{h}:{m:02d}:{x:02d}' if h else f'{m}:{x:02d}'


ch_ja, ch_en = [], []
for b in range(BLOCKS):
    t0 = b * (FOCUS + BREAK)
    ch_ja += [f'{"0:00" if b == 0 else ts(SHIFT + t0)} 作業 {b + 1}／{BLOCKS}', f'{ts(SHIFT + t0 + FOCUS)} 休憩 {b + 1}']
    ch_en += [f'{"0:00" if b == 0 else ts(SHIFT + t0)} Focus {b + 1}/{BLOCKS}', f'{ts(SHIFT + t0 + FOCUS)} Break {b + 1}']

title_ja = '新しいノートの、1ページ目。｜ポモドーロタイマー 3時間 25分×6 勉強用BGM 朝 Lo-fi'
title_en = '3 Hour Pomodoro Timer 25/5 ×6 | Fresh Morning Study Lo-fi | First Page of a New Notebook'
assert len(title_ja) <= 100 and len(title_en) <= 100
tags_hash = '#勉強用BGM #作業用BGM #集中BGM'
desc_ja = ('25分の作業と5分の休憩を6回。3時間ぶんのポモドーロです。\n'
           '晴れた朝の8時から11時まで。白紙のノートを開いて、最初の見開きが埋まるまで。\n\n'
           '画面の上の隅に残り時間を出しています。\n'
           '作業の25分はLo-fiのビート、休憩の5分はビートのない静かな曲に変わります。\n'
           '切り替わりには小さなチャイムが鳴ります（休憩へは下がる2音、作業へは上がる2音）。\n\n'
           'ウクレレ、オカリナ、アコーディオン、バンジョー、フレットレスベース、オルゴール。\n'
           '主役の楽器が違う曲を7曲ずつ入れ替えながら流します。休憩はシンギングボウルとリコーダーのやわらかい響きです。\n'
           '3時間のあいだ、同じ曲は二度出てきません。歌や人の声は入っていません。\n\n'
           '1回終わるごとに、ノートの文字が少しずつ増え、窓からの朝日が高くなっていきます。\n'
           '足もとでは、ゴールデンレトリバーが日だまりで眠っています。\n'
           '新しい教科書の1章目、資格の勉強、習いごとや新学期のはじまりにどうぞ。\n\n'
           '── 章 ──\n' + '\n'.join(ch_ja) + '\n\n' + tags_hash)
desc_en = ('Six rounds of 25 minutes of focus and 5 minutes of rest — a three-hour Pomodoro session.\n'
           'A clear morning, from 8 to 11 a.m.: open a blank notebook and stay until the first two pages are full.\n\n'
           'A countdown timer is shown in the top corner.\n'
           'Focus rounds play lo-fi beats; breaks switch to quiet, beatless music.\n'
           'A soft chime marks each change (two falling notes into a break, two rising notes back to focus).\n\n'
           'Ukulele, ocarina, accordion, banjo, fretless bass and music box — the tracks rotate between different lead instruments.\n'
           'Breaks feature singing bowls and a soft recorder ensemble.\n'
           'No track repeats in the full three hours. No vocals.\n\n'
           'With each round, a little more writing appears in the notebook, and the morning sun climbs higher.\n'
           'At her feet, a golden retriever sleeps in a patch of sunlight.\n\n'
           '── Chapters ──\n' + '\n'.join(ch_en))

S = {'A': ('新しいノートの、1ページ目。', '朝8時。まだ何も書いていない見開きに、最初の1行。', 'The first page of a new notebook.'),
     'B': ('つぎの1冊ぶん、空けてある。', '使い終えたノートの横に、ちょうど1冊ぶんのすき間。', 'Room on the shelf for one more notebook.'),
     'C': ('1ページ書いたら、ひと息。', '休憩の5分。席を立ったすきに、相棒は日だまりで夢の中。', 'One page down. Time for a breather.'),
     'D': ('見開き、埋まった。', '最後の行まで書いて、鉛筆を置く。相棒もちょうど目を覚ましたところ。', 'Two pages, all filled in.')}
short = {t: f'【タイトル】\n{a}📓 ポモドーロ #shorts\n\n【説明】\n{b}\n{c}\n\n朝の勉強・作業用BGM（ポモドーロ 25分×6・3時間）の本編は、関連動画からどうぞ。\n\n#勉強用BGM #ポモドーロ #shorts\n\n【関連動画】本編 IRO29 を公開後に設定'
         for t, (a, b, c) in S.items()}

files = {
    '01_タイトル_日本語.txt': title_ja,
    '02_タイトル_英語.txt': title_en,
    '03_章立て_日本語.txt': '\n'.join(ch_ja),
    '04_章立て_英語.txt': '\n'.join(ch_en),
    '05_説明文_日本語.txt': desc_ja,
    '06_説明文_英語.txt': desc_en,
    '07_ハッシュタグ.txt': tags_hash,
    '08_タグ.txt': '勉強用BGM, 作業用BGM, 集中BGM, ポモドーロ, ポモドーロタイマー, タイマー付き, 3時間, Lo-fi, ローファイ, 朝, 朝活, 新しいノート, 日差し, 新学期, 資格勉強, 犬, ゴールデンレトリバー, pomodoro timer, pomodoro 25/5, study timer, 3 hour timer, study with me, lofi study, morning study, focus music, IRO Sounds',
    '09_再生リスト_タイトル.txt': '📚 Study / Focus｜勉強・作業用BGM（既存）',
    '10_英語ローカライズ_説明文.txt': title_en + '\n\n' + desc_en,
    '13_ショートA_1ページ目.txt': short['A'], '14_ショートB_つぎの1冊.txt': short['B'], '15_ショートC_ひと息.txt': short['C'], '16_ショートD_見開き.txt': short['D'],
}
files['00_説明文_これを貼る.txt'] = desc_ja + '\n\n── English ──\n\n' + desc_en
files['00_使い方.txt'] = ('★予約は本人の通し視聴と指示の後。本編・ショート4本・サムネ（本編用と、ショート1本ずつの縦）は Mac の 投稿用 フォルダ。\n'
                        'IRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n再生リストは 09（既存）。公開案は1/2（土）10時・ショート案は1/3〜4（未確定）。\n'
                        'IRO の公開は本編＋ショートで1日3本まで・ショートは1日2本まで。予約前にその日の IRO Sounds の本数を合算して照合する。')
for k, v in files.items():
    (KIT / k).write_text(v + '\n')
    if MAC.exists(): shutil.copy2(KIT / k, MAC / k)
print(len(files), '件', '題', len(title_ja), len(title_en), '字'); print('\n'.join(ch_ja))
