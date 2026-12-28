"""IRO34 のサムネ（Claude 2026-12-28）。用途「お正月BGM」を青空に大きく置く。A＝S1 初日の出のあと／B＝S3 初詣の石段 の2案。

字の後ろは黒でなく濃い青をうすく敷く（iro32 と同じ）。
"""
import importlib.util
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('t32', R / 'iro32_用途中心サムネを作る.py'); u = importlib.util.module_from_spec(s); s.loader.exec_module(u); t = u.t
OUT = Path('/Users/ryo/Desktop/BGM/IRO/Morning/34_あけましていい天気/_work/用途中心サムネ')
W = Path('/Volumes/ESD-02/IRO/IRO34_素材_元日の朝1時間/_映像作業')


def lines(big, k=1.0):
    return [('お正月BGM', t.HEAVY, big, t.WHITE, 22 * k), ('元旦の朝に', t.BOLD, 50 * k, t.YELLOW, 20 * k),
            ('明るいポップ｜1時間', t.MID, 38 * k, t.WHITE, 18 * k), ('あけまして、いい天気。', t.MID, 27 * k, t.WHITE, 0)]


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for tag, sc, big, k, x, y in (('A', 'S1', 128, 1.0, 480, 26), ('B', 'S3', 88, .8, 446, 16)):
        im, b = u.put(Image.open(W / f'{sc}.png').convert('RGB').resize((1280, 720), Image.LANCZOS), lines(big, k), x, y)
        im.save(OUT / f'iro34_サムネ_案{tag}.jpg', quality=92)
        im.resize((168, 95), Image.LANCZOS).save(OUT / f'iro34_サムネ_案{tag}_168px.png'); print(tag, b)
        if tag == 'A': im.save(OUT / 'iro34_サムネ.jpg', quality=92)
