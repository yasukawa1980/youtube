"""Quiet Origins 第25〜29話 サムネ案A・Bの比較（Claude 2026-12-25）。原寸はESD-02（変更しない）。
使い方: /usr/bin/python3 wom25-29_サムネ案を作る.py [話数...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
B = Path('/Volumes/ESD-02/新チャンネル'); H = Path(__file__).resolve().parent / 'サムネ確認用'
F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
D = {25: 'EP025_Atlantis', 26: 'EP026_Dracula', 27: 'EP027_Daruma', 28: 'EP028_Stonehenge', 29: 'EP029_ValentinesDay'}
# 素材, 切り抜き(左, 上, 幅の割合。高さは16:9), 字の側, 字[(文, 大きさ, 色)], 暗くする濃さ, 字の上端。割合が1を超える分は余白を地の色で足す
SPEC = {
 25: {'A': ('A01.jpg', (.17, .205, .62), 'L', [('ATLANTIS', 128, 'y'), ('MAPPED?', 122, 'w')], .9, 40),
      'B': ('A25.jpg', (0, .10, 1), 'L', [('ATLANTIS', 170, 'y'), ('REAL?', 150, 'w')], .55, 50)},
 26: {'A': ('D01.jpg', (-.62, .17, 1.45), 'L', [('REAL', 170, 'w'), ('DRACULA?', 128, 'y')], .85, 180),
      'B': ('D02.jpg', (-.75, 0, 1.75), 'L', [('NOT', 170, 'w'), ('VLAD?', 150, 'y')], .85, 180)},
 27: {'A': ('D23_118096.jpg', (-.62, .42, 1.62), 'L', [('NO', 200, 'w'), ('ARMS?', 170, 'y')], .85, 150),
      'B': ('D01_136785.jpg', (-.62, .32, 1.5), 'L', [('NO', 200, 'w'), ('ARMS?', 170, 'y')], .85, 150)},
 28: {'A': ('S02.jpg', (0, .10, 1), 'L', [('WHO', 170, 'w'), ('BUILT IT?', 130, 'y')], .8, 40),
      'B': ('S01.jpg', (.42, .30, .45), 'L', [('WHO', 170, 'w'), ('BUILT IT?', 130, 'y')], .5, 30)},
 29: {'A': ('V17.jpg', (.0, .14, .72), 'R', [('LOVE', 170, 'y'), ('BIRDS?', 140, 'w')], .5, 400),
      'B': ('V24.jpg', (-.55, .02, 1.5), 'L', [('WHY', 170, 'w'), ('LOVE?', 160, 'y')], .85, 180)}}
def make(n, k):
    f, (x, y, w), side, lines, dk, yy = SPEC[n][k]
    im = Image.open(B / D[n] / '素材' / f).convert('RGB'); W, Hh = im.size
    x, y, w = int(x * W), int(y * Hh), int(w * W); h = w * 9 // 16
    s = 1280 / w
    a = np.asarray(im.resize((max(1, int(W * s)), max(1, int(Hh * s))), Image.LANCZOS)); X, Y = int(x * s), int(y * s)
    ix = np.clip(np.arange(1280) + X, 0, a.shape[1] - 1); iy = np.clip(np.arange(720) + Y, 0, a.shape[0] - 1)
    c = a[iy][:, ix].astype(np.float32)
    out = (np.arange(1280) + X < 0) | (np.arange(1280) + X >= a.shape[1]); c[:, out] = (20, 22, 38)
    g = np.clip(1 - np.arange(1280) / 900, 0, 1); g = g * g * (3 - 2 * g) * dk
    if side == 'R': g = g[::-1]
    c = c * (1 - g[None, :, None]) + np.array([14, 18, 34], np.float32) * g[None, :, None]
    if f.startswith('D23'): c = 255 * (c.clip(0, 255) / 255) ** .72
    im = Image.fromarray(c.clip(0, 255).astype('uint8')); d = ImageDraw.Draw(im)
    for t, z, col in lines:
        ft = ImageFont.truetype(F, z); l, tt, r, b = d.textbbox((0, 0), t, font=ft)
        d.text(((1240 - r) if side == 'R' else (40 - l), yy - tt), t, font=ft, fill=(255, 214, 92) if col == 'y' else 'white', stroke_width=8, stroke_fill=(12, 14, 26)); yy += b - tt + 34
    return im
al = []
for n in [int(v) for v in sys.argv[1:]] or list(D):
    c = Image.new('RGB', (1300, 480), (24, 24, 24))
    for i, k in enumerate('AB'):
        im = make(n, k); im.save(H / f'wom{n}' / f'EP0{n}_サムネ案_{k}.jpg', quality=88)
        c.paste(im.resize((640, 360)), (i * 660, 0)); c.paste(im.resize((168, 94), Image.LANCZOS), (i * 660 + 10, 373))
    c.save(H / f'wom{n}' / f'EP0{n}_サムネ案_AB.jpg', quality=90); al.append(c)
s = Image.new('RGB', (1300, 490 * len(al)), 'white')
for i, c in enumerate(al): s.paste(c, (0, i * 490))
if len(al) == 5: s.save(H / 'EP025-029_サムネ案_一覧.jpg', quality=85)
