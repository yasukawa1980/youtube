#!/usr/bin/env python3
"""第4話の場面表 v04。v03の時刻・絵番号をそのまま使い、B群①12枚の採用（B03だけv02）と、実際の絵に合わせた説明・注意、B群②の構図を重ねる。
  python3 場面表_v04.py            検算だけ
  python3 場面表_v04.py --書き出し  timeline_v04_計画.json と 第4話_場面表_v04.md を作る（既にあれば止まる）"""
import json,os,sys
from collections import Counter
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
v3=__import__('場面表_v03');v2=v3.v2;shots=[dict(s) for s in v3.shots];by={s['id']:s for s in shots}
採用=dict(v3.採用)
for n in range(1,13): 採用['B%02d'%n]='video/04/絵/本番/B_昭和版/B%02d_%s.png'%(n,'v02' if n==3 else 'v01')
回=[x for x in v3.回 if x[0]!='B1']
for s in shots: s.pop('changed',None)
直し={
'S021':'早朝の仕込み。粉のついた右の指先で、額の前髪に触れる母。左手は生地の上',
'S027':'通りの先の角へ向かう、マスターの後ろ姿。食パンの包みを抱えている。戸口から見送る娘',
'S036':'戸に手をかけたまま待つ母。待つ表情と手を一緒に見せる',
'S039':'A12と同じ左手が、黄色い上着を枕元に置いて離れる。ここで初めて枕元に上着が来る',
'S040':'枕元の上着。B13の下側へ寄って母の手を画面から外し、色と明るさを夜から朝へ変える（同じ絵）',
'S048':'母のよそゆきの黒い靴を一足、両手に揃えて持つ娘',
'S049':'夕方の商店街。つないだ手（母の右手と娘の左手）の向こうに母の横顔。母は前掛けを外した姿',
'S051':'歩幅を合わせて駆け出す二人。画面の右へ',
'S052':'娘の目の高さから。木の改札と駅の桜。早く咲いた木に花。改札の向こうに父の姿',
'S053':'改札の向こうの父。紺の上着、右手に鞄。まだ娘に気づいていない',
}
注意={
'S019':'寄りは黄色い袖二つと握り。袖口だけには絞れない。左右反転しない',
'S021':'脚本は「粉のついた肘で前髪を押し上げる」。絵は指先で触れる仕草で、本人が確認のうえ採用。使うのはB03のv02だけ',
'S022':'ほうきの手は左手が上（指定と逆）。そのまま使い、左右反転しない',
'S024':'寄りは画面の左下へ。右上に母の顔が半端に残らない範囲にする',
'S027':'手前と奥の両方にパンがあり、二軒に見えることがある。気になれば、娘の手とマスターの背中を残して左端を少し切り出す',
'S028':'かごの底が約134px字幕域。日英字幕との重なりを確認',
'S029':'押す手が主役。寄りでは母の目が外れるので、必ずS028の全体を先に見せる',
'S030':'娘は左の手のひらで体を支える（指定は左ひじ）。自然なのでそのまま。かご約75px、支える手約68pxが字幕域',
'S031':'寄りは画面の右上へ。支える手が画面の外になる',
'S032':'母の靴が約82px字幕域。二人の表情を優先する',
'S033':'母の目だけに寄りすぎない。口もとの笑いも残す',
'S034':'母の指が戸の室内側へ回り込んで見える。指を強調しない',
'S035':'左端の戸だけ外の景色が透けて見える。気になれば左端を少し切り出す',
'S036':'手だけへ寄らない。母の顔と手を両方残す控えめな寄りか、全体のまま',
'S040':'寄りは約1.5倍（通常は1.3倍まで）。手が残るときは無理に使わず、朝の絵を1枚足すか本人に相談',
'S044':'針と数字は後入れ',
'S053':'再会を先取りしない。父の笑顔と、しゃがむ姿はS054から',
}
for i,x in 直し.items(): by[i]['description']=x;by[i]['changed']=True
for i,x in 注意.items(): by[i]['note']=x
for s in shots:
    if s['img'] in 採用: s.update(file=採用[s['img']],status='採用済');s.pop('batch',None)
if __name__=='__main__':
    todo=sorted({s['img'] for s in shots if s['status']=='未制作'});al=sorted(k for *_,ks in 回 for k in ks)
    assert todo==al and len(todo)==68 and len(採用)==27 and len(shots)==141 and shots[-1]['stop']==14206
    assert all((a['first'],a['stop'],a['img'],a['crop'])==(b['first'],b['stop'],b['img'],b['crop']) for a,b in zip(shots,v3.shots))
    for p in 採用.values(): assert v2.png(p)==(1672,941),p
    used=[s for s in shots if s['status']=='採用済']
    assert {s['img'] for s in used}==set(採用) and all(s['file']==採用[s['img']] for s in used)
    assert by['S021']['file'].endswith('B03_v02.png') and by['S011']['file'].endswith('A08_昭和のパン屋_v02.png')
    print('141場面・14206コマ／未制作',len(todo),dict(Counter(k[0] for k in todo)),'／採用済',len(採用),'／採用済の絵だけで組める場面',len(used))
    if '--書き出し' in sys.argv:
        J=json.load(open(os.path.join(H,'timeline_v03_計画.json')))
        J.update(version='計画v04',status='確認用4枚、A群11枚、B群①12枚を採用。残り68枚と語り・台詞は未制作。声の実測後に曲以外の時刻を取り直す',batches=[dict(id=g,name=n,images=k) for g,n,k in 回],shots=shots)
        json.dump(J,open(os.path.join(H,'timeline_v04_計画.json'),'x'),ensure_ascii=False,indent=1)
        o=open(os.path.join(H,'第4話_場面表_v04.md'),'x');o.write(open(os.path.join(H,'場面表_前文_v04.md')).read());cur=None;v1=v2.v1
        for s in shots:
            if s['section']!=cur:
                cur=s['section'];o.write('\n### %s\n\n| 場面 | 本編 | %s | 絵 | 回 | 内容 | 注意 |\n|---|---|---|---|---|---|---|\n'%(cur,'曲の時刻・歌' if '番' in cur else '区間内'))
            loc='%d:%04.1f'%(s['local']//60,s['local']%60)
            if '番' in cur: loc+=''.join(' '+x['text'] for x in v1.ly if x['era']==s['era'] and s['start']-.6<=x['start']<s['end']-.6)
            im=s['img']+(' 寄り' if s['crop']=='寄り' else '');b='採用済' if s['status']=='採用済' else s.get('batch','－')
            o.write('| %s%s | %s | %s | %s | %s | %s | %s |\n'%(s['id'],'＊' if s.get('changed') else '',v1.tc(s['first']),loc,im,b,s['description'],s.get('note','')))
