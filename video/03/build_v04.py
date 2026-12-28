"""第3話 試写v04。検品済みv03の映像をED直前まで保持し、登録案内Aを追加。"""
import argparse
import json
from pathlib import Path
import subprocess as sp

import cv2
import numpy as np
import build_v03 as v3

R, BUILD = v3.R, v3.BUILD
BASE = BUILD/'第3話_試写v03'
NAME = '終電のレモンソーダ_試写v04'
CARD = BUILD/'ED1_登録案内比較_v01/ED1_A_登録案内入り.png'
PLATE = BASE/'_work/ED1_朝の商店街_clean.png'
FPS, BLACK, START, END = 24, 8958, 8982, 9174
VARIANTS = [
    ('main', '', '48f192c476d3c89174c88d19db333ede'),
    ('clean', '_字幕なし', '8db6a07b2cea134d557ce3513ad9265b'),
    ('mobile', '_スマホ', 'c6b4d8489fe971defc95ea188de6c55e'),
]


def prepare(work):
    """採用静止画と同一のSwift組版から案内の2行だけを除いた先行表示を作る。"""
    assert v3.md5(CARD) == 'f15028cb01d729b6cb7144a4ddf9df3c'
    base = (R/'series_cards_v01.swift').read_text().split('let sheet=canvas(')[0]
    code = (R/'ed1_cta_v01.sh').read_text().split("cat <<'SWIFT'\n")[1]
    first = code.index('txt(overlay,"この街の物語')
    last = code.index('txt(overlay,"Whispers of Japan"')
    script = base + code[:first] + code[last:code.index('try save(overlay,')]
    script += 'try save(card,"brand.png")\n'
    source = work/'brand.swift'
    source.write_text(script)
    sp.run(['swift','-module-cache-path','/private/tmp/mizuiro_swift_cache',
            str(source),str(work)],cwd=R,check=True)
    brand, full, clean = [cv2.imread(str(p)) for p in (work/'brand.png', CARD, PLATE)]
    assert all(x.shape == (1080,1920,3) for x in (brand,full,clean))
    rows = np.flatnonzero(np.any(brand != full, axis=(1,2)))
    assert 740 <= rows[0] < 815 and 885 < rows[-1] <= 958
    return brand, full, clean


def ending(brand, full):
    black = np.zeros_like(full)
    for k in range(BLACK, END):
        i = k-START
        if i < 0:
            yield black
        elif i < 12:
            yield v3.blend(black, brand, v3.smooth((i+1)/12))
        elif i < 30:
            yield brand
        elif i < 48:
            yield v3.blend(brand, full, v3.smooth((i-29)/18))
        elif k < END-24:
            yield full
        else:
            yield v3.blend(black, full, v3.smooth((END-1-k)/24))


def join(dest, work, key, suffix, source, audio):
    d = work/key
    d.mkdir()
    # スマホ版は朝景の先頭にもキーフレームがあるため、黒画面までをコピー。
    cut = START if key=='mobile' else BLACK
    v3.ff('-i',source,'-map','0:v','-c','copy','-frames:v',cut,d/'prefix.mp4')
    if key=='mobile':
        v3.ff('-ss',1,'-i',work/'main-ed.mp4','-an','-vf','scale=960:540:flags=lanczos',
              '-c:v','libx264','-preset','veryfast','-crf',18,work/'mobile-ed.mp4')
    playlist = d/'playlist.txt'
    playlist.write_text(f"file 'prefix.mp4'\nduration {cut/FPS}\nfile '../{key}-ed.mp4'\n")
    out = dest/(NAME+suffix+'.mp4')
    v3.ff('-f','concat','-safe',0,'-i',playlist,'-i',audio,'-map','0:v','-map','1:a',
          '-c','copy','-movflags','+faststart',out)
    v,a = json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(out)]))['streams']
    assert int(v['nb_frames'])==END and v['r_frame_rate']=='24/1'
    assert all(float(s['duration'])==END/FPS and int(s['start_pts'])==0 for s in (v,a))
    assert v3.packets(out)==v3.packets(audio)
    v3.verify_fade(out)
    print(out, out.stat().st_size, v3.md5(out),flush=True)


def timeline(dest):
    data = json.loads((R/'timeline_v03.json').read_text())
    shot = data['shots'][-1]
    assert (data['frames'],shot['id'],shot['first']) == (9126,'L97',START)
    data.update(version='試写v04',frames=END,length=END/FPS)
    data['audio_tail']['end'] = END/FPS
    shot.update(stop=END,end=END/FPS,card=str(CARD.relative_to(R.parents[1])),
                description='朝の商店街とシリーズ名。1.25秒後から登録案内Aを重ね、最後の1秒で暗転')
    data['cards']['ED1'].update(
        layout='video/03/ed1_cta_v01.sh',brand_first=START,
        cta=['この街の物語を気に入っていただけたら、','チャンネル登録と高評価をお願いします。'],
        cta_first=START+30,cta_fade_in_frames=18,cta_hold=[START+48,END-24],
        fade_out_first=END-24,stop=END,clean_version='背景のみ')
    with (dest/'timeline_v04.json').open('x') as f:
        json.dump(data,f,ensure_ascii=False,indent=1)
        f.write('\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out',type=Path,default=BUILD/'第3話_試写v04')
    ap.add_argument('--audio',type=Path,help='照合済みの無音延長版を使う場合のみ')
    args = ap.parse_args()
    dest = args.out.resolve()
    work = dest/'_work'
    dest.mkdir(parents=True,exist_ok=False)
    work.mkdir()
    brand, full, clean = prepare(work)
    wav = BUILD/'全体音声_v04.wav'
    assert v3.md5(wav)=='0e4524721b4b180fa0e84930a3b960fd'
    audio = args.audio or work/'extended.m4a'
    if not args.audio:
        v3.ff('-i',wav,'-af','apad=pad_dur=9','-c:a','aac','-b:a','320k',audio)
    packets = v3.packets(audio)
    v3.encode(work/'main-ed.mp4',ending(brand,full))
    v3.encode(work/'clean-ed.mp4',ending(clean,clean))
    for key,suffix,digest in VARIANTS:
        src = BASE/(v3.NAME+suffix+'.mp4')
        assert v3.md5(src)==digest and v3.packets(src)==packets[:17826]
        join(dest,work,key,suffix,src,audio)
    timeline(dest)
    clips = dest/'変更箇所の確認'
    clips.mkdir()
    v3.ff('-ss','359.25','-i',dest/(NAME+'.mp4'),'-c','copy','-movflags','+faststart',
          clips/'第3話_v04_ED1_登録案内A.mp4')


if __name__ == '__main__':
    main()
