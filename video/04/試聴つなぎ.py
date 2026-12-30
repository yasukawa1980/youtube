#!/usr/bin/env python3
"""候補ごとに「一番のサビ」「ブリッジ〜結び」を抜き、番号順につなぐ（試聴用。本編には使わない）"""
import subprocess,glob,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
seg={1:((60.8,79.6),(161.4,193.5),-15.5),2:((80.4,102.2),(199.2,233.6),-15.5),3:((62.8,93),(187.2,233.8),-15.9),4:((71.6,96),(194,233.8),-15.7),
     5:((46.6,66.2),(135.8,169),-15.2),6:((57.9,78.8),(157.9,191.5),-15),7:((53.4,73),(147,180.5),-15.5),8:((46.8,66.3),(133.4,167),-15.2)}
for name,ns in (('昭和_01-04',(1,2,3,4)),('令和_05-08',(5,6,7,8))):
    inp=[];fc=[];lab='';k=0;t=0
    for n in ns:
        for a,b in seg[n][:2]:
            inp+=['-ss',str(a),'-to',str(b),'-i',glob.glob(f'audio/候補/{n}_*.wav')[0]]
            d=b-a;gap=2 if (a,b)==seg[n][1] else .7
            fc.append(f'[{k}]volume={-16-seg[n][2]}dB,afade=t=in:d=0.1,afade=t=out:st={d-.5}:d=0.5,apad=pad_dur={gap}[s{k}]')
            if (a,b)==seg[n][0]: print(f'{n}番 {int(t//60)}:{int(t%60):02d}〜')
            t+=d+gap;lab+=f'[s{k}]';k+=1
    out=f'audio/試聴_{name}_サビと結び.m4a'
    subprocess.run(['ffmpeg','-v','error','-n',*inp,'-filter_complex',';'.join(fc)+f';{lab}concat=n={k}:v=0:a=1','-c:a','aac','-b:a','192k',out],check=True)
    print(out,round(t,1))
