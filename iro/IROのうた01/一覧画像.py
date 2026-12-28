"""Codex確認用の一覧画像。本編v02を2秒ごと、ショートを1.5秒ごとに時刻入りで並べる。"""
import os,cv2,numpy as np
D=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/Codex確認用/')
def 並べる(f,名,間,列,幅,枚):
    c=cv2.VideoCapture(D+f);fps=c.get(5);N=int(c.get(7));st=round(間*fps);L=[]
    for i in range(N):
        if not c.grab():break
        if i%st==0:
            o=c.retrieve()[1];o=cv2.resize(o,(幅,round(幅*o.shape[0]/o.shape[1])),interpolation=cv2.INTER_AREA)
            s=f'{int(i/fps//60)}:{i/fps%60:04.1f}';cv2.rectangle(o,(0,0),(92,28),(0,0,0),-1);cv2.putText(o,s,(6,21),0,.65,(255,255,255),1,cv2.LINE_AA);L.append(o)
    for j in range(0,len(L),枚):
        P=L[j:j+枚];P+=[np.zeros_like(L[0])]*(-len(P)%列)
        cv2.imencode('.jpg',np.vstack([np.hstack(P[k:k+列]) for k in range(0,len(P),列)]),[1,86])[1].tofile(D+名+(f'_{j//枚+1}' if len(L)>枚 else '')+'.jpg')
    print(名,len(L))
並べる('01_本編_v02_720p.mp4','06_本編一覧',2,4,480,24)
並べる('02_ショートA.mp4','07_ショートA一覧',1.5,6,300,30)
並べる('03_ショートB.mp4','08_ショートB一覧',1.5,6,300,30)
