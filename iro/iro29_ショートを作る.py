"""IRO29 ショート4本（各15秒・1080×1920）を場面の30秒の部品から切り出す（iro28 版を写した・Claude 2026-12-20）。

動きは湯気・光の粒と、15秒で3%のごくゆっくりした寄り。部品にタイマーは入っていない。
4本とも場面と寄り引きを変える：
  A＝S1 白紙のノートに書き始める女性（608×1080）／B＝S3 棚のすき間と鉛筆（608×1080・字は上）／
  C＝S5 日だまりで眠る犬と空いた椅子（608×1080・字は上）／D＝S6 埋まった見開き（540×960）
音は4本とも別の楽器の曲（本編に使った曲）の30秒目から15秒。縦サムネは1本ずつ（irokit/short_thumb.py）。
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'bgm/IRO/irokit'))
import short_thumb as st

MAC = Path('/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目'); SSD = Path('/Volumes/ESD-02/IRO/IRO29_素材_新しいノートのポモドーロ3時間')
LOOPS = SSD / '_映像作業/loops'; OUT = MAC / '投稿用'; W = MAC / '_work'; SONGS = Path('/Volumes/ESD-02/Suno書き出し/IRO29_全72曲')
JP = '/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc'; AV = '/System/Library/Fonts/Avenir Next.ttc'
#   場面・切り抜き (x, y, 幅, 高さ)・字の位置・題（2行）・曲（選曲と時刻.json で本編に使った曲から各種1曲）
SC = [('A', 'S1', (1000, 0, 608, 1080), 'bottom', ['新しいノートの、', '1ページ目。'], 'A'),
      ('B', 'S3', (820, 0, 608, 1080), 'top', ['つぎの1冊ぶん、', '空けてある。'], 'F'),
      ('C', 'S5', (860, 0, 608, 1080), 'top', ['1ページ書いたら、', 'ひと息。'], 'B'),
      ('D', 'S6', (1010, 100, 540, 960), 'bottom', ['見開き、', '埋まった。'], 'D')]


def run(a): subprocess.run(['ffmpeg', '-y', '-v', 'error', *map(str, a)], check=True)


def overlay(tag, where, lines):
    top = 1430 if where == 'bottom' else 110
    y = np.arange(1920); a = np.clip(np.minimum(y - (top - 140), (top + 470) - y) / 140, 0, 1) * 165
    band = Image.new('RGBA', (1080, 1920), (30, 18, 10, 0)); band.putalpha(Image.fromarray(np.repeat(a[:, None], 1080, axis=1).astype('uint8')))
    lay = Image.new('RGBA', band.size); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((66, top, 560, top + 56), 28, fill=(243, 238, 227, 255))
    d.text((90, top + 6), 'WHITE  |  Study Lo-fi', font=ImageFont.truetype(AV, 34, index=2), fill=(74, 60, 50))
    for i, t in enumerate(lines): d.text((65, top + 85 + i * 105), t, font=ImageFont.truetype(JP, 84), fill='white')
    d.text((70, top + 328), 'ポモドーロ 3時間・本編は関連動画から', font=ImageFont.truetype(JP, 34), fill=(255, 215, 90, 255))
    shade = Image.new('RGBA', band.size, (10, 4, 0, 0)); shade.putalpha(lay.getchannel('A').filter(ImageFilter.GaussianBlur(7)))
    p = W / f'short_{tag}_文字.png'; Image.alpha_composite(Image.alpha_composite(band, shade), lay).save(p); return p


def song_for(kind):
    used = [t['name'] for b in json.loads((SSD / '選曲と時刻.json').read_text())['timeline'] for t in b['tracks']]
    return next(n for n in used if n.startswith(kind))


if __name__ == '__main__':
    W.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True); info = []
    for tag, scene, (x, y, w, h), where, lines, kind in SC:
        ov = overlay(tag, where, lines); v = W / f'short_{tag}_映像.mp4'; a = W / f'short_{tag}_音声.wav'; fin = OUT / f'iro29_ショート_{tag}.mp4'
        song = song_for(kind)
        # 2倍に拡大してから zoompan で 15秒かけて 1.00→1.03 倍（整数の丸めでがたつかないように）
        z = "1+0.03*on/359"
        run(['-t', 15, '-i', LOOPS / f'{scene}.mp4', '-i', ov, '-filter_complex',
             f'[0:v]crop={w}:{h}:{x}:{y},scale=2160:3840:flags=lanczos,zoompan=z=\'{z}\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':d=1:s=1080x1920:fps=24[b];'
             f'[b][1:v]overlay=0:0,format=yuv420p[v]',
             '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-frames:v', 360, v])
        run(['-ss', 30, '-t', 15, '-i', SONGS / f'iro29_{song}.wav', '-af', 'loudnorm=I=-14:TP=-2.5:LRA=11,aresample=48000,afade=t=in:d=0.4,afade=t=out:st=13.8:d=1.2', '-c:a', 'pcm_s24le', a])
        run(['-i', v, '-i', a, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-af', 'aresample=192000,alimiter=limit=0.60:attack=1:release=60:level=false,aresample=48000',
             '-c:a', 'aac_at', '-b:a', '256k', '-t', 15, '-movflags', '+faststart', fin])
        m = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', str(fin), '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
        I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', m)[-1]); TP = float(re.findall(r'Peak:\s+(-?[\d.]+)', m)[-1])
        yavg = subprocess.run(f"ffmpeg -v error -i '{fin}' -vf fps=1,signalstats,metadata=print:file=- -f null - | awk -F= '/YAVG/{{s+=$2;n++}} END{{print s/n}}'",
                              shell=True, capture_output=True, text=True).stdout.strip()
        st.make(st.clean_frame(LOOPS / f'{scene}.mp4', 1, (x, y, w, h)), '勉強用BGM', lines, where, OUT / f'iro29_ショート_{tag}_サムネ.jpg')
        info.append({'tag': tag, 'scene': scene, 'crop': [x, y, w, h], 'title': ''.join(lines), 'song': song, 'LUFS': I, 'TP': TP, '平均輝度': float(yavg)})
        print(info[-1], flush=True)
    (W / 'ショート設定.json').write_text(json.dumps(info, ensure_ascii=False, indent=1))
