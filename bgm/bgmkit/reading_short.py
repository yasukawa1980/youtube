"""朗読（RDG）の縦型ショート（1080x1920）を、完成した本編から切り出して作る。

本編の音（声＋床、混ぜ済み）を区間で切り、その場面の絵を縦に切って、字幕を大きく焼く。
- 0秒から題と字幕を出す（フィードは1秒未満でスワイプされる）
- 字幕は1行14字・1画面3行まで。長い文は句読点で画面を分け、時間は字数で割る
- 文と文の間が1秒未満なら前の字幕を残す（ちらつかせない）
- 語りが終わったあと TAIL 秒、「全編は本編で」と登録の案内を出す
- 音は −14 LUFS にそろえ、真のピークを −1.5 dB に抑える
- 絵は 1.08 倍に拡げて、端から端へゆっくり横に動かす（静止画のまま止めない）
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 30
MINCHO = '/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
GOTHIC = '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'
INK = (242, 236, 222, 255)          # 生成り
HALO = (6, 10, 22)
LINE_CHARS = 14
MAX_LINES = 3
SUB_SIZE = 60
SUB_CENTER = 1300                   # 字幕のかたまりの縦の中心
HOLD_GAP = 1.0
TAIL = 3.0                          # 語りのあとに案内を出す秒数
LEAD = 0.25                         # 最初の文の少し前から切る
TARGET_LUFS = -14.0
ZOOM = 1.08
NO_HEAD = 'ぁぃぅぇぉっゃゅょゎァィゥェォッャュョー、。！？」』）'   # 行頭に置かない字


def sec(t):
    h, m, s = t.replace(',', '.').split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def load_srt(path):
    cues = []
    for block in Path(path).read_text().strip().split('\n\n'):
        lines = block.split('\n')
        if len(lines) < 3:
            continue
        a, b = lines[1].split(' --> ')
        cues.append((int(lines[0]), sec(a), sec(b), ''.join(lines[2:]).strip()))
    return cues


def wrap(text):
    """14字以内で、なるべく読点・句点の直後で折る。"""
    out = []
    while len(text) > LINE_CHARS:
        cut = max(text.rfind(p, 0, LINE_CHARS + 2) for p in '、。！？」') + 1
        if cut < LINE_CHARS * 0.5:
            # 句読点が無いときは均等に割る（1字だけ次の行に残さない）
            n = -(-len(text) // LINE_CHARS)
            cut = _soft_cut(text, -(-len(text) // n))
        out.append(text[:cut])
        text = text[cut:]
    return out + [text] if text else out


def _kana(c):
    return '\u3041' <= c <= '\u309f'


def _soft_cut(text, target):
    """句読点の無い文の切れ目：助詞のあと＞かなから漢字・カナへの境目＞目標の位置。"""
    best, key = target, None
    for c in range(max(5, target - 7), min(LINE_CHARS, len(text) - 2) + 1):
        a, b = text[c - 1], text[c]
        if b in NO_HEAD:
            continue
        nk = not _kana(b) or (b in 'おご' and c + 1 < len(text) and not _kana(text[c + 1]))
        if a in 'はがをにでともへや' and nk:
            rank = 0
        elif a == 'の' and nk and text[c - 2] not in 'あこそど':
            rank = 0
        elif a in 'はがをにで' and b not in 'もはのがをにでとへやっ':
            rank = 1
        elif a in 'てた' and _kana(b) and b not in NO_HEAD + 'りらのはもめるれ':
            rank = 1
        elif _kana(a) and nk:
            rank = 1
        else:
            rank = 2
        k = (rank, abs(c - target))
        if key is None or k < key:
            best, key = c, k
    return best


def pages(text):
    """1画面3行に収まるように、句読点で文を画面に分ける。"""
    lines = wrap(text)
    if len(lines) <= MAX_LINES:
        return [lines]
    res, cur = [], []
    for ln in lines:
        cur.append(ln)
        if len(cur) == MAX_LINES or (len(cur) >= 2 and ln.endswith(('、', '。'))):
            res.append(cur)
            cur = []
    if cur:
        res.append(cur)
    return res


def _font(path, size, index=0):
    return ImageFont.truetype(path, size, index=index)


def _haloed(img, draw_fn, blur, alpha=210):
    halo = Image.new('L', img.size, 0)
    draw_fn(ImageDraw.Draw(halo), True)
    halo = halo.filter(ImageFilter.GaussianBlur(blur))
    shade = Image.new('RGBA', img.size, (*HALO, alpha))
    img.paste(shade, (0, 0), halo)
    draw_fn(ImageDraw.Draw(img), False)
    return img


def sub_png(lines, path):
    f = _font(MINCHO, SUB_SIZE, 2)
    step = SUB_SIZE * 1.55
    top = SUB_CENTER - (step * (len(lines) - 1) + SUB_SIZE) / 2
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def draw(d, halo):
        for k, ln in enumerate(lines):
            w = d.textlength(ln, font=f)
            d.text(((W - w) / 2, top + step * k), ln, font=f, fill=235 if halo else INK)
    _haloed(img, draw, SUB_SIZE * 0.22).save(path)


def blank_png(path):
    Image.new('RGBA', (W, H), (0, 0, 0, 0)).save(path)


def frame_png(spec, path):
    """上の題（0秒から最後まで）と、上下の暗いぼかし帯。"""
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    grad = Image.new('L', (1, H), 0)
    for y in range(H):
        a = 0
        if y < 560:
            a = int(170 * (1 - y / 560) ** 1.2)
        elif y > 1000:
            a = int(150 * min(1, (y - 1000) / 600))
        grad.putpixel((0, y), a)
    img.paste(Image.new('RGBA', (W, H), (*HALO, 255)), (0, 0), grad.resize((W, H)))
    f_brand = _font(GOTHIC, 26)
    f_kind = _font(MINCHO, 40, 2)
    f_title = _font(MINCHO, 76, 2)
    f_author = _font(MINCHO, 42, 2)
    title_lines = spec['title'].split('\n')

    def draw(d, halo):
        fill = 235 if halo else INK
        x = 88
        d.text((x, 150), 'WHISPERS OF JAPAN', font=f_brand, fill=fill if halo else (215, 205, 180, 255))
        d.text((x, 196), '眠る前の朗読', font=f_kind, fill=fill if halo else (215, 205, 180, 255))
        y = 270
        for ln in title_lines:
            d.text((x, y), ln, font=f_title, fill=fill)
            y += 96
        d.text((x, y + 8), spec['author'], font=f_author, fill=fill)
    _haloed(img, draw, 14, 180).save(path)


def end_png(spec, path, cta):
    f1 = _font(MINCHO, 64, 2)
    f2 = _font(MINCHO, 40, 2)
    l1 = spec.get('end', '続きは、本編の朗読で')
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0))

    def draw(d, halo):
        for text, f, y in ((l1, f1, 1220), (cta, f2, 1340)):
            w = d.textlength(text, font=f)
            d.text(((W - w) / 2, y), text, font=f, fill=235 if halo else INK)
    _haloed(img, draw, 14, 210).save(path)


def run(cmd):
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)


def lufs(path):
    err = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(path), '-af', 'ebur128=peak=true',
                          '-f', 'null', '-'], capture_output=True, text=True).stderr
    i = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', err)[-1])
    pk = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', err)
    return i, (float(pk[-1]) if pk else None)


def make(spec, work: Path, out: Path, cta: str):
    """spec: id, source(mp4), srt, cues(a,b), image, anchor(0..1), pan(-1..1), title, author"""
    work.mkdir(parents=True, exist_ok=True)
    cues = [c for c in load_srt(spec['srt']) if spec['cues'][0] <= c[0] <= spec['cues'][1]]
    t0 = cues[0][1] - LEAD
    speech_end = cues[-1][2] - t0
    total = speech_end + TAIL

    # 字幕の並び（concat demuxer 用）
    sub_dir = work / 'subs'
    sub_dir.mkdir(exist_ok=True)
    seq, k = [], 0
    blank = sub_dir / 'blank.png'
    blank_png(blank)
    cur = 0.0
    for i, (_, a, b, text) in enumerate(cues):
        a, b = a - t0, b - t0
        nxt = cues[i + 1][1] - t0 if i + 1 < len(cues) else speech_end
        end = nxt if nxt - b < HOLD_GAP else b
        if a > cur + 0.01:
            seq.append((blank, a - cur))
        pg = pages(text)
        n = sum(len(''.join(p)) for p in pg)
        tt = a
        for p in pg:
            dur = (end - a) * len(''.join(p)) / n
            k += 1
            png = sub_dir / f'p{k:03d}.png'
            sub_png(p, png)
            seq.append((png, dur))
            tt += dur
        cur = end
    if speech_end > cur + 0.01:
        seq.append((blank, speech_end - cur))
    endp = sub_dir / 'end.png'
    end_png(spec, endp, cta)
    seq.append((endp, TAIL))
    lst = work / 'subs.txt'
    lst.write_text(''.join(f"file '{p}'\nduration {d:.3f}\n" for p, d in seq) + f"file '{endp}'\n")
    framep = work / 'frame.png'
    frame_png(spec, framep)

    # 音：本編から切り、−14 LUFSへ
    raw = work / 'raw.wav'
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-ss', f'{t0:.3f}', '-t', f'{total:.3f}',
         '-i', str(spec['source']), '-vn', '-ac', '2', '-ar', '48000', '-c:a', 'pcm_s24le', str(raw)])
    gi, _ = lufs(raw)
    gain = TARGET_LUFS - gi
    aud = work / 'audio.wav'
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-i', str(raw), '-af',
         f'afade=t=in:d=0.15,afade=t=out:st={total - 1.5:.3f}:d=1.5,volume={gain:.2f}dB,'
         f'alimiter=limit=0.84:level=false', '-c:a', 'pcm_s24le', str(aud)])

    # 絵：縦に切って、ゆっくり横へ
    im = Image.open(spec['image'])
    iw, ih = im.size
    sh = int(H * ZOOM)
    sw = int(iw * sh / ih)
    span = sw - W
    cx = int(span * spec.get('anchor', 0.5))
    pan = spec.get('pan', 0.0)                  # 区間中に動く幅（span に対する割合、±）
    move = int(max(-cx, min(span - cx, span * pan)))
    x_expr = f'{cx}+{move}*t/{total:.3f}'
    y_off = int((sh - H) * spec.get('vy', 0.5))
    fc = (f'[0:v]scale={sw}:{sh}:flags=lanczos,crop={W}:{H}:x=\'{x_expr}\':y={y_off},setsar=1,fps={FPS},format=yuv420p[bg];'
          f'[bg][1:v]overlay=0:0[f];'
          f'[2:v]format=rgba[s];[f][s]overlay=0:0:eof_action=pass,'
          f'fade=t=in:d=0.3,fade=t=out:st={total - 0.6:.3f}:d=0.6[v]')
    out.parent.mkdir(parents=True, exist_ok=True)
    run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', '-filter_complex_threads', '2',
         '-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', str(spec['image']),
         '-loop', '1', '-framerate', str(FPS), '-t', f'{total:.3f}', '-i', str(framep),
         '-f', 'concat', '-safe', '0', '-i', str(lst), '-i', str(aud),
         '-filter_complex', fc, '-map', '[v]', '-map', '3:a', '-t', f'{total:.3f}',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-threads', '3', '-pix_fmt', 'yuv420p',
         '-r', str(FPS), '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', str(out)])
    return dict(id=spec['id'], seconds=round(total, 2), start=round(t0, 2), out=str(out))
