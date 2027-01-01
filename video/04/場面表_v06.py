#!/usr/bin/env python3
"""第4話の場面表 v06。v05の時刻・絵番号をそのまま使い、B群③前半7枚（B23〜B29）の採用と編集の注意を重ねる。
  python3 場面表_v06.py            検算だけ
  python3 場面表_v06.py --書き出し  timeline_v06_計画.json と 第4話_場面表_v06.md を作る（既にあれば止まる）"""
import json,os,sys
from collections import Counter
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
v5=__import__('場面表_v05');v2=v5.v2;shots=[dict(s) for s in v5.shots];by={s['id']:s for s in shots}
採用=dict(v5.採用)
for n in range(23,30): 採用['B%02d'%n]='video/04/絵/本番/B_昭和版/B%02d_v01.png'%n
回=[x for x in v5.回 if x[0]!='B3前']
for s in shots: s.pop('changed',None)
直し={
'S060':'B25と同じカメラで、鞄の底が初めて地面に着く。右手はまだ持ち手を握り、娘は左腕だけ。167.5秒の「ごとん」に合わせる',
'S072':'つないだ手（母の右手と娘の右手）。動きを止め、最後の音が消えるまで待つ',
}
注意={
'S055':'両手の先が約95〜101px字幕域。字幕は左へ',
'S057':'絵の横幅は1671px。書き出しでそろえる',
'S058':'寄りは約1.5倍。開始(203,0)・1115×627px',
'S059':'試写で、167.5秒まで延ばしてB26へ切る案を比べる',
'S060':'字幕は右へ（鞄の底が約34px字幕域）。B25から溶かさずに切り替える。絵は165.8秒からで、音より約1.7秒早いので、試写で167.5秒に切る案を比べる。曲は動かさない',
'S061':'字幕は右へ（支える左手が字幕域）。父の髪の白い点（約22px）を編集で消す。時計は後入れ',
'S062':'字幕を出すなら右へ（靴と鞄が字幕域）。時計は後入れ',
'S063':'開始(90,101)・1493×840px（約1.12倍）なら花びらが字幕域の上に出て、父の顔も残る。字幕は左へ',
}
for i,x in 直し.items(): by[i]['description']=x;by[i]['changed']=True
for i,x in 注意.items(): by[i]['note']=x
for s in shots:
    if s['img'] in 採用: s.update(file=採用[s['img']],status='採用済');s.pop('batch',None)
if __name__=='__main__':
    todo=sorted({s['img'] for s in shots if s['status']=='未制作'});al=sorted(k for *_,ks in 回 for k in ks)
    assert todo==al and len(todo)==52 and len(採用)==43 and len(shots)==141 and shots[-1]['stop']==14206
    assert all((a['first'],a['stop'],a['img'],a['crop'])==(b['first'],b['stop'],b['img'],b['crop']) for a,b in zip(shots,v5.shots))
    for k,p in 採用.items(): assert v2.png(p)==((1671,941) if k in('B24','B25','B26') else (1672,941)),p
    used=[s for s in shots if s['status']=='採用済']
    assert {s['img'] for s in used}==set(採用) and all(s['file']==採用[s['img']] for s in used)
    assert by['S051']['file'].endswith('B20_v02.png') and by['S021']['file'].endswith('B03_v02.png') and by['S011']['file'].endswith('A08_昭和のパン屋_v02.png')
    print('141場面・14206コマ／未制作',len(todo),dict(Counter(k[0] for k in todo)),'／採用済',len(採用),'／採用済の絵だけで組める場面',len(used),'／説明',len(直し),'注意',len(注意))
    if '--書き出し' in sys.argv:
        J=json.load(open(os.path.join(H,'timeline_v05_計画.json')))
        J.update(version='計画v06',status='確認用4枚、A群11枚、B群①12枚、B群②9枚、B群③前半7枚を採用。残り52枚と語り・台詞は未制作。声の実測後に曲以外の時刻を取り直す',batches=[dict(id=g,name=n,images=k) for g,n,k in 回],shots=shots)
        json.dump(J,open(os.path.join(H,'timeline_v06_計画.json'),'x'),ensure_ascii=False,indent=1)
        o=open(os.path.join(H,'第4話_場面表_v06.md'),'x');o.write(open(os.path.join(H,'場面表_前文_v06.md')).read());cur=None;v1=v2.v1
        for s in shots:
            if s['section']!=cur:
                cur=s['section'];o.write('\n### %s\n\n| 場面 | 本編 | %s | 絵 | 回 | 内容 | 注意 |\n|---|---|---|---|---|---|---|\n'%(cur,'曲の時刻・歌' if '番' in cur else '区間内'))
            loc='%d:%04.1f'%(s['local']//60,s['local']%60)
            if '番' in cur: loc+=''.join(' '+x['text'] for x in v1.ly if x['era']==s['era'] and s['start']-.6<=x['start']<s['end']-.6)
            im=s['img']+(' 寄り' if s['crop']=='寄り' else '');b='採用済' if s['status']=='採用済' else s.get('batch','－')
            o.write('| %s%s | %s | %s | %s | %s | %s | %s |\n'%(s['id'],'＊' if s.get('changed') else '',v1.tc(s['first']),loc,im,b,s['description'],s.get('note','')))
