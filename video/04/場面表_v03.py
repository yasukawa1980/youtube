#!/usr/bin/env python3
"""第4話の場面表 v03。v02の時刻・絵番号をそのまま使い、A群11枚の採用と、A12からB13への左手のつながり、編集の注意だけを重ねる。
  python3 場面表_v03.py            検算だけ
  python3 場面表_v03.py --書き出し  timeline_v03_計画.json と 第4話_場面表_v03.md を作る（既にあれば止まる）"""
import json,os,sys
from collections import Counter
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
v2=__import__('場面表_v02');shots=[dict(s) for s in v2.shots];by={s['id']:s for s in shots}
採用=dict(v2.採用)
for n in (1,2,3,4,5,6,7,9,10,11,12): 採用['A%02d'%n]='video/04/絵/本番/A_昭和の序/A%02d_v01.png'%n
回=[x for x in v2.回 if x[0] not in('A1','A2')]
for s in shots: s.pop('changed',None)
直し={
'S017':'眠る娘の布団のそばに膝をつき、娘の肩へ伸ばした左手を、触れる前に止める母。右手は膝の黄色い上着。枕元に上着はまだない',
'S018':'母の膝の黄色い上着。B01の娘の黄色い袖口へ溶かす',
'S038':'電話の夜の続き。左手を止めたまま、眠る娘を見る母',
'S039':'A12と同じ左手が、黄色い上着を枕元に置く。ここで初めて枕元に上着が来る',
'S040':'枕元の上着。B13の寄りで、色と明るさを夜から朝へ変える（同じ絵）',
}
注意={
'S001':'画面左の手首の曲がりがやや強い。拡大しない',
'S002':'手前の靴が約40px字幕域。この場面に台詞はない',
'S003':'指先が約130px字幕域。日英字幕と重なるので試写で最初に確認',
'S005':'駅名標の予定位置の下端に遠景の桜が少しかかる。題字と駅灯の明るさも確認',
'S008':'寄りは画面の上側を切り出す。靴が画面の外になる',
'S009':'寄りは画面の上側を切り出す。指先が画面の外になる',
'S010':'靴下の先が約28px字幕域。足が浮いているか分かりにくい。足元だけを拡大しない',
'S012':'指先が約78〜85px字幕域。ボタンの並びに違和感があるので、胸元だけを拡大しない',
'S014':'靴を切らない。原画の画角のまま',
'S016':'黄色い上着の下端が約36px字幕域。父の声の字幕との重なりを確認',
'S017':'娘の手首付近が約10px字幕域。この場面に台詞はない。左右反転しない',
'S018':'寄りは画面の下側を切り出す。上着が字幕域より上に収まる',
'S038':'S017と同じ絵。上着は右手の下、母の膝にある',
'S039':'左手でつなぐ。B13の依頼書では必ずA12を参照する',
}
for i,x in 直し.items(): by[i]['description']=x;by[i]['changed']=True
for i,x in 注意.items(): by[i]['note']=x
for s in shots:
    if s['img'] in 採用: s.update(file=採用[s['img']],status='採用済');s.pop('batch',None)
if __name__=='__main__':
    todo=sorted({s['img'] for s in shots if s['status']=='未制作'});al=sorted(k for *_,ks in 回 for k in ks)
    assert todo==al and len(todo)==80 and len(採用)==15 and len(shots)==141 and shots[-1]['stop']==14206
    assert all((a['first'],a['stop'],a['img'],a['crop'])==(b['first'],b['stop'],b['img'],b['crop']) for a,b in zip(shots,v2.shots))
    for p in 採用.values(): assert v2.png(p)==(1672,941),p
    used=[s for s in shots if s['status']=='採用済']
    assert {s['img'] for s in used}==set(採用) and all(s['file']==採用[s['img']] for s in used)
    print('141場面・14206コマ／未制作',len(todo),dict(Counter(k[0] for k in todo)),'／採用済',len(採用),'／採用済の絵だけで組める場面',len(used))
    if '--書き出し' in sys.argv:
        J=json.load(open(os.path.join(H,'timeline_v02_計画.json')))
        J.update(version='計画v03',status='確認用4枚とA群11枚を採用。残り80枚と語り・台詞は未制作。声の実測後に曲以外の時刻を取り直す',batches=[dict(id=g,name=n,images=k) for g,n,k in 回],shots=shots)
        json.dump(J,open(os.path.join(H,'timeline_v03_計画.json'),'x'),ensure_ascii=False,indent=1)
        o=open(os.path.join(H,'第4話_場面表_v03.md'),'x');o.write(open(os.path.join(H,'場面表_前文_v03.md')).read());cur=None;v1=v2.v1
        for s in shots:
            if s['section']!=cur:
                cur=s['section'];o.write('\n### %s\n\n| 場面 | 本編 | %s | 絵 | 回 | 内容 | 注意 |\n|---|---|---|---|---|---|---|\n'%(cur,'曲の時刻・歌' if '番' in cur else '区間内'))
            loc='%d:%04.1f'%(s['local']//60,s['local']%60)
            if '番' in cur: loc+=''.join(' '+x['text'] for x in v1.ly if x['era']==s['era'] and s['start']-.6<=x['start']<s['end']-.6)
            im=s['img']+(' 寄り' if s['crop']=='寄り' else '');b='採用済' if s['status']=='採用済' else s.get('batch','－')
            o.write('| %s%s | %s | %s | %s | %s | %s | %s |\n'%(s['id'],'＊' if s.get('changed') else '',v1.tc(s['first']),loc,im,b,s['description'],s.get('note','')))
