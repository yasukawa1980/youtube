"""完成映像と描画結果の一致を全場面の中央と全境界前後で検査。"""
import 映画 as m
import cv2 as cv,numpy as np,json
cap=cv.VideoCapture(str(m.OUT/(m.BASE+'.mp4')))
order=[(a+b)//2 for a,b in zip(m.st,m.st[1:])]
edges=[n+d for n in m.st[1:-1] for d in (-1,0,1)]
indices=sorted(set(order+edges+[250,252,256,258,394,396,400,402]+[1,m.N-2]))
snaps={};err={}
for i in range(m.N):
    assert cap.grab(),i
    if i not in indices:continue
    ok,img=cap.retrieve()
    assert ok and img.shape==(1080,1920,3)
    snaps[i]=cv.resize(img,(256,144),interpolation=cv.INTER_AREA)
    test=cv.resize(m.draw(i),(256,144),interpolation=cv.INTER_AREA)
    err[i]=round(float(cv.absdiff(test,snaps[i]).mean()),3)
assert not cap.grab()
cap.release()
def sheet(ids,cols,name):
    arr=[snaps[i] for i in ids]
    while len(arr)%cols:arr.append(np.zeros_like(arr[0]))
    cv.imwrite(str(m.A/name),np.vstack([np.hstack(arr[i:i+cols]) for i in range(0,len(arr),cols)]))
sheet(order,4,'本編確認.jpg')
sheet(edges,6,'境界確認.jpg')
print('照合枚数と平均絶対誤差の最大値',len(err),max(err.values()))
assert max(err.values()) < 5
(m.Path('画面照合.json')).write_text(json.dumps(dict(frames=m.N,compared=len(err),mae_bgr_256x144=err),indent=2)+'\n')
