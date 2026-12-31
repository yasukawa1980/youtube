#!/usr/bin/env python3
"""第4話の場面表 v02。v01の時刻・絵番号をそのまま使い、採用4枚・担当の回・注意と、下の「直し」だけを重ねる。
  python3 場面表_v02.py            検算だけ
  python3 場面表_v02.py --書き出し  timeline_v02_計画.json と 第4話_場面表_v02.md を作る（既にあれば止まる）"""
import json,os,re,struct,sys
from collections import Counter
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
v1=__import__('場面表_v01');shots=[dict(s) for s in v1.shots];by={s['id']:s for s in shots}
K='video/04/絵/確認用/'
採用={'A08':K+'A08_昭和のパン屋_v02.png','C08':K+'C08_令和のパン屋_v01.png','B22':K+'B22_昭和の駅_v01.png','C22':K+'C22_令和の駅_v01.png'}
群={'A':'A_昭和の序','B':'B_昭和版','T':'T_つなぎ','C':'C_令和版','D':'D_夜と翌朝','E':'E_エンドカード'}
def r(g,*ns): return ['%s%02d'%(g,n) for n in ns]
回=[('A1','昭和のパン屋',r('A',1,2,3,5,7,9,10)),('A2','題字・電話の夜',r('A',4,6,11,12)),
 ('B1','練習の日々',r('B',*range(1,13))),('B2','間奏から夕方の道',r('B',*range(13,22))),('B3','昭和の駅',r('B',*range(23,37))),
 ('T1','時代のつなぎ',['T01']),('C1','令和の練習',r('C',*range(1,8),9,10,11)),('C2','電話から夕方の道',r('C',*range(12,20))),('C3','令和の駅と帰り道',r('C',20,21,*range(23,33))),
 ('D1','帰ってきた夜',r('D',*range(1,7))),('D2','翌朝',r('D',*range(7,14))),('E1','春のエンドカード背景',['E01'])]
# 直し: 場面 -> 変える所。時刻と絵の枚数は変えない
直し={
'S002':dict(description='外からガラス戸を開け、片足だけ店に入れた母。右手に買い物かご。戸の横の柱に鈴（A08と同じ位置）'),
'S005':dict(description='題字「おかえりの練習」。第3話の駅名標カードと同じ組み方。昭和の春の駅、咲きはじめの枝。人物なし。駅名標は板ごと後入れなので、絵には描かない'),
'S006':dict(description='ほぼ空の棚と店の奥。棚の残りはA08と同じ食パン二つと丸パン。上がりかまちで足をぶらぶらさせる娘。場所表示「昭和48年　春」。語り「この子のお父さんは、遠い町へ、橋を架けに行っています」'),
'S007':dict(description='茶の間。伏せたままの父の湯のみ、奥に黒電話。語り「帰る日が二度延びたころ、パン屋の店じまいに、仕事がひとつ増えました」'),
'S013':dict(description='母娘の表情と母の手元。「ねえ。もういっぺん、いい？」。かごを下ろす動きは見せず、置く音で伝える',note='寄りは顔と手元を優先'),
'S015':dict(img='A06',description='夜。伏せた湯のみの奥で、黒電話が鳴る。A06を夜の明るさに落として電話へ寄る'),
'S017':dict(description='眠る娘の布団のそばに膝をつき、起こしかけた手を引っ込める母。黄色い上着は母の膝。枕元にはまだない'),
'S029':dict(description='母を戸の外へ押し出す、娘のもう一方の手'),
'S033':dict(description='目を丸くした母。口もとに笑いが出かけている'),
'S040':dict(description='枕元の上着。色と明るさを夜から朝へ変える（同じ絵）'),
'S084':dict(description='母を戸の外へ送り出す、娘のもう一方の手'),
'S095':dict(description='枕元の上着と窓。色と明るさを夜から朝へ変える（同じ絵）'),
}
注意={
'S011':'母の靴が字幕域に入る。日英字幕との重なりを試写で確認',
'S054':'娘は父の前で一度立ち止まった姿。S055の背すじを伸ばす芝居へ続ける。娘の靴は字幕域',
'S055':'B22の立ち止まりから続ける',
'S085':'拡大しない。紙袋の底が約40px字幕域に入り、母の頭上も狭い',
'S086':'拡大は控えめに。母の頭を切らない',
'S111':'鞄は接地前。底と地面の隙間を字幕で隠さない。娘の左脇のボタン、父の靴、娘の軸足と字幕の重なりを確認',
'S113':'S111の浮いた鞄と区別できるよう、底が地面に着いた絵にする',
'S138':'1枚の絵では、声を合わせる瞬間と吹き出す瞬間を両立できない。追加1枚（D14）の候補。決めるのはD群の前でよい',
}
for i,x in 直し.items(): by[i].update({k:v for k,v in x.items() if k!='note'}); by[i]['changed']=True
by['S015']['kind']='同じ絵';by['S016']['kind']='新規'
for i,x in 注意.items(): by[i]['note']=x
by['S013']['note']=直し['S013']['note']
担当={k:g for g,_,ks in 回 for k in ks}
for s in shots:
    k=s['img']
    if k in 採用: s.update(file=採用[k],status='採用済');s['description']=re.sub('【確認用.】','',s['description'])
    elif re.match('[ABTCDE]\\d\\d$',k): s.update(file='video/04/絵/本番/%s/%s_v01.png'%(群[k[0]],k),status='未制作',batch=担当[k])
    elif s['source']: s.update(file=s['source'],status='再利用')
    else: s.update(file=None,status='黒')
def png(p):
    b=open(os.path.join(H,'../..',p),'rb').read(24);assert b[:4]==b'\x89PNG';return struct.unpack('>II',b[16:24])
if __name__=='__main__':
    todo=sorted({s['img'] for s in shots if s['status']=='未制作'});al=sorted(担当)
    assert todo==al and len(al)==sum(len(k) for *_,k in 回)==91,(len(todo),len(al))
    assert len(todo)+len(採用)==95 and len(shots)==141 and shots[-1]['stop']==14206
    assert all(a['stop']==b['first'] for a,b in zip(shots,shots[1:]))
    assert all((a['first'],a['stop'])==(b['first'],b['stop']) for a,b in zip(shots,v1.shots))
    for p in 採用.values(): assert png(p)==(1672,941),p
    for s in shots:
        if s['status']=='再利用': assert os.path.exists(os.path.join(H,'../..',s['file'])),s
    c=Counter(k[0] for k in todo);print('141場面・14206コマ／未制作',len(todo),dict(c),'／採用済',len(採用),'／再利用',len({s['img'] for s in shots if s['status']=='再利用'}))
    for g,n,ks in 回: print(g,n,len(ks))
    if '--書き出し' in sys.argv:
        J=json.load(open(os.path.join(H,'timeline_v01_計画.json')))
        J.update(version='計画v02',status='確認用4枚を採用。残り91枚と語り・台詞は未制作。声の実測後に曲以外の時刻を取り直す',batches=[dict(id=g,name=n,images=k) for g,n,k in 回],shots=shots)
        json.dump(J,open(os.path.join(H,'timeline_v02_計画.json'),'x'),ensure_ascii=False,indent=1)
        o=open(os.path.join(H,'第4話_場面表_v02.md'),'x');o.write(open(os.path.join(H,'場面表_前文_v02.md')).read());cur=None
        for s in shots:
            if s['section']!=cur:
                cur=s['section'];o.write('\n### %s\n\n| 場面 | 本編 | %s | 絵 | 回 | 内容 | 注意 |\n|---|---|---|---|---|---|---|\n'%(cur,'曲の時刻・歌' if '番' in cur else '区間内'))
            loc='%d:%04.1f'%(s['local']//60,s['local']%60)
            if '番' in cur: loc+=''.join(' '+x['text'] for x in v1.ly if x['era']==s['era'] and s['start']-.6<=x['start']<s['end']-.6)
            im=s['img']+(' 寄り' if s['crop']=='寄り' else '');b='採用済' if s['status']=='採用済' else s.get('batch','－')
            o.write('| %s%s | %s | %s | %s | %s | %s | %s |\n'%(s['id'],'＊' if s.get('changed') else '',v1.tc(s['first']),loc,im,b,s['description'],s.get('note','')))
