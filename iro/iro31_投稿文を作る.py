"""IRO31 の投稿文一式（Claude 2026-12-27）。貼り付け用は iro/ と Mac の 投稿用/ に同じものを置く。
章は場面の変わり目の4つ（扉のぶんを足し、秒を切り上げる）。★効能は書かない。マリンバ・カリンバは耳で未確認なので楽器名に書かない。
"""
import importlib.util, math, shutil
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('v30', R / 'iro31_映像を組む.py'); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
KIT = R / 'IRO31_窓をあけて片づけ日和_貼り付け用'; KIT.mkdir(exist_ok=True); MAC = v.OUT
SH = v.d.dur(v.d.MOVIE) + v.d.BREATH; cs, _ = v.cuts()
ts = lambda x: '%d:%02d' % divmod(math.ceil(x), 60)
T = ['0:00'] + [ts(SH + c + v.XF / 2) for c in cs]
ja = '\n'.join(f'{t} {n}' for t, n in zip(T, ['窓を全部あける', '床を掃く', '庭でクッションに風をあてる', '片づいた部屋でひと休み']))
en = '\n'.join(f'{t} {n}' for t, n in zip(T, ['Opening every window', 'Sweeping the floor', 'Airing the cushions in the garden', 'A quiet break in a tidy room']))
tj = '【ケルト音楽】窓をあけて、片づけ日和。｜家事BGM 1時間 掃除・片付け・朝の作業用BGM'
te = '1 Hour Happy Celtic Music for Cleaning & Tidying | Bright Acoustic Instrumentals | Open the Windows'
assert len(tj) <= 100 and len(te) <= 100
H = '#家事BGM #ケルト音楽 #作業用BGM'
dj = f'''窓を全部あけて、片づけをはじめる朝に。明るいケルト音楽の、1時間の家事BGMです。

窓をあけて、床を掃いて、庭でクッションに風をあてて、片づいた部屋でひと休み。
どの場面にも、青空が広がっています。
となりには、いつものゴールデンレトリバー。

笛やフィドル、アコースティックギターの軽やかな音に、やさしい太鼓とタンバリン。
ケルト音楽ふうのオリジナル曲を、16曲つないで流します。
1時間のあいだ、同じ曲は二度出てきません。歌は入っていません。

掃除、片づけ、洗いもの、朝の作業のおともにどうぞ。

── 章 ──
{ja}

{H}'''
de = f'''Open every window and start tidying up: one hour of bright, happy Celtic-style music for the house.

Opening the windows, sweeping the floor, airing cushions in the garden, and a quiet break in a tidy room.
There is blue sky in every scene, and a golden retriever close by.

Light whistles and flutes, fiddle and acoustic guitar, with soft hand drums and tambourine.
Sixteen original Celtic-style instrumentals. No track repeats in the full hour. No vocals.

For cleaning, tidying, washing up, or a morning at your desk.

── Chapters ──
{en}'''


def short(a, b, c): return f'【タイトル】\n{a}🍀 家事BGM #shorts\n\n【説明】\n{b}\n{c}\n\n家事BGM 1時間（明るいケルト音楽・全16曲）の本編は、関連動画からどうぞ。\n\n#家事BGM #ケルト音楽 #shorts\n\n【関連動画】本編 IRO31 を公開後に設定'


F = {'00_説明文_これを貼る.txt': dj + '\n\n── English ──\n\n' + de, '01_タイトル_日本語.txt': tj, '02_タイトル_英語.txt': te, '03_章立て_日本語.txt': ja, '04_章立て_英語.txt': en,
     '05_説明文_日本語.txt': dj, '06_説明文_英語.txt': de, '07_ハッシュタグ.txt': H,
     '08_タグ.txt': '家事BGM, ケルト音楽, 掃除 BGM, 片付け BGM, 作業用BGM, 朝の音楽, 朝BGM, 料理 BGM, 明るいBGM, アコースティック, フィドル, 1時間, インストゥルメンタル, 青空, 犬, ゴールデンレトリバー, celtic music, cleaning music, happy celtic music, tidying music, acoustic instrumental, 1 hour music, IRO Sounds',
     '09_再生リスト_タイトル.txt': '☀️ Morning｜朝BGM（既存）', '10_英語ローカライズ_説明文.txt': te + '\n\n' + de,
     '13_ショートA_床を掃く.txt': short('窓をあけて、片づけ日和。', 'まずは床から。風が気持ちいい朝です。', 'Open the windows. Start with the floor.'),
     '14_ショートB_ひと休み.txt': short('片づいた部屋で、ひと休み。', '一杯の水と、よく晴れた空。', 'A glass of water in a tidy room.'),
     '00_使い方.txt': '★予約は本人の指示の後。本編・ショート2本・サムネは Mac の 投稿用 フォルダ。\nIRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n公開案：本編 1/16（土）10:00、ショート 1/17・1/18 各12:00（未確定。予約前にその日の本数を照合）。'}
for k, x in F.items():
    (KIT / k).write_text(x + '\n'); shutil.copy2(KIT / k, MAC / k)
print(len(F), '件 題', len(tj), len(te), 'タグ', len(F['08_タグ.txt'])); print(ja)
