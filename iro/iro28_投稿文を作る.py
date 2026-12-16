"""IRO28 の投稿文一式を作る（Claude 2026-12-16。iro27_投稿文を作る.py を写した）。

章は作業と休憩の始まり12か所（IRO01 と同じ）。時刻は扉ムービーの分（長さ＋間）を足して、秒を切り上げる（0:00 は扉から）。
貼り付け用は iro/IRO28_冬休みここで取り戻す_貼り付け用/ と Mac の 投稿用/ に同じものを置く。
★説明文の楽器名は Suno の指定どおり（判定器での確認結果は iro28_テーマ設計.md）。
★効能（集中力が上がる等）は書かない。「冬休み」「共通テスト」「資格」は利用場面として説明文に1回ずつ。
"""
import math, shutil, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIT = ROOT / 'IRO28_冬休みここで取り戻す_貼り付け用'; KIT.mkdir(exist_ok=True)
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Study/28_冬休みここで取り戻す/投稿用')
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

title_ja = '冬休み、ここで取り戻す。｜ポモドーロタイマー 3時間 25分×6 勉強用BGM 冬休み Lo-fi'
title_en = '3 Hour Pomodoro Timer 25/5 ×6 | Sunny Winter Break Study Lo-fi | Catch Up This Winter Break'
assert len(title_ja) <= 100 and len(title_en) <= 100
tags_hash = '#勉強用BGM #作業用BGM #集中BGM'
desc_ja = ('25分の作業と5分の休憩を6回。3時間ぶんのポモドーロです。\n'
           '冬晴れの午前10時から午後1時まで。日の差す部屋の机で、遅れていたところを取り戻すまで。\n\n'
           '画面の上の隅に残り時間を出しています。\n'
           '作業の25分はLo-fiのビート、休憩の5分はビートのない静かな曲に変わります。\n'
           '切り替わりには小さなチャイムが鳴ります（休憩へは下がる2音、作業へは上がる2音）。\n\n'
           'ローズ（電気ピアノ）、ミュートのトランペット、ジャズギター、チェンバロ、オーボエ、スティールパン。\n'
           '主役の楽器が違う曲を7曲ずつ入れ替えながら流します。休憩はオートハープとライアーのやわらかい和音です。\n'
           '3時間のあいだ、同じ曲は二度出てきません。歌や人の声は入っていません。\n\n'
           '1回終わるごとに、机の上の参考書の山が少しずつ低くなり、窓からの日差しは高くなっていきます。\n'
           '足もとでは、ゴールデンレトリバーが日だまりで眠っています。\n'
           '冬休みの宿題や共通テスト前の追い込み、資格の勉強のおともにどうぞ。\n\n'
           '── 章 ──\n' + '\n'.join(ch_ja) + '\n\n' + tags_hash)
desc_en = ('Six rounds of 25 minutes of focus and 5 minutes of rest — a three-hour Pomodoro session.\n'
           'A sunny winter morning, from 10 a.m. to 1 p.m., at a desk in a sunlit room — catching up on everything that fell behind.\n\n'
           'A countdown timer is shown in the top corner.\n'
           'Focus rounds play lo-fi beats; breaks switch to quiet, beatless music.\n'
           'A soft chime marks each change (two falling notes into a break, two rising notes back to focus).\n\n'
           'Rhodes electric piano, muted trumpet, jazz guitar, harpsichord, oboe and steelpan — the tracks rotate between different lead instruments.\n'
           'Breaks feature gentle autoharp and lyre chords.\n'
           'No track repeats in the full three hours. No vocals.\n\n'
           'With each round, the stack of books on the desk gets a little lower, and the winter sun climbs higher.\n'
           'At her feet, a golden retriever sleeps in a patch of sunlight.\n\n'
           '── Chapters ──\n' + '\n'.join(ch_en))

S = {'A': ('冬休み、ここで取り戻す。', '午前10時。日だまりの机で、今日の1回目。', 'Catching up, right here this winter break.'),
     'B': ('ここから、あと4回。', '窓辺に、冬の日差しと鉢植え。2回終わって、まだ午前11時。', 'Four more rounds to go.'),
     'C': ('ココア1杯ぶん、休憩。', '休憩の5分。ココアを両手に、窓の外の青空をながめる。', 'A break, just long enough for one cocoa.'),
     'D': ('午前の分、おわり。', '最後の1つにチェックして、のびをひとつ。相棒は日だまりで夢の中。', "That's the morning done.")}
short = {t: f'【タイトル】\n{a}☀️ ポモドーロ #shorts\n\n【説明】\n{b}\n{c}\n\n冬休みの勉強・作業用BGM（ポモドーロ 25分×6・3時間）の本編は、関連動画からどうぞ。\n\n#勉強用BGM #ポモドーロ #shorts\n\n【関連動画】本編 IRO28 を公開後に設定'
         for t, (a, b, c) in S.items()}

files = {
    '01_タイトル_日本語.txt': title_ja,
    '02_タイトル_英語.txt': title_en,
    '03_章立て_日本語.txt': '\n'.join(ch_ja),
    '04_章立て_英語.txt': '\n'.join(ch_en),
    '05_説明文_日本語.txt': desc_ja,
    '06_説明文_英語.txt': desc_en,
    '07_ハッシュタグ.txt': tags_hash,
    '08_タグ.txt': '勉強用BGM, 作業用BGM, 集中BGM, ポモドーロ, ポモドーロタイマー, タイマー付き, 3時間, Lo-fi, ローファイ, 冬休み, 冬晴れ, 昼, 日差し, 共通テスト, 資格勉強, 犬, ゴールデンレトリバー, pomodoro timer, pomodoro 25/5, study timer, 3 hour timer, study with me, lofi study, winter break study, focus music, IRO Sounds',
    '09_再生リスト_タイトル.txt': '📚 Study / Focus｜勉強・作業用BGM（既存）',
    '10_英語ローカライズ_説明文.txt': title_en + '\n\n' + desc_en,
    '13_ショートA_ここで取り戻す.txt': short['A'], '14_ショートB_あと4回.txt': short['B'], '15_ショートC_ココア.txt': short['C'], '16_ショートD_午前の分おわり.txt': short['D'],
}
files['00_説明文_これを貼る.txt'] = desc_ja + '\n\n── English ──\n\n' + desc_en
files['00_使い方.txt'] = ('★作成まで（12/16 本人「公開や送信はせず、作成まで」）。予約は本人の通し視聴と指示の後。本編・ショート4本・サムネ（本編用と、ショート1本ずつの縦）は Mac の 投稿用 フォルダ。\n'
                        'IRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n再生リストは 09（既存）。公開案は12/26（土）10時・ショート案は12/27〜28（未確定）。\n'
                        'IRO の公開は本編＋ショートで1日3本まで・ショートは1日2本まで。予約前にその日の IRO Sounds の本数を合算して照合する。')
for k, v in files.items():
    (KIT / k).write_text(v + '\n')
    if MAC.exists(): shutil.copy2(KIT / k, MAC / k)
print(len(files), '件', '題', len(title_ja), len(title_en), '字'); print('\n'.join(ch_ja))
