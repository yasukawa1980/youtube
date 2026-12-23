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
    # 12/16 追加。RDG06は12/12の差し替え版（v2）がEPBにだけある
    'RDG06': dict(source=Path('/Volumes/ESD-EPB/BGM/9_朗読/RDG06_素材_宮沢賢治冬の童話/完成/RDG06_宮沢賢治冬の童話_朗読_v2.mp4'),
                  srt=HERE / 'RDG06_宮沢賢治冬の童話/作業/narration_satomi.srt', img=HERE / 'RDG06_宮沢賢治冬の童話/画像',
                  author='宮沢賢治'),
    'RDG07': dict(source=SRC / 'RDG07_素材_小川未明童話集/完成/RDG07_小川未明童話集_朗読.mp4',
                  srt=HERE / 'RDG07_小川未明童話集/作業/narration_satomi.srt', img=HERE / 'RDG07_小川未明童話集/画像',
                  author='小川未明'),
    'RDG08': dict(source=SRC / 'RDG08_素材_新美南吉小さな童話集/完成/RDG08_新美南吉小さな童話集_朗読.mp4',
                  srt=HERE / 'RDG08_新美南吉小さな童話集/作業/narration_satomi.srt', img=HERE / 'RDG08_新美南吉小さな童話集/画像',
                  author='新美南吉'),
    'RDG09': dict(source=SRC / 'RDG09_素材_中島敦短編集/完成/RDG09_中島敦短編集_朗読.mp4',
                  srt=HERE / 'RDG09_中島敦短編集/作業/narration_satomi.srt', img=HERE / 'RDG09_中島敦短編集/画像',
                  author='中島敦'),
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
    # 12/16 本人「ショートがないもののショートを作成して下さい」
    ('RDG06_S1', 'RDG06', 4, 10, 'rdg06_01.png', 0.8, -0.2, '雪渡り'),
    ('RDG06_S2', 'RDG06', 296, 302, 'rdg06_04.png', 0.5, -0.25, '水仙月の四日'),
    ('RDG06_S3', 'RDG06', 508, 518, 'rdg06_07.png', 0.5, 0.25, 'やまなし'),
    ('RDG07_S1', 'RDG07', 3, 9, 'rdg07_01.png', 0.5, 0.25, '赤いろうそくと\n人魚'),
    ('RDG07_S2', 'RDG07', 201, 208, 'rdg07_05.png', 0.5, -0.25, '野ばら'),
    ('RDG07_S3', 'RDG07', 377, 382, 'rdg07_09.png', 0.1, 0.12, '月夜と眼鏡'),
    ('RDG08_S1', 'RDG08', 48, 56, 'rdg08_02.png', 0.15, 0.15, '赤い蝋燭'),
    ('RDG08_S2', 'RDG08', 277, 289, 'rdg08_07.png', 0.5, -0.25, '去年の木'),
    ('RDG08_S3', 'RDG08', 517, 524, 'rdg08_11.png', 0.5, 0.25, '花のき村と\n盗人たち'),
    # 12/23 RDG09（本編1/3公開）
    ('RDG09_S1', 'RDG09', 22, 28, 'rdg09_02.png', 0.9, -0.12, '山月記'),
    ('RDG09_S2', 'RDG09', 216, 221, 'rdg09_06.png', 0.5, -0.25, '文字禍'),
    ('RDG09_S3', 'RDG09', 505, 511, 'rdg09_11.png', 0.5, 0.25, '名人伝'),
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
