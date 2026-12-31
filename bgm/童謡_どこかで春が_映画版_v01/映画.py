"""どこかで春が　春をみつけたのはだれ？　DOYO12映画版v01の描画器を継承。"""
from pathlib import Path
from functools import lru_cache
from glob import glob
import csv,os,sys,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(3)
W,H,F,N=1920,1080,24,3600
A=Path('_work');OUT=A/'完成'; OUT.mkdir(parents=True,exist_ok=True)
BASE='どこかで春が_映画版_v01'
# 開始秒、入口重なり半幅、倍率始終、基準xy、素材、内容
edl=[
(0,0,1,1.065,.73,.52,'01','雪の残る朝'),
(8.25,8,1.03,1.14,.44,.58,'02','ひとしずく'),
(11,0,1.02,1.07,.38,.39,'03','耳を澄ます'),
(15,0,1.47,1.53,.38,.65,'02','もうひとしずく'),
(17,0,1.24,1,.5,.52,'20','庭の波紋'),
(20.25,0,1.64,1.52,.55,.97,'04','手袋を引く・待つ柴犬'),
(25.5,0,1.03,1.10,.64,.67,'21','先に日なたへ'),
(27.75,0,1.16,1,.46,.7,'05','田んぼの道へ'),
(35.25,9,1.02,1.14,.51,.64,'06','雪解けの小川'),
(41.25,0,1.105,1,.62,.79,'07','水音に並ぶ'),
(48.75,0,1.04,1.20,.38,.35,'23','柴犬の耳'),
(54.75,0,1.02,1.14,.42,.61,'08','鼻の先へ'),
(60.75,0,1.12,1,.53,.56,'09','ふきのとう'),
(66.75,0,1,1.079,.54,.58,'10','同じ高さで'),
(75.75,0,1,1.065,.47,.43,'19','風に顔を上げる'),
(81.75,0,1.04,1.17,.45,.39,'11','梅のつぼみ'),
(86.25,0,1.12,1,.55,.32,'12','ほころぶ'),
(95.25,0,1.14,1.01,.65,.86,'18','泥に残る足あと'),
(99.75,0,1.18,1,.56,.66,'13','家が見えた'),
(107.25,10,1,1.26,.95,.81,'14','日なたのしっぽ'),
(112.5,0,1.12,1,.46,.57,'15','お腹を出して'),
(117.75,0,1,1.075,.51,.52,'16','ふたりの笑顔'),
(125.25,0,1.025,1.11,.36,.55,'22','寝顔'),
(136.5,15,1.1,1,.7,.52,'17','家と終幕')]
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
        notes={1:"0〜0.65秒明転、1〜7.75秒題字",2:"11秒に着水音",4:"17秒に着水音",6:"手元を中心にトリミング",9:"水面反射",10:"水面反射",11:"尺八",15:"尺八",22:"尺八",24:"137.5〜149秒クレジットと登録案内、148秒から暗転"}
        for i,e in enumerate(edl):
            wr.writerow([i+1,desc[i],round(st[i]/F,6),round(st[i+1]/F,6),st[i],st[i+1],st[i]-half[i],st[i+1]+half[i+1],half[i]*2,'元絵/'+ids[i]+'.png',*e[2:6],notes.get(i+1,'')])
@lru_cache(5)
def plate(name):
    img=cv.imread(str(A/'元絵'/(name+'.png')))
    assert img is not None,name
    return img
def droplet(img,x,y,scale,t):
    # 軒先に育つ滴。切り離しから着水まで0.5秒。近接の円形屈折と縁の反射。
    d=t+.5
    radius=(3+9*smooth(1+d/1.45))*scale
    if d<0 and d>-0.09:
        cv.line(img,(round(x),round(y)),(round(x),round(y+radius)),(161,177,193),3,cv.LINE_AA)
    y+=radius*(.59+.28*smooth(1+d/.15))+scale*4700*max(0,d)**2
    r=round(radius*1.6)
    x,y=round(x),round(y)
    if y-r<0 or y+r>=H:return
    roi=img[y-r:y+r+1,x-r:x+r+1]
    b,a=np.mgrid[-r:r+1,-r:r+1].astype('f')/radius
    b/=1+.19*np.exp(-abs(d)*12)
    # 水滴の上端を絞り、逆さに映る山影と空、朝日を重ねる
    u=a*(1+.53*np.maximum(0,-b)**1.6*smooth(-d/.04))
    dist=np.sqrt(u*u+b*b)
    m=np.clip((1-dist)*radius,0,1)[:,:,None]
    edge=np.maximum(0,dist-.8)/.2
    sky=np.clip((b+.06+.16*np.sin(6*u)+.10*np.cos(9*u))*6+.38,0,1)
    c=(.12+.71*sky-.45*edge**2+.19*np.sin(17*u+3*b)*np.maximum(0,-b))[:,:,None]
    g=(np.exp(-((u+.45)**2+(b+.56)**2)*95)+.68*np.exp(-((u-.33)**2+(b-.67)**2)*38)+
       (.24+.65*np.maximum(0,u-b))*np.exp(-((dist-.90)*28)**2))[:,:,None]
    refract=np.array([75,56,34])+c*np.array([144,164,199])+g*np.array([234,255,255])
    roi[:]=np.clip(roi*(1-.84*m)+.84*m*refract,0,255)
@lru_cache(3)
def highlights(name):
    im=plate(name);h,w=im.shape[:2]
    y,x=np.nonzero(cv.cvtColor(im,cv.COLOR_BGR2GRAY)>185)
    pick=(x>w*.31)&(x<w*.71)&(y>h*.50)&(y<h*.87) if name=='06' else (x>w*.70)&(x<w*.87)&(y>h*.81)
    pts=np.c_[x[pick],y[pick]]
    return np.random.default_rng(34).choice(pts,size=55)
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
    if ids[i]=='02':
        x,y=M@np.float32([715,494,1])
        droplet(img,x,y,s,n/F-(11 if i==1 else 17))
    if ids[i] in ('06','07'):
        glow=np.zeros((H,W),np.uint8)
        for k,(x,y) in enumerate(highlights(ids[i])):
            a=np.sin(n*(.18+.012*(k%13))+k*3.45)
            if a>.6:
                px,py=M@np.float32([x,y,1])
                cv.circle(glow,(round(px),round(py)),4+k%5,int(185*(a-.6)/.4),-1)
        glow=cv.GaussianBlur(glow,(15,15),4)
        cv.add(img,cv.cvtColor(glow,cv.COLOR_GRAY2BGR),dst=img)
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
        lettering(d,(491,437),'どこかで春が',font(113),6,white)
        lettering(d,(491,583),'春をみつけたのはだれ？',font(45),6,gold)
    elif kind==24:
        lettering(d,(459,375),'どこかで春が',font(67),4,white)
        lettering(d,(459,476),'作曲　草川 信　　原詩　百田 宗治',font(34),2,gold)
        lettering(d,(459,603),'WHISPERS OF JAPAN',font(33,eng=True),7,white)
        lettering(d,(459,680),'チャンネル登録で、次の歌もお届けします',font(30),2,white)
    else:
        lettering(d,(422,646),'どこかで春が',font(119,True),1,white)
        lettering(d,(422,806),'春をみつけたのはだれ？',font(52,True),3,'#ffd4c4')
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
    if 1<t<7.75: overlay(img,3,smooth((t-1)/1.1)*smooth((7.75-t)/.85))
    if 137.5<t<149: overlay(img,24,smooth((t-137.5)/1.4)*smooth((149-t)/1.15))
    a=smooth(t/.65)*smooth((N/F-t)/2)
    if a<1:img=cv.convertScaleAbs(img,alpha=a)
    return img

def thumb():
    img=plate('12')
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
