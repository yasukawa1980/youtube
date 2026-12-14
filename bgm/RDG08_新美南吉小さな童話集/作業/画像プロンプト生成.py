"""RDG08の絵のプロンプト全文を書き出す（コピー用md と 場面ごとのtxt）。生成は本人かCodex。RDG07版を流用。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / '画像プロンプト'
MD = HERE.parent.parent / 'RDG08_コピー用プロンプト.md'

NOBODY = 'No people, no human figures, no silhouettes of people, no faces, no hands, no cats.'
NO_ANIMAL = 'No animals, no birds, no dogs, no fish of any kind anywhere in the image.'
ANIMALS = {
    '04': 'The only animals are five or six small dark grebes floating on the pond, drawn simply in the print manner.',
    '06': 'The only creatures are the tiny glowing fireflies and a few small pale butterflies, drawn simply in the print manner.',
    '07': 'The only animal is one small brown bird, drawn simply in the print manner.',
    '08': 'The only animal is one small fawn, drawn simply in the print manner.',
    '11': 'The only animal is one small calf, drawn simply in the print manner.',
    '14': 'The only animals are two small frogs, one green and one yellow, drawn simply in the print manner, not as cartoon characters.',
    '15': 'The only animal is one small calf, drawn simply in the print manner.',
}
STYLE = ('Japanese shin-hanga woodblock print in the manner of the 1920s-30s revival: flat layered areas of colour, '
         'visible woodgrain in the flat passages, softly gradated sky (bokashi), Western perspective and cast light held '
         'inside Japanese printmaking. Everything in the scene is drawn as part of the print, in the same flat woodblock '
         'manner, never photographic. Calm, dreamlike and hushed. Strong clear difference between the light and dark masses '
         'so the image still reads when reduced to a thumbnail. No text, no signature, no seal stamp, no lettering of any '
         'kind. No modern objects: no power lines, no cars, no trucks, no plastic, no electric signs. Wide 16:9 landscape. Exposed so that '
         'texture is clearly visible everywhere. Shadows are lifted and open, full of visible detail, nothing crushed to '
         'pure black. High dynamic range, rich texture even in the darkest areas.')

SCENES = [
 ('01', '雪の朝の野原と赤い靴', '子どものすきな神さま',
  'A wide snowy field at the edge of a deep forest in the Japanese countryside, very early on a winter morning before sunrise. The fresh snow is smooth and pale blue, crossed by a line of small footprints that leads away toward the dark trees. In the foreground, lying alone on the snow, is one single tiny red shoe. Far behind, a few thatched roofs under thick snow. Colours: pale blue snow, deep blue-green forest, faint rose light low in the sky, one small vivid red shoe. Quiet, magical and gentle.'),
 ('02', '山の頂上の赤い蝋燭', '赤い蝋燭',
  'The top of a mountain in Japan at night under a wide sky full of stars. One red candle is tied upright to the bare branch of a small old pine tree, its flame burning quietly and casting a small warm circle of light on the bark and the grass below. Tall grass and bushes stand all around in the dark, and layers of blue mountains fade into the distance. Colours: deep indigo sky, pale stars, dark green grass, one vivid red candle with a warm amber flame. Still, a little funny and peaceful.'),
 ('03', '春の渡し舟', '飴だま',
  'A broad calm river in old Japan on a warm spring evening. An empty flat wooden ferry boat rests by a low grassy bank, with a long pole lying across it. On the wooden edge of the boat sits a small open paper wrapping with one round amber candy on it. Cherry trees in bloom line the far bank, and petals float on the water. Colours: soft gold and rose evening light, pale pink blossom, calm grey-green water, warm brown wood. Drowsy, mild and peaceful.'),
 ('04', '池のひよめ', '一年生たちとひよめ',
  'A large quiet pond beside a country road in Japan in the soft light of late afternoon. Several small dark water birds float on the still water, and round ripples spread where one has just dived. Reeds grow along the edge, and beyond the pond stands a small old wooden schoolhouse with a tiled roof among pine trees. Colours: calm slate-blue water, amber light on the reeds, dark pines, soft peach sky. Simple, friendly and hushed.'),
 ('05', '靴屋の灯り', '売られていった靴',
  'A tiny old shoemaker shop at dusk, seen from just inside the open door. On the low wooden workbench, under a warm oil lamp, lie a small hammer, a few nails, a shoe brush and a round tin of polish, and an empty space where a pair of shoes has just been taken away. Through the open door a pale road winds away over low hills under the evening sky. Colours: warm amber lamplight, dark brown wood, dusty violet road, deep blue and rose sky. Tender, quiet and a little wistful.'),
 ('06', '白い花の木と蛍', '木の祭り',
  'A single large tree covered with white blossom standing alone in the middle of a wide green meadow at nightfall. In every blossom a tiny firefly glows, so the whole tree looks as if it were hung with hundreds of small lanterns. A narrow stream runs through the meadow and more fireflies drift up from its banks. Colours: deep blue evening sky, white flowers, soft yellow-green points of light, dark green grass. Joyful but hushed, like a festival in a dream.'),
 ('07', 'ランプと小鳥', '去年の木',
  'Inside a simple old country house at night. On a plain wooden table stands a small oil lamp with a glass chimney, its flame clear and steady. On the sill of the open window beside it sits one small brown bird, looking toward the flame. Outside the window, a dark valley and a few faint stars, with the last patches of snow on the hills. Colours: warm amber lamplight, dark brown wood, deep blue night, pale snow. Very quiet, tender and gently sad.'),
 ('08', '桜の枝と子鹿', '里の春、山の春',
  'A wide valley in Japan on a hazy spring evening. A large old cherry tree in full bloom stands at the edge of a green field, and a small fawn is walking away from it up a mountain path, with one short sprig of cherry blossom tied to its little head. On the hillside above stands the roof of an old temple bell tower, and the far mountain tops are still white with snow. Colours: soft pink blossom, fresh green field, blue-grey hills, white snow, warm rose evening sky. Innocent, calm and fragrant.'),
 ('09', '山道の提灯の火', 'ひとつの火',
  'A mountain pass in old Japan at night. In the foreground a single round paper lantern hangs from a wooden post beside the path, glowing warm orange. Far away along the winding path, over one dark ridge after another, many tiny lantern lights shine in a long scattered line, smaller and smaller into the distance. Colours: deep indigo mountains in layers, dark blue sky with a thin moon, warm orange points of light. Vast, quiet and reassuring.'),
 ('10', '花のき村の水車', '花のき村と盗人たち 一',
  'A peaceful old farming village in Japan on an early summer evening, seen from the bank of a small river. The river runs under a thicket of young bamboo and slowly turns an old wooden water wheel beside a thatched hut. Beyond are green fields, a few thatched farmhouses, a white-walled storehouse and a pine wood. Colours: fresh greens, warm gold evening light, brown thatch, white wall, calm blue-grey water. Open, mild and trusting.'),
 ('11', '藪のそばの仔牛', '花のき村と盗人たち 二',
  'Beside a small river near a bamboo thicket in old Japan at dusk, one small calf with gentle wet eyes stands quietly in the long grass, with a soft red rope halter whose loose end lies on the ground. White evening mist flows low over the fields from the village behind, and a pale moon has just risen above the thatched roofs. Colours: violet and blue-grey dusk, dark green bamboo, brown and white calf, red rope, pale silver moon. Quiet, tender and lonely.'),
 ('12', '月夜の縁側', '花のき村と盗人たち 三',
  'The open wooden veranda of an old Japanese farmhouse on a bright moonlit night in early summer. On the boards stand a small sake flask and six little cups on a round tray, and the paper screens behind glow with warm lamplight. In the garden a persimmon tree with only fresh green leaves and no fruit, and white wild roses are lit by the round moon, and beyond the hedge lies the sleeping village. Colours: pale blue moonlight, warm amber paper screens, dark wood, white roses, deep blue sky. Warm, forgiving and calm.'),
 ('13', '土橋の地蔵と草鞋', '花のき村と盗人たち 四',
  'At the foot of a small earthen bridge over a stream in old Japan, a small weathered stone Jizo statue stands under a simple wooden roof, its features worn almost smooth by time. At its feet lies one pair of tiny new straw sandals. Wild flowers and grass grow around the stone, and beyond the bridge the village roofs rest in the soft light of early dawn. Colours: grey stone, pale straw, soft green grass, blue-grey dawn with a band of warm light. Humble, kind and very still. The stone statue is the only figure.'),
 ('14', '春の夜の池と二ひきの蛙', '二ひきの蛙',
  'A small clear pond at the edge of a field in Japan on a mild spring night. On a round flat leaf at the edge of the water two small frogs sit peacefully side by side, one green and one yellow. The full moon is reflected in the pond, with soft rings spreading on the water, and young grass and a few small flowers grow on the bank. Colours: deep blue night, silver moonlight, fresh dark green, one soft yellow accent. Sleepy, content and calm, like the last page of a picture book.'),
 ('15', 'サムネ：月夜の花のき村と仔牛', 'サムネ専用',
  'A moonlit old Japanese farming village on an early summer night under a very large pale full moon. In the foreground, to the right of centre, one small calf stands clearly on a pale country path with a vivid red rope halter, and white wild roses bloom beside it. Behind it are a few dark thatched roofs with one small warm amber window. The left third of the picture is calm deep blue sky and dark hills with no detail, so that large text can be placed there. Colours: deep indigo sky, silver moon, pale path, brown and white calf, vivid red rope, one warm window. Clear, quiet, tender and easy to read at a small size.'),
]


def full(body, n):
    nobody = NOBODY.replace('no human figures, ', '').replace('no faces, ', '') if n == '13' else NOBODY   # 石の地蔵
    return f"{body} {nobody} {ANIMALS.get(n, NO_ANIMAL)} {STYLE}"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    out = ['# RDG08 コピー用プロンプト — 新美南吉 小さな童話集 11編（新版画・14場面＋サムネ）', '',
           '生成は本人かCodex。各ブロックを**そのまま全文**貼る（画風と露出の文まで含む）。16:9・横長。',
           '置き場：`bgm/RDG08_新美南吉小さな童話集/画像/rdg08_NN.png`（NN＝下の番号。サムネは rdg08_15.png）。',
           '全場面に人物を描かない（動物は04・06・07・08・11・14・15だけ）。昼の場面も夕方・夜として描かせる。受け取ったら明るさの並びと潰れを測る。', '']
    for n, name, where, body in SCENES:
        text = full(body, n)
        (OUT_DIR / f'{n}_{name}.txt').write_text(text + '\n')
        out += [f'## {n}_{name}（{where}）', '', '```', text, '```', '']
    MD.write_text('\n'.join(out))
    print(len(SCENES), max(len(full(s[3], s[0])) for s in SCENES))


if __name__ == '__main__':
    main()
