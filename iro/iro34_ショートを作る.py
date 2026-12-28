"""IRO34 ショート2本（各15秒・1080×1920。Claude 2026-12-28）。作り方は iro29_ショートを作る.py と同じ。

A＝S1 初日の出のあと・箏「あけまして、いい天気。」／B＝S4 縁側・ジャズギター「元日から、ひるね日和。」
"""
import importlib.util, json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
R = Path(__file__).resolve().parent
s = importlib.util.spec_from_file_location('s29', R / 'iro29_ショートを作る.py'); q = importlib.util.module_from_spec(s); s.loader.exec_module(q)
MAC = Path('/Users/ryo/Desktop/BGM/IRO/Morning/34_あけましていい天気'); SSD = Path('/Volumes/ESD-02/IRO/IRO34_素材_元日の朝1時間')
LOOPS, OUT, W, SONGS = SSD / '_映像作業/loops', MAC / '投稿用', MAC / '_work', Path('/Volumes/ESD-02/Suno書き出し/IRO34_全36曲')
SC = [('A', 'S1', (315, 0, 608, 1080), ['あけまして、', 'いい天気。'], 'A'), ('B', 'S4', (1130, 0, 608, 1080), ['元日から、', 'ひるね日和。'], 'E')]


def overlay(tag, lines):
    top = 1430 if tag == 'A' else 130; y = np.arange(1920); a = np.clip(np.minimum(y - (top - 140), (top + 470) - y) / 140, 0, 1) * 165
    band = Image.new('RGBA', (1080, 1920), (62, 42, 16, 0) if tag == 'A' else (16, 84, 176, 0)); band.putalpha(Image.fromarray(np.repeat(a[:, None], 1080, axis=1).astype('uint8')))
    lay = Image.new('RGBA', band.size); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((66, top, 620, top + 56), 28, fill=(217, 67, 47, 255))
    d.text((90, top + 6), 'VERMILION  |  Morning Pop', font=ImageFont.truetype(q.AV, 34, index=2), fill='white')
    for i, t in enumerate(lines): d.text((65, top + 85 + i * 105), t, font=ImageFont.truetype(q.JP, 84), fill='white')
    d.text((70, top + 328), 'お正月BGM 1時間・本編は関連動画から', font=ImageFont.truetype(q.JP, 34), fill=(255, 230, 120, 255))
    sh = Image.new('RGBA', band.size, (24, 14, 4, 0)); sh.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(7)))
    p = W / f'short_{tag}_文字.png'; Image.alpha_composite(Image.alpha_composite(band, sh), lay).save(p); return p


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True); info = []; used = [t['name'] for t in json.loads((SSD / '選曲と時刻.json').read_text())['tracks']]
    for tag, sc, (x, y, w, h), lines, kind in SC:
        ov = overlay(tag, lines); vid = W / f'short_{tag}_映像.mp4'; au = W / f'short_{tag}_音声.wav'; fin = OUT / f'iro34_ショート_{tag}.mp4'
        song = next(n for n in used if n[6] == kind)
        q.run(['-t', 15, '-i', LOOPS / f'{sc}.mp4', '-i', ov, '-filter_complex',
               f"[0:v]crop={w}:{h}:{x}:{y},scale=2160:3840:flags=lanczos,zoompan=z='1+0.03*on/359':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=24[b];[b][1:v]overlay=0:0,format=yuv420p[v]",
               '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', 18, '-preset', 'medium', '-threads', 2, '-frames:v', 360, vid])
        q.run(['-ss', 30, '-t', 15, '-i', SONGS / f'{song}.wav', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,aresample=48000,afade=t=in:d=0.4,afade=t=out:st=13.8:d=1.2', '-c:a', 'pcm_s24le', au])
        q.run(['-i', vid, '-i', au, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'aresample=192000,alimiter=limit=0.76:attack=1:release=60:level=false,aresample=48000',
               '-c:a', 'aac_at', '-b:a', '256k', '-t', 15, '-movflags', '+faststart', fin])
        m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(fin), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
        q.st.make(q.st.clean_frame(LOOPS / f'{sc}.mp4', 1, (x, y, w, h)), 'お正月BGM', lines, 'bottom' if tag == 'A' else 'top', OUT / f'iro34_ショート_{tag}_サムネ.jpg')
        info.append(dict(tag=tag, scene=sc, crop=[x, y, w, h], title=''.join(lines), song=song, LUFS=float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]), TP=float(re.findall(r'Peak:\s+(-?[\d.]+)', m)[-1])))
        print(info[-1], flush=True)
    (W / 'ショート設定.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
