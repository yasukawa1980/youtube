"""IRO27 の映像を組む（Claude 2026-12-08。IRO26 の映像スクリプトを写し、塵をやめて窓・天窓の中だけに降る雪を足した）。

Kling は使わない。場面の静止画6枚（S1〜S6）を1回のポモドーロ（30分）に1枚ずつ。
境目は8秒の溶かしで、休憩の最後の8秒に溶け終わる（作業中は絵を変えない）。
動きは計算で足す：湯気（S1・S2・S4・S6 のマグ）、S3〜S6 の窓・天窓のガラスの中だけに降る雪、タイマー。
雪の範囲は多角形＋「暖色（木枠・ランプ）を除く」色の条件で決める。
タイマーは左上の壁。S3（入口から引き）だけは左上が戸の枠なので、左の壁の中ほどへ移す（3回目の作業の始まりで移り、4回目の始まりで戻る）。
どれも30秒で一周する式で作り、30秒の部品（無劣化 -qp 0）を繰り返す（継ぎ目なし）。

  python iro27_映像を組む.py prep            # 1920 に揃え、暗部が多ければ持ち上げる（ESD-02 の _映像作業/）
  python iro27_映像を組む.py loops           # 場面ごとの30秒の部品
  python iro27_映像を組む.py check           # 部品から見本の静止画と継ぎ目の差
  python iro27_映像を組む.py timer           # タイマーの PNG（1秒1枚・10800枚）
  python iro27_映像を組む.py tcheck          # 各場面にタイマーを重ねた見本
  python iro27_映像を組む.py card            # 終了カード
  python iro27_映像を組む.py final [秒] [開始秒]  # 扉なしの本編。秒を付けると見本
  python iro27_映像を組む.py door [gain]     # 扉ムービーを入れ、音を aac_at で作り直して差し替える
"""
import sys, json, subprocess, importlib.util
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Study/27_年内に終わらせる')
SSD = Path('/Volumes/ESD-02/IRO/IRO27_素材_年末のポモドーロ3時間')   # EPB は空き12GiB（12/8）
SRC = MAC / '開始画像'; WORK = SSD / '_映像作業'; LOOPS = WORK / 'loops'; TDIR = WORK / 'timer'
BED = SSD / 'music_bed.wav'
OUT = MAC / '投稿用'; MAIN0 = SSD / 'iro27_完成_扉なし.mov'
MAIN = OUT / 'iro27_年内に終わらせる_本編_扉入り.mp4'
CARD_PNG = MAC / '_work/iro_エンドカード_IRO27.png'
FPS = 24; LOOP = 30; NF = FPS * LOOP
OPEN = 4.2
FOCUS, BREAK, BLOCKS = 1500, 300, 6
T = BLOCKS * (FOCUS + BREAK)
SCENES = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6']
FILES = {'S1': 'iro27_S1_案1.png', 'S2': 'iro27_S2.png', 'S3': 'iro27_S3.png', 'S4': 'iro27_S4.png', 'S5': 'iro27_S5.png', 'S6': 'iro27_S6.png'}
XF = 8
CARD_LEN, CARD_XF = 15, 2
AV = '/System/Library/Fonts/Avenir Next.ttc'

# タイマーの板（x, y, 幅, 高さ・1920基準）。IRO26 と同じ 0.88 倍
TSCALE = 0.88
TW, TH = int(430 * TSCALE), int(230 * TSCALE)
TBOX = (36, 110, TW, TH)                # S1・S2・S4・S5・S6：左上の無地の壁／天井（屋根の梁は x≥385・y<80 なので下げた）
TBOX_S3 = (230, 220, TW, TH)            # S3：入口の戸の枠を避けて、左の壁の中ほど
S3_SPAN = (2 * 1800, 3 * 1800)          # 本編（OPEN を除く）で S3 の間：3回目の作業の始まり〜4回目の作業の始まり
# 板の色：SLATE を基調に、回ごとにわずかに明るく（雪明かり）
PANEL = [(52, 60, 78), (56, 64, 82), (62, 70, 88), (68, 76, 94), (74, 82, 100), (80, 88, 106)]

# 湯気：液面の中心（1920基準）・縁の幅・立ちのぼる高さ・濃さ（マグの位置は tcheck の見本で確かめる）
STEAM = {
    'S1': [dict(x=1137, y=518, w=46, h=100, a=0.45)],
    'S2': [dict(x=1133, y=520, w=46, h=100, a=0.45)],
    'S4': [dict(x=1135, y=520, w=46, h=100, a=0.45)],
    'S6': [dict(x=1157, y=520, w=46, h=100, a=0.45)],
}
DUST = {}
# 降る雪：多角形（ガラス）の中で、暖色でない画素だけ（木枠・ランプ・梁を除く）。box は雪片を生む範囲
WIN_BASE = dict(box=(770, 0, 1810, 462), polys=[[(775, 145), (1088, 145), (1088, 458), (775, 458)],
                                                [(1380, 0), (1650, 0), (1800, 200), (1600, 240), (1385, 40)]])
WIN = {
    'S3': dict(box=(828, 48, 1705, 466), polys=[[(833, 200), (1115, 200), (1115, 462), (833, 462)],
                                                [(1367, 93), (1487, 53), (1700, 247), (1580, 267)]]),
    'S4': WIN_BASE, 'S6': WIN_BASE,
    'S5': dict(box=(595, 0, 1670, 672), polys=[[(600, 265), (690, 170), (1300, 0), (1430, 0), (1665, 560), (880, 665)]]),
}
SNOW = {
    'S3': dict(n=170, r=(1.3, 2.6), k=(2, 3), a=(0.8, 1.0), col=(255, 255, 255)),          # 降り始め・まばら
    'S4': dict(n=260, r=(1.2, 2.6), k=(2, 4), a=(0.75, 1.0), col=(255, 255, 255)),
    'S5': dict(n=170, r=(2.2, 4.6), k=(2, 3), a=(0.7, 0.95), col=(250, 252, 255), blur=1.3),  # 天窓の見上げ・近いので大きく
    'S6': dict(n=340, r=(1.2, 2.8), k=(2, 4), a=(0.75, 1.0), col=(255, 255, 255)),          # いちばん多い
}
DARK_TARGET = 4.0   # 16未満の画素の割合（%）をこれ以下へ
VIGNETTE = {}


def snow_mask(s, base):
    """多角形の中で、暖色（R が B より 18 以上大きい）と明るすぎる所（ランプの笠）を除いたマスク。box の大きさで返す。"""
    w = WIN[s]; x0, y0, x1, y1 = w['box']
    m = np.zeros((1080, 1920), np.uint8)
    for p in w['polys']: cv2.fillPoly(m, [np.array(p, np.int32)], 1)
    r, b = base[:, :, 0], base[:, :, 2]; lum = base @ np.array([0.299, 0.587, 0.114], np.float32)
    ok = (m > 0) & (r < b + 18) & (lum < 215)
    ok = cv2.morphologyEx(ok.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(np.float32)
    return cv2.GaussianBlur(ok, (0, 0), 1.0)[y0:y1, x0:x1]


def run(a): subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                                capture_output=True, text=True).stdout)


def dark(a): return float((a.astype(np.float32) @ [0.299, 0.587, 0.114] < 16).mean() * 100)


def toe(L):
    x = np.arange(256, dtype=np.float32)
    return np.clip(x + L * np.clip(1 - x / 64, 0, 1) ** 2, 0, 255)


def prep():
    WORK.mkdir(parents=True, exist_ok=True); rep = {}
    for s in SCENES:
        im = np.array(Image.open(SRC / FILES[s]).convert('RGB').resize((1920, 1080), Image.LANCZOS))
        d0 = dark(im)
        if s in VIGNETTE:
            v = VIGNETTE[s]; yy, xx = np.mgrid[0:1080, 0:1920].astype(np.float32)
            r = np.sqrt((xx - v['cx']) ** 2 + (yy - v['cy']) ** 2) / v['r']
            g = 1 - v['depth'] * np.clip(r, 0, 1) ** 1.6
            im = np.uint8(np.clip(im * g[:, :, None] + .5, 0, 255))
        L = 0
        while dark(np.uint8(toe(L)[im] + .5)) > DARK_TARGET and L < 12: L += 1
        out = np.uint8(toe(L)[im] + .5) if L else im
        Image.fromarray(out).save(WORK / f'{s}.png')
        rep[s] = dict(暗部_元=round(d0, 2), 周辺減光=s in VIGNETTE, 持ち上げ=L, 暗部_後=round(dark(out), 2))
        print(s, rep[s], flush=True)
    (WORK / '暗部.json').write_text(json.dumps(rep, ensure_ascii=False, indent=1))


def periodic(rng, t, kmin, kmax, n=4):
    """30秒で一周するなめらかな揺れ（-1〜1 程度）"""
    v = 0
    for _ in range(n):
        k = rng.integers(kmin, kmax + 1); v = v + np.sin(2 * np.pi * k * t / LOOP + rng.uniform(0, 2 * np.pi)) / n
    return v


def steam_field(sp, t, rng_seed):
    """縁の上の箱に、上へ流れる細い筋を3本描く（アルファ 0〜1）。返り値：(x0, y0, alpha)"""
    w, h = sp['w'], sp['h']; bw = int(w * 1.8); x0 = int(sp['x'] - bw / 2); y0 = int(sp['y'] - h)
    yy, xx = np.mgrid[0:h, 0:bw].astype(np.float32)
    up = 1 - yy / h
    env = np.clip(up / sp.get('base', 0.12), 0, 1) * np.clip((1 - up) / 0.55, 0, 1) ** 1.3
    a = np.zeros((h, bw), np.float32); rng = np.random.default_rng(rng_seed)
    for j in range(3):
        P = LOOP / rng.choice([4, 5, 6])
        lam = h * rng.uniform(0.45, 0.7); ph = rng.uniform(0, 2 * np.pi)
        sway = periodic(rng, t, 1, 3) * w * 0.12
        cx = bw / 2 + (j - 1) * w * 0.22 + sway * up + np.sin(2 * np.pi * (yy / lam - t / P) + ph) * w * 0.18 * up ** 0.8
        width = w * (0.04 + 0.10 * up)
        dens = 0.55 + 0.45 * np.sin(2 * np.pi * (yy / (lam * 1.7) - t / P) + ph * 1.3)
        a += np.exp(-((xx - cx) / width) ** 2) * dens
    a = cv2.GaussianBlur(a * env, (0, 0), max(1.0, w * 0.02))
    return x0, y0, np.clip(a, 0, 1)


def snow_layer(s, t, flakes, W, H):
    lay = np.zeros((H, W), np.float32)
    for f in flakes:
        y = (f['y0'] + f['k'] * (H + 20) * t / LOOP) % (H + 20) - 10
        x = (f['x0'] + f['sw'] * np.sin(2 * np.pi * f['ks'] * t / LOOP + f['ph'])) % W
        cv2.circle(lay, (int(x * 4), int(y * 4)), max(1, int(f['r'] * 4)), float(f['a']), -1, cv2.LINE_AA, shift=2)
    return cv2.GaussianBlur(lay, (0, 0), SNOW[s].get('blur', 0.8))


def make_flakes(s, W, H):
    c = SNOW[s]; rng = np.random.default_rng(2700 + SCENES.index(s)); fl = []
    for _ in range(c['n']):
        r = rng.uniform(*c['r']); q = (r - c['r'][0]) / (c['r'][1] - c['r'][0])     # 大きい＝手前＝速い
        k = int(round(c['k'][0] + q * (c['k'][1] - c['k'][0]) + rng.uniform(-0.5, 0.5))); k = max(c['k'][0], min(c['k'][1], k))
        fl.append(dict(x0=rng.uniform(0, W), y0=rng.uniform(0, H + 20), k=k, r=r, a=rng.uniform(*c['a']) * (0.7 + 0.3 * q),
                       sw=rng.uniform(4, 14) * (0.5 + q), ks=int(rng.integers(1, 4)), ph=rng.uniform(0, 2 * np.pi)))
    return fl


def make_dust(s):
    c = DUST[s]; rng = np.random.default_rng(2600 + SCENES.index(s)); x0, y0, x1, y1 = c['box']; out = []
    for _ in range(c['n']):
        out.append(dict(x=rng.uniform(x0, x1), y=rng.uniform(y0, y1), r=rng.uniform(*c['r']), ax=rng.uniform(*c['amp']), ay=rng.uniform(*c['amp']),
                        kx=int(rng.integers(1, 3)), ky=int(rng.integers(1, 3)), ka=int(rng.integers(1, 4)), px=rng.uniform(0, 6.283), py=rng.uniform(0, 6.283),
                        pa=rng.uniform(0, 6.283), a=rng.uniform(*c['a'])))
    return out


def dust_layer(s, t, motes, lum_mask):
    lay = np.zeros((1080, 1920), np.float32)
    for m in motes:
        x = m['x'] + m['ax'] * np.sin(2 * np.pi * m['kx'] * t / LOOP + m['px'])
        y = m['y'] + m['ay'] * np.sin(2 * np.pi * m['ky'] * t / LOOP + m['py'])
        a = m['a'] * (0.55 + 0.45 * np.sin(2 * np.pi * m['ka'] * t / LOOP + m['pa']))
        cv2.circle(lay, (int(x * 4), int(y * 4)), max(1, int(m['r'] * 4)), float(a), -1, cv2.LINE_AA, shift=2)
    return cv2.GaussianBlur(lay, (0, 0), 0.9) * lum_mask


def loops():
    LOOPS.mkdir(parents=True, exist_ok=True)
    for s in SCENES:
        out = LOOPS / f'{s}.mp4'
        if out.exists(): continue
        base = np.array(Image.open(WORK / f'{s}.png').convert('RGB')).astype(np.float32)
        if s not in STEAM and s not in SNOW and s not in DUST:
            run(['-loop', 1, '-framerate', FPS, '-i', WORK / f'{s}.png', '-t', LOOP, '-c:v', 'libx264', '-qp', 0, '-preset', 'veryfast',
                 '-g', NF, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', out])
            print('部品', s, '（静止）', flush=True); continue
        if s in SNOW:
            sx0, sy0, sx1, sy1 = WIN[s]['box']; W, H = sx1 - sx0, sy1 - sy0
            mask = snow_mask(s, base)
            flakes = make_flakes(s, W, H)
            col = np.array(SNOW[s].get('col', (238, 242, 250)), np.float32)
        if s in DUST:
            motes = make_dust(s); lum = base @ np.array([0.299, 0.587, 0.114], np.float32)
            lum_mask = np.clip((lum - DUST[s]['lum']) / 60, 0, 1); lum_mask = cv2.GaussianBlur(lum_mask, (0, 0), 6)
            dcol = np.array(DUST[s]['col'], np.float32)
        e = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1920x1080', '-r', str(FPS), '-i', '-', '-an',
                              '-c:v', 'libx264', '-qp', '0', '-preset', 'veryfast', '-g', str(NF), '-pix_fmt', 'yuv420p',
                              '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', str(out)], stdin=subprocess.PIPE)
        for k in range(NF):
            t = k / FPS; img = base.copy()
            for i, sp in enumerate(STEAM.get(s, [])):
                x0, y0, a = steam_field(sp, t, 77 + i); h, w_ = a.shape
                roi = img[y0:y0 + h, x0:x0 + w_]; aa = (a * sp['a'])[:, :, None]
                roi[:] = roi * (1 - aa) + np.array([244, 238, 228], np.float32) * aa
            if s in SNOW:
                lay = (snow_layer(s, t, flakes, W, H) * mask)[:, :, None]
                roi = img[sy0:sy0 + H, sx0:sx0 + W]; roi[:] = roi * (1 - lay) + col * lay
            if s in DUST:
                lay = dust_layer(s, t, motes, lum_mask)[:, :, None]; img = img * (1 - lay) + dcol * lay
            e.stdin.write(np.uint8(np.clip(img + .5, 0, 255)).tobytes())
        e.stdin.close(); assert e.wait() == 0
        print('部品', s, flush=True)


def check():
    (MAC / '_work').mkdir(parents=True, exist_ok=True)
    for s in SCENES:
        p = LOOPS / f'{s}.mp4'
        for t in (0, 11.5, 22.0):
            run(['-ss', t, '-i', p, '-frames:v', 1, '-q:v', 2, MAC / f'_work/見本_{s}_{t:04.1f}秒.jpg'])
        # ★全コマを持つと約9GB → 1コマずつ読み、最初・直前・最後だけ持つ
        c = cv2.VideoCapture(str(p)); first = prev = None; n = 0; steps = []
        while True:
            ok, b = c.read()
            if not ok: break
            b = b.astype(np.int16)
            if first is None: first = b
            elif n % 30 == 0: steps.append(np.abs(b - prev).mean())
            prev = b; n += 1
        seam = np.abs(prev - first).mean()
        print(s, f'コマ数{n} 継ぎ目の差{seam:.3f} ふだんのコマ間{np.mean(steps) if steps else 0:.3f}', flush=True)


# ---- タイマー（IRO14・22 の描き方。板は回ごとに灰青→群青） ----
def timer_png(label, remain, frac, b):
    bw, bh = TW, TH; k = TSCALE
    im = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    pm = Image.new('L', (bw, bh), 0); ImageDraw.Draw(pm).rounded_rectangle((0, 0, bw - 1, bh - 1), int(26 * k), fill=255)
    panel = Image.new('RGBA', (bw, bh), PANEL[b] + (0,)); panel.putalpha(pm.point(lambda v: int(v * 0.5)))
    im = Image.alpha_composite(im, panel)
    d = ImageDraw.Draw(im)
    fb = ImageFont.truetype(AV, int(116 * k), index=5); fl = ImageFont.truetype(AV, int(26 * k), index=2)

    def sp(y, t, f, tr):
        w = sum(d.textlength(c, font=f) for c in t) + tr * (len(t) - 1); x = (bw - w) / 2
        for c in t:
            d.text((x, y), c, font=f, fill=(255, 255, 255, 250)); x += d.textlength(c, font=f) + tr
    sp(int(24 * k), label, fl, 10 * k)
    sp(int(52 * k), '%02d:%02d' % (remain // 60, remain % 60), fb, 4 * k)
    barw = int(300 * k); x0 = (bw - barw) // 2; y = int(196 * k)
    d.rounded_rectangle((x0, y, x0 + barw, y + 5), 2, fill=(255, 255, 255, 55))
    if frac > 0:
        d.rounded_rectangle((x0, y, x0 + max(5, int(barw * frac)), y + 5), 2, fill=(255, 255, 255, 240))
    return im


def timer_seq():
    for b in range(BLOCKS):
        for s in range(FOCUS):
            yield f'FOCUS  {b + 1} / {BLOCKS}', FOCUS - s, s / FOCUS, b
        for s in range(BREAK):
            yield 'BREAK', BREAK - s, s / BREAK, b


def timer():
    TDIR.mkdir(parents=True, exist_ok=True)
    for n, (lab, rem, fr, b) in enumerate(timer_seq()):
        p = TDIR / f'{n:05d}.png'
        if not p.exists(): timer_png(lab, rem, fr, b).save(p, compress_level=1)
    print('タイマー', n + 1, '枚', flush=True)


def tcheck():
    """各場面の見本（作業の始め・休憩中）にタイマーを重ねる。"""
    (MAC / '_work').mkdir(parents=True, exist_ok=True)
    for b, s in enumerate(SCENES):
        for sec, tag in ((b * 1800 + 60, '作業'), (b * 1800 + 1620, '休憩')):
            out = MAC / f'_work/タイマー見本_{s}_{tag}.jpg'
            bx = TBOX_S3 if s == 'S3' else TBOX
            run(['-i', WORK / f'{s}.png', '-i', TDIR / f'{sec:05d}.png', '-filter_complex', f'[0:v][1:v]overlay={bx[0]}:{bx[1]}',
                 '-frames:v', 1, '-q:v', 3, out])
        print(s, flush=True)


def card():
    sys.path.insert(0, str(ROOT.parent / 'bgm/IRO/irokit')); import endcard as ec
    bg = np.asarray(Image.open(WORK / 'S6.png').convert('RGB').filter(ImageFilter.GaussianBlur(28))).astype(np.float32) * .62
    bg[..., 0] *= 1.03
    ec.build(bg, str(CARD_PNG), greet_ja='おつかれさま。よいお年を。', greet_en='Well done. Have a happy new year.')
    ec.check(str(CARD_PNG), str(MAC / '_work/エンドカード_位置検証.png')); print('card ok')


def lengths():
    """1枚目は30分、2枚目以降は 30分＋溶かし。溶かしは各回の休憩の最後の8秒（本編の 1792〜1800秒など）。"""
    L = [1800.0] + [1800.0 + XF] * (len(SCENES) - 1)
    assert abs(sum(L) - (len(L) - 1) * XF - T) < 1e-6
    return L


def final(preview=None, start=0.0):
    L = lengths(); total = T + OPEN
    a = []
    for s, l in zip(SCENES, L):
        a += ['-stream_loop', -1, '-t', f'{l:.3f}', '-i', LOOPS / f'{s}.mp4']
    fc = ''; prev = '[0:v]'; acc = L[0]
    for i in range(1, len(L)):
        fc += f'{prev}[{i}:v]xfade=transition=fade:duration={XF}:offset={acc - XF:.3f}[x{i}];'; prev = f'[x{i}]'; acc += L[i] - XF
    ti, ci, ai = len(L), len(L) + 1, len(L) + 2
    fc += (f'{prev}tpad=start_duration={OPEN}:start_mode=clone,setpts=PTS-STARTPTS,format=yuv420p[v0];'
           f'[{ti}:v]fps={FPS},format=rgba[tm];[v0][tm]overlay=x=if(between(t\\,{OPEN + S3_SPAN[0]}\\,{OPEN + S3_SPAN[1]})\\,{TBOX_S3[0]}\\,{TBOX[0]}):y=if(between(t\\,{OPEN + S3_SPAN[0]}\\,{OPEN + S3_SPAN[1]})\\,{TBOX_S3[1]}\\,{TBOX[1]}):eval=frame:eof_action=pass[v1];'
           f'[{ci}:v]format=rgba,fade=t=in:st={total - CARD_LEN}:d={CARD_XF}:alpha=1[cd];'
           f'[v1][cd]overlay=0:0:enable=gte(t\\,{total - CARD_LEN}),format=yuv420p[v]')
    a += ['-itsoffset', OPEN, '-framerate', 1, '-i', TDIR / '%05d.png',
          '-loop', 1, '-framerate', FPS, '-t', total, '-i', CARD_PNG, '-i', BED,
          '-filter_complex', fc, '-map', '[v]', '-map', f'{ai}:a',
          '-c:v', 'libx264', '-crf', 16, '-preset', 'medium', '-g', 240, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', FPS, '-c:a', 'pcm_s24le',
          '-threads', 4, '-filter_complex_threads', 2]   # ★8GBのMacが固まらないよう絞る
    out = WORK / f'見本_{int(start)}秒から.mov' if preview else MAIN0
    if preview: a += ['-ss', start, '-t', preview]
    else: a += ['-t', f'{total:.3f}']
    run(a + [out]); print('final', out)


def door():
    """扉ムービーを入れる（映像）→ 音は IRO22・24 と同じ式で aac_at に作り直して差し替える（天井0.63・本編部分を測ってから GAIN を決める）。"""
    spec = importlib.util.spec_from_file_location('door', ROOT.parent / 'bgm/IRO/irokit/扉ムービーを入れる.py'); d = importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
    tmp = SSD / 'iro27_扉入り_仮.mp4'
    if not tmp.exists():
        m = d.dur(d.MOVIE); hold = d.XF + d.BREATH
        fc = (f'[0:v]fps=24,format=yuv420p,setpts=PTS-STARTPTS[a];'
              f'[1:v]fps=24,format=yuv420p,setpts=PTS-STARTPTS,tpad=start_duration={hold}:start_mode=clone[b];'
              f'[a][b]xfade=transition=fade:duration={d.XF}:offset={m - d.XF:.3f}[v]')
        run(['-i', d.MOVIE, '-ss', d.SKIP, '-i', MAIN0, '-filter_complex', fc, '-map', '[v]', '-an',
             '-c:v', 'libx264', '-crf', 16, '-preset', 'medium', '-g', 240, '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', 24, '-movflags', '+faststart',
             '-threads', 4, tmp])
    M = d.dur(d.MOVIE); au = SSD / '配信用音声.m4a'
    gain = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    fc = (f'[0:a]volume={d.GAIN}dB,aformat=sample_rates=48000:channel_layouts=stereo,apad=whole_dur={M + d.BREATH:.6f}[ma];'
          f'[1:a]asetpts=PTS-STARTPTS,volume={gain}dB,aresample=192000,alimiter=limit=0.63:attack=1:release=60:level=false,alimiter=limit=0.63:attack=1:release=60:level=false,aresample=48000,'
          f'aformat=channel_layouts=stereo,afade=t=in:d={d.FADE_IN}[ba];[ma][ba]concat=n=2:v=0:a=1[pre];[pre]volume=-0.2dB[a]')
    run(['-i', d.MOVIE, '-ss', d.SKIP, '-i', BED, '-filter_complex', fc, '-map', '[a]', '-c:a', 'aac_at', '-b:a', '320k', au])
    OUT.mkdir(parents=True, exist_ok=True)
    run(['-i', tmp, '-i', au, '-map', '0:v:0', '-map', '1:a:0', '-c', 'copy', '-shortest', '-movflags', '+faststart', MAIN])
    print('MAIN', MAIN)


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True)
    s = sys.argv[1]
    if s == 'final': final(float(sys.argv[2]) if len(sys.argv) > 2 else None, float(sys.argv[3]) if len(sys.argv) > 3 else 0.0)
    else: {'prep': prep, 'loops': loops, 'check': check, 'timer': timer, 'tcheck': tcheck, 'card': card, 'door': door}[s]()
