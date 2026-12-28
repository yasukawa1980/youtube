"""本編を書き出す。本編.py 2 v01 ＝字幕なし・日英字幕の2本／本編.py 2 一覧 出力.jpg ＝場面の見本／本編.py 2 書類 v01 ＝SRTと場面表"""
import csv,math
from 芯 import *
W,H=1920,1080
n=int(sys.argv[1]);m=設定(n);T=m.尺;L=m.場面;E=[s[0] for s in L[1:]]+[T];名=m.フォルダ[3:]
def 題(m):
    c,e=m.題色;return [字([(s,M,2,88,y) for s,y in m.題字],c,e,m.題x),字([('IROのうた',G,0,34,m.題字[0][1]-128),(m.英題,M,0,34,m.題字[-1][1]+108)],m.__dict__.get('題色2',c),(e[0],max(0,e[1]-1),e[2]),m.題x+4)]
題札=題(m);札=[(s,e,字([(j,G,0,50,918),(x,G,0,33,984)],(255,255,255),((52,36,28),4,.86))) for s,e,j,x in m.字幕]
def 仕上げ(t):
    o=場面画(m,L,E,t,W,H);a,z=m.題時
    if a<t<z:
        k=min(1,(t-a)/.8,(z-t)/.6);o=載せる(載せる(o,題札[0],k),題札[1],k)
    if t>T-1.1:u=min(1,(t-T+1.1)/1.);o=(o*(1-u)+np.float32(m.終色)[::-1]*u).astype(np.uint8)
    q=o
    for s,e,g in 札:
        if s<=t<e:q=載せる(o,g,min(1,(t-s)/.15,(e-t)/.12+.05));break
    return o,q
if __name__=='__main__':
    if sys.argv[2]=='一覧':
        c=6;w=330;h=186;r=-(-len(L)//c);S=Image.new('RGB',(c*w,r*h))
        for i in range(len(L)):
            t=L[i][0]+(E[i]-L[i][0])*.75;S.paste(Image.fromarray(仕上げ(t)[1][...,::-1]).resize((w,h),1),(i%c*w,i//c*h));ImageDraw.Draw(S).text((i%c*w+4,i//c*h+2),f'S{i+1} {L[i][1]} {L[i][0]:.1f} ({E[i]-L[i][0]:.1f})',fill=(255,0,0),stroke_width=2,stroke_fill=(255,255,255))
        S.save(sys.argv[3],quality=88)
    elif sys.argv[2]=='書類':
        d=f'{R}IROのうた0{n}/';f=lambda x:(lambda v:f'{v//3600000:02}:{v//60000%60:02}:{v//1000%60:02},{v%1000:03}')(round(x*1000))
        for a,g in(('日英',lambda j,e:j+'\n'+e),('日本語',lambda j,e:j),('英語',lambda j,e:e)):open(f'{d}字幕_{a}.srt','w').write('\n'.join(f'{i+1}\n{f(s)} --> {f(z)}\n{g(j,e)}\n' for i,(s,z,j,e) in enumerate(m.字幕)))
        c=lambda t:math.ceil(round(t*F,4)-1e-4);fs=sorted(os.listdir(m.A))
        with open(f'{d}場面表_{sys.argv[3]}.csv','w',encoding='utf-8-sig',newline='') as h:
            w=csv.writer(h);w.writerow(['ID','開始フレーム','終了フレーム','開始秒','終了秒','元絵','窓の始め(x,y,幅)','窓の終わり','頭の溶かし秒','効果','保護事項'])
            for i,(s,z) in enumerate(zip(L,E),1):w.writerow([f'S{i:02d}',c(s[0]),c(z) if i<len(L) else round(T*F),round(s[0],2),round(z,2),'絵/'+(s[1]+'.png' if os.path.exists(m.A+s[1]+'.png') else next(x for x in fs if x.startswith(s[1]+'_') and x.endswith('.png'))),' '.join(map(str,s[2])),' '.join(map(str,s[3])),s[4],s[5] or '',m.保護.get(s[1],'')])
        print(len(L),'場面',len(m.字幕),'行')
    else:
        v=sys.argv[2];O=m.出+'/書き出し/';os.makedirs(O,exist_ok=True);D=round(T*F)/F
        p=[ff(None,W,H,m.B+'音源/採用.wav',0,D,f'volume={m.音量}dB',f'{O}{名}_{x}_{v}.mp4') for x in('字幕なし','日英字幕')]
        for i in range(round(T*F)):
            a,b=仕上げ(i/F);p[0].stdin.write(a.tobytes());p[1].stdin.write(b.tobytes())
        for q in p:q.stdin.close();assert q.wait()==0
        print('完了',round(T*F),'コマ')
