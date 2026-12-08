"""IRO27 の投稿文一式を作る（Claude 2026-12-08。iro27_投稿文を作る.py を写した）。

章は作業と休憩の始まり12か所（IRO01 と同じ）。時刻は扉ムービーの分（長さ＋間）を足して、秒を切り上げる（0:00 は扉から）。
貼り付け用は iro/IRO27_年内に終わらせる_貼り付け用/ と Mac の 投稿用/ に同じものを置く。
★説明文の楽器名は Suno の指定どおり（判定器での確認結果は iro27_テーマ設計.md）。
★効能（集中力が上がる等）は書かない。「受験」「仕事納め」は利用場面として説明文に1回ずつ。
"""
import math, shutil, importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent
KIT = ROOT / 'IRO27_年内に終わらせる_貼り付け用'; KIT.mkdir(exist_ok=True)
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Study/27_年内に終わらせる/投稿用')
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

title_ja = '年内に、終わらせる。｜ポモドーロタイマー 3時間 25分×6 勉強用BGM 年末 Lo-fi'
title_en = '3 Hour Pomodoro Timer 25/5 ×6 | Late Night Study Lo-fi | Finish It Before the Year Ends'
assert len(title_ja) <= 100 and len(title_en) <= 100
tags_hash = '#勉強用BGM #作業用BGM #集中BGM'
desc_ja = ('25分の作業と5分の休憩を6回。3時間ぶんのポモドーロです。\n'
           '12月の夜9時、屋根裏部屋の机で、今年のうちに片づけたいことを終わらせるまで。\n\n'
           '画面の上の隅に残り時間を出しています。\n'
           '作業の25分はLo-fiのビート、休憩の5分はビートのない静かな曲に変わります。\n'
           '切り替わりには小さなチャイムが鳴ります（休憩へは下がる2音、作業へは上がる2音）。\n\n'
           'クラリネット、ミュートのトロンボーン、オルガン、ハーモニカ、ヴィオラ、ペダルスチール・ギター。\n'
           '主役の楽器が違う曲を7曲ずつ入れ替えながら流します。休憩はやわらかい金管と木管の和音です。\n'
           '3時間のあいだ、同じ曲は二度出てきません。歌や人の声は入っていません。\n\n'
           '1回終わるごとに、机の上の書類の山が少しずつ低くなり、窓の外では雪が降りはじめて、屋根に積もっていきます。\n'
           '足もとでは、ゴールデンレトリバーがラグの上で眠っています。\n'
           '冬休みの宿題や受験の追い込み、仕事納めまでの片づけのおともにどうぞ。\n\n'
           '── 章 ──\n' + '\n'.join(ch_ja) + '\n\n' + tags_hash)
desc_en = ('Six rounds of 25 minutes of focus and 5 minutes of rest — a three-hour Pomodoro session.\n'
           'A late December night at a desk in a cozy attic room, getting the last tasks of the year done.\n\n'
           'A countdown timer is shown in the top corner.\n'
           'Focus rounds play lo-fi beats; breaks switch to quiet, beatless music.\n'
           'A soft chime marks each change (two falling notes into a break, two rising notes back to focus).\n\n'
           'Clarinet, muted trombone, organ, harmonica, viola and pedal steel guitar — the tracks rotate between different lead instruments.\n'
           'Breaks feature soft brass and woodwind chords.\n'
           'No track repeats in the full three hours. No vocals.\n\n'
           'With each round, the pile of papers on the desk gets a little smaller, and outside, snow begins to fall and settle on the rooftops.\n'
           'At her feet, a golden retriever sleeps on the rug.\n\n'
           '── Chapters ──\n' + '\n'.join(ch_en))

S = {'A': ('雪が降ってきた。年内、あと少し。', '夜10時。窓の外に、今年はじめての雪。', 'It started to snow. Almost done for the year.'),
     'B': ('みかん1個ぶん、休憩。', '休憩の5分。みかんをむきながら、窓の雪をながめる。', 'A break, just long enough for one mandarin.'),
     'C': ('屋根の上にも、積もってきた。', '見上げると、天窓のふちに雪。机のランプがあたたかい。', 'The snow is piling up on the roof, too.'),
     'D': ('終わった。おやすみ。', '最後の1つにチェック。相棒は、とっくに夢の中。', 'All done. Good night.')}
short = {t: f'【タイトル】\n{a}❄️ ポモドーロ #shorts\n\n【説明】\n{b}\n{c}\n\n年末の勉強・作業用BGM（ポモドーロ 25分×6・3時間）の本編は、関連動画からどうぞ。\n\n#勉強用BGM #ポモドーロ #shorts\n\n【関連動画】本編 IRO27 を公開後に設定'
         for t, (a, b, c) in S.items()}

files = {
    '01_タイトル_日本語.txt': title_ja,
    '02_タイトル_英語.txt': title_en,
    '03_章立て_日本語.txt': '\n'.join(ch_ja),
    '04_章立て_英語.txt': '\n'.join(ch_en),
    '05_説明文_日本語.txt': desc_ja,
    '06_説明文_英語.txt': desc_en,
    '07_ハッシュタグ.txt': tags_hash,
    '08_タグ.txt': '勉強用BGM, 作業用BGM, 集中BGM, ポモドーロ, ポモドーロタイマー, タイマー付き, 3時間, Lo-fi, ローファイ, 年末, 冬休み, 夜, 雪, 受験勉強, 犬, ゴールデンレトリバー, pomodoro timer, pomodoro 25/5, study timer, 3 hour timer, study with me, lofi study, late night study, focus music, IRO Sounds',
    '09_再生リスト_タイトル.txt': '📚 Study / Focus｜勉強・作業用BGM（既存）',
    '10_英語ローカライズ_説明文.txt': title_en + '\n\n' + desc_en,
    '13_ショートA_雪が降ってきた.txt': short['A'], '14_ショートB_みかん.txt': short['B'], '15_ショートC_天窓の雪.txt': short['C'], '16_ショートD_終わった.txt': short['D'],
}
files['00_説明文_これを貼る.txt'] = desc_ja + '\n\n── English ──\n\n' + desc_en
files['00_使い方.txt'] = ('本人の通し視聴の後に予約する。本編・ショート4本・サムネ（本編用と、ショート1本ずつの縦）は Mac の 投稿用 フォルダ。\n'
                        'IRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n再生リストは 09（既存）。公開は12/19（土）10時・ショートは12/20〜21の12時／21時。\n'
                        'IRO の公開は本編＋ショートで1日3本まで・ショートは1日2本まで。予約前にその日の IRO Sounds の本数を合算して照合する。')
for k, v in files.items():
    (KIT / k).write_text(v + '\n')
    if MAC.exists(): shutil.copy2(KIT / k, MAC / k)
print(len(files), '件', '題', len(title_ja), len(title_en), '字'); print('\n'.join(ch_ja))
