"""IRO32 のサムネ（Claude 2026-12-27）。用途「朝カフェBGM」を青空に大きく置く。A＝S2 外の席／B＝S4 店の前の2案。

字の後ろは黒でなく濃い青をうすく敷く（青空を濁らせない）。
"""
import importlib.util, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('t29', R / 'iro29_用途中心サムネを作る.py'); t = importlib.util.module_from_spec(s); s.loader.exec_module(t)
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Cafe/32_少し早く出て朝カフェ'); OUT = MAC / '_work/用途中心サムネ'
W = Path('/Volumes/ESD-02/IRO/IRO32_素材_朝カフェ1時間/_映像作業')


def lines(big, k=1.0):
    return [('朝カフェBGM', t.HEAVY, big, t.WHITE, 22 * k), ('一日のはじまりに', t.BOLD, 50 * k, t.YELLOW, 20 * k),
            ('明るいボサノバ｜1時間', t.MID, 38 * k, t.WHITE, 18 * k), ('少し早く出て、朝カフェ。', t.MID, 25 * k, t.WHITE, 0)]


def put(base, ls, x, y, a=88):
    boxes = t.draw_lines(Image.new('RGB', base.size), ls, x, y, 1.0)
    m = Image.new('L', base.size, 0); d = ImageDraw.Draw(m)
    for b in boxes: d.rounded_rectangle((b[0] - 26, b[1] - 14, b[2] + 26, b[3] + 14), 26, fill=a)
    out = Image.composite(Image.new('RGB', base.size, (16, 84, 176)), base, m.filter(ImageFilter.GaussianBlur(24)))
    t.draw_lines(out, ls, x, y, 1.0); return out, boxes


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for tag, sc, big, k, x, y in (('A', 'S2', 96, .9, 300, 40), ('B', 'S4', 130, 1.0, 40, 24)):
        im, b = put(Image.open(W / f'{sc}.png').convert('RGB').resize((1280, 720), Image.LANCZOS), lines(big, k), x, y)
        im.save(OUT / f'iro32_サムネ_案{tag}.jpg', quality=92)
        im.resize((168, 95), Image.LANCZOS).save(OUT / f'iro32_サムネ_案{tag}_168px.png'); print(tag, b)
        if tag == 'B': im.save(OUT / 'iro32_サムネ.jpg', quality=92)
