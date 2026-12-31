#!/usr/bin/env python3
"""第4話の場面表 v05。v04の時刻・絵番号をそのまま使い、B群②9枚の採用（B20だけv02）と、B群③14枚の構図・手の左右を重ねる。
  python3 場面表_v05.py            検算だけ
  python3 場面表_v05.py --書き出し  timeline_v05_計画.json と 第4話_場面表_v05.md を作る（既にあれば止まる）"""
import json,os,sys
from collections import Counter
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
v4=__import__('場面表_v04');v2=v4.v2;shots=[dict(s) for s in v4.shots];by={s['id']:s for s in shots}
採用=dict(v4.採用)
for n in range(13,22): 採用['B%02d'%n]='video/04/絵/本番/B_昭和版/B%02d_%s.png'%(n,'v02' if n==20 else 'v01')
前=['B%02d'%n for n in range(23,30)];後=['B%02d'%n for n in range(30,37)];回=[]
for g,name,k in v4.回:
    if g=='B2': continue
    回+=[('B3前','昭和の駅・抱き上げるまで',前),('B3後','母と手がつながるまで',後)] if g=='B3' else [(g,name,k)]
for s in shots:
    s.pop('changed',None)
    if s['img'] in 前: s['batch']='B3前'
    if s['img'] in 後: s['batch']='B3後'
直し={
'S051':'歩幅を合わせて駆け出す二人の後ろ姿を、斜め後ろから見送る。画面の右へ。つなぐのは母の右手と娘の左手',
'S055':'練習どおり背すじを伸ばし、息を吸う娘。両手は体の横。長くはもたない',
'S057':'B23と同じカメラ。声が出ないまま、両手が父へひらく娘',
'S058':'父の上着の肩の縫い目と、そばの布をつかむ娘の指と頬',
'S059':'しゃがんだ父。右手に鞄（まだ浮いている）、左腕に娘',
'S060':'B25と同じ姿勢のまま、鞄の底が初めて地面に着く。娘はまだ左腕だけ。167.5秒の「ごとん」に合わせる',
'S061':'鞄から手を離し、両腕で娘を抱いて立ち上がった父。駅の時計が近い',
'S062':'父が娘を抱いたまま、母（カメラ）の方へ向きを変える途中。鞄は地面に残る',
'S063':'母の方を向いた父。抱かれた娘の背中と、靴底の桜の花びら一枚',
'S064':'さらに回った父の左肩が母を向く。その肩から顔を出し、母を探す娘',
'S068':'人の間に戻った母。娘と目が合う',
'S069':'父の背中の側から。左肩越しに、娘の右手が画面の左の母へ伸びる',
'S070':'画面の左から、母が一歩近づく。よそゆきの靴と、上がりかけた右手',
'S071':'母の右手（左から）と娘の右手（右から）の指先が触れる',
}
注意={
'S040':'寄りは約1.5倍を採用。開始(470,314)・1115×627pxなら娘の口元が切れず、母の手も入らない。朝専用の絵は足さない',
'S043':'棚に添えるのは右手。靴と踏み台が字幕域にかかる',
'S044':'針と数字は後入れ。切り出しは左上から1190×670px（約1.4倍）で、娘の鼻先と手が外れる',
'S046':'短いひもの端が約72px字幕域。試写で確認',
'S047':'短いひもの端と字幕の重なりを試写で確認',
'S048':'裾にボタンが二つ見える。裾だけを拡大しない。靴が約75px字幕域',
'S049':'母の指が約135px、娘の手首が約114px字幕域。字幕は右上の空などへ',
'S050':'寄っても下側の指は字幕域。歌詞の表示は前の場面で消えるようにするか、位置を変える',
'S051':'使うのはB20のv02だけ',
'S052':'駅の時計に淡い点が見える。後入れの時刻はB22、B27とそろえる',
'S053':'再会を先取りしない。寄りでは鞄の下側が画面の下25％に入るので、字幕との重なりを確認',
'S057':'泣き顔にしない。B23との差は、手、背すじ、口で見せる',
'S058':'1.3倍で縫い目が読めなければ1.5倍までを試写で見る',
'S059':'試写で、167.5秒まで延ばしてB26へ切る案を比べる',
'S060':'絵の始まりは165.8秒で、音より約1.7秒早い。S059の終わりを167.5秒へ延ばす案を試写で比べる。曲は動かさない',
'S061':'時計の針と数字は後入れ',
'S063':'全身の引きでは花びらが約5pxで見えない。ひざ上の構図にし、必要なら場面の中でゆっくり寄る',
'S064':'S063からの残りの回転は、絵の変わり目で見せる',
'S065':'泣き顔にしない。口は動く手前で止める',
'S072':'つないだ手の中心は横50％・高さ約42％。T01はこの絵を測ってから依頼する',
'S074':'令和の娘は左手。手の中心、大きさ、傾きをB36に合わせる。別の家族なので手の左右は同じでなくてよい',
}
for i,x in 直し.items(): by[i]['description']=x;by[i]['changed']=True
for i,x in 注意.items(): by[i]['note']=x
for s in shots:
    if s['img'] in 採用: s.update(file=採用[s['img']],status='採用済');s.pop('batch',None)
if __name__=='__main__':
    todo=sorted({s['img'] for s in shots if s['status']=='未制作'});al=sorted(k for *_,ks in 回 for k in ks)
    assert todo==al and len(todo)==59 and len(採用)==36 and len(shots)==141 and shots[-1]['stop']==14206
    assert all((a['first'],a['stop'],a['img'],a['crop'])==(b['first'],b['stop'],b['img'],b['crop']) for a,b in zip(shots,v4.shots))
    for p in 採用.values(): assert v2.png(p)==(1672,941),p
    used=[s for s in shots if s['status']=='採用済']
    assert {s['img'] for s in used}==set(採用) and all(s['file']==採用[s['img']] for s in used)
    assert by['S051']['file'].endswith('B20_v02.png') and by['S021']['file'].endswith('B03_v02.png') and by['S011']['file'].endswith('A08_昭和のパン屋_v02.png')
    print('141場面・14206コマ／未制作',len(todo),dict(Counter(k[0] for k in todo)),'／採用済',len(採用),'／採用済の絵だけで組める場面',len(used),'／説明',len(直し),'注意',len(注意))
    if '--書き出し' in sys.argv:
        J=json.load(open(os.path.join(H,'timeline_v04_計画.json')))
        J.update(version='計画v05',status='確認用4枚、A群11枚、B群①12枚、B群②9枚を採用。残り59枚と語り・台詞は未制作。声の実測後に曲以外の時刻を取り直す',batches=[dict(id=g,name=n,images=k) for g,n,k in 回],shots=shots)
        json.dump(J,open(os.path.join(H,'timeline_v05_計画.json'),'x'),ensure_ascii=False,indent=1)
        o=open(os.path.join(H,'第4話_場面表_v05.md'),'x');o.write(open(os.path.join(H,'場面表_前文_v05.md')).read());cur=None;v1=v2.v1
        for s in shots:
            if s['section']!=cur:
                cur=s['section'];o.write('\n### %s\n\n| 場面 | 本編 | %s | 絵 | 回 | 内容 | 注意 |\n|---|---|---|---|---|---|---|\n'%(cur,'曲の時刻・歌' if '番' in cur else '区間内'))
            loc='%d:%04.1f'%(s['local']//60,s['local']%60)
            if '番' in cur: loc+=''.join(' '+x['text'] for x in v1.ly if x['era']==s['era'] and s['start']-.6<=x['start']<s['end']-.6)
            im=s['img']+(' 寄り' if s['crop']=='寄り' else '');b='採用済' if s['status']=='採用済' else s.get('batch','－')
            o.write('| %s%s | %s | %s | %s | %s | %s | %s |\n'%(s['id'],'＊' if s.get('changed') else '',v1.tc(s['first']),loc,im,b,s['description'],s.get('note','')))
