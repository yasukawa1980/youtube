"""雪　いちばんの足あと　器楽版。時刻は24fps。元絵と文字・降雪を分ける。"""
from pathlib import Path
from functools import lru_cache
from glob import glob
import csv,os,sys,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(3)
W,H,F,N=1920,1080,24,3738
A=Path('_work');OUT=A/'完成'; OUT.mkdir(parents=True,exist_ok=True)
BASE='雪_映画版_v01'
# 時刻、入口の重なりの半分(F)、開始/終了倍率、画角の基準点、元絵、意図
edl=[
(0,0,1.00,1.09,.69,.48,'01','灯りのともる家と題字'),
(10.9,10,1.01,1.10,.50,.38,'02','ふたりで窓から'),
(18.4,4,1.16,1.01,.76,.53,'03','長靴の隣には'),
(24.9,6,1.02,1.095,.44,.49,'03b','もう一匹の目線'),
(30.8,12,1.03,1.15,.75,.45,'03c','柿に積もる夜の雪'),
(37,14,1.12,1.0,.55,.58,'04','まだ誰もいない朝'),
(43.306,0,1.00,1.075,.48,.43,'05','位置について'),
(49.7,0,1.01,1.11,.49,.81,'06b','最初の一歩を'),
(52.03,0,1.14,1.01,.28,.46,'07','先を越される'),
(55.2,0,1.19,1.02,.25,.84,'08','庭を横切る足あと'),
(60.4,0,1.01,1.10,.46,.43,'09','ほんの少し口をとがらせる'),
(65.8,0,1.05,1.26,.64,.45,'09b','柴犬が待っている'),
(71.15,0,1.15,1.01,.50,.81,'11','となりに踏み出す'),
(76.55,0,1.01,1.08,.48,.44,'12b','手袋の雪をくんくん'),
(81.063,0,1.12,1.00,.49,.46,'10','鼻に雪がのって笑う'),
(90.1,0,1.01,1.12,.40,.52,'12','ふたりで駆ける'),
(97.9,0,1.04,1.14,.48,.49,'12c','雪の花の下で'),
(105.6,7,1.24,1.00,.63,.51,'13','並んで帰る'),
(113.3,12,1.02,1.12,.57,.66,'14','こたつで丸くなる'),
(118.82,0,1.10,1.0,.43,.45,'15','遊び疲れたふたり'),
(126.6,0,1.20,1.38,.16,.68,'15b','そっと目を開ける'),
(132.15,0,1.01,1.12,.39,.62,'16','縁側の端へ'),
(138.2,0,1.04,1.30,.60,.69,'17','ひとつだけ'),
(147.1,13,1.08,1.0,.69,.5,'01','また雪が降る・終幕')]
ids=[e[-2] for e in edl];desc=[e[-1] for e in edl]
st=[round(e[0]*F) for e in edl]+[N]
half=[e[1] for e in edl]+[0]
assert len(edl)==24
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)
def write_table():
    with open('場面表.csv','w',encoding='utf-8-sig',newline='') as fp:
        wr=csv.writer(fp,lineterminator='\n')
        wr.writerow(['ID','内容','開始秒','終了秒','開始F','終了F除外','描画開始F','描画終了F除外','入口重なりF','元絵','寄り始','寄り終','基準x','基準y','動きと文字'])
        notes={1:'冒頭0.65秒フェード、降雪、1.4〜9.9秒題字',2:'窓外のみ降雪',5:'降雪',7:'高音の箏で直切り',15:'尺八で直切り',17:'木から落ちる粉雪',22:'縁側の外に降雪',20:'箏で直切り',24:'降雪、147.8〜154.85秒クレジット、153.75秒から暗転'}
        for i,e in enumerate(edl):
            wr.writerow([i+1,desc[i],round(st[i]/F,6),round(st[i+1]/F,6),st[i],st[i+1],st[i]-half[i],st[i+1]+half[i+1],half[i]*2,'元絵/'+ids[i]+'.png',*e[2:6],notes.get(i+1,'')])
@lru_cache(5)
def plate(name):
    img=cv.imread(str(A/'元絵'/(name+'.png')))
    assert img is not None,name
    return img
# 風を受ける雪。手前ほど速く大きく。窓の外と外景に限定。
def snowfall(img,t,clip=1.):
    layer=np.zeros((540,960),np.uint8)
    rng=np.random.default_rng(1202)
    for n,r,v,b in [(200,1,33,79),(62,2,55,86),(12,4,91,42)]:
        x,y,phase,speed=rng.random((4,n))
        x=((x*1020+(v*.16)*t+11*np.sin(phase*6+t*1.4)+8*np.sin(t*.78))%1020)-30
        y=(y*580+t*v*(.7+.6*speed))%580-20
        for u,w in zip(x,y):
            if u<clip*960:cv.ellipse(layer,(int(4*u),int(4*w)),(r*4,r*5),-14,0,360,b,-1,cv.LINE_AA,2)
    layer=cv.GaussianBlur(layer,(7,7),1.48)
    if clip<1:layer[:,round(clip*960):]=0
    roi=img[:,:round(W*clip)]
    m=cv.resize(layer,(W,H))[:,:roi.shape[1]]
    cv.add(roi,cv.cvtColor(m,cv.COLOR_GRAY2BGR),dst=roi)
def camera(i,n):
    source=plate(ids[i])
    start=st[i]-half[i];finish=st[i+1]+half[i+1]
    u=(n-start)/(finish-start)
    u=.55*u+.45*smooth(u)
    z0,z1,cx,cy=edl[i][2:6]
    z=z0+(z1-z0)*u
    h,w=source.shape[:2]
    s=max(W/w,H/h)*z
    M=np.float32([[s,0,-(s*w-W)*cx],[0,s,-(s*h-H)*cy]])
    img=cv.warpAffine(source,M,(W,H),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    if ids[i] in ('01','03c','02','16','12c'):snowfall(img,n/F,{'02':.285,'16':.33}.get(ids[i],1.))
    return img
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
        lettering(d,(495,420),'雪',font(201),0,white)
        lettering(d,(495,624),'いちばんの足あと',font(49),10,gold)
    elif kind==24:
        lettering(d,(474,399),'文部省唱歌　雪',font(54),5,white)
        lettering(d,(474,491),'WHISPERS OF JAPAN',font(34,eng=True),8,white)
        lettering(d,(474,602),'チャンネル登録で、次の歌もお届けします',font(32),2,white)
    else:
        lettering(d,(276,390),'雪',font(292,True),0,white)
        lettering(d,(306,663),'いちばんの足あと',font(54,True),5,gold)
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
    if 1.4<t<9.9: overlay(img,3,smooth((t-1.4)/1.1)*smooth((9.9-t)/.85))
    if 147.8<t<154.85: overlay(img,24,smooth((t-147.8)/1.4)*smooth((154.85-t)/1.15))
    a=smooth(t/.65)*smooth((N/F-t)/2)
    if a<1:img=cv.convertScaleAbs(img,alpha=a)
    return img

def thumb():
    img=plate('02')
    img=cv.resize(img,(W,H),interpolation=cv.INTER_CUBIC)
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

    samples=[draw((a+b)//2) for a,b in zip(st,st[1:])]
    rows=[np.hstack([cv.resize(x,(400,225),interpolation=cv.INTER_AREA) for x in samples[i:i+4]]) for i in range(0,len(samples),4)]
    cv.imwrite(str(OUT/'全24場面.jpg'),np.vstack(rows))
    if 'check' not in sys.argv:render()
