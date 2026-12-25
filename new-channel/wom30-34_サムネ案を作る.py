"""Quiet Origins 第30〜34話 サムネ案A・Bの比較（Claude 2026-12-26）。原寸はESD-02（変更しない）。
使い方: /usr/bin/python3 wom30-34_サムネ案を作る.py [話数...]"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
B = Path('/Volumes/ESD-02/新チャンネル'); H = Path(__file__).resolve().parent / 'サムネ確認用'
F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
D = {30: 'EP030_SevenLuckyGods', 31: 'EP031_AchillesHeel', 32: 'EP032_NinjaBlack', 33: 'EP033_GlassSlipper', 34: 'EP034_DaysOfTheWeek'}
# 素材, 切り抜き(左, 上, 幅の割合。高さは16:9), 字の側, 字[(文, 大きさ, 色)], 暗くする濃さ, 字の上端。割合が1を超える分は余白を地の色で足す
SPEC = {
 30: {'A': ('F33.jpg', (-.28, .09, 1.24), 'L', [('WHY', 170, 'w'), ('THESE 7?', 135, 'y')], .85, 180),
      'B': ('F01.jpg', (-.60, .10, 1.60), 'L', [('WHY', 170, 'w'), ('THESE 7?', 135, 'y')], .85, 180)},
 31: {'A': ('A26.jpg', (-.25, .10, 1.25), 'L', [('WHY', 170, 'w'), ('THE HEEL?', 125, 'y')], .8, 40),
      'B': ('A11.tif', (-1.05, .12, 2.1), 'L', [('WEAK', 170, 'w'), ('SPOT?', 160, 'y')], .8, 180)},
 32: {'A': ('N02.jpg', (.07, .20, .85), 'L', [('REALLY', 150, 'w'), ('BLACK?', 160, 'y')], .97, 180),
      'B': ('N01.jpg', (.30, .19, .62), 'L', [('REALLY', 150, 'w'), ('BLACK?', 160, 'y')], .9, 180)},
 33: {'A': ('G06.tif', (-1.0, .10, 2.1), 'L', [('NOT', 180, 'w'), ('GLASS?', 160, 'y')], .8, 170),
      'B': ('G01.jpg', (.52, .55, .46), 'L', [('NOT', 180, 'w'), ('GLASS?', 160, 'y')], .9, 170)},
 34: {'A': ('D06.jpg', (-.20, .16, 1.15), 'L', [('WHO MIXED', 118, 'w'), ('THE WEEK?', 122, 'y')], .85, 200),
      'B': ('D02.jpg', (-.22, .52, 1.0), 'L', [('WHO MIXED', 118, 'w'), ('THE WEEK?', 122, 'y')], .85, 200)}}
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
    if f == 'F33.jpg': c = 255 * (c.clip(0, 255) / 255) ** .72  # 原画が暗いので明るくする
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
if len(al) == 5: s.save(H / 'EP030-034_サムネ案_一覧.jpg', quality=85)
