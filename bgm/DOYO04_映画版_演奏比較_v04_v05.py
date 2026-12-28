"""赤とんぼ v04・v05 既存本編の等速比較。/usr/bin/python3 -B bgm/DOYO04_映画版_演奏比較_v04_v05.py"""
from pathlib import Path
import hashlib
import subprocess as sp
import tempfile
from PIL import Image, ImageDraw, ImageFont

BASE = Path.home() / 'Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ'
LEFT = BASE / '映画版_v04_20261228/赤とんぼ_映画版_v04_4カット編集.mp4'
RIGHT = BASE / '映画版_v05_20261228/赤とんぼ_映画版_v05_箏演奏編集.mp4'
DEST = Path(__file__).resolve().parent / 'DOYO04_赤とんぼ_映画版/_work/映画版_v04_v05_演奏比較_v01'
FF = ['ffmpeg','-hide_banner','-v','error','-nostdin','-n','-xerror']
W,H = 1920,92
FONT = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc',37)
SM = ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc',21)
NUM = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc',29)

def title(zoom):
    band=Image.new('RGB',(W,H),'#201c19')
    pen=ImageDraw.Draw(band)
    for x,txt in [(480,'映画版  v04'),(1440,'映画版  v05')]:
        pen.text((x,43),txt,font=FONT,fill='#fff3df',anchor='mm')
    pen.text((960,22),'手元拡大  /  本編時刻' if zoom else '本編時刻',font=SM,fill='#dabe92',anchor='mm')
    pen.line((0,H-2,W,H-2),fill='#91704a',width=2)
    return band

def build(start,end,zoom,name):
    target=DEST/name
    if target.exists():
        raise FileExistsError(target)
    count=(end-start)*24
    band=title(zoom)
    sizing='crop=960:540:600:400' if zoom else 'scale=960:540:flags=lanczos'
    def pane(i):
        return f'[{i}:v]trim=start_frame={start*24}:end_frame={end*24},setpts=PTS-STARTPTS,{sizing},setsar=1[v{i}];'
    vf=(pane(0)+pane(1)+'[v0][v1]hstack=inputs=2:shortest=1[p];'
        '[2:v]scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1[h];'
        '[h][p]vstack=inputs=2:shortest=1[video]')
    with tempfile.TemporaryDirectory(dir=DEST) as folder:
        video=Path(folder)/'side.mp4'
        cmd=[*FF,'-i',LEFT,'-i',RIGHT,'-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}',
             '-framerate','24','-i','pipe:0','-filter_complex',vf,'-map','[video]',
             '-frames:v',str(count),'-an','-c:v','libx264','-preset','veryfast','-crf','14',
             '-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',video]
        with sp.Popen(cmd,stdin=sp.PIPE) as proc:
            for n in range(start*24,end*24):
                h=band.copy()
                ImageDraw.Draw(h).text((960,59),f'00:{n/24:05.2f}',font=NUM,fill='#fff3df',anchor='mm')
                proc.stdin.write(h.tobytes())
            proc.stdin.close()
            assert proc.wait()==0
        # 重複や位相差を避けるため音声はv04の1トラックのみをコピー。
        seek=['-ss',str(start)] if start else []
        sp.run([*FF,'-i',video,*seek,'-i',LEFT,'-map','0:v:0','-map','1:a:0','-t',str(end-start),
                '-c','copy','-movflags','+faststart',target],check=True)
        sp.run([*FF,'-i',target,'-f','null','-'],check=True)
        print(name,count,flush=True)

if __name__=='__main__':
    DEST.mkdir(parents=True,exist_ok=True)
    for f,digest in [(LEFT,'9903554ad04261ecc5a1706250269b85b4249f91c3926d417e98ffafa768b9c0'),
                     (RIGHT,'fdfaa8cb088c7146d3eef0a729240bc7cb539ccbdc3bbca4701175ab0ad1246a')]:
        assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
    build(0,20,False,'赤とんぼ_v04_v05_演奏左右比較.mp4')
    build(8,16,True,'赤とんぼ_v04_v05_手元拡大比較.mp4')
