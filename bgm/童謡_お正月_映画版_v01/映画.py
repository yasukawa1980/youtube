"""お正月　あとひと晩。画像はカメラ原板として保持。編集の時間基準は24fps、区間は半開。"""
from pathlib import Path
from functools import lru_cache
from glob import glob
from math import sin,cos,pi
import csv,os,sys,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from 凧 import fly,smooth,ribbon
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(3)
W,H,F,N=1920,1080,24,4014
A=Path('_work');OUT=A/'完成'; OUT.mkdir(parents=True,exist_ok=True)
BASE='お正月_映画版_v01'
# 中心時刻、重ね時間の半分のフレーム数、ズーム、画角の基準点
edl=[
(0,0,1.25,1.04,.13,.68),(4,3,1.01,1.09,.48,.21),(9.82,12,1.09,1.00,.73,.35),
(17,12,1.02,1.11,.54,.29),(24,7,1.02,1.09,.36,.75),(31,10,1.11,1.01,.66,.55),
(39,6,1.06,1.16,.36,.38),(46,10,1.00,1.09,.66,.29),(54,20,1.11,1.01,.36,.43),
(62.32,0,1.01,1.14,.51,.94),(69,0,1.14,1.25,.51,.94),(75,0,1.14,1.01,.79,.64),
(81,6,1.02,1.10,.54,.36),(88,1,1.02,1.09,.36,.75),(95,3,1.12,1.01,.55,.28),
(102,6,1.01,1.10,.45,.54),(109,12,1.21,1.16,.67,.1),(114.82,0,1.00,1.98,.52,.04),
(121,2,1.02,1.09,.34,.48),(128,8,1.00,1.08,.34,.28),(134,3,1.04,1.13,.63,.29),
(142,2,1.17,1.01,.80,.68),(150,10,1.21,1.14,.56,.17),(158,14,1.00,1.06,.52,.06)]
desc='草履と赤い尾|娘のお願い|夕暮れと題字|枕をすすめる父|並んだ履物|枕元の凧|片目で確認|障子の向こう|寝息|朝の光|しっぽが動く|敷居を越える|廊下から|玄関の父の足|振り向いた父|糸巻き|土手|手を離れる凧|梢を越えて|娘の視線|父の笑顔|大小のかかと|二人の背中|空とクレジット'.split('|')
st=[round(e[0]*F) for e in edl]+[N]
half=[e[1] for e in edl]+[0]
ids=['%02d'%i for i in range(1,25)]
ids[10]='10';ids[21]='22b'
def write_table():
    with open('場面表.csv','w',encoding='utf-8-sig',newline='') as fp:
        wr=csv.writer(fp,lineterminator="\n")
        wr.writerow(['ID','内容','開始秒','終了秒','開始F','終了F除外','描画開始F','描画終了F除外','入口重なりF','元絵','寄り始','寄り終','基準x','基準y','動きと文字'])
        notes={1:'冒頭0.55秒フェード',3:'題字10.1–16.6秒',9:'62.333秒の尺八で夜から朝へ直切り',10:'赤い紙の尾',11:'70.2–71.65秒に尾を引く',12:'76.25–79.85秒に尾を引く',18:'114.833秒でカット、離陸',19:'上昇',23:'凧と糸',24:'凧、159–166.25秒クレジット、164.75秒から暗転'}
        for i,e in enumerate(edl):
            wr.writerow([i+1,desc[i],round(st[i]/F,6),round(st[i+1]/F,6),st[i],st[i+1],st[i]-half[i],st[i+1]+half[i+1],half[i]*2,'元絵/'+ids[i]+'.png',*e[2:],notes.get(i+1,'')])
@lru_cache(5)
def plate(name):
    img=cv.imread(str(A/'元絵'/(name+'.png')))
    assert img is not None,name
    return img
def paper(frame,num,t):
    # 室内の尾。敷居を横切るカットは畳・框・廊下を別々の傾斜でつなぐ。
    u=np.linspace(0,1,121)
    if num in (10,11):
        dist=smooth((t-70.2)/1.45)
        x=725+229*dist+u*1320
        y=916-39*dist-94*u+23*np.sin(11*u+.7+dist)-13*np.sin(6*u+dist)
        width=46-24*u+7*np.sin(14*u+dist)
        shade=.87+.13*np.cos(14*u+dist)
    else:
        dist=smooth((t-76.25)/3.60)
        v=.09+.96*dist+u*1.12
        x=65+2060*v+32*np.sin(v*13+dist*3)*(1-v)
        y=880-399*v-75*np.tanh((v-.56)*41)-12*np.sin(v*19+dist*5)
        width=np.maximum(12,65-46*v+9*np.sin(v*11-dist*6))
        shade=.95+.22*np.sin(20*v-dist*7)-.36*np.exp(-((v-.55)/.022)**2)
    ribbon(frame,x,y,width,shade,.96,True)
def camera(i,n):
    num=i+1
    source=plate(ids[i])
    t=n/F
    start=st[i]-half[i];finish=st[i+1]+half[i+1]
    u=(n-start)/(finish-start)
    u=.55*u+.45*smooth(u)
    _,_,z0,z1,cx,cy=edl[i]
    z=z0+(z1-z0)*u
    h,w=source.shape[:2]
    if num in (10,11,12,18,19,23,24):
        source=cv.resize(source,(W,H),interpolation=cv.INTER_CUBIC)
        w,h=W,H
        if num<=12: paper(source,num,t)
        else: fly(source,num,(n-st[i])/F)
    s=max(W/w,H/h)*z
    M=np.float32([[s,0,-(s*w-W)*cx],[0,s,-(s*h-H)*cy]])
    return cv.warpAffine(source,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
def font(size,bold=False,eng=False):
    if eng:return ImageFont.truetype('/System/Library/Fonts/Supplemental/Baskerville.ttc',size)
    return ImageFont.truetype(glob('/System/Library/Fonts/*明朝*')[0],size,index=2 if bold else 0)
def lettering(d,xy,text,f,spacing,fill):
    x,y=xy
    x-=.5*(sum(f.getlength(c) for c in text)+(len(text)-1)*spacing)
    for c in text:
        d.text((round(x),y),c,font=f,anchor='lm',fill=fill)
        x+=spacing+f.getlength(c)
@lru_cache(None)
def typography(kind):
    l=Image.new('RGBA',(W,H));d=ImageDraw.Draw(l)
    white='#fff9e8';gold='#ffe3ae'
    if kind==3:
        lettering(d,(514,455),'お正月',font(148),24,white)
        lettering(d,(514,608),'あとひと晩',font(47),14,gold)
    elif kind==24:
        lettering(d,(474,399),'作曲　瀧廉太郎',font(54),5,white)
        lettering(d,(474,491),'WHISPERS OF JAPAN',font(34,eng=True),8,white)
        lettering(d,(474,602),'チャンネル登録で、次の歌もお届けします',font(27),2,white)
    else:
        lettering(d,(1430,435),'お正月',font(225,True),12,white)
        lettering(d,(1430,680),'あとひと晩',font(98,True),14,gold)
    scale=2 if kind==0 else 1
    shadow=Image.new('RGBA',l.size,(19,15,26,0))
    shadow.putalpha(l.getchannel(3).filter(ImageFilter.MaxFilter(5*scale+1-scale%2)).filter(ImageFilter.GaussianBlur(8*scale)).point(lambda x:min(255,x*1.7)))
    o=Image.alpha_composite(shadow,l)
    box=o.getbbox()
    a=np.asarray(o.crop(box))
    return box,a[:,:,2::-1].astype('f'),a[:,:,3:]/np.float32(255)
def overlay(frame,kind,amt):
    (x,y,x2,y2),img,mask=typography(kind)
    roi=frame[y:y2,x:x2]; alpha=mask*amt
    roi[:]=roi+(img-roi)*alpha
def draw(n):
    i=int(np.searchsorted(st,n,side='right'))-1
    t=n/F
    img=camera(i,n)
    j=i if n<st[i]+half[i] else i+1
    if half[j] and abs(n-st[j])<half[j]:
        b=smooth(.5+(n-st[j])/(2*half[j]))
        other=camera(j-1 if i==j else j,n)
        if i==j: b=1-b
        cv.addWeighted(img,1-b,other,b,0,dst=img)
    if 10.1<t<16.6: overlay(img,3,smooth((t-10.1)/1.1)*smooth((16.6-t)/.85))
    if 159<t<166.25: overlay(img,24,smooth((t-159)/1.4)*smooth((166.25-t)/1.15))
    a=smooth(t/.55)*smooth((N/F-t)/2.5)
    if a<1:img=cv.convertScaleAbs(img,alpha=a)
    return img
def thumb():
    img=camera(9,1525)
    overlay(img,0,1)
    cv.imwrite(str(OUT/(BASE+'_サムネ.jpg')),cv.resize(img,(1280,720),interpolation=cv.INTER_AREA),[cv.IMWRITE_JPEG_QUALITY,95])
def render():
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-s','1920x1080','-pix_fmt','bgr24','-r','24','-i','-','-i',str(A/'音声'/(BASE+'.wav')),'-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-c:v','libx264','-preset','veryfast','-crf','15','-threads','5','-g','48','-c:a','aac','-b:a','320k','-movflags','+faststart',str(OUT/(BASE+'.mp4'))]
    with sp.Popen(cmd,stdin=sp.PIPE) as p:
        for n in range(N):
            if n in st:print(n,desc[st.index(n)],flush=True)
            p.stdin.write(memoryview(draw(n)))
        p.stdin.close()
        assert p.wait()==0
    sp.run(['ffmpeg','-v','error','-y','-i',str(OUT/(BASE+'.mp4')),'-vf','scale=960:540:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','19','-c:a','copy','-movflags','+faststart',str(OUT/(BASE+'_スマホ試写.mp4'))],check=True)
if __name__=='__main__':
    write_table()
    thumb()
    if 'check' in sys.argv:
        samples=[draw(round(t*F)) for t in (1,7,13,21,26,34,41,50,58,65,73,77,84,91,98,105,111,115,124,131,138,146,154,162)]
        rows=[np.hstack([cv.resize(x,(400,225),interpolation=cv.INTER_AREA) for x in samples[i:i+4]]) for i in range(0,len(samples),4)]
        cv.imwrite(str(A/'一覧.jpg'),np.vstack(rows))
    else: render()
