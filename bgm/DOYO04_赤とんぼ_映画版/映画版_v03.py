"""24枚を固定してディゾルブでつなぎ、v02のAACをコピーする。/usr/bin/python3 -B 映画版_v03.py"""
from pathlib import Path
import csv,sys,subprocess as sp
import cv2 as cv
import numpy as np
import 映像 as v
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
from bgmkit.patch24 import preview
old=R/'完成/赤とんぼ_映画版_v02.mp4'
out=R/'完成/赤とんぼ_映画版_v03.mp4'
panels={2:(1,0),3:(1,3),6:(2,0),7:(2,1),9:(2,2),15:(2,3)}
fixed={17:2712,23:3612}
titles={2:'縁側の奏者',3:'箏爪と弦',9:'赤とんぼを見上げる少女',17:'目を閉じた奏者',
        20:'はじめて弦に触れる指',22:'竿の赤とんぼを見上げる母娘',23:'夕空の赤とんぼ'}
rows=list(csv.DictReader((R/'場面表.csv').open()))
assert v.N==3875 and len(rows)==24
images=[]
for i,row in enumerate(rows,1):
    src=row['元絵']
    if i in fixed:
        k=fixed[i]
        raw=sp.check_output(['ffmpeg','-v','error','-ss',str(k/24),'-i',str(old),
          '-frames:v','1','-an','-pix_fmt','bgr24','-f','rawvideo','-'])
        im=np.frombuffer(raw,np.uint8).reshape(1080,1920,3)
        src=str(old.relative_to(R))+' #'+str(k)
    else:
        if i in panels:
            num,q=panels[i]
            name=f'work/rig/素材/{num}.png'
            x,y=(q%2)*836+5,(q//2)*470+5
            im=cv.imread(str(R/name))[y:y+460,x:x+826]
            src=name+f' (x={x} y={y} w=826 h=460)'
        else:
            if i==4: src='work/rig/素材/0.png'
            im=cv.imread(str(R/src))
        assert im is not None,src
        h,w=im.shape[:2]
        zoom,ax,ay={3:(1.20,.72,.60),9:(1.015,.5,.5),15:(1.05,.5,.16)}.get(i,(1.,.5,.5))
        z=max(1920/w,1080/h)*zoom
        im=cv.warpAffine(im,np.float64([[z,0,(1920-w*z)*ax],[0,z,(1080-h*z)*ay]]),
                         (1920,1080),flags=cv.INTER_LANCZOS4,borderMode=cv.BORDER_REPLICATE)
    images.append(im)
    row['元絵']=src
    row['内容']=titles.get(i,row['内容'])
    center=round(float(row['開始秒'])*24)
    half=round(max(.90,float(row['前との重なり秒']))*12) if i>1 else 0
    row['中心コマ']=center
    row['開始コマ']=center-half
    row['フェード完了コマ']=center+half
    row['前との重なり秒']=round(2*half/24,6)
for i,row in enumerate(rows):
    row['終了コマ_含まず']=rows[i+1]['フェード完了コマ'] if i<23 else v.N

def draw(k):
    i=max(j for j,r in enumerate(rows) if r['開始コマ']<=k)
    a,b=rows[i]['開始コマ'],rows[i]['フェード完了コマ']
    pic=images[i]
    if k<b:
        u=v.S((k-a+0.5)/(b-a))
        pic=cv.addWeighted(images[i-1],1-u,images[i],u,0)
    t=k/24
    if i in (3,23):
        pic=pic.copy()
        v.base.overlay(pic,v.base.title,v.S(t-19.2)*v.S((24.9-t)/.9))
        v.base.overlay(pic,v.CRE,v.S((t-155.2)/1.1)*v.S(160.4-t))
        v.base.overlay(pic,v.CTA,v.S((t-156.2)/1.1)*v.S(160.4-t))
    d=v.S(t)*v.S((161.3-t)/1.3)
    return cv.convertScaleAbs(pic,alpha=d) if d<1 else pic

def main():
    assert not out.exists()
    with (R/'場面表_v03.csv').open('x') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)
    p=sp.Popen(['ffmpeg','-n','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080',
      '-r','24','-i','-','-i',str(old),'-map','0:v','-map','1:a:0','-c:a','copy',
      '-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-colorspace','bt709',
      '-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-threads','5',
      '-preset','veryfast','-tune','stillimage','-crf','15','-movflags','+faststart',str(out)],stdin=sp.PIPE)
    for k in range(v.N):
        p.stdin.write(memoryview(draw(k)))
    p.stdin.close()
    assert p.wait()==0
    preview(out,out.with_name(out.stem+'_スマホ試写.mp4'))
if __name__=='__main__': main()
