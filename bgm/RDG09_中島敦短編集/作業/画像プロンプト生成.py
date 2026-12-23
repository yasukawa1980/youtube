"""RDG09の絵のプロンプト全文を書き出す（コピー用md と 場面ごとのtxt）。生成は本人かCodex。RDG08版を流用。

舞台は中国（山月記・名人伝）とアッシリア（文字禍）だが、画風はシリーズの新版画のまま揃える。
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT_DIR = HERE.parent / '画像プロンプト'
MD = HERE.parent.parent / 'RDG09_コピー用プロンプト.md'

NOBODY = 'No people, no human figures, no silhouettes of people, no faces, no hands, no cats.'
NO_ANIMAL = 'No animals, no birds, no dogs, no fish of any kind anywhere in the image.'
ANIMALS = {
    '02': 'The only animal is one tiger, drawn calmly in the print manner, not snarling, not attacking, no blood.',
    '04': 'The only animal is one small tiger seen from far away, drawn calmly in the print manner, no blood.',
    '10': 'The only creature is one kite bird circling very high and small in the sky.',
    '12': 'The only animal is one tiger, drawn calmly in the print manner, not snarling, not attacking, no blood.',
}
STYLE = ('Drawn as a Japanese shin-hanga woodblock print in the manner of the 1920s-30s revival: flat layered areas of colour, '
         'visible woodgrain in the flat passages, softly gradated sky (bokashi), Western perspective and cast light held '
         'inside Japanese printmaking. Everything in the scene is drawn as part of the print, in the same flat woodblock '
         'manner, never photographic. Calm, dreamlike and hushed. Strong clear difference between the light and dark masses '
         'so the image still reads when reduced to a thumbnail. No text, no signature, no seal stamp, no lettering of any '
         'kind. No modern objects: no power lines, no cars, no plastic, no electric lights. Wide 16:9 landscape. Exposed so that '
         'texture is clearly visible everywhere. Shadows are lifted and open, full of visible detail, nothing crushed to '
         'pure black. High dynamic range, rich texture even in the darkest areas.')
TABLETS = ('The clay tablets carry only tiny, indistinct pressed wedge marks like texture, never readable letters, '
           'never any modern alphabet or Chinese characters.')

SCENES = [
 ('01', '月の残る山道', '山月記',
  'A lonely mountain road in ancient China in the last hour before dawn. The road winds between dark forest and tall '
  'grass toward distant layered blue peaks, and a pale moon still hangs low in the west. Dew shines faintly on the grass '
  'beside the road. Colours: deep indigo and slate-blue hills, silver moon, dark green grass, a thin band of pale light '
  'on the horizon. Lonely, cool and very quiet. The landscape is plainly Chinese: sharp karst-like peaks and old pines.'),
 ('02', '叢の中の虎', '山月記',
  'Tall autumn grass at the edge of a forest in ancient China under a bright moon. Half hidden in the grass, a single '
  'tiger lies low and still, only its head and striped shoulder visible, its eyes looking down and away as if ashamed, '
  'not threatening. Moonlight silvers the tops of the grass; the forest behind is deep blue. Colours: deep blue night, '
  'silver-white grass tips, muted amber and black stripes. Sad, gentle and hushed.'),
 ('03', '白露の草地', '山月記',
  'A small grassy clearing in a forest in ancient China in the moonlight just before dawn. Heavy white dew lies on '
  'every blade of grass and glitters coldly, and a cold wind moves the tops of the trees. Through the trees, faint '
  'mountains and a pale moon beginning to fade. Colours: cold blue and silver, dark green, a faint touch of grey dawn. '
  'Still, sorrowful and beautiful.'),
 ('04', '丘の上の虎と白い月', '山月記',
  'Seen from a road far below, a small grassy hill in ancient China at the first light of dawn. On the top of the hill, '
  'small against the wide pale sky, a tiger stands on a rock looking up toward a fading white moon. The road in the '
  'foreground is empty and leads away. Colours: pale grey-blue sky warming to rose at the horizon, dark hill, white '
  'moon, a tiny dark-and-amber tiger. Vast, lonely and calm, the last scene of the story.'),
 ('05', '宮殿の書庫', '文字禍',
  'The library of an ancient Assyrian palace in the city of Nineveh, at evening. Long rows of plain wooden shelves hold '
  'hundreds of flat clay tablets stacked on their edges. A small clay oil lamp burns on a low table, and through a tall '
  'doorway between massive mud-brick walls the sky glows deep orange over flat roofs and a distant river. ' + TABLETS +
  ' Colours: warm ochre clay, deep brown shadows, amber lamplight, orange and violet sky. Ancient, dusty and quiet.'),
 ('06', 'ランプと一枚の粘土板', '文字禍',
  'Close view of a low wooden reading table in the same ancient Assyrian library at night. In the warm circle of a small '
  'clay oil lamp lies one flat clay tablet, and beside it a reed stylus. Around the circle of light, the dark shelves of '
  'tablets fade into shadow. ' + TABLETS + ' Colours: warm amber light, ochre clay, deep brown and blue shadows. '
  'Mysterious, still and a little uncanny.'),
 ('07', '地震のあとの書庫', '文字禍',
  'The same ancient Assyrian library in the quiet morning after an earthquake. Several wooden shelves have toppled and '
  'a great heap of fallen clay tablets lies across the floor in a soft drift of dust. A broad shaft of pale morning '
  'light falls through the tall doorway onto the heap, and the dust hangs still in the air. Nothing else moves. ' + TABLETS +
  ' Colours: pale gold morning light, ochre clay, grey dust, soft brown shadows. Silent and strangely peaceful.'),
 ('08', '機織りの部屋', '名人伝',
  'Inside a simple house in the old Chinese city of Handan on a bright afternoon. A large wooden loom stands by a window '
  'with a half-woven bolt of cloth, and its wooden shuttle rests in the threads. Sunlight falls through the window lattice '
  'onto the loom and the plain earthen floor beneath it. Colours: warm honey wood, cream cloth, soft blue window light. '
  'Calm, humble and patient.'),
 ('09', '南の窓の一本の糸', '名人伝',
  'A south-facing window of a simple old Chinese house. From the top of the open window lattice hangs one single long '
  'thread, perfectly still, shining in the sunlight against the bright sky. Outside, through the window, the seasons '
  'seem to pass: bare branches on one side and fresh leaves on the other. Colours: bright pale sky, warm wood, one fine '
  'line of silver thread. Quiet, focused and meditative.'),
 ('10', '霍山の頂', '名人伝',
  'The summit of a steep rocky mountain in ancient China, high above a sea of white clouds. Narrow ledges and twisted '
  'old pines cling to the sheer cliffs, and a thin path winds up toward a tiny hermit hut at the very top. Far above, '
  'one small bird circles in the wide blue sky. Colours: grey-blue rock, dark green pines, white clouds, clear deep '
  'blue sky. Lofty, silent and immense.'),
 ('11', '壁の弓と晩年の家', '名人伝',
  'A quiet room in an old Chinese house in the soft light of a late autumn afternoon. On the plain clay wall hangs a '
  'long unstrung bow, covered with fine dust, as if forgotten for many years. Below it, a low table with a teapot and '
  'a single cup, and through the open door a small garden with a few yellow leaves falling. Colours: warm grey wall, '
  'soft gold light, faded brown bow, pale yellow leaves. Peaceful, empty and serene, the last scene of the volume.'),
 ('12', 'サムネ：月下の叢の虎', 'サムネ専用',
  'Tall grass at the edge of a forest in ancient China under a very large pale full moon. In the foreground, to the right '
  'of centre, one tiger sits clearly visible in the grass, its striped head and shoulders lit by the moon, gazing up at '
  'the moon calmly and sadly. The left third of the picture is calm deep blue sky and dark distant hills with no detail, '
  'so that large text can be placed there. Colours: deep indigo sky, large silver moon, silver grass tips, amber and '
  'black stripes. Clear, quiet, melancholy and easy to read at a small size.'),
]


def full(body, n):
    return f"{body} {NOBODY} {ANIMALS.get(n, NO_ANIMAL)} {STYLE}"


def main():
    OUT_DIR.mkdir(exist_ok=True)
    out = ['# RDG09 コピー用プロンプト — 中島敦 短編集（山月記・文字禍・名人伝／新版画・11場面＋サムネ）', '',
           '生成は本人かCodex。各ブロックを**そのまま全文**貼る（画風と露出の文まで含む）。16:9・横長。',
           '置き場：`bgm/RDG09_中島敦短編集/画像/rdg09_NN.png`（NN＝下の番号。サムネは rdg09_12.png）。',
           '全場面に人物を描かない（動物は虎02・04・12と鳥10だけ）。舞台は中国とアッシリアだが画風は新版画で揃える。',
           '受け取ったら明るさの並びと潰れ、粘土板に読める字が出ていないかを測る。', '']
    for n, name, where, body in SCENES:
        text = full(body, n)
        (OUT_DIR / f'{n}_{name}.txt').write_text(text + '\n')
        out += [f'## {n}_{name}（{where}）', '', '```', text, '```', '']
    MD.write_text('\n'.join(out))
    print(len(SCENES), max(len(full(s[3], s[0])) for s in SCENES))


if __name__ == '__main__':
    main()
