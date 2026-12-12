"""RDG07の絵のプロンプト全文を書き出す（コピー用md と 場面ごとのtxt）。生成は本人かCodex。RDG06版を流用。"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / '画像プロンプト'
MD = HERE.parent.parent / 'RDG07_コピー用プロンプト.md'

NOBODY = 'No people, no mermaids, no figures, no silhouettes of people, no faces, no hands, no cats.'
NO_ANIMAL = 'No animals, no birds, no dogs, no fish of any kind anywhere in the image.'
ANIMALS = {
    '05': 'The only animals are three or four tiny honeybees near the roses, drawn simply in the print manner.',
    '10': 'The only animal is one small pale white butterfly resting on the wild roses, drawn simply in the print manner.',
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
 ('01', '北の夜の海と岩', '赤いろうそくと人魚 一',
  'A cold northern sea in Japan at night. Big dark blue waves roll slowly toward a group of black rocks near the shore. Between heavy clouds a pale moon shines through a gap, laying a thin silver path of light on the waves. The flat top of the largest rock is wet and gleaming, empty, as if someone has just been sitting there. Colours: deep blue-black sea, silver moonlight, dark rocks, slate clouds. Lonely, vast and hushed, but calm rather than frightening.'),
 ('02', '海辺の町と山のお宮', '赤いろうそくと人魚 二',
  'A small old fishing town on the coast of northern Japan at dusk. Low wooden houses with tiled roofs line the shore, and behind the town rises a small hill covered with pine trees. On top of the hill, among the pines, stands a small Shinto shrine with stone steps leading up to it, a few tiny lamps glowing at the shrine. At the foot of the hill one little shop has a warm light in its window and a hanging cloth sign with no writing. The sea is calm and violet in the evening light. Colours: violet and rose dusk sky, dark green pines, warm amber windows, grey roofs, calm violet sea. Quiet and homely.'),
 ('03', '赤い絵のろうそく', '赤いろうそくと人魚 三',
  'Inside a small old Japanese candle shop at night, lit by a single oil lamp. On a low wooden counter stand rows of tall white candles, each one hand-painted in bright red with simple pictures of seashells, seaweed and waves. A small brush and a dish of red paint lie beside them. Through the open paper sliding door, the dark sea and the moon can be seen far away. Colours: warm amber lamplight, white candles with vivid red painting, dark wooden interior, deep blue night outside. Warm, careful and quietly beautiful. The candles are unlit.'),
 ('04', '嵐の海と山の赤い灯', '赤いろうそくと人魚 四・五',
  'The same coast of northern Japan on a stormy night. Huge dark waves crash on the black rocks and the sky is a mass of dark rolling clouds. High on the pine-covered hill above the town, at the little shrine, one small red candle flame glows steadily in the darkness, the only warm light in the whole scene. The houses of the town below are dark. Colours: dark slate and indigo storm, white wave crests, black rocks, one small vivid red light. Wild and sad, but drawn calmly, with clear shapes and no lightning.'),
 ('05', '国境の石碑と野ばら', '野ばら（前半）',
  'A quiet border between two countries in an open grassy plain on a late spring afternoon, drawn as a soft evening light. A single old stone marker stands in the grass, and beside it a large bush of white wild roses is in full bloom. A small wooden guard hut stands on each side. On a flat stone near the roses lies a wooden shogi board with its pieces, as if a game was just paused. Far away, low blue hills. Colours: soft green grass, white roses, grey stone, warm gold evening light, pale blue sky. Peaceful, warm and friendly.'),
 ('06', '秋の国境と枯れた野ばら', '野ばら（後半）',
  'The same border plain in late autumn at dusk. The grass has turned brown and gold, and the wild rose bush beside the old stone marker has withered, only a few dry leaves and red rose hips left on its bare branches. The guard huts are empty. A long line of pale clouds drifts south above the low hills, and the evening sky is cool rose fading to grey-blue. Colours: brown and gold grass, grey stone, dry rose bush with red hips, rose and grey-blue sky. Lonely, quiet and gently sad.'),
 ('07', '眠い町', '眠い町（前半）',
  'A strange old small town in Japan on a moonlit night where everyone is asleep. Narrow empty streets of low old houses with closed wooden shutters, a crumbling yellow earthen wall running along the street, and a few bare trees. No smoke from any chimney and not a single light in any window. A pale blue full moon shines over everything and long soft shadows lie across the road. Colours: pale blue moonlight, dusty yellow earthen wall, grey-brown wood, deep blue sky. Utterly still, drowsy and dreamlike.'),
 ('08', '眠りの砂の袋', '眠い町（後半）',
  'A large old cloth sack, tied loosely at the top, rests on a moonlit hilltop path in Japan. A thin stream of fine silver sand spills from its mouth and drifts away on the night wind in a long glittering ribbon, floating out over a wide valley where far-away towns, railway lines and factory chimneys lie small and quiet under the moon. Colours: deep indigo sky, silver moon, glittering silver sand, dark hills, tiny faint lights of distant towns. Magical, calm and sleepy.'),
 ('09', '月夜の家と眼鏡', '月夜と眼鏡（前半）',
  'A small old house at the edge of a quiet Japanese town on a mild early-summer night. Through the open window a warm oil lamp glows on a low table where a sewing box, a spool of thread, a needle cushion and a pair of round old-fashioned spectacles are laid out. Outside, a big full moon pours pale blue light over the green trees and fields, so that everything looks as if it were soaking in warm water. Colours: warm amber lamplight, pale blue moonlight, deep green leaves, dark blue sky. Gentle, calm and kind.'),
 ('10', '月夜の花園と白い野ばら', '月夜と眼鏡（後半）',
  'A small flower garden behind an old Japanese house on a bright moonlit night. Many flowers are in full bloom, and along the fence a thick bank of white wild roses blooms like snow. A narrow path leads through the garden toward the fence. The full moon is high and the whole garden glows silver and pale blue. Colours: silver moonlight, white roses, soft pinks and blues of other flowers, deep green leaves, deep blue sky. Very quiet, gentle and lovely, like the last page of a fairy tale.'),
 ('11', 'サムネ：月夜の海と赤いろうそく', 'サムネ専用',
  'A dark calm sea in northern Japan at night under a large pale full moon. In the foreground, slightly to the right of centre, a single tall white candle painted with red seashells and waves stands on a flat black rock by the water, its small flame burning steadily, clear and readable. A silver path of moonlight lies across the waves behind it. The left third of the picture is calm open sea and sky with no detail, so that large text can be placed there. Colours: deep indigo sky, silver moon, dark sea, black rock, white candle with vivid red painting, small warm flame. Clear, quiet and haunting but gentle.'),
]


def full(body, n):
    return f"{body} {NOBODY} {ANIMALS.get(n, NO_ANIMAL)} {STYLE}"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    out = ['# RDG07 コピー用プロンプト — 小川未明 赤いろうそくと人魚・野ばら・眠い町・月夜と眼鏡（新版画・10場面＋サムネ）', '',
           '生成は本人かCodex。各ブロックを**そのまま全文**貼る（画風と露出の文まで含む）。16:9・横長。',
           '置き場：`bgm/RDG07_小川未明童話集/画像/rdg07_NN.png`（NN＝下の番号。サムネは rdg07_11.png）。',
           '全場面に人物・人魚を描かない（05の蜂・10の蝶だけ描く）。昼の場面も夕方・夜として描かせる。受け取ったら明るさの並びと潰れを測る。', '']
    for n, name, where, body in SCENES:
        text = full(body, n)
        (OUT_DIR / f'{n}_{name}.txt').write_text(text + '\n')
        out += [f'## {n}_{name}（{where}）', '', '```', text, '```', '']
    MD.write_text('\n'.join(out))
    print(len(SCENES), max(len(full(s[3], s[0])) for s in SCENES))


if __name__ == '__main__':
    main()
