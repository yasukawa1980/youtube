"""KCF09「初春の座敷」の Suno 6種と画像5枚の全文を作る（KCF08 の形をそのまま流用）。

  python3 プロンプト生成.py   → bgm/KCF09_コピー用プロンプト.md と _suno_prompts.js を書き、禁句を機械で確かめる
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
MD = HERE.parent / 'KCF09_コピー用プロンプト.md'
JS = HERE / '_suno_prompts.js'

HEAD = ('for solo acoustic grand piano alone — no strings, no bass, no drums, no guitar, no synth, '
        'no pad, no koto, no flute, no bells.')
TAIL = ('Recorded close in a small wooden room, a little natural room sound, no long reverb.\n'
        'A long, continuous, slowly unfolding piece with no clear sections and no ending.\n'
        'It continues in this same way for many minutes.\n'
        'For working, reading and studying in a quiet cafe.\n'
        'Pure instrumental. No lyrics. No vocals. No vocalise. No choir. No humming. '
        'No wordless singing. No aahs. Instruments only.')

SUNO = {
    'A': ('祝いの序（D major）', 'Classical solo piano in D major, 60 BPM',
          'A calm, festive prelude: broad, ringing chords in the middle and low register moving in a '
          'slow, stately processional, with a simple, noble tune on top, every phrase open and '
          'allowed to settle. Clear, bright and composed, like the first morning light of the year lying '
          'white on paper screens in a quiet old room. In the manner of a nineteenth-century piano prelude, '
          'never jazz, never grand or loud.'),
    'B': ('子守歌（C major）', 'Classical solo piano in C major, 56 BPM, 3/4 time',
          'A tender cradle song: a gentle rocking figure in the left hand, two soft beats and a rest, and a '
          'simple, singing melody above that rises a little and falls back home, legato and hushed. '
          'Peaceful and safe, like a warm room on a still winter morning when the whole house is quiet. '
          'In the manner of a nineteenth-century piano berceuse, never jazz.'),
    'C': ('松風（A♭ major）', 'Classical solo piano in A flat major, 66 BPM',
          'A flowing piece of soft, rippling broken chords that keep the same gentle shape while the harmony '
          'slowly changes, with a long, calm melody floating in the upper middle register. Airy and serene, '
          'like a light winter breeze moving through pine branches in a sunlit garden. In the manner of a '
          'nineteenth-century piano nocturne played in daylight, never jazz.'),
    'D': ('書き初め（A minor→C major）', 'Classical solo piano in A minor, 72 BPM',
          'A clear two-voice piece: two lines, one in each hand, answering and following each other '
          'patiently like a small invention, each note placed with care and evenness, a little serious at '
          'first and then opening into the light of C major. Focused, clean and calm, like a fresh brush '
          'stroke of black ink on white paper. Like a baroque two-part invention played softly and legato on '
          'a modern piano. Never jazz, no swing.'),
    'E': ('初日のうた（E major）', 'Classical solo piano in E major, 64 BPM',
          'A warm, hymn-like song: a broad melody sung high in the right hand over full, soft chords that '
          'move slowly beneath it, hopeful and gently glowing, never dramatic. Like the low winter sun '
          'rising and slowly warming the wooden floor of a quiet room. In the manner of a nineteenth-century '
          'piano song, never jazz.'),
    'F': ('梅のつぼみ（G major）', 'Classical solo piano in G major, 92 BPM, 2/4 time',
          'A light, graceful little piece in the upper register: a neat, cheerful melody of small flowing '
          'notes over a soft, even accompaniment, playful but quiet, smooth and legato, never loud. Fresh and '
          'delicate, like tiny buds opening on a bare branch in clear, cold sunlight. In the manner of a '
          'nineteenth-century piano miniature or sonatina, never jazz.'),
}
BANNED = ['short', 'brief', 'staccato', 'detached', 'stop', 'cut off', 'wide silences', 'walking',
          'Japanese', 'pentatonic', 'New Year', 'Christmas', 'shamisen']

# ---- 画像 ----------------------------------------------------------------
STYLE = ('Oil painting on canvas: thick impasto in the lit areas with visible brush and palette-knife marks, '
         'thin scumbled paint in the shadows, clear pale winter morning daylight, calm, quiet and festive '
         'in a restrained way. Painterly, clearly not a photograph. Strong clear difference between the light '
         'and dark masses so the image still reads when reduced to a thumbnail.')
RULES = ('No people, no figures, no animals. No text, no signature, no seal stamp, no lettering of any kind. '
         'Do not place any mark, monogram or initials in any corner of the image. Any hanging scroll is '
         'painted only with a simple ink picture of pine branches, with NO characters, NO calligraphy and NO '
         'writing at all; any noren curtain, signboard, paper or envelope is completely plain. No modern '
         'objects: no power lines, no electric appliances, no lamps, no plastic, no computers, no printed signs '
         'or labels.')
WORLD = ('This is a small JAPANESE cafe inside an old wooden folk house (kominka) on the clear, sunny, still '
         'morning of the first day of the new year: a tatami-matted zashiki room with a tokonoma alcove, '
         'dark polished wooden posts and engawa boards, paper shoji screens and sliding fusuma doors, '
         'earthen clay walls, a round ceramic hibachi brazier with a low bed of glowing charcoal in white ash '
         'and a small iron kettle on a trivet, flat zabuton cushions, plain ceramic yunomi teacups or a white '
         'cup and saucer on a low lacquered tray. The quiet New Year feeling comes ONLY from these: a small '
         'kagami-mochi (two stacked round white rice cakes with one small bitter orange on top) on a plain '
         'wooden stand in the alcove, a simple arrangement of young pine branches with '
         'ornamental kale leaves (habotan) in a plain vase, a plain straw shimenawa rope '
         'with white zigzag paper strips over the entrance, and outside, a pair of plain kadomatsu made of '
         'three cut green bamboo stems and pine. Soft white frost in the garden and a clear pale blue sky. '
         'No snow anywhere. The fire is ONLY a low bed of glowing charcoal in the brazier: no flames, no smoke. '
         'NO irori sunken hearth, no pot hook. No wood stove. No persimmons, no mikan baskets, no narcissus, '
         'no senryo berries. No plum blossom, no cherry blossom, no autumn leaves. No red-and-white striped '
         'curtains, no gold folding screens, no gaudy decoration, no fireworks, no lanterns lit at night. '
         'Absolutely no Western cafe or cottage look: no fireplace with a mantelpiece, no log cabin, no leather '
         'armchairs or sofas, no Persian rugs, no wrought-iron or wicker furniture, no brick, no stained glass, '
         'no lace curtains, no Christmas decoration. THE INTERIOR SIDE IS ALSO LIT: the room in front of and '
         'beside any window or screen is open and clearly visible, never a dark silhouette against a bright '
         'opening; morning daylight bounces off the tatami, the paper screens and the clay walls onto the '
         'alcove, the brazier and the objects in the foreground so they keep their colour and texture; the '
         'dark posts still show their wood grain. Each picture in this set is seen from a clearly different '
         'viewpoint; do not repeat the composition of another scene. Wide 16:9 landscape. Exposed so that '
         'texture is clearly visible everywhere. Shadows are lifted and open, full of visible detail, nothing '
         'crushed to pure black. High dynamic range, rich texture even in the darkest areas.')
OUTPUT = ('Output exactly 1920 x 1080 pixels, landscape 16:9. Single full-frame image. UNSIGNED painting. Every '
          'corner must contain only natural scene paint strokes, absolutely no cursive signature-like strokes.')

IMAGES = [
    ('01', '座敷の全景', '',
     'The zashiki room of a Japanese folk-house cafe on the clear morning of New Year\'s Day, seen from a '
     'standing height at the far corner of the room, looking diagonally across the tatami toward the tokonoma '
     'alcove. In the alcove: a small kagami-mochi on a plain wooden stand, a plain vase of young pine '
     'branches with a few habotan leaves, and a hanging scroll painted only with a simple ink pine. In the '
     'middle of the room, a round ceramic hibachi with a small iron kettle and a thin wisp of steam, two '
     'zabuton cushions and a low lacquered tray with two teacups. On the right, a long row of shoji screens '
     'glows white with low morning sun, and long soft shafts of sunlight lie across the tatami. Pale green-gold '
     'tatami, cream shoji, ochre clay wall, dark polished posts, the white of the rice cakes and the small '
     'orange. The brightest thing is the glowing row of shoji; the second brightest is the sunlit tatami.'),
    ('02', '縁側の手元', '',
     'A close, low view on the sunny engawa veranda of a Japanese folk-house cafe on the clear morning of '
     'New Year\'s Day, at the height of someone sitting on the boards. In the foreground, on the warm polished '
     'veranda boards, a low lacquered tray with a white cup and saucer with steam rising and a small plate '
     'with a plain white round sweet. Low morning sun falls across the tray from the left. Beyond the edge of '
     'the veranda, softly blurred, a frosty garden with moss and stepping stones silvered white, a stone '
     'lantern with no light, a few young pines and a clear pale blue sky. Warm, still and intimate. The '
     'brightest things are the sunlit boards and the white cup; the garden is bright and crisp.'),
    ('03', '門松のある表口', '★屋外。いちばん明るい絵＝ショートの安全牌。',
     'Outdoors, at the front of an old Japanese folk house that is now a quiet cafe, on the clear, cold '
     'morning of New Year\'s Day, looking at the entrance from the swept earth path. A deep thatched roof '
     'catches the low morning sun. Over the plain wooden sliding door hangs a simple straw shimenawa rope '
     'with white zigzag paper strips, and on each side of the door stands a plain kadomatsu of three cut '
     'green bamboo stems with pine branches, bound with straw. The door is slid half open so that the sunlit '
     'earthen entrance hall and a glimpse of the tatami room inside can be seen, lit, never a black hole. '
     'White frost on the moss beside the path and a deep clear blue sky. Crisp, bright and still. This is '
     'the brightest picture of the set: sunlit thatch, green bamboo, white frost and blue sky.'),
    ('04', '襖ごしの次の間', '',
     'Looking from one tatami room into the next through a pair of fusuma doors slid wide open, in a Japanese '
     'folk-house cafe on the clear morning of New Year\'s Day, from a low viewpoint near the tatami as if '
     'kneeling. The near room is in soft shade with the dark edge of the fusuma frame on both sides; the far '
     'room is filled with morning light through its shoji, and in it a round ceramic hibachi with a small '
     'iron kettle, steam rising, a zabuton beside it and a low tray with a teacup. On the far wall, part of '
     'the tokonoma with its plain vase of young pine. Deep, layered and calm. The brightest thing is the far '
     'room\'s glowing shoji; the hibachi and tray between are clearly lit by bounced light.'),
    ('05', 'サムネ専用',
     '★構図の指定がほかの4枚と違う。題字が左に乗る。★★左3分の1を明るい障子・白い壁にしない。本編には使わない。',
     'The zashiki room of a Japanese folk-house cafe on the clear morning of New Year\'s Day, arranged so '
     'that the LEFT THIRD of the frame is simple and quiet and DARK, and the subject sits on the RIGHT. On '
     'the right two-thirds: the tokonoma alcove with a small kagami-mochi on a plain wooden stand and a vase '
     'of young pine, in front of it a round ceramic hibachi with a small iron kettle and white steam, a '
     'zabuton and a low tray with a white cup; behind and beside them shoji screens glowing with morning sun, '
     'so that the picture is immediately readable as a calm Japanese room on New Year morning even at '
     'thumbnail size. The LEFT THIRD is ONLY a broad dark polished wooden post and the dark earthen clay wall '
     'beside it, deep in shade, even and low in detail: no shoji, no window, no cup, no vase, no scroll, '
     'nothing to read, a calm DARK ground for title characters. Strong contrast between the lit alcove and '
     'shoji on the right and the dark wood and clay on the left.'),
]


def main():
    js = {}
    lines = ['# KCF09「初春の座敷」コピー用プロンプト（2026-12-23 / Claude）', '',
             '設計は `bgm/KCF09_テーマ設計.md`。巻の設定は `bgm/volumes/kcf09.yaml`。'
             'このファイルは `bgm/KCF09_初春の座敷/プロンプト生成.py` から作る（手で直さない）。', '',
             '## Suno（ピアノ独奏・6種×8テイク）', '',
             '- Style 欄にそのまま貼る。**各プロンプト4回生成（1回2曲）＝8テイク**。保存名は `kcf09_A-1` 〜 `kcf09_F-8`',
             '- **長さはカスタム3:30**（スライダーに JS で `focus()` → 実キー ArrowRight）',
             '- 書き出し先は **`/Volumes/ESD-02/Suno書き出し/KCF09_48曲/`**（wav は `wav/`）',
             '- 禁句（' + '・'.join(f'`{b}`' for b in BANNED) + '）が無いことを生成時に機械で確かめた', '']
    for k, (name, lead, body) in SUNO.items():
        text = f'{lead}, {HEAD} {body}\n{TAIL}'
        hit = [b for b in BANNED if b.lower() in text.lower()]
        assert not hit, (k, hit)
        js[k] = text
        lines += [f'### {k} — {name}（{len(text)}字）', '', '```', text, '```', '']
    lines += ['---', '', '## 画像（4場面＋サムネ・合成済みの全文）', '',
              '- 1枚ずつ、コードブロックの中身をそのまま貼る。共通の末尾は合成済み',
              '- 保存名は `kcf09_01.png` 〜 `kcf09_05.png`。受け取りは `bgm/KCF09_初春の座敷_画像/` → 作業先 `画像/`',
              '- 届いたら：16未満の割合（潰れ）／9:16 に切った題字帯の明るさ／5枚の構図の相関／四隅の署名と、掛軸・紙に字が出ていないかを等倍で', '']
    for no, name, note, scene in IMAGES:
        lines += [f'### {no} — {name}', '']
        if note:
            lines += [note, '']
        lines += ['```', f'{scene}\n\n{STYLE} {RULES} {WORLD}\n\n{OUTPUT}', '```', '']
    MD.write_text('\n'.join(lines))
    JS.write_text('window.__P=' + json.dumps(js, ensure_ascii=False) + ';\n')
    print(MD, 'Suno', {k: len(v) for k, v in js.items()})


if __name__ == '__main__':
    main()
