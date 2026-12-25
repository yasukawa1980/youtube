"""python3 build.py [開始秒 終了秒] [--notext] [--out=名前.mp4] : 画像と audio/ の音から動画を書き出す(build/ に出る)
絵の差し替え：絵_差し替え/ に S07.png(その場面だけ) か kiosk.png(その絵を使う全場面) を置くと、build/ の元絵の代わりに使う"""
import cv2,json,subprocess as sp,sys,os,glob,numpy as np
from concurrent.futures import ProcessPoolExecutor
D=os.path.dirname(os.path.abspath(__file__));B=D+"/build/";T=json.load(open(D+"/timeline.json"));FPS=T["fps"];W,H=1920,1080
cv2.setNumThreads(1)
rng=np.random.default_rng(1)
GN=5 if glob.glob(D+"/絵_差し替え/*.png") else 9 # 描き込んだ絵では昭和の粒子を弱める
GR=[cv2.resize(rng.normal(0,GN,(H//2+20,W//2+20)).astype(np.float32),(W,H)) for _ in range(6)]
GR=[cv2.merge([np.clip(g,-40,40).astype(np.int16)]*3) for g in GR]
yy,xx=np.mgrid[0:H,0:W];VG=(1-.42*np.clip(np.hypot((xx-W/2)/(W/2),(yy-H/2)/(H/2))-.45,0,1)); VG=cv2.merge([VG.astype(np.float32)]*3)
SEP=np.array([[.62,.22,.08],[.12,.74,.14],[.10,.26,.72]],np.float32) # BGR
P=rng.random((46,5))
OPT=[a for a in sys.argv[1:] if a.startswith("--")];sys.argv=[a for a in sys.argv if not a.startswith("--")]
if "--notext" in OPT: os.environ["EP_NOTEXT"]="1" # 分担する別プロセスには引数が届かないので環境変数で伝える
if os.environ.get("EP_NOTEXT"): T["text"]=[]
def base(i,img,look):
    im=None
    for f in (f"{D}/絵_差し替え/S{i+1:02d}.png",f"{D}/絵_差し替え/{img}.png",B+img+".png"):
        if os.path.exists(f):
            im=cv2.imread(f)
            if im is None: raise RuntimeError("読めない絵: "+f)
            break
    if im.shape[:2]!=(1350,2400): # 画面比が違う絵は中央を切り出して16:9にそろえる
        h,w=im.shape[:2];z=max(2400/w,1350/h);im=cv2.resize(im,(round(w*z),round(h*z)),interpolation=cv2.INTER_AREA if z<1 else cv2.INTER_CUBIC)
        y,x=(im.shape[0]-1350)//2,(im.shape[1]-2400)//2;im=im[y:y+1350,x:x+2400]
    if look=="showa": im=np.clip(cv2.transform(im.astype(np.float32),SEP)*.93+12,0,255).astype(np.uint8)
    return im
def frame(s,im,t,look,k):
    u=(t-s["start"])/(s["end"]-s["start"]);i=T["shots"].index(s)
    if look=="plain" and s["img"]=="compare": z,cx=.8,.5
    else: z=.8*(1+.10*(u if i%2 else 1-u))+.0; cx=.5+(.5-u)*.12*(1 if i%3 else -1)
    iw,ih=im.shape[1],im.shape[0];M=np.float32([[z,0,-(iw*z-W)*cx],[0,z,-(ih*z-H)*.5]])
    f=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    if s["fx"]=="petal" and s["img"]!="knit": # 室内のセーターの場面には花びらを降らせない
        for a,b,c,d,e in P:
            v=.05+.07*c;x=(a+t*v)%1.1*W-60;y=(b+t*v*.55+.02*np.sin(t*1.5+d*6))%1.1*H-40
            q=1.
            if s["img"]=="face": # 顔に花びらを重ねない(近づくと小さくなって消える)
                fx,fy=M[0,0]*1212+M[0,2],M[1,1]*480+M[1,2];q=np.clip((np.hypot((x-fx)/(z*270),(y-fy)/(z*370))-1)/.25,0,1)
                if q<=0: continue
            cv2.ellipse(f,((x,y),((12+14*e)*q,(6+7*e)*q),(t*70*(d+.3)+d*360)%360),(200,190,255),-1,cv2.LINE_AA)
    if look=="showa":
        f=np.clip(f.astype(np.int16)+GR[k//2%6],0,255).astype(np.uint8)
        f=cv2.multiply(f,VG,dtype=cv2.CV_8U)
    return f
def part(j):
    a,b,out=j
    ff=sp.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","21","-threads","1","-pix_fmt","yuv420p",out],stdin=sp.PIPE)
    C={};X={}
    def g(s,t,k):
        key=(T["shots"].index(s),s["img"],s["look"]); C.setdefault(key,None)
        if C[key] is None: C[key]=base(*key)
        return frame(s,C[key],t,s["look"],k)
    for k in range(a,b):
        t=k/FPS;n=next(i for i,s in enumerate(T["shots"]) if t<s["end"]);s=T["shots"][n];f=g(s,t,k)
        r=s["end"]-t
        if r<.6 and n+1<len(T["shots"]): f=cv2.addWeighted(f,r/.6,g(T["shots"][n+1],s["end"],k),1-r/.6,0)
        for i,e in enumerate(T["text"]):
            if e["start"]<=t<e["end"]:
                if i not in X:
                    q=cv2.imread(f"{B}t{i}.png",-1);ys,xs=np.where(q[...,3]>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
                    q=q[y0:y1,x0:x1].astype(np.float32);X[i]=(y0,y1,x0,x1,q[...,:3],q[...,3:]/255)
                y0,y1,x0,x1,c,al=X[i];o=min(1,(t-e["start"])/.4,(e["end"]-t)/.4)*al
                f[y0:y1,x0:x1]=(f[y0:y1,x0:x1]*(1-o)+c*o).astype(np.uint8)
        e=min(1,(T["length"]-t)/1.5)
        if e<1: f=(f*max(e,0)).astype(np.uint8)
        ff.stdin.write(f.tobytes())
    ff.stdin.close()
    if ff.wait(): raise RuntimeError(out)
    return out
def main():
    s,e=(float(sys.argv[1]),float(sys.argv[2])) if len(sys.argv)>2 else (0,T["length"])
    a,b=int(s*FPS),int(e*FPS);n=8;c=[a+(b-a)*i//n for i in range(n+1)]
    with ProcessPoolExecutor(4) as x: parts=list(x.map(part,[(c[i],c[i+1],f"{B}part{i}.mp4") for i in range(n)]))
    open(B+"list.txt","w").write("".join(f"file '{p}'\n" for p in parts))
    inp=[];fl=[];lab=[]
    for name,src,pos,d,fo in T["audio"]:
        m=[p for p in glob.glob(D+"/audio/"+name+".*")]
        if not m: print("音なし:",name);continue
        i=len(lab)+2;inp+=["-ss",str(src),"-t",str(d),"-i",m[0]]
        vol="anull" if name[:5] in("showa","reiwa") else "loudnorm=I=-15:TP=-1.5" # 曲は元から約-15LUFSで揃っているので音量を動かさない
        fl.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,{vol},aresample=48000,afade=t=in:d=0.1,afade=t=out:st={d-fo}:d={fo},adelay={int(pos*1000)}:all=1[a{i}]");lab.append(f"[a{i}]")
    fl.append("[1:a]"+"".join(lab)+f"amix=inputs={len(lab)+1}:normalize=0:duration=first,alimiter=limit=0.89,atrim=start={s},asetpts=PTS-STARTPTS[o]")
    out=B+next((o[6:] for o in OPT if o.startswith("--out=")),"ep01.mp4")
    sp.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",B+"list.txt","-f","lavfi","-t",str(e),"-i","anullsrc=r=48000:cl=stereo",*inp,"-filter_complex",";".join(fl),"-map","0:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","256k","-movflags","+faststart",out],check=True);print(out)
if __name__=="__main__": main()
