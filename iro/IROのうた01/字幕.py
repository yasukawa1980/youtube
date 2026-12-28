"""歌詞の表（最終企画案）と時刻から、日英のSRTを作る。"""
import re,os
H=os.path.dirname(os.path.abspath(__file__))
t=open(H+'/../IROのうた_第1作_最終企画案.md').read()
L=[(a,b.replace('　',' ').strip(),c.strip()) for a,b,c in re.findall(r'^\| ((?:A|B|C|サビ|大サビ|結び)\d?-\d)★? \| (.+?) \| (.+?) \|$',t,re.M)]
# 歌い始めの時刻（音声認識）。2行ずつ1枚
T=[12.30,15.06,17.64,20.16,23.28,27.36,33.48,36.00,38.76,41.58,44.94,48.60,63.18,65.76,68.40,71.16,74.22,78.00,83.70,87.24,90.30,92.58,95.10,99.54,106.45,108.36,111.24,119.25,121.14,124.80,127.44,130.02,133.38,137.34,143.52,147.72]
E=[31.4,54.0,73.8,83.4,103.9,121.0,142.2,155.2] # かたまりの終わり
assert len(L)==len(T)==36
字幕=[]
for i,(k,j,e) in enumerate(L):
    s=T[i]-.1; n=T[i+1]-.1 if i<35 else 155.2
    for x in E:
        if s<x<n:n=x
    字幕.append((round(s,2),round(n,2),j,e))
def f(x):
    m=round(x*1000);return f'{m//3600000:02}:{m//60000%60:02}:{m//1000%60:02},{m%1000:03}'
if __name__=='__main__':
    for n,g in(('日英',lambda j,e:j+'\n'+e),('日本語',lambda j,e:j),('英語',lambda j,e:e)):
        open(f'{H}/字幕_{n}.srt','w').write('\n'.join(f'{i+1}\n{f(s)} --> {f(z)}\n{g(j,e)}\n' for i,(s,z,j,e) in enumerate(字幕)))
    print(min(z-s for s,z,_,_ in 字幕),max(z-s for s,z,_,_ in 字幕));print(open(H+'/字幕_日英.srt').read()[:300])
