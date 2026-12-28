"""IRO34 の投稿文一式（Claude 2026-12-28）。貼り付け用は iro/ と Mac の 投稿用/ に同じものを置く。
章は場面の変わり目の4つ（扉のぶんを足し、秒を切り上げる）。★効能は書かない。主役の楽器は耳で未確認なので、どの楽器が主役かは断定しない。
"""
import importlib.util, math, shutil
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('v30', R / 'iro34_映像を組む.py'); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
KIT = R / 'IRO34_あけましていい天気_貼り付け用'; KIT.mkdir(exist_ok=True); MAC = v.OUT
SH = v.d.dur(v.d.MOVIE) + v.d.BREATH; cs, _ = v.cuts()
ts = lambda x: '%d:%02d' % divmod(math.ceil(x), 60)
T = ['0:00'] + [ts(SH + c + v.XF / 2) for c in cs]
ja = '\n'.join(f'{t} {n}' for t, n in zip(T, ['初日の出のあとの青空', 'お雑煮の朝ごはん', '近くの神社へ、初詣', '日だまりの縁側で、みかん']))
en = '\n'.join(f'{t} {n}' for t, n in zip(T, ['Blue sky after the first sunrise', "A New Year's breakfast", 'Up the steps to the local shrine', 'Mandarins on the sunny veranda']))
tj = '【お正月BGM】あけまして、いい天気。｜元旦の朝の音楽 1時間 明るいポップ 朝BGM・おうち時間'
te = '1 Hour Happy New Year Morning Music | Bright Pop Instrumentals | Blue Sky, New Year'
assert len(tj) <= 100 and len(te) <= 100
H = '#お正月BGM #元旦 #朝の音楽'
dj = f'''あけまして、おめでとうございます。
元旦の朝に、明るいポップの1時間のお正月BGMです。

初日の出のあとの青空、お雑煮の朝ごはん、近くの神社への初詣。昼は日だまりの縁側で、みかんをひとつ。
朱色のカーディガンと、よく晴れた元日の空。
となりには、いつものゴールデンレトリバー。

軽やかで明るいオリジナル曲を、16曲つないで流します。
1時間のあいだ、同じ曲は二度出てきません。歌は入っていません。

お正月の朝ごはん、身支度、おせちの支度、家でのんびり過ごす時間のおともにどうぞ。

── 章 ──
{ja}

{H}'''
de = f'''Happy New Year. One hour of bright pop instrumentals for the first morning of the year.

A blue sky after the first sunrise, a New Year's breakfast, a walk up the steps to the local shrine, and mandarins on a sunny veranda.
A vermilion cardigan, a clear New Year's sky, and a golden retriever close by.

Sixteen original instrumentals. No track repeats in the full hour. No vocals.

For New Year's breakfast, getting ready, cooking, or a slow day at home.

── Chapters ──
{en}'''


def short(a, b, c): return f'【タイトル】\n{a}🌅 お正月BGM #shorts\n\n【説明】\n{b}\n{c}\n\nお正月BGM 1時間（明るいポップ・全16曲）の本編は、関連動画からどうぞ。\n\n#お正月BGM #元旦 #shorts\n\n【関連動画】本編 IRO34 を公開後に設定'


F = {'00_説明文_これを貼る.txt': dj + '\n\n── English ──\n\n' + de, '01_タイトル_日本語.txt': tj, '02_タイトル_英語.txt': te, '03_章立て_日本語.txt': ja, '04_章立て_英語.txt': en,
     '05_説明文_日本語.txt': dj, '06_説明文_英語.txt': de, '07_ハッシュタグ.txt': H,
     '08_タグ.txt': 'お正月 BGM, 正月 BGM, 元旦, 元日, 新年 BGM, 朝BGM, 朝の音楽, 明るいBGM, 初詣, 初日の出, おせち, お雑煮, 作業用BGM, 1時間, インストゥルメンタル, 青空, 犬, ゴールデンレトリバー, new year music, happy new year, morning music, happy pop instrumental, 1 hour music, IRO Sounds',
     '09_再生リスト_タイトル.txt': '☀️ Morning｜朝BGM（既存）', '10_英語ローカライズ_説明文.txt': te + '\n\n' + de,
     '13_ショートA_初日の出.txt': short('あけまして、いい天気。', '今年さいしょの、青い空。', 'The first blue sky of the year.'),
     '14_ショートB_縁側の犬.txt': short('元日から、ひるね日和。', '日なたは、もう先に取られていました。', 'The sunny spot is already taken.'),
     '00_使い方.txt': '★予約は本人の指示の後。本編・ショート2本・サムネは Mac の 投稿用 フォルダ。\nIRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n公開案：本編 1/1（金）7:00、ショートA 1/1 18:00・B 1/2 18:00（未確定。両日とも既存の予約と合わせて3本＝上限。予約前に Studio と照合）。'}
for k, x in F.items():
    (KIT / k).write_text(x + '\n'); shutil.copy2(KIT / k, MAC / k)
print(len(F), '件 題', len(tj), len(te), 'タグ', len(F['08_タグ.txt'])); print(ja)
