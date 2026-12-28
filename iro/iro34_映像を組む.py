"""IRO34 の映像を組む（Claude 2026-12-28）。部品の一部は iro29_映像を組む.py の関数を使う。

場面4枚を曲の変わり目（5・9・13曲目の頭）で8秒かけて溶かす。タイマーなし。
動き：松・庭木の葉のそよぎ（±5px）と、明るい所のごくゆっくりした明るさの揺れ（±2.5%）。室内の鉢植えと人物・犬は動かさない。どれも30秒で一周。
IRO30 で見えなかった湯気と光の粒は入れない。
★速くするため、変化のない区間は30秒の部品を1回だけ圧縮して -c copy で繰り返す。圧縮するのは冒頭（扉）・溶かし・末尾だけ。
  prep / loops [場面…] / check / card / segs / join
"""
import json, math, subprocess, sys, importlib.util
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent


def mod(name, p):
    s = importlib.util.spec_from_file_location(name, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m


v = mod('v29', ROOT / 'iro29_映像を組む.py'); d = mod('door', ROOT.parent / 'bgm/IRO/irokit/扉ムービーを入れる.py')
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Morning/34_あけましていい天気')
SSD = Path('/Volumes/ESD-02/IRO/IRO34_素材_元日の朝1時間')
v.MAC, v.SSD, v.SRC, v.WORK = MAC, SSD, MAC / '開始画像', SSD / '_映像作業'
WORK = v.WORK; v.LOOPS = LOOPS = WORK / 'loops'; SEG = WORK / 'segs'; OUT = MAC / '投稿用'
v.SCENES = SCENES = ['S1', 'S2', 'S3', 'S4']
v.FILES = {'S1': 'iro34_S1_案2.png', 'S2': 'iro34_S2.png', 'S3': 'iro34_S3.png', 'S4': 'iro34_S4.png'}
v.VIGNETTE = {}
v.DUST = {}
# 葉のそよぎ：元絵（1672幅）の座標の範囲。この中の緑だけを ±数px ゆっくり動かす（窓枠・人物は動かさない）
LEAF = {'S1': [(527, 290, 860, 460), (790, 480, 1330, 760), (1410, 570, 1672, 840)],
        'S2': [(275, 50, 690, 490), (345, 360, 780, 525), (800, 320, 918, 480)],
        'S3': [(0, 0, 380, 330), (380, 0, 580, 45), (0, 460, 300, 860), (900, 235, 1195, 460), (1350, 0, 1672, 280), (1560, 270, 1672, 380), (1440, 490, 1672, 941)],
        'S4': [(940, 115, 1575, 430), (600, 360, 880, 580), (880, 420, 1190, 570), (1290, 320, 1672, 640), (1610, 250, 1672, 350), (1555, 550, 1672, 700)]}
TWIG = {'S1': [], 'S2': [], 'S3': [], 'S4': []}      # 裸木は無い（iro33 で使った枝の範囲）
LEAF_AMP = 5.0
CARD = MAC / '_work/iro_エンドカード_IRO34.png'
MAIN = OUT / 'iro34_あけましていい天気_本編_扉入り.mp4'
FPS, LOOP, NF, XF, CARD_LEN = 24, 30, 720, 8, 15
ENC = ['-c:v', 'libx264', '-crf', 16, '-preset', 'medium', '-g', 240, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', FPS,
       '-video_track_timescale', 12288, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', 4, '-an']


def cuts():
    """溶かしの始まり（本編の頭＝0）。曲のクロスフェード4秒の真ん中に溶かしの真ん中を合わせる。"""
    j = json.loads((SSD / '選曲と時刻.json').read_text())
    return [round((j['tracks'][i]['at'] + 2 - XF / 2) * FPS) / FPS for i in (4, 8, 12)], round(j['total'] * FPS) / FPS


def leaf_weight(s, base):
    r, g, b = base[:, :, 0], base[:, :, 1], base[:, :, 2]; k = 1920 / 1672; reg = np.zeros((1080, 1920), np.float32)
    for x0, y0, x1, y1 in LEAF[s]: reg[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 1
    green = ((g > r + 8) & (g > b + 25)).astype(np.uint8)
    fix = ((r > g + 12) & (r > b + 30)).astype(np.uint8)                     # 木の枠・肌・髪
    fix = cv2.dilate(cv2.morphologyEx(fix, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)), np.ones((13, 13), np.uint8))
    w = cv2.dilate(green, np.ones((25, 25), np.uint8)).astype(np.float32) * reg * (1 - fix)
    soft = cv2.GaussianBlur(cv2.erode(reg, np.ones((31, 31), np.uint8)), (0, 0), 7)      # 範囲の端が木の途中にあっても段差が出ないように
    leaf = cv2.GaussianBlur(cv2.erode(w, np.ones((9, 9), np.uint8)), (0, 0), 5) * soft
    tw = np.zeros((1080, 1920), np.float32)
    for x0, y0, x1, y1 in TWIG[s]: tw[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)] = 1
    tw = cv2.GaussianBlur(cv2.erode(tw, np.ones((31, 31), np.uint8)), (0, 0), 7) * (1 - cv2.GaussianBlur(fix.astype(np.float32), (0, 0), 5))
    return np.maximum(leaf, .7 * tw)


def sway(base, w, gx, gy, t):
    a = 2 * np.pi * t / LOOP
    dx = w * LEAF_AMP * (.65 * np.sin(5 * a + gx / 170 + gy / 260) + .35 * np.sin(8 * a - gx / 110 + gy / 150))
    dy = w * LEAF_AMP * .45 * np.sin(6 * a + gx / 140 - gy / 210)
    return cv2.remap(base, gx + dx, gy + dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def loops(which):
    LOOPS.mkdir(parents=True, exist_ok=True)
    for s in which:
        base = np.array(Image.open(WORK / f'{s}.png').convert('RGB')).astype(np.float32)
        lum = base @ np.array([.299, .587, .114], np.float32)
        warm = np.clip((base[:, :, 0] - base[:, :, 2] - 4) / 14, 0, 1)      # 空（青）には光の粒も揺れも出さない
        lm = cv2.GaussianBlur(np.clip((lum - 170) / 50, 0, 1) * warm, (0, 0), 6)[:, :, None]
        lw = leaf_weight(s, base).astype(np.float32); gy, gx = np.mgrid[0:1080, 0:1920].astype(np.float32)
        cv2.imwrite(str(WORK / f'葉マスク_{s}.png'), np.uint8(lw * 255))
        e = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-an',
                              '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', '-g', '240', '-pix_fmt', 'yuv420p', '-threads', '2',
                              '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(LOOPS / f'{s}.mp4')], stdin=subprocess.PIPE)
        for k in range(NF):
            t = k / FPS; img = sway(base, lw, gx, gy, t) * (1 + .025 * math.sin(2 * math.pi * t / LOOP) * lm)
            e.stdin.write(np.uint8(np.clip(img + .5, 0, 255)).tobytes())
        e.stdin.close(); assert e.wait() == 0; print('部品', s, flush=True)


def card():
    sys.path.insert(0, str(ROOT.parent / 'bgm/IRO/irokit')); import endcard as ec
    (MAC / '_work').mkdir(exist_ok=True)
    bg = np.asarray(Image.open(WORK / 'S4.png').convert('RGB').filter(ImageFilter.GaussianBlur(28))).astype(np.float32) * .55
    ec.build(bg, str(CARD), greet_ja='今年も、いい一年を。', greet_en='Happy New Year.')
    ec.check(str(CARD), str(MAC / '_work/エンドカード_位置検証.png')); print('card ok')


def plan():
    """[(ファイル名, 種類, 開始, 終了, 引数)]。開始・終了は本編の秒（30秒の格子）。"""
    cs, total = cuts(); out = [('intro', 'intro', 0, 30, 'S1')]; pos = 30
    for i, c in enumerate(cs):
        a, b = math.floor(c / LOOP) * LOOP, math.ceil((c + XF) / LOOP) * LOOP
        out += [(SCENES[i], 'loop', pos, a, SCENES[i]), (f'x{i + 1}', 'xfade', a, b, (SCENES[i], SCENES[i + 1], c - a))]; pos = b
    a = math.floor((total - CARD_LEN) / LOOP) * LOOP
    return out + [('S4', 'loop', pos, a, 'S4'), ('end', 'end', a, total, total - CARD_LEN - a)], total


def segs(which):
    SEG.mkdir(parents=True, exist_ok=True); p, _ = plan()
    for name, kind, a, b, arg in p:
        o = SEG / f'{name}.mp4'
        if name not in which: continue
        if kind == 'loop': v.run(['-i', LOOPS / f'{arg}.mp4', *ENC, o])
        elif kind == 'xfade':
            s1, s2, off = arg
            v.run(['-stream_loop', -1, '-t', b - a, '-i', LOOPS / f'{s1}.mp4', '-stream_loop', -1, '-t', b - a, '-i', LOOPS / f'{s2}.mp4', '-filter_complex',
                   f"[1:v]trim=start={off:.6f},setpts=PTS-STARTPTS[n];[0:v][n]xfade=transition=fade:duration={XF}:offset={off:.6f},format=yuv420p[v]",
                   '-map', '[v]', '-frames:v', (b - a) * FPS, *ENC, o])
        elif kind == 'intro':
            m = d.dur(d.MOVIE); hold = d.XF + d.BREATH; n = round((m + d.BREATH + 30) * FPS)
            v.run(['-i', d.MOVIE, '-i', LOOPS / 'S1.mp4', '-filter_complex',
                   f'[0:v]scale=1920:1080,fps=24,format=yuv420p,setpts=PTS-STARTPTS[a];[1:v]fps=24,format=yuv420p,setpts=PTS-STARTPTS,tpad=start_duration={hold}:start_mode=clone[b];'
                   f'[a][b]xfade=transition=fade:duration={d.XF}:offset={m - d.XF:.3f}[v]', '-map', '[v]', '-frames:v', n, *ENC, o])
        else:
            v.run(['-stream_loop', -1, '-t', b - a, '-i', LOOPS / 'S4.mp4', '-loop', 1, '-framerate', FPS, '-t', b - a, '-i', CARD, '-filter_complex',
                   f'[1:v]format=rgba,fade=t=in:st={arg}:d=2:alpha=1[c];[0:v][c]overlay=0:0,format=yuv420p[v]', '-map', '[v]', '-frames:v', round((b - a) * FPS), *ENC, o])
        print(name, a, b, flush=True)


def join(gain=0.0):
    p, total = plan(); L = []; at = 0; tab = []
    for name, kind, a, b, _ in p:
        k = (b - a) // LOOP if kind == 'loop' else 1; L += [f"file '{SEG / (name + '.mp4')}'"] * int(k)
    (SEG / 'list.txt').write_text('\n'.join(L)); M = d.dur(d.MOVIE); au = SSD / '配信用音声.m4a'
    fc = (f'[0:a]volume={d.GAIN}dB,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={M + d.BREATH:.6f}[ma];'
          f'[1:a]volume={gain}dB,aresample=192000,alimiter=limit=0.76:attack=1:release=60:level=false,aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d={d.FADE_IN}[ba];'
          f'[ma][ba]concat=n=2:v=0:a=1[a]')
    v.run(['-i', d.MOVIE, '-i', SSD / 'music_bed.wav', '-filter_complex', fc, '-map', '[a]', '-c:a', 'aac_at', '-b:a', '320k', au])
    OUT.mkdir(parents=True, exist_ok=True)
    v.run(['-f', 'concat', '-safe', 0, '-i', SEG / 'list.txt', '-i', au, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-movflags', '+faststart', MAIN]); print(MAIN)


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True); c, a = sys.argv[1], sys.argv[2:]
    {'prep': v.prep, 'check': v.check, 'card': card, 'join': lambda: join(*map(float, a)), 'loops': lambda: loops(a or SCENES), 'segs': lambda: segs(a),
     'plan': lambda: print(*plan()[0], sep='\n')}[c]()
