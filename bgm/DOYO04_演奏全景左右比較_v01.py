"""DOYO04 演奏全景試作v01。元のMP4を保持し、両方の先頭10秒を並べる。"""
from pathlib import Path
import subprocess as sp
from PIL import Image, ImageDraw, ImageFont

root = Path(__file__).resolve().parent
left = root / '演奏全景_DomoAI2.6_A_指先中心.mp4'
right = root / '演奏全景_DomoAI2.6_B_手首の返し.mp4'
out = root / '赤とんぼ_演奏全景_左右比較_v01.mp4'
for path in (left, right):
    if not path.is_file():
        raise FileNotFoundError(path)
bar = Image.new('RGB', (1920, 76), '#211c19')
draw = ImageDraw.Draw(bar)
font = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc', 32)
for x, caption in [(480, 'A　指先中心'), (1440, 'B　手首の返し')]:
    draw.text((x, 36), caption, font=font, fill='#fff4df', anchor='mm')
draw.line((960, 16, 960, 60), fill='#9e856e', width=2)
bar.save(root / 'bar.png')
scale = ('setpts=PTS-STARTPTS,fps=24,scale=960:540:force_original_aspect_ratio=decrease:'
         'flags=lanczos,pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p')
filters = (f'[0:v]{scale}[a];[1:v]{scale}[b];'
           '[a][b]hstack=inputs=2:shortest=1[pair];[2:v]format=yuv420p[bar];'
           '[bar][pair]vstack=inputs=2:shortest=1[out]')
sp.run(['ffmpeg','-v','error','-n','-i',str(left),'-i',str(right),
        '-loop','1','-framerate','24','-i',str(root / 'bar.png'),
        '-filter_complex',filters,'-map','[out]','-frames:v','240','-an',
        '-crf','15','-preset','fast','-c:v','libx264','-movflags','+faststart',str(out)],check=True)
