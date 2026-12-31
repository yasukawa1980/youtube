"""完成映像と描画結果の一致を全場面の中央と全境界前後で検査。"""
import 映画 as m
import cv2 as cv,numpy as np,json,subprocess as sp
video=str(m.OUT/(m.BASE+'.mp4'))
order=[(a+b)//2 for a,b in zip(m.st,m.st[1:])]
edges=[n+d for n in m.st[1:-1] for d in (-1,0,1)]
indices=sorted(set(order+edges+[24,72,192,1200,1230,2400,2430,3672,3890,3936]+[1,m.N-2]))
snaps={};err={}
# BT.709のタグを検証し、色空間を明示してデコードしてから縮小する。
space=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_space','-of','csv=p=0',video],text=True).strip()
assert space=='bt709'
ranges=[]
for n in indices:
    if ranges and n==ranges[-1][1]+1:ranges[-1][1]=n
    else:ranges.append([n,n])
select="select='"+'+'.join('between(n,%d,%d)'%(a,b) for a,b in ranges)+"'"
with sp.Popen(['ffmpeg','-v','error','-i',video,'-vf',select+',scale=in_color_matrix=bt709:out_range=full,format=bgr24','-fps_mode','passthrough','-f','rawvideo','-'],stdout=sp.PIPE) as proc:
    for i in indices:
        img=np.frombuffer(proc.stdout.read(m.W*m.H*3),np.uint8).reshape(m.H,m.W,3)
        snaps[i]=cv.resize(img,(256,144),interpolation=cv.INTER_AREA)
        test=cv.resize(m.draw(i),(256,144),interpolation=cv.INTER_AREA)
        err[i]=round(float(cv.absdiff(test,snaps[i]).mean()),3)
    assert not proc.stdout.read(1) and proc.wait()==0
def sheet(ids,cols,name):
    arr=[snaps[i] for i in ids]
    while len(arr)%cols:arr.append(np.zeros_like(arr[0]))
    cv.imwrite(str(m.A.parent/name),np.vstack([np.hstack(arr[i:i+cols]) for i in range(0,len(arr),cols)]))
sheet(order,4,'本編確認.jpg')
sheet(edges,6,'境界確認.jpg')
print('照合枚数と平均絶対誤差の最大値',len(err),max(err.values()))
assert max(err.values()) < 5
(m.Path('画面照合.json')).write_text(json.dumps(dict(colorspace=space,frames=m.N,compared=len(err),mae_bgr_256x144=err),indent=2)+'\n')
