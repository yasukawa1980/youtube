"""IRO30 の投稿文一式（Claude 2026-12-27）。貼り付け用は iro/ と Mac の 投稿用/ に同じものを置く。
章は場面の変わり目の4つ（扉のぶんを足し、秒を切り上げる）。★効能は書かない。IRO08 の曲は使っていない。
"""
import importlib.util, math, shutil
from pathlib import Path
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('v30', R / 'iro30_映像を組む.py'); v = importlib.util.module_from_spec(s); s.loader.exec_module(v)
KIT = R / 'IRO30_カーテンを開けたらいい天気_貼り付け用'; KIT.mkdir(exist_ok=True); MAC = v.OUT
SH = v.d.dur(v.d.MOVIE) + v.d.BREATH; cs, _ = v.cuts()
ts = lambda x: '%d:%02d' % divmod(math.ceil(x), 60)
T = ['0:00'] + [ts(SH + c + v.XF / 2) for c in cs]
ja = '\n'.join(f'{t} {n}' for t, n in zip(T, ['寝室の窓辺', '台所で朝ごはん', 'ベランダの水やり', '玄関で靴をはく']))
en = '\n'.join(f'{t} {n}' for t, n in zip(T, ['By the bedroom window', 'Breakfast in the kitchen', 'Watering the plants', 'Tying shoes at the door']))
tj = 'カーテンを開けたら、いい天気。｜朝の音楽 1時間 明るいポップ 朝BGM・朝の支度・朝活'
te = '1 Hour Happy Morning Music | Bright Pop Instrumentals to Start Your Day | Open the Curtains'
assert len(tj) <= 100 and len(te) <= 100
H = '#朝の音楽 #朝BGM #朝活'
dj = f'''カーテンを開けてから、玄関を出るまで。明るいポップの、1時間の朝の音楽です。

寝室の窓辺、台所の朝ごはん、ベランダの水やり、玄関。
どの場面の窓やドアの外にも、青空が広がっています。
となりには、いつものゴールデンレトリバー。

跳ねるピアノ、弦のピチカート、柔らかいホルン、グロッケン、軽やかな弦、丸い音のサックス。
主役の楽器が違うオリジナル曲を、16曲つないで流します。
1時間のあいだ、同じ曲は二度出てきません。歌や人の声は入っていません。

朝の支度、朝ごはん、朝活、休みの日の家事のおともにどうぞ。

── 章 ──
{ja}

{H}'''
de = f'''From opening the curtains to stepping out the door: one hour of bright, happy morning music.

By the bedroom window, breakfast in the kitchen, watering the plants on the balcony, tying shoes at the front door.
There is blue sky outside in every scene, and a golden retriever close by.

Bouncy piano, pizzicato strings, soft French horns, glockenspiel, light strings and a mellow tenor sax.
Sixteen original pop instrumentals, each led by a different instrument from the one before.
No track repeats in the full hour. No vocals.

For getting ready, breakfast, morning routines, or weekend chores.

── Chapters ──
{en}'''


def short(a, b, c): return f'【タイトル】\n{a}☀️ 朝の音楽 #shorts\n\n【説明】\n{b}\n{c}\n\n朝の音楽1時間（明るいポップ・全16曲）の本編は、関連動画からどうぞ。\n\n#朝の音楽 #朝BGM #shorts\n\n【関連動画】本編 IRO30 を公開後に設定'


F = {'00_説明文_これを貼る.txt': dj + '\n\n── English ──\n\n' + de, '01_タイトル_日本語.txt': tj, '02_タイトル_英語.txt': te, '03_章立て_日本語.txt': ja, '04_章立て_英語.txt': en,
     '05_説明文_日本語.txt': dj, '06_説明文_英語.txt': de, '07_ハッシュタグ.txt': H,
     '08_タグ.txt': '朝の音楽, 朝BGM, 朝の支度, 朝活, 朝ごはん, モーニングルーティン, 明るい曲, 明るいBGM, ポップ, 作業用BGM, 家事BGM, 青空, 1時間, インストゥルメンタル, 犬, ゴールデンレトリバー, morning music, happy morning music, upbeat instrumental, morning routine, 1 hour music, feel good music, IRO Sounds',
     '09_再生リスト_タイトル.txt': '☀️ Morning｜朝BGM（既存）', '10_英語ローカライズ_説明文.txt': te + '\n\n' + de,
     '13_ショートA_カーテン.txt': short('カーテンを開けたら、いい天気。', '最初にやることは、空を見ること。相棒も一緒に。', 'Open the curtains. Blue sky.'),
     '14_ショートB_お見送り.txt': short('お見送り、ありがとう。', '靴ひもを結ぶあいだ、ずっと隣にいてくれる。', 'Thanks for seeing me off.'),
     '00_使い方.txt': '★予約は本人の通し視聴と指示の後。本編・ショート2本・サムネは Mac の 投稿用 フォルダ。\nIRO Sounds の既定説明文を残し、その上に 00 の本文を挿入（日本語→英語）。\n公開案：本編 1/9（土）10:00、ショート 1/10・1/11 各12:00（未確定。予約前にその日の本数を照合）。'}
for k, x in F.items():
    (KIT / k).write_text(x + '\n'); shutil.copy2(KIT / k, MAC / k)
print(len(F), '件 題', len(tj), len(te), 'タグ', len(F['08_タグ.txt'])); print(ja)
