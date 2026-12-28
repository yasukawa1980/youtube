"""ショート2本（1080×1920・24fps）。紙のページに絵を貼り、上に一言、下に日英の歌詞。
A＝あご→まちがえた（23.0〜49.1秒）／B＝耳→きみがいた（68.45〜90.05秒）。鼻の光と最後の毛は見せない。
使い方: ショート.py [A|B] [画像パス]   画像パスを付けると場面の一覧だけ"""
import sys,subprocess
a_=sys.argv[1:];sys.argv=sys.argv[:1]
from 組み立て import *
PW,PH,PY=1080,1040,372;SH=1920;O=B+'投稿用/';os.makedirs(O,exist_ok=True)
設定={
'A':(23.0,49.1,['犬のあごが、のった。'],[
 (23.0,A+'E05a_あごが来る前',(470,0,972),(480,0,960),0),(25.3,A+'E05_あごが乗る',(480,0,960),(500,0,930),.08),
 (29.72,C+'E06_線',(600,0,972),(620,10,900),.04),(33.45,C+'紙_線',(690,0,740),(670,0,780),.25),
 (38.76,C+'紙_線',(670,0,780),(560,0,972),0),(44.7,A+'E07_困った顔',(340,0,972),(400,20,880),.35)]),
'B':(68.45,90.05,['まちがえた線に、','見覚えがある。'],[
 (68.45,A+'E11a_犬が顔を上げる',(250,0,972),(270,0,940),0),(71.3,A+'E11b_耳が揺れる',(270,0,940),(290,0,910),.16),
 (74.15,K+'K2_E12_犬の耳',(300,0,972),(600,0,900),.4),(83.65,C+'K3b_線',(600,0,900),(600,0,900),.8)])}
def 窓2(i,w):
    z=i.shape[1]/1664;x,y,b=[v*z for v in w];s=PW/b
    if s<.72:i=cv2.GaussianBlur(i,(0,0),.45/s)
    return cv2.warpAffine(i,np.float32([[s,0,-x*s],[0,s,-y*s]]),(PW,PH),flags=cv2.INTER_CUBIC if s>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def コマ(k,t):
    st,en,_,L=設定[k];n=max(i for i,s in enumerate(L) if s[0]<=t+1e-6)
    def g(n,t):
        a,p,w0,w1,_=L[n];e=L[n+1][0] if n+1<len(L) else en;u=滑(min(1,max(0,(t-a)/(e-a))));return 窓2(読(p),[p0+(p1-p0)*u for p0,p1 in zip(w0,w1)])
    o=g(n,t);d=L[n][4]
    if d and t<L[n][0]+d:u=滑((t-L[n][0])/d);o=cv2.addWeighted(g(n-1,L[n][0]),1-u,o,u,0)
    return o
def 札(k): # 紙と一言
    i=np.full((SH,1080,3),(227,238,243),np.float32);i+=cv2.GaussianBlur(np.random.RandomState(4).randn(SH,1080).astype(np.float32),(0,0),1.1)[...,None]*3.2
    p=Image.fromarray(np.clip(i,0,255).astype(np.uint8)[...,::-1]);d=ImageDraw.Draw(p)
    d.text((70,98),'IROのうた',font=ImageFont.truetype(G,36),fill=(128,118,112))
    h=設定[k][2];z=92 if len(h)==1 else 80
    for j,s in enumerate(h):d.text((66,(196 if len(h)==1 else 152)+j*98),s,font=ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W7.ttc',z),fill=(52,46,46))
    o=np.asarray(p)[...,::-1].copy()
    if k=='B': # まちがえた線を余白に小さく
        z=読(C+'紙_線');z=z[10:640,810:1300].astype(np.float32);z=np.clip(z/cv2.GaussianBlur(cv2.dilate(z,np.ones((41,41))),(0,0),20)*1.03,0,1)
        z=cv2.resize(z,(202,260),interpolation=cv2.INTER_AREA);r=o[80:340,820:1022];r[:]=(r*z).astype(np.uint8)
    return o
def 歌詞(j,e):
    m=Image.new('L',(1080,190),0);n=Image.new('L',(1080,190),0)
    ImageDraw.Draw(m).text((540,52),j,font=ImageFont.truetype(G,60),fill=255,anchor='mm')
    z=38
    while ImageFont.truetype(G,z).getlength(e)>960:z-=1
    ImageDraw.Draw(n).text((540,126),e,font=ImageFont.truetype(G,z),fill=255,anchor='mm')
    return np.asarray(m,np.float32)[...,None]/255,np.asarray(n,np.float32)[...,None]/255
def 画面(k,t,base,Ls):
    o=base.copy();o[PY:PY+PH]=コマ(k,t);r=o[PY+PH+14:PY+PH+204]
    for s,e,(m,n) in Ls:
        if s<=t<e:
            q=min(1,(t-s)/.12+.05,(e-t)/.12+.05);v=r.astype(np.float32);v=v*(1-m*q)+np.float32([46,46,52])*m*q;v=v*(1-n*q)+np.float32([104,110,120])*n*q;r[:]=v;break
    return o
if __name__=='__main__':
    for k in (a_[:1] or 'AB'):
        st,en,_,L=設定[k];base=札(k);Ls=[(st if s<st+.3 else s,en+1 if e>en-.3 else e,歌詞(j,x)) for s,e,j,x in 字幕 if e>st+.3 and s<en-.3]
        if len(a_)>1:
            ts=[s[0]+((L[i+1][0] if i+1<len(L) else en)-s[0])*q for i,s in enumerate(L) for q in ((.8,) if k=='A' else (.4,.95))]
            cv2.imwrite(a_[1],np.hstack([cv2.resize(画面(k,t,base,Ls),(405,720),interpolation=cv2.INTER_AREA) for t in ts]));continue
        N=round((en-st)*F);D=N/F;f=O+f'一行目にきみがいた_ショート_{k}.mp4'
        p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'1080x{SH}','-r',str(F),'-i','-','-ss',str(st),'-t',str(D),'-i',B+'音源/候補3_採用.wav','-af',f'volume=2.3dB,afade=t=in:d=0.04,afade=t=out:st={D-.2}:d=0.2','-map','0:v','-map','1:a','-c:v','h264_videotoolbox','-b:v','12M','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:a','aac','-b:a','320k','-movflags','+faststart',f],stdin=subprocess.PIPE)
        for i in range(N):p.stdin.write(画面(k,st+i/F,base,Ls).tobytes())
        p.stdin.close();assert p.wait()==0;print(k,N,'コマ',D,'秒')
