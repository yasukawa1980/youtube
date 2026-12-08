"""RDG06の絵のプロンプト全文を書き出す（コピー用md と 場面ごとのtxt）。生成は本人かCodex。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / '画像プロンプト'
MD = HERE.parent.parent / 'RDG06_コピー用プロンプト.md'

NOBODY = 'No people, no figures, no silhouettes of people, no faces, no hands, no animals except those named above, no cats.'
FOX_OK = 'Any fox is a real wild Japanese red fox drawn simply and gently in the print manner, small in the scene, never cartoonish, never wearing clothes.'
NO_FOX = 'No foxes, no dogs, no animals of any kind anywhere in the image.'
FOX_SCENES = {'01', '02', '03', '09'}
CRAB = 'The only animals are two or three small river crabs, drawn simply in the print manner, small in the scene.'
CRAB_SCENES = {'07', '08'}
STYLE = ('Japanese shin-hanga woodblock print in the manner of the 1920s-30s revival: flat layered areas of colour, '
         'visible woodgrain in the flat passages, softly gradated sky (bokashi), Western perspective and cast light held '
         'inside Japanese printmaking. Everything in the scene is drawn as part of the print, in the same flat woodblock '
         'manner, never photographic. Calm, dreamlike and hushed. Strong clear difference between the light and dark masses '
         'so the image still reads when reduced to a thumbnail. No text, no signature, no seal stamp, no lettering of any '
         'kind. No modern objects: no power lines, no cars, no trucks, no plastic, no electric signs. Wide 16:9 landscape. Exposed so that '
         'texture is clearly visible everywhere. Shadows are lifted and open, full of visible detail, nothing crushed to '
         'pure black. High dynamic range, rich texture even in the darkest areas.')

SCENES = [
 ('01', '堅雪の野原と柏の森', '雪渡り その一',
  'A wide snowfield in rural Japan on a clear cold winter morning soon after sunrise, drawn as a soft early-morning scene and not as harsh noon. The snow has frozen hard as marble and glitters with countless tiny sparkles like small mirrors. At the edge of the field stands a wood of big old oak trees, their branches bent under heavy hanging icicles that shine clear as glass. The sky is a cold smooth pale blue like a slab of polished stone. From the edge of the wood a small white fox cub has just stepped out onto the snow, its tiny silver whiskers catching the light. Colours: pale blue sky, white and blue snow with sparkles, dark oak trunks, clear icicles, a soft gold touch of sun. Fresh, bright-cold and playful.'),
 ('02', '月夜の雪野原と森の灯', '雪渡り その二（前半）',
  'The same snowy field in rural Japan on a night of a big blue-white full moon. The frozen snow glows pale blue and a line of small footprints crosses it toward a dark wood of oak and fir. Deep among the trees, a cluster of tiny warm paper lanterns glows, as if a small festival is waiting inside the wood. A few stars are out above the moon. Colours: deep indigo sky, silver moon, blue-white snow, tiny warm amber lanterns, dark trees. Most of the image is dark, hushed and full of anticipation.'),
 ('03', '森の幻燈会', '雪渡り その二（幻燈会）',
  'A clearing in a snowy wood at night where a little magic-lantern show is being held. A white cloth screen is stretched between two oak trees and glows softly with a projected picture made only of soft shapes and colours. In front of it, on the snow, are rows of tiny wooden benches, little paper lanterns on poles, and a low table with small plates of millet dumplings. A few small foxes sit on the benches seen from behind, looking at the screen. Snow lies on the branches overhead and a full moon shows between them. Colours: deep blue night, glowing white screen, warm lantern amber, russet and white foxes, white snow. Warm, cosy and gently magical.'),
 ('04', '象の頭の雪丘と宿り木', '水仙月の四日（前半）',
  'A rounded snowy hill in the mountains of northern Japan shaped like the head of a great elephant, on a calm clear winter morning, drawn as an early-morning scene. The snow on the hill is smooth and dazzling white with blue shadows. Beside it stands a big bare chestnut tree, and high in its branches hangs a round green bunch of mistletoe with small golden berries. Far behind, a range of jagged snowy mountains with crinkled shining clouds above them. The sky is a deep clear blue. Colours: deep blue sky, white and blue snow, dark chestnut branches, green and gold mistletoe. Clear, cold and still.'),
 ('05', '吹雪の雪丘', '水仙月の四日（吹雪）',
  'The same elephant-shaped snowy hill in northern Japan in the afternoon as a great blizzard sweeps in. Dark grey snow clouds pour over the mountains, and wild white snow whirls across the hill in long curving streams and spirals, so that hill, sky and drifting snow can hardly be told apart. The bare chestnut tree bends in the wind. A dim pale sun shows faintly through the storm. Colours: dark slate grey, swirling white, cold blue shadows, a faint pale disc of sun. Wild but drawn calmly, with clear shapes.'),
 ('06', '吹雪の翌朝', '水仙月の四日（翌朝）',
  'The snowy hills of northern Japan the morning after a long blizzard, at sunrise. Everything is buried in fresh deep soft snow, smooth and untouched, with long rose-gold light on the tops of the drifts and soft blue shadows in the hollows. Near the foot of a slope a small corner of red woollen blanket peeks out from the snow. Far away, a small village with thin white smoke rising from a chimney, and the jagged mountains glowing pink. The sky is clear pale gold fading to blue. Colours: rose-gold light, blue shadows, white snow, one small touch of red. Peaceful, quiet and relieved.'),
 ('07', '五月の谷川の底', 'やまなし 一、五月',
  'The bottom of a clear mountain stream in Japan in May, seen from underwater. Blue-green water fills the picture; from above, sunlight falls in a shimmering golden net that wavers across the white stones of the stream bed. Small bubbles rise in beaded strings, and the slanting shadows of the bubbles stand like little rods on the bottom. Two small river crabs sit side by side on a pale stone looking up. The surface far above is a bright wavering ceiling. Colours: blue-green water, golden light net, pale stones, small reddish-brown crabs. Bright, cool and dreamlike.'),
 ('08', '十二月の谷川の底と月光', 'やまなし 二、十二月',
  'The bottom of the same clear mountain stream on a December night, seen from underwater. The water is deep blue and full of soft silver moonlight that comes down from the surface like a pale veil. The stream bed is covered with small smooth white pebbles and a few glittering crystals. A round ripe yellow wild pear floats slowly down through the water, glowing softly, giving off a sweet golden haze. Two small river crabs and their father watch it from beside a stone. Colours: deep blue water, silver moonlight, golden pear, white pebbles, small reddish-brown crabs. Quiet, gentle and peaceful.'),
 ('09', 'サムネ：月夜の雪原と白い子狐', 'サムネ専用',
  'A snowy field at the edge of an oak wood in rural Japan on a night of a big full moon. In the foreground, slightly to the right of centre, a small white fox cub stands on the frozen snow, its head turned toward the viewer, clear and readable. Behind it the oaks hang with shining icicles, and among the trees a few tiny warm lanterns glow. The moon is large and pale in a deep indigo sky. The left third of the picture is calm open snow and sky with no detail, so that large text can be placed there. Colours: deep indigo sky, silver moon, blue-white snow, white fox, small warm amber lanterns. Clear, quiet and inviting.'),
]

def full(body, n):
    return f"{body} {NOBODY.replace(', no cats.', ', no cats, no birds.') if n in CRAB_SCENES else NOBODY} {FOX_OK if n in FOX_SCENES else (CRAB if n in CRAB_SCENES else NO_FOX)} {STYLE}"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    out = ['# RDG06 コピー用プロンプト — 宮沢賢治 雪渡り・水仙月の四日・やまなし（新版画・8場面＋サムネ）', '',
           '生成は本人かCodex。各ブロックを**そのまま全文**貼る（画風と露出の文まで含む）。16:9・横長。',
           '置き場：`bgm/RDG06_宮沢賢治冬の童話/画像/rdg06_NN.png`（NN＝下の番号。サムネは rdg06_09.png）。',
           '全場面に人物を描かない（狐・蟹は描く）。昼の場面も夕方・夜明けとして描かせる。受け取ったら明るさの並びと潰れを測る。', '']
    for n, name, where, body in SCENES:
        text = full(body, n)
        (OUT_DIR / f'{n}_{name}.txt').write_text(text + '\n')
        out += [f'## {n}_{name}（{where}）', '', '```', text, '```', '']
    MD.write_text('\n'.join(out))
    print(len(SCENES), max(len(full(s[3], s[0])) for s in SCENES))


if __name__ == '__main__':
    main()
