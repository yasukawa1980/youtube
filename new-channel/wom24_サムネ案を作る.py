"""Quiet Origins 第24話 サムネ案A・Bの比較（Claude 2026-12-25）。原寸はESD-02。A=囲いの中のユニコーン(U01-B) B=イッカクの博物画(U02-A、横倒しを起こす)。"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Image.MAX_IMAGE_PIXELS = None
S = Path('/Volumes/ESD-02/新チャンネル/EP024_UnicornHorn/素材'); O = Path(__file__).resolve().parent / 'サムネ確認用/wom24'
F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
# A は字を右に置く（角と顔を暗くしない）。素材, 回転, 切り抜き(x,y,w), 字[(文, 大きさ, 色)], 暗くする幅px, 濃さ, 字の上端
SPEC = {'A': ('U01-B.jpg', 0, (500, 700, 2060), [('REAL', 190, 'w'), ('HORN?', 165, 'y')], 800, 0.80, 60),
        'B': ('U02-A.jpg', -90, (330, 330, 2560), [('UNICORN?', 150, 'y')], 0, 0, 40)}
out = {}
for k, (f, rot, (x, y, w), lines, gw, dk, yy) in SPEC.items():
    im = Image.open(S / f).convert('RGB').rotate(rot, expand=True)
    im = im.crop((x, y, x + w, y + w * 9 // 16)).resize((1280, 720), Image.LANCZOS)
    if gw:
        a = np.asarray(im).astype(np.float32); g = np.clip(1 - np.arange(1280)[::-1] / gw, 0, 1) ** 0.6 * dk
        im = Image.fromarray((a * (1 - g[None, :, None]) + np.array([14, 18, 34], np.float32) * g[None, :, None]).astype('uint8'))
    d = ImageDraw.Draw(im)
    for t, s, c in lines:
        ft = ImageFont.truetype(F, s); l, tt, r, b = d.textbbox((0, 0), t, font=ft)
        d.text(((1240 - r) if gw else (40 - l), yy - tt), t, font=ft, fill=(255, 214, 92) if c == 'y' else 'white', stroke_width=8, stroke_fill=(12, 14, 26)); yy += b - tt + 34
    im.save(O / f'EP024_サムネ案_{k}.jpg', quality=88); out[k] = im
c = Image.new('RGB', (1300, 480), (24, 24, 24))
for i, k in enumerate('AB'):
    c.paste(out[k].resize((640, 360)), (i * 660, 0)); c.paste(out[k].resize((168, 94), Image.LANCZOS), (i * 660 + 10, 373))
c.save(O / 'EP024_サムネ案_AB.jpg', quality=90)
