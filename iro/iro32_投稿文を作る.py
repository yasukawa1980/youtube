"""IRO32 の投稿文一式（Claude 2026-12-27）。貼り付け用は iro/ と Mac の 投稿用/ に同じものを置く。
章は場面の変わり目の4つ（扉のぶんを足し、秒を切り上げる）。★効能は書かない。主役の楽器は耳で未確認なので、どの楽器が主役かは断定しない。
"""
import importlib.util, math, shutil
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('v30', R / 'iro32_映像を組む.py'); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
KIT = R / 'IRO32_少し早く出て朝カフェ_貼り付け用'; KIT.mkdir(exist_ok=True); MAC = v.OUT
SH = v.d.dur(v.d.MOVIE) + v.d.BREATH; cs, _ = v.cuts()
ts = lambda x: '%d:%02d' % divmod(math.ceil(x), 60)
T = ['0:00'] + [ts(SH + c + v.XF / 2) for c in cs]
ja = '\n'.join(f'{t} {n}' for t, n in zip(T, ['カフェへ向かう坂道', '外の席で、最初の一杯', '窓をあけた席で、ノートをひらく', 'いってきます']))
en = '\n'.join(f'{t} {n}' for t, n in zip(T, ['Up the hill to the café', 'First cup at an outdoor table', 'A notebook by the open window', 'Off to start the day']))
tj = '【朝カフェBGM】少し早く出て、朝カフェ。｜明るい朝ボサノバ 1時間 カフェ音楽・作業用BGM'
te = '1 Hour Happy Morning Bossa Nova | Bright Café Instrumentals | Coffee Before the Day Begins'
assert len(tj) <= 100 and len(te) <= 100
H = '#朝カフェ #ボサノバ #作業用BGM'
dj = f'''いつもより少し早く家を出て、カフェに寄っていく朝に。明るいボサノバの、1時間の朝カフェBGMです。

坂道を歩いて、外の席で最初の一杯。窓ぎわでノートをひらいたら、いってきます。
赤い日よけの小さなカフェと、よく晴れた青空。
となりには、いつものゴールデンレトリバー。

軽やかなボサノバのリズムに、ギターとピアノ、ビブラフォンやチェロのあたたかい音。
オリジナル曲を、16曲つないで流します。
1時間のあいだ、同じ曲は二度出てきません。歌は入っていません。

朝のコーヒー、身支度、読書、仕事や勉強のおともにどうぞ。

── 章 ──
{ja}

{H}'''
de = f'''Leave home a little early and stop for coffee: one hour of bright, happy bossa nova for the morning.

A walk up the hill, the first cup at an outdoor table, a notebook by the open window, and then off to start the day.
A small café with a red awning, a clear blue sky, and a golden retriever close by.

Light bossa nova rhythms with guitar and piano, and the warm sound of vibraphone and cello.
Sixteen original instrumentals. No track repeats in the full hour. No vocals.

For morning coffee, getting ready, reading, or a morning at your desk.

── Chapters ──
{en}'''


def short(a, b, c): return f'【タイトル】\n{a}☕ 朝カフェBGM #shorts\n\n【説明】\n{b}\n{c}\n\n朝カフェBGM 1時間（明るいボサノバ・全16曲）の本編は、関連動画からどうぞ。\n\n#朝カフェ #ボサノバ #shorts\n\n【関連動画】本編 IRO32 を公開後に設定'


F = {'00_説明文_これを貼る.txt': dj + '\n\n── English ──\n\n' + de, '01_タイトル_日本語.txt': tj, '02_タイトル_英語.txt': te, '03_章立て_日本語.txt': ja, '04_章立て_英語.txt': en,
     '05_説明文_日本語.txt': dj, '06_説明文_英語.txt': de, '07_ハッシュタグ.txt': H,
     '08_タグ.txt': '朝カフェ BGM, ボサノバ, 朝ボサノバ, カフェBGM, カフェ音楽, 作業用BGM, 朝BGM, 朝の音楽, 明るいBGM, 勉強用BGM, 読書用BGM, 1時間, インストゥルメンタル, 青空, 犬, ゴールデンレトリバー, bossa nova, morning bossa nova, cafe music, happy bossa nova, morning cafe music, 1 hour music, IRO Sounds',
     '09_再生リスト_タイトル.txt': '☕ Café / Chill｜カフェ・チルBGM（既存）', '10_英語ローカライズ_説明文.txt': te + '\n\n' + de,
     '13_ショートA_外の席.txt': short('少し早く出て、朝カフェ。', '今日は、いつもより10分早く。', 'Ten minutes early, just for this.'),
     '14_ショートB_窓辺.txt': short('窓をあけた席で、ノートをひらく。', 'コーヒーと、よく晴れた空。', 'An open window, a notebook, a clear blue sky.'),
     '00_使い方.txt': '★予約は本人の指示の後。本編・ショート2本・サムネは Mac の 投稿用 フォルダ。\nIRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n公開案：本編 1/4（月）10:00、ショート 1/5・1/6 各12:00（未確定。1/4 は IRO29 のショート2本と合わせて3本＝上限。予約前に照合）。'}
for k, x in F.items():
    (KIT / k).write_text(x + '\n'); shutil.copy2(KIT / k, MAC / k)
print(len(F), '件 題', len(tj), len(te), 'タグ', len(F['08_タグ.txt'])); print(ja)
