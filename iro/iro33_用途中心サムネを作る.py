"""IRO33 のサムネ（Claude 2026-12-28）。用途「大掃除BGM」を青空に大きく置く。A＝S4 玄関のしめ飾り／B＝S1 本棚のほこり の2案。

字の後ろは黒でなく濃い青をうすく敷く（iro32 と同じ）。
"""
import importlib.util
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('t32', R / 'iro32_用途中心サムネを作る.py'); u = importlib.util.module_from_spec(s); s.loader.exec_module(u); t = u.t
OUT = Path('/Users/ryo/Desktop/BGM/IRO/Morning/33_一年ぶんきれいにする/_work/用途中心サムネ')
W = Path('/Volumes/ESD-02/IRO/IRO33_素材_大掃除1時間/_映像作業')


def lines(big, k=1.0):
    return [('大掃除BGM', t.HEAVY, big, t.WHITE, 22 * k), ('年末の掃除・片づけに', t.BOLD, 50 * k, t.YELLOW, 20 * k),
            ('明るいスウィング｜1時間', t.MID, 38 * k, t.WHITE, 18 * k), ('一年ぶん、きれいにする。', t.MID, 27 * k, t.WHITE, 0)]


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    for tag, sc, big, k, x, y in (('A', 'S4', 128, 1.0, 36, 28), ('B', 'S1', 90, .9, 640, 96)):
        im, b = u.put(Image.open(W / f'{sc}.png').convert('RGB').resize((1280, 720), Image.LANCZOS), lines(big, k), x, y)
        im.save(OUT / f'iro33_サムネ_案{tag}.jpg', quality=92)
        im.resize((168, 95), Image.LANCZOS).save(OUT / f'iro33_サムネ_案{tag}_168px.png'); print(tag, b)
        if tag == 'A': im.save(OUT / 'iro33_サムネ.jpg', quality=92)
