"""IRO33 の投稿文一式（Claude 2026-12-28）。貼り付け用は iro/ と Mac の 投稿用/ に同じものを置く。
章は場面の変わり目の4つ（扉のぶんを足し、秒を切り上げる）。★効能は書かない。主役の楽器は耳で未確認なので、どの楽器が主役かは断定しない。
"""
import importlib.util, math, shutil
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('v30', R / 'iro33_映像を組む.py'); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
KIT = R / 'IRO33_一年ぶんきれいにする_貼り付け用'; KIT.mkdir(exist_ok=True); MAC = v.OUT
SH = v.d.dur(v.d.MOVIE) + v.d.BREATH; cs, _ = v.cuts()
ts = lambda x: '%d:%02d' % divmod(math.ceil(x), 60)
T = ['0:00'] + [ts(SH + c + v.XF / 2) for c in cs]
ja = '\n'.join(f'{t} {n}' for t, n in zip(T, ['本棚の上の、ほこりから', '廊下のぞうきんがけ', '台所の鍋をみがく', '玄関に、しめ飾り']))
en = '\n'.join(f'{t} {n}' for t, n in zip(T, ['Dust on top of the bookshelf', 'Wiping down the hallway', 'Polishing the pots', 'A wreath on the front door']))
tj = '【大掃除BGM】一年ぶん、きれいにする。｜明るいスウィング 1時間 年末の掃除・片付け・家事BGM'
te = '1 Hour Upbeat Swing for Year-End Cleaning | Bright Instrumentals | A Clean Start'
assert len(tj) <= 100 and len(te) <= 100
H = '#大掃除 #掃除BGM #家事BGM'
dj = f'''年末の大掃除に。明るいスウィングの、1時間の大掃除BGMです。

本棚の上のほこりを払って、廊下をぞうきんがけ。台所の鍋をみがいたら、最後は玄関にしめ飾り。
レモン色のエプロンと、よく晴れた冬の青空。
となりには、いつものゴールデンレトリバー。

軽やかに弾むスウィングのオリジナル曲を、16曲つないで流します。
1時間のあいだ、同じ曲は二度出てきません。歌は入っていません。

大掃除のほか、ふだんの掃除や片付け、洗いもの、年末の支度のおともにどうぞ。

── 章 ──
{ja}

{H}'''
de = f'''One hour of bright, upbeat swing for the big year-end clean.

Dust the top of the bookshelf, wipe down the hallway, polish the pots, and finish by hanging a New Year's wreath on the front door.
A lemon-yellow apron, a clear blue winter sky, and a golden retriever close by.

Sixteen original swing instrumentals. No track repeats in the full hour. No vocals.

For the year-end clean, everyday housework, washing up, or getting ready for the New Year.

── Chapters ──
{en}'''


def short(a, b, c): return f'【タイトル】\n{a}🧹 大掃除BGM #shorts\n\n【説明】\n{b}\n{c}\n\n大掃除BGM 1時間（明るいスウィング・全16曲）の本編は、関連動画からどうぞ。\n\n#大掃除 #掃除BGM #shorts\n\n【関連動画】本編 IRO33 を公開後に設定'


F = {'00_説明文_これを貼る.txt': dj + '\n\n── English ──\n\n' + de, '01_タイトル_日本語.txt': tj, '02_タイトル_英語.txt': te, '03_章立て_日本語.txt': ja, '04_章立て_英語.txt': en,
     '05_説明文_日本語.txt': dj, '06_説明文_英語.txt': de, '07_ハッシュタグ.txt': H,
     '08_タグ.txt': '大掃除 BGM, 掃除BGM, 大掃除, 家事BGM, 片付け BGM, 年末 BGM, 年末の大掃除, お掃除BGM, 作業用BGM, 明るいBGM, スウィング, スウィングジャズ, 1時間, インストゥルメンタル, 青空, 犬, ゴールデンレトリバー, cleaning music, swing music, upbeat swing, happy swing jazz, housework music, 1 hour music, IRO Sounds',
     '09_再生リスト_タイトル.txt': '☀️ Morning｜朝BGM（既存）', '10_英語ローカライズ_説明文.txt': te + '\n\n' + de,
     '13_ショートA_廊下の犬.txt': short('廊下のまんなかに、犬。', 'ぞうきんがけは、ここだけ遠回り。', 'The hallway is almost done. Almost.'),
     '14_ショートB_しめ飾り.txt': short('一年ぶん、きれいになった。', '最後に、玄関へしめ飾りをひとつ。', 'One last thing for the front door.'),
     '00_使い方.txt': '★予約は本人の指示の後。本編・ショート2本・サムネは Mac の 投稿用 フォルダ。\nIRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n公開案：本編 12/29（火）10:00、ショートA 12/30 18:00・B 12/31 12:00（未確定。どの日も本編＋ショートで3本以内。予約前に Studio と照合）。'}
for k, x in F.items():
    (KIT / k).write_text(x + '\n'); shutil.copy2(KIT / k, MAC / k)
print(len(F), '件 題', len(tj), len(te), 'タグ', len(F['08_タグ.txt'])); print(ja)
