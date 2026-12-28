from PIL import Image, ImageDraw, ImageFont
import subprocess as sp
from pathlib import Path
base=Path(__file__).resolve().parent
im=Image.new("RGB",(1920,68),"#191816")
d=ImageDraw.Draw(im)
f=ImageFont.truetype('/System/Library/Fonts/HelveticaNeue.ttc',32)
for x,m in ((480,'2.5'),(1440,'2.6')):
    d.text((x,32),'DomoAI  '+m,font=f,fill='#fff4df',anchor='mm')
d.line((960,16,960,52),fill='#7c7265',width=2)
im.save(base/'bar.png')
filt=';'.join('[%d:v]setpts=PTS-STARTPTS,fps=24,scale=960:540:force_original_aspect_ratio=decrease:flags=lanczos,pad=960:540:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p[v%d]'%(i,i) for i in [0,1])+';[v0][v1]hstack=inputs=2:shortest=1[pair];[2:v]format=yuv420p[bar];[bar][pair]vstack=inputs=2:shortest=1[out]'
sp.run(['ffmpeg','-v','error','-n','-i',str(base/'指先_DomoAI2.5.mp4'),'-i',str(base/'指先_DomoAI2.6.mp4'),'-loop','1','-framerate','24','-i',str(base/'bar.png'),'-filter_complex',filt,'-map','[out]','-frames:v','120','-an','-crf','15','-preset','fast','-c:v','libx264','-movflags','+faststart',str(base/'赤とんぼ_指先_左右比較_v01.mp4')],check=True)
