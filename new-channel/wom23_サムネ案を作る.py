"""Quiet Origins 第23話 サムネ案A・Bの比較（Claude 2026-12-20）。原寸はESD-02。A=ヤヌスのメダル(Y01-A) B=1月の食卓(Y02-A)。"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
Image.MAX_IMAGE_PIXELS = None
S = Path('/Volumes/ESD-02/新チャンネル/EP023_January1/素材'); O = Path(__file__).resolve().parent / 'サムネ確認用/wom23'
F = '/System/Library/Fonts/Supplemental/Arial Black.ttf'
SPEC = {'A': ('Y01-A.jpg', (640, 600, 1760, 990), ['WHY', 'JANUARY', '1?'], 0.92),
        'B': ('Y02-A.jpg', (330, 2650, 3700, 2081), ['WHY', 'JANUARY', '1?'], 0.80)}
SZ = [118, 118, 150]
out = {}
for k, (f, (x, y, w, h), lines, dk) in SPEC.items():
    im = Image.open(S / f).convert('RGB').crop((x, y, x + w, y + h)).resize((1280, 720), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32); g = np.clip(1 - np.arange(1280) / 900, 0, 1) ** 0.8 * dk
    a = a * (1 - g[None, :, None]) + np.array([14, 18, 34], np.float32) * g[None, :, None]
    im = Image.fromarray(a.astype('uint8')); d = ImageDraw.Draw(im); yy = 120
    for t, s in zip(lines, SZ):
        ft = ImageFont.truetype(F, s); l, tt, r, b = d.textbbox((0, 0), t, font=ft)
        d.text((54 - l, yy - tt), t, font=ft, fill=(255, 214, 92) if t == '1?' else 'white', stroke_width=5, stroke_fill=(12, 14, 26)); yy += b - tt + 34
    im.save(O / f'EP023_サムネ案_{k}.jpg', quality=90); out[k] = im
c = Image.new('RGB', (1300, 480), (24, 24, 24))
for i, k in enumerate('AB'):
    c.paste(out[k].resize((640, 360)), (i * 660, 0)); c.paste(out[k].resize((168, 94), Image.LANCZOS), (i * 660 + 10, 373))
c.save(O / 'EP023_サムネ案_AB.jpg', quality=90)
