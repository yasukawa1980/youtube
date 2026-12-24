"""RDG10の絵のプロンプト全文を書き出す（コピー用md と 場面ごとのtxt）。生成は本人かCodex。RDG09版を流用。

舞台は江戸中期の京都（高瀬舟）と平安末の越後・丹後・佐渡（山椒大夫）。画風はシリーズの新版画で揃える。
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / '画像プロンプト'
MD = HERE.parent.parent / 'RDG10_コピー用プロンプト.md'

NOBODY = 'No people, no human figures, no silhouettes of people, no faces, no hands, no cats.'
NO_ANIMAL = 'No animals, no birds, no dogs, no fish of any kind anywhere in the image.'
ANIMALS = {'14': 'The only animals are three or four small sparrows on the ground.'}
STYLE = ('Drawn as a Japanese shin-hanga woodblock print in the manner of the 1920s-30s revival: flat layered areas of colour, '
         'visible woodgrain in the flat passages, softly gradated sky (bokashi), Western perspective and cast light held '
         'inside Japanese printmaking. Everything in the scene is drawn as part of the print, in the same flat woodblock '
         'manner, never photographic. Calm, dreamlike and hushed. Strong clear difference between the light and dark masses '
         'so the image still reads when reduced to a thumbnail. No text, no signature, no seal stamp, no lettering of any '
         'kind. No modern objects: no power lines, no cars, no plastic, no electric lights. Wide 16:9 landscape. Exposed so that '
         'texture is clearly visible everywhere. Shadows are lifted and open, full of visible detail, nothing crushed to '
         'pure black. High dynamic range, rich texture even in the darkest areas.')
EDO = 'The setting is Kyoto in the 1790s, Edo period. '
HEIAN = 'The setting is Japan in the late eleventh century, Heian period: plain thatched or shingled wooden buildings, no castles, no tiled town houses. '

SCENES = [
 ('01', '高瀬川の夕暮れ', '高瀬舟',
  EDO + 'A narrow, shallow canal lined with low stone banks runs between dark wooden town houses at dusk in late spring. '
  'One long, flat-bottomed wooden riverboat with a low straw-mat shelter is moored at the bank, empty. A few cherry petals '
  'float on the water, and small warm lights glow behind paper windows. Colours: soft violet and rose sky, dark brown '
  'wood, pale pink petals, amber windows. Quiet, tender and a little sad.'),
 ('02', 'おぼろ月の川舟', '高瀬舟',
  EDO + 'Night on a calm river just south of the city. One long, flat-bottomed wooden riverboat with a low straw-mat shelter '
  'drifts alone and empty in the middle distance, leaving a faint ripple at its bow. Thin cloud covers the whole sky and '
  'softens the outline of the moon, and mist rises from both low banks. Colours: blue-grey night, a blurred cream moon, '
  'pale mist, dark reeds. Hushed, mild and dreamlike.'),
 ('03', '十露盤と行灯', '高瀬舟',
  EDO + 'A plain room in the modest house of a low-ranking official at night. On the worn tatami stand a paper floor lamp, a '
  'low desk with a wooden abacus, a closed account book with a blank cover, and one small straw rice bale against the wall. '
  'Beyond a half-open sliding door the night garden is dim blue. Colours: warm cream lamplight, straw gold, brown wood, '
  'blue shadow. Frugal, orderly and thoughtful.'),
 ('04', '紙屋川の小さな橋', '高瀬舟',
  EDO + 'Autumn dusk at the northern edge of the city. A small, simple wooden footbridge crosses a narrow stream, and beyond '
  'it stands one poor little hut with a board roof held down by stones, its door closed, a faint light inside. Pampas grass '
  'bends by the path, and low wooded hills lie behind. Colours: dull blue and grey dusk, silver grass, one small amber '
  'light. Lonely, gentle and still.'),
 ('05', '黒い水の面', '高瀬舟',
  EDO + 'Deep night on a broad, black, glassy river seen from low over the water. Very far away one tiny dark riverboat slides '
  'toward the mist, empty and almost lost in the wide dark. The hazy moon lays a long, soft, broken path of light on the '
  'water. Colours: ink blue and charcoal water, pale silver light, soft grey mist. Silent and vast, the last scene of the story.'),
 ('06', '越後の秋の道', '山椒大夫',
  HEIAN + 'A country road near the sea in northern Japan on a dry autumn evening. The road passes a few thatched farmhouses '
  'enclosed by a grove of oaks whose leaves have turned deep red and gold, and the low sun strikes the grove full on. '
  'Four travelling hats of woven sedge and two walking staffs rest on a flat stone by the roadside. Colours: glowing red '
  'and gold leaves, straw thatch, long blue shadows. Beautiful, warm, with a faint unease.'),
 ('07', '橋の下の材木', '山椒大夫',
  HEIAN + 'Beneath a long plain wooden bridge over a wide river at nightfall. Great rough logs are stacked leaning against a '
  'stone embankment, making a cave-like hollow between them, and a small travelling bundle and a folded robe lie inside on '
  'one flat log. The river gravel and the slow water shine beyond. Colours: deep blue evening, brown timber, grey stones, '
  'one last band of orange sky. Sheltered, lonely and quiet.'),
 ('08', '別れてゆく二艘', '山椒大夫',
  HEIAN + 'Early morning on a calm, indigo-blue sea with thin mist along a rocky coast. Two small open wooden boats, both '
  'empty and seen from far away, have drawn apart, one toward the left edge of the picture and one toward the right, with a '
  'wide stretch of shining empty water between them. The season is late autumn: bare rocks and dark pines on the coast, no blossoms, no flowering trees, no houses. Colours: deep indigo sea, white mist, pale gold sunrise. Wide, '
  'beautiful and heartbreaking.'),
 ('09', '冬の浜の桶と杓', '山椒大夫',
  HEIAN + 'A cold winter beach at first light. Two wooden pails, a carrying pole and one wooden ladle stand on wet sand at the '
  'edge of the tide, and low grey waves roll in. On the hill behind, bare trees and thin frost. Colours: grey-blue sea, '
  'silver sand, pale wood, a narrow line of cold pink dawn. Bleak, patient and still.'),
 ('10', '大きな館の炉', '山椒大夫',
  HEIAN + 'The deep, wide hall of a wealthy landowner at night, with rows of very thick wooden pillars. In the middle of the '
  'board floor a large square sunken hearth holds a bed of glowing charcoal, and three straw cushions are piled on the far '
  'side, empty. Pine torches burn low in iron stands on both sides. Colours: deep brown darkness, red-orange embers, amber '
  'pillars. Heavy, grand and silent, with no violence shown.'),
 ('11', '小屋の灯と守り本尊', '山椒大夫',
  HEIAN + 'Inside a tiny, poor wooden hut at night. On a folded cloth beside a straw mat stands one very small old gilt-bronze '
  'Buddhist statuette of Jizo, only as tall as a finger, simple and worn, beside a small clay oil lamp with one steady '
  'flame. The statuette is the only figure in the picture and is clearly a tiny metal object. Moonlight enters between the wall '
  'boards. Colours: warm amber lamplight, dull gold, straw, deep blue shadow. Tender, protective and hushed.'),
 ('12', '岩の菫と春の沼', '山椒大夫',
  HEIAN + 'An early spring morning on a mountain path. In the foreground small violets bloom in a crack of a weathered rock '
  'face lit by the morning sun. Below, a quiet marsh with dry reeds and new green shoots, and far off across a river a '
  'wooded hill with the tip of one temple pagoda showing above the trees. Colours: clear pale blue sky, violet flowers, '
  'straw reeds, fresh green, soft grey rock. Bright, brave and quietly sad.'),
 ('13', '中山の国分寺の夜', '山椒大夫',
  HEIAN + 'Night at an old mountain temple. A wide stone-paved approach leads from a large wooden gate to the closed doors of '
  'the main hall, and behind the hall rises a seven-storied wooden pagoda. Several pine torches stand burning in the ground '
  'along both sides of the paving, their light wavering on the closed doors. Tall cedars and stars beyond. Colours: deep blue '
  'night, orange torchlight, dark cedar green, pale stone. Tense, solemn and calm.'),
 ('14', '佐渡の粟の庭', '山椒大夫',
  HEIAN + 'A sunny autumn afternoon at a large farmhouse on Sado island. In a yard of beaten earth inside a thin hedge, wide '
  'straw mats are spread with drying ears of golden millet, and a long bamboo pole lies across one mat. A strip of blue sea '
  'shows beyond the hedge under a clear sky. Colours: warm gold millet, straw, soft blue sea and sky, brown earth. Peaceful, '
  'warm and tearful, the last scene of the volume.'),
 ('15', 'サムネ：おぼろ月と高瀬舟', 'サムネ専用',
  EDO + 'Night on a wide calm river under a very large hazy full moon. To the right of centre, clearly visible, one long '
  'flat-bottomed wooden riverboat with a low straw-mat shelter and one small lit paper lantern at its bow floats empty on the '
  'water, and the moonlight falls in a broad soft path beneath it. The left third of the picture is calm deep blue sky and '
  'dark distant hills with no detail, so that large text can be placed there. Colours: deep indigo, cream moon, amber '
  'lantern, silver water. Clear, quiet, melancholy and easy to read at a small size.'),
]


def full(body, n):
    return f"{body} {NOBODY} {ANIMALS.get(n, NO_ANIMAL)} {STYLE}"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    out = ['# RDG10 コピー用プロンプト — 森鴎外 短編集（高瀬舟・山椒大夫／新版画・14場面＋サムネ）', '',
           '生成は本人かCodex。各ブロックを**そのまま全文**貼る（画風と露出の文まで含む）。16:9・横長。',
           '置き場：`bgm/RDG10_森鴎外短編集/画像/rdg10_NN.png`（NN＝下の番号。サムネは rdg10_15.png）。',
           '全場面に人物を描かない（動物は14の雀だけ。11は指ほどの小さな地蔵の像）。舟はすべて無人。',
           '受け取ったら明るさの並びと潰れを測り、人影・読める字・血が出ていないかを見る。', '']
    for n, name, where, body in SCENES:
        text = full(body, n)
        (OUT_DIR / f'{n}_{name}.txt').write_text(text + '\n')
        out += [f'## {n}_{name}（{where}）', '', '```', text, '```', '']
    MD.write_text('\n'.join(out))
    print(len(SCENES), max(len(full(s[3], s[0])) for s in SCENES))


if __name__ == '__main__':
    main()
