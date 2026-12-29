"""ショート（1080×1920）。紙に、上＝一言、中＝絵、下＝日英の歌詞。ショート.py 2 A [見本.jpg]"""
from 芯 import *
n=int(sys.argv[1]);m=設定(n);PW,PH,PY,SH=1080,1040,372,1920
def 札(k):
    c=m.ショート[k];地=np.float32(m.紙色)[::-1];i=np.full((SH,1080,3),地,np.float32);i+=cv2.GaussianBlur(np.random.RandomState(4).randn(SH,1080).astype(np.float32),(0,0),1.1)[...,None]*3.2
    p=Image.fromarray(np.clip(i,0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(p);d.text((70,98),'IROのうた',font=ImageFont.truetype(G,36),fill=(128,118,112));h=c['一言'];z=92 if len(h)==1 else 80
    while max(ImageFont.truetype(G7,z).getlength(s) for s in h)>950:z-=2
    for j,s in enumerate(h):d.text((66,(196 if len(h)==1 else 152)+j*98),s,font=ImageFont.truetype(G7,z),fill=(52,46,46))
    return np.asarray(p)[...,::-1].copy()
def 歌詞(j,e):
    o=[]
    for s,z,y in((j,60,52),(e,38,126)):
        a=Image.new('L',(1080,190),0)
        while ImageFont.truetype(G,z).getlength(s)>970:z-=1
        ImageDraw.Draw(a).text((540,y),s,font=ImageFont.truetype(G,z),fill=255,anchor='mm');o.append(np.asarray(a,np.float32)[...,None]/255)
    return o
k=sys.argv[2];c=m.ショート[k];st,en=m.時(c['始']),m.時(c['終']);L=[(m.時(s[0]),)+tuple(s[1:5])+(s[5] if len(s)>5 else {},) for s in c['場面']];L[0]=(st,)+L[0][1:];E=[s[0] for s in L[1:]]+[en]
base=札(k);Ls=[(max(s,st) if s>st+.3 else st,en+1 if e>en-.3 else e,歌詞(j,x)) for s,e,j,x in m.字幕 if e>st+.4 and s<en-.4]
def 画面(t):
    o=base.copy();o[PY:PY+PH]=場面画(m,L,E,t,PW,PH);r=o[PY+PH+14:PY+PH+204]
    for s,e,(a,b) in Ls:
        if s<=t<e:q=min(1,(t-s)/.12+.05,(e-t)/.12+.05);v=r.astype(np.float32);v=v*(1-a*q)+np.float32([46,46,52])*a*q;v=v*(1-b*q)+np.float32([104,110,120])*b*q;r[:]=v;break
    return o
if len(sys.argv)>3:cv2.imencode('.jpg',np.hstack([cv2.resize(画面(s[0]+(z-s[0])*.75),(324,576),interpolation=cv2.INTER_AREA) for s,z in zip(L,E)]))[1].tofile(sys.argv[3])
else:
    N=round((en-st)*F);D=N/F;消=c.get('消し',.35);f=f'{m.出}/投稿用/{m.フォルダ[3:]}_ショート_{k}.mp4';os.makedirs(os.path.dirname(f),exist_ok=True)
    p=ff(None,1080,SH,m.B+'音源/採用.wav',st,D,f'volume={m.音量}dB,afade=t=in:d=0.04,afade=t=out:st={D-消}:d={消}',f)
    for i in range(N):p.stdin.write(画面(st+i/F).tobytes())
    p.stdin.close();assert p.wait()==0;print(k,N,'コマ',round(D,2),'秒')
