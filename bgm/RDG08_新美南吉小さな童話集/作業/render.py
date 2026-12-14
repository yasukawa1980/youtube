"""朗読（narration_satomi.wav）とBGM床（WAVE11の自前合成）を混ぜ、静止画14場面で本編を書き出す。

RDG08：RDG07の render.py を流用。
- 場面は作品の題と、花のき村の章の区切りで切り替える（SCENES）。転換は区切りの無音の真ん中を中心に6秒
- 字幕を下中央に焼く（subtitles.py）。作品名の札と、1:00の登録のお願いは左上
- BGMは0秒から2秒で入る（冒頭を無音にしない）。末尾6秒で黒へ
- Mac本体の空きが少ないので、混ぜた音と完成はESD-EPBに書く
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
BGM = HERE.parents[1]
sys.path.insert(0, str(BGM))
from bgmkit.config import CTA_TEXT                                    # noqa: E402
from bgmkit.video import CTA_DEFAULT, LABEL_DEFAULT, _fade_over, _text_png  # noqa: E402

FPS = 30
SIZE = (1920, 1080)
IMG = HERE.parent / '画像'
# (切り替わる語りの位置[秒], その前の無音の長さ[秒], 絵)。時刻は narration.srt の実測
SCENES = [(0.0, 0.0, 'rdg08_01.png'),        # 子どものすきな神さま
          (275.98, 3.0, 'rdg08_02.png'),     # 赤い蝋燭
          (556.86, 3.0, 'rdg08_03.png'),     # 飴だま
          (797.04, 3.0, 'rdg08_04.png'),     # 一年生たちとひよめ
          (1011.19, 3.0, 'rdg08_05.png'),    # 売られていった靴
          (1134.61, 3.0, 'rdg08_06.png'),    # 木の祭り
          (1433.61, 3.0, 'rdg08_07.png'),    # 去年の木
          (1645.09, 3.0, 'rdg08_08.png'),    # 里の春、山の春
          (1846.95, 3.0, 'rdg08_09.png'),    # ひとつの火
          (2040.45, 3.0, 'rdg08_10.png'),    # 花のき村と盗人たち 一
          (2918.76, 2.0, 'rdg08_11.png'),    # 同 二（「とつぜん」）
          (3448.88, 2.0, 'rdg08_12.png'),    # 同 三（「かしら、ただいま戻りました」）
          (4202.67, 2.0, 'rdg08_13.png'),    # 同 四（「こうして五人の盗人は」）
          (4298.54, 3.0, 'rdg08_14.png')]    # 二ひきの蛙
BED = Path('/Volumes/ESD-02/BGM/4_Waves of Japan/WAVE11_素材_雪の無人駅/本編音声/wave11_3時間_自前合成_v2_整音.flac')   # RDG04と同じ床（いちばん間が空いた）
VOICE_LUFS = -20.0    # 左右に振ると約3dB上がる。完成で約-16 LUFS
BED_LUFS = -39.0       # 声より19dB下。無音の間に聞こえるのはこちら
TRANSITION = 6.0
END_FADE = 6.0
OPENING_LABEL = (0.5, '新美南吉　小さな童話集')
LABEL = dict(LABEL_DEFAULT, y=70)
OPENING = dict(LABEL, hold=4.0)    # 1話目の札（約7秒）と重ならないように短く
CTA = dict(CTA_DEFAULT, y=88)
SSD = Path('/Volumes/ESD-EPB/BGM/9_朗読/RDG08_素材_新美南吉小さな童話集')
SUF = '_satomi'   # ElevenLabs v4・Satomi
WORK = SSD / f'_work{SUF}'
MIX = WORK / 'mix.wav'
OUT = SSD / '完成' / 'RDG08_新美南吉小さな童話集_朗読.mp4'


def _starts(name):
    return [float(h) * 3600 + float(m) * 60 + float(sec.replace(',', '.'))
            for h, m, sec in re.findall(r'^(\d+):(\d+):([\d,]+) -->', (HERE / name).read_text(), re.M)]


PREVIEW = float(sys.argv[1]) if len(sys.argv) > 1 else None   # 秒。頭だけ試しに書き出す


class _TextCfg(dict):
    images_dir = ''


def lufs(path, seconds=None):
    args = ['ffmpeg', '-hide_banner', '-nostats']
    if seconds:
        args += ['-t', str(seconds)]
    args += ['-i', str(path), '-af', 'ebur128', '-f', 'null', '-']
    err = subprocess.run(args, capture_output=True, text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration',
                          '-of', 'csv=p=0', str(path)], capture_output=True, text=True).stdout
    return float(out)


def label_png(text, image, name, st):
    cfg = _TextCfg(video={'output': list(SIZE)}, images=[str(IMG / image)])
    out = HERE / 'labels' / f'{name}.png'
    out.parent.mkdir(exist_ok=True)
    return Path(_text_png(cfg, 0, text, st, str(out), name))


def mix(total):
    voice = SSD / f'narration{SUF}.wav'
    gv = VOICE_LUFS - lufs(voice)
    gb = BED_LUFS - lufs(BED, 600)
    MIX.parent.mkdir(parents=True, exist_ok=True)
    fc = (f'[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume={gv:.2f}dB[v];'
          f'[1:a]atrim=0:{total:.3f},asetpts=N/SR/TB,volume={gb:.2f}dB,'
          f'afade=t=in:d=2,afade=t=out:st={total - END_FADE - 4:.3f}:d={END_FADE + 4}[b];'
          f'[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.89[a]')
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(voice),
                    '-i', str(BED), '-filter_complex', fc, '-map', '[a]', '-t', f'{total:.3f}',
                    '-c:a', 'pcm_s24le', str(MIX)], check=True)
    print(f'声 {gv:+.1f}dB・床 {gb:+.1f}dB → 完成 {lufs(MIX):.1f} LUFS')
    return MIX


def scene_of(t):
    return max(i for i, (s, gap, _) in enumerate(SCENES) if s - gap / 2 <= t)


def main():
    chapters = json.loads((HERE / f'chapters{SUF}.json').read_text())   # 章題の位置
    total = duration(SSD / f'narration{SUF}.wav')
    cuts = [s - gap / 2 for s, gap, _ in SCENES[1:]]     # 転換の中心＝区切りの無音の真ん中
    starts = [0.0] + cuts
    ends = cuts + [total]
    n = len(SCENES)
    lens = [e - s + (TRANSITION / 2 if i else 0) + (TRANSITION / 2 if i < n - 1 else 0)
            for i, (s, e) in enumerate(zip(starts, ends))]

    overlays = [(OPENING_LABEL[0], label_png(OPENING_LABEL[1], SCENES[0][2], 'opening', OPENING),
                 OPENING)]
    for k, (t, name) in enumerate(chapters):
        overlays.append((t + 1.0, label_png(name, SCENES[scene_of(t + 1.0)][2], f'chap{k + 1}', LABEL),
                         LABEL))
    overlays.append((CTA['at'], label_png(CTA_TEXT['video'], SCENES[scene_of(CTA['at'])][2], 'cta', CTA),
                     CTA))

    audio = mix(total)
    args = ['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-filter_complex_threads', '2']  # 8GBのMacで固まったので軽く（11/7）
    for (_, _, img), sec in zip(SCENES, lens):
        args += ['-loop', '1', '-framerate', str(FPS), '-t', f'{sec:.3f}', '-i', str(IMG / img)]
    for at, png, st in overlays:
        # 出す時刻まで入力ごと遅らせ、出している間だけ読む（1時間ぶん重ね続けない）
        args += ['-loop', '1', '-framerate', str(FPS), '-itsoffset', f'{at - 0.5:.3f}',
                 '-t', f'{2 * st["fade"] + st["hold"] + 1:.2f}', '-i', str(png)]
    subs = n + len(overlays)          # 字幕（subtitles.py が作る画像列）
    args += ['-f', 'concat', '-safe', '0', '-i', str(WORK / 'subs.txt'), '-i', str(audio)]

    f = [f'[{i}:v]scale={SIZE[0]}:{SIZE[1]}:flags=lanczos,setsar=1,fps={FPS},format=yuv420p[s{i}]'
         for i in range(n)]
    prev, offset = '[s0]', 0.0
    for i in range(1, n):
        offset += lens[i - 1] - TRANSITION
        f.append(f'{prev}[s{i}]xfade=transition=fade:duration={TRANSITION}:offset={offset:.3f}[x{i}]')
        prev = f'[x{i}]'
    f.append(f'[{subs}:v]format=rgba[sub];{prev}[sub]overlay=0:0:eof_action=pass[st]')
    base = 'st'
    for j, (at, _, st) in enumerate(overlays):
        idx = n + j
        f.append(_fade_over(idx, at, st['fade'], st['hold'], base, f'o{j}',
                            ov=':eof_action=pass') + f'[c{j}]')
        base = f'c{j}'
    f.append(f'[{base}]fade=t=out:st={total - END_FADE:.3f}:d={END_FADE}[v]')
    out = WORK / '冒頭の試し.mp4' if PREVIEW else OUT
    out.parent.mkdir(parents=True, exist_ok=True)
    args += ['-filter_complex', ';'.join(f), '-map', '[v]', '-map', f'{subs + 1}:a',
             '-t', f'{PREVIEW or total:.3f}', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-threads', '3',
             '-tune', 'stillimage', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-g', str(FPS * 10),
             '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(out)]
    subprocess.run(args, check=True, stdin=subprocess.DEVNULL)
    print(out, f'{duration(out) / 60:.1f}分')


if __name__ == '__main__':
    main()
