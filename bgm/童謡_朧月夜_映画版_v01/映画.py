"""朧月夜　お月さまも、帰り道　DOYO13映画版v01の描画器を継承。"""
from pathlib import Path
from functools import lru_cache
from glob import glob
import csv,os,sys,subprocess as sp
import cv2 as cv,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
os.chdir(Path(__file__).resolve().parent)
cv.setNumThreads(3)
W,H,F,N=1920,1080,24,3960
A=Path('_work/仕上がり');OUT=A; OUT.mkdir(parents=True,exist_ok=True)
BASE='朧月夜_映画版_v01'
# 開始秒、入口重なり半幅、倍率始終、基準xy、素材、内容
edl=[
(0,0,1,1.052,.71,.60,'01','春の里'),
(9+4/24,10,1.08,1,.6,.68,'23','菜の花に触れる袖'),
(15,0,1.12,1.05,.55,.84,'02','帰り道'),
(19+4/24,0,1,1.08,.38,.22,'04','あれ？'),
(25,0,1.08,1,.56,.36,'03','月とひとり'),
(34+4/24,0,1,1.086,.42,.17,'05','梅の枝の向こう'),
(40,0,1.45,1.35,.36,.88,'02','もう少し歩く'),
(43+8/24,0,1.09,1,.44,.3,'22','花の間にも'),
(49+4/24,0,1.13,1,.59,.53,'06','ためしに駆ける'),
(51.25,0,1.04,1.04,.51,.65,'24','ぴたっ'),
(54+4/24,0,1.5,1.5,.33,.09,'05','月も止まった'),
(59+4/24,0,1,1.075,.43,.41,'07','ついてきた'),
(65,0,1,1.125,.68,.53,'09','お迎え'),
(71+16/24,0,1.108,1,.5,.52,'10','手をとる'),
(75,0,1,1.052,.54,.31,'11','ふたりだけの秘密'),
(81+16/24,0,1.09,1,.55,.37,'12','ほら、あそこ'),
(89+4/24,0,1.02,1.045,.58,.49,'13','ふたりで止まる'),
(95,0,1,1.064,.48,.37,'14','おばあちゃんの目'),
(99+4/24,0,1.094,1,.71,.56,'15','今度はおばあちゃん'),
(101.25,0,1.04,1.04,.5,.73,'16','ぴたっ、もう一度'),
(104+4/24,0,1.05,1.05,.65,.41,'17','先に見上げたのは'),
(109+4/24,0,1.04,1,.4,.46,'22','月の返事'),
(114+4/24,0,1,1.06,.51,.4,'18','笑いあう'),
(122.5,0,1.26,1.19,.52,.5,'10','手をつなぎ直す'),
(126+16/24,0,1,1.082,.62,.65,'08','夕餉の灯'),
(131+16/24,13,1.085,1,.58,.57,'19','大小ふたつの後ろ姿'),
(141+16/24,10,1,1.078,.70,.62,'20','ただいま'),
(149+4/24,14,1.055,1,.72,.54,'21','お月さまも、帰り道')]
ids=[e[-2] for e in edl];desc=[e[-1] for e in edl]
st=[round(e[0]*F) for e in edl]+[N]
half=[e[1] for e in edl]+[0]
assert len(edl)==28 and len(set(ids))==24 and st==sorted(set(st))
def smooth(x):
    x=min(1.,max(0.,x))
    return x*x*(3.-2.*x)
def write_table():
    with open('場面表.csv','w',encoding='utf-8-sig',newline='') as fp:
        wr=csv.writer(fp,lineterminator='\n')
        wr.writerow(['ID','内容','開始秒','終了秒','開始F','終了F除外','描画開始F','描画終了F除外','入口重なりF','元絵','寄り始','寄り終','基準x','基準y','動きと文字'])
        notes={1:'0〜0.65秒明転、1〜8.5秒題字',9:'高音の箏で小走り',10:'51.25秒の箏で静止',11:'静止・月を動かさない',19:'1分39秒4Fから小走り、低音の箏',20:'101.25秒の箏で静止',21:'目線でつなぐ',28:'152〜164秒終幕、163秒から暗転'}
        for i,e in enumerate(edl):
            wr.writerow([i+1,desc[i],round(st[i]/F,6),round(st[i+1]/F,6),st[i],st[i+1],st[i]-half[i],st[i+1]+half[i+1],half[i]*2,'元絵/'+ids[i]+'.png',*e[2:6],notes.get(i+1,'')+(' 夕景の色補正' if i+1 in grades else '')])
@lru_cache(5)
def plate(name):
    img=cv.imread(str(A/'元絵'/(name+'.png')))
    assert img is not None,name
    return img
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
    # 同じ手や花が二度目に映る頃は、日没後の少し冷たい光へ。
    if i+1 in grades: img=cv.LUT(img,grades[i+1])
    return img
def dusk(strength):
    x=np.arange(256,dtype='f')[:,None,None]
    night=x*np.array([.98,.76,.67])+np.array([9,1,2])
    return np.clip(x+(night-x)*strength,0,255).astype('uint8')
grades={i:dusk(s) for i,s in [(16,.14),(17,.18),(18,.24),(19,.32),(22,.43),(24,.83),(25,.72)]}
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
        lettering(d,(962,220),'朧月夜',font(130),22,'#30243a')
        lettering(d,(960,352),'お月さまも、帰り道',font(48),8,'#422d39')
    elif kind==24:
        lettering(d,(495,396),'朧月夜',font(74),10,white)
        lettering(d,(495,503),'作曲　岡野 貞一　　原詩　高野 辰之',font(34),2,gold)
        lettering(d,(495,632),'WHISPERS OF JAPAN',font(33,eng=True),7,white)
        lettering(d,(495,714),'チャンネル登録で、次の歌もお届けします',font(30),2,white)
    else:
        lettering(d,(535,193),'朧月夜',font(168,True),18,white)
        lettering(d,(535,367),'お月さまも、帰り道',font(65,True),4,'#fff2cd')
    scale=2 if kind==0 else 1
    shadow=Image.new('RGBA',l.size,(19,15,26,0))
    shadow.putalpha(l.getchannel(3).filter(ImageFilter.MaxFilter(5*scale+1-scale%2)).filter(ImageFilter.GaussianBlur(8*scale)).point(lambda x:min(255,x*(.97 if kind==0 else 1.7))))
    o=l if kind==3 else Image.alpha_composite(shadow,l)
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
    if 1<t<8.5: overlay(img,3,smooth((t-1)/1.1)*smooth((8.5-t)/.85))
    if 152<t<164: overlay(img,24,smooth((t-152)/1.4)*smooth((164-t)/1.15))
    a=smooth(t/.65)*smooth((N/F-t)/2)
    if a<1:img=cv.convertScaleAbs(img,alpha=a)
    return img

def thumb():
    img=plate('03')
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

    def small(a,b):
        return cv.resize(draw((a+b)//2),(400,225),interpolation=cv.INTER_AREA)
    samples=[small(a,b) for a,b in zip(st,st[1:])]
    rows=[np.hstack([x for x in samples[i:i+4]]) for i in range(0,len(samples),4)]
    cv.imwrite(str(OUT/'全28場面.jpg'),np.vstack(rows))
    if 'check' not in sys.argv:render()
