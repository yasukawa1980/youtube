"""朗読RDG01〜05の縦型ショートを、各巻3本ずつ書き出す（2026-12-07 本人「今までの朗読全てのショートを何本かずつ」）。

区間は字幕（SRT）の番号で指定する。本編の時刻＝字幕の時刻（本編は語りの0秒から始まる）。
本編は控えのESD-02から読む。書き出しはESD-EPB `BGM/9_朗読/ショート/`。
使い方： bgm/.venv-tts/bin/python bgm/RDG_ショート_制作.py [ID ...]
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from bgmkit.config import CTA_TEXT            # noqa: E402
from bgmkit.reading_short import make         # noqa: E402

SRC = Path('/Volumes/ESD-02/BGM/9_朗読')
OUT = Path('/Volumes/ESD-EPB/BGM/9_朗読/ショート')
WORK = OUT / '_work'

V = {
    'RDG01': dict(source=SRC / 'RDG01_素材_夢十夜/RDG01_夢十夜_朗読.mp4',
                  srt=HERE / 'RDG01_夢十夜/作業/narration.srt', img=HERE / 'RDG01_夢十夜/画像',
                  author='夏目漱石'),
    'RDG02': dict(source=SRC / 'RDG02_素材_芥川短編集/完成/RDG02_芥川短編集_朗読.mp4',
                  srt=HERE / 'RDG02_芥川短編集/作業/narration.srt', img=HERE / 'RDG02_芥川短編集/画像',
                  author='芥川龍之介'),
    'RDG03': dict(source=SRC / 'RDG03_素材_銀河鉄道の夜/完成/RDG03_銀河鉄道の夜_朗読_satomi.mp4',
                  srt=HERE / 'RDG03_銀河鉄道の夜/作業/narration_satomi.srt', img=HERE / 'RDG03_銀河鉄道の夜/画像',
                  author='宮沢賢治'),
    'RDG04': dict(source=SRC / 'RDG04_素材_太宰短編集/完成/RDG04_太宰治短編集_朗読.mp4',
                  srt=HERE / 'RDG04_太宰短編集/作業/narration_satomi.srt', img=HERE / 'RDG04_太宰短編集/画像',
                  author='太宰治'),
    'RDG05': dict(source=SRC / 'RDG05_素材_新美南吉短編集/完成/RDG05_新美南吉短編集_朗読.mp4',
                  srt=HERE / 'RDG05_新美南吉短編集/作業/narration_satomi.srt', img=HERE / 'RDG05_新美南吉短編集/画像',
                  author='新美南吉'),
}

# (ID, 巻, 字幕番号の始め, 終り, 絵, 横の位置, 動く幅, 題)
SHORTS = [
    ('RDG01_S1', 'RDG01', 30, 37, 'rdg01_01.png', 0.5, 0.25, '夢十夜\n第一夜'),
    ('RDG01_S2', 'RDG01', 241, 248, 'rdg01_02.png', 0.5, -0.25, '夢十夜\n第三夜'),
    ('RDG01_S3', 'RDG01', 455, 461, 'rdg01_03.png', 0.5, 0.25, '夢十夜\n第六夜'),
    ('RDG02_S1', 'RDG02', 47, 57, 'rdg02_02.png', 0.5, 0.25, '蜘蛛の糸'),
    ('RDG02_S2', 'RDG02', 172, 180, 'rdg02_04.png', 0.5, -0.25, 'トロッコ'),
    ('RDG02_S3', 'RDG02', 446, 453, 'rdg02_06.png', 0.5, 0.25, '杜子春'),
    ('RDG03_S1', 'RDG03', 3, 6, 'rdg03_01.png', 0.5, 0.25, '銀河鉄道の夜\n午后の授業'),
    ('RDG03_S2', 'RDG03', 244, 246, 'rdg03_04.png', 0.5, -0.25, '銀河鉄道の夜\n銀河ステーション'),
    ('RDG03_S3', 'RDG03', 1043, 1053, 'rdg03_09.png', 0.5, 0.25, '銀河鉄道の夜\nほんとうのさいわい'),
    ('RDG04_S1', 'RDG04', 3, 10, 'rdg04_01.png', 0.5, 0.25, '走れメロス'),
    ('RDG04_S2', 'RDG04', 401, 411, 'rdg04_04.png', 0.5, -0.25, '走れメロス\n信じられているから'),
    ('RDG04_S3', 'RDG04', 504, 512, 'rdg04_05.png', 0.5, 0.25, '満願'),
    ('RDG05_S1', 'RDG05', 101, 112, 'rdg05_03.png', 0.5, 0.25, '手袋を買いに'),
    ('RDG05_S2', 'RDG05', 282, 292, 'rdg05_06.png', 0.5, -0.25, 'ごん狐'),
    ('RDG05_S3', 'RDG05', 600, 609, 'rdg05_10.png', 0.5, 0.25, 'おじいさんのランプ'),
]


def main(ids):
    res = []
    for sid, vol, a, b, img, anchor, pan, title in SHORTS:
        if ids and sid not in ids:
            continue
        v = V[vol]
        spec = dict(id=sid, source=v['source'], srt=v['srt'], cues=(a, b), image=v['img'] / img,
                    anchor=anchor, pan=pan, title=title, author=v['author'])
        r = make(spec, WORK / sid, OUT / f'{sid}.mp4', CTA_TEXT['short'])
        print(r, flush=True)
        res.append(r)
    (WORK / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
