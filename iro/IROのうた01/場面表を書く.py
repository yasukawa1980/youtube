"""組み立て.py の場面リストから、書き出し版の場面表CSV（24fps・0始まり・終了を含めない）を作る。"""
import csv,os,sys
sys.argv=sys.argv[:1]
from 組み立て import 場面,E_,F,T,B
import math
c=lambda t:math.ceil(round(t*F,4)-1e-4)
保=lambda p:('線は全場面で共通の1本。形・位置を変えない' if '_合成' in p else '')+('・K2とK3bの線の重なりを保つ' if 'K2' in p or 'K3b' in p else '')
with open(os.path.dirname(os.path.abspath(__file__))+'/場面表_v03.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['ID','開始フレーム','終了フレーム','開始秒','終了秒','元絵','窓の始め(x,y,幅)','窓の終わり','頭の溶かし秒','保護事項'])
    for i,((a,p,x,y,d),e) in enumerate(zip(場面,E_),1):w.writerow([f'S{i:02d}',c(a),c(e) if i<len(場面) else round(T*F),a,e,os.path.relpath(p,B)+'.png',' '.join(map(str,x)),' '.join(map(str,y)),d,保(p)])
print(i,'行',c(E_[-2]),round(T*F))
