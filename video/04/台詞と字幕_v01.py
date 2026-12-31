#!/usr/bin/env python3
"""第4話の語り・台詞・日英字幕の原稿。通信も音声の生成もしない。
  python3 台詞と字幕_v01.py            脚本との照合、字数、消費と長さの見積もり
  python3 台詞と字幕_v01.py --書き出し  台詞と字幕_v01.json と 第4話_日英字幕案_v01.md を作る"""
import json,os,re,sys
sys.dont_write_bytecode=True
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
# 場面, 役, 日本語字幕, 読ませる文, 英語字幕, 芝居, 後ろの間(秒)
T=[
('S003','昭和の娘','ちがう。お父さん、そんなふうに帰ってこないよ','ちがう。おとうさん、そんなふうにかえってこないよ。','No. That’s not how Daddy comes home.','怒らず、まじめに教える',1.2),
('S006','語り','この子のお父さんは、遠い町へ、\n橋を架けに行っています。','この子のお父さんは、遠い町へ、橋をかけに行っています。','This girl’s father is far away,\nbuilding a bridge in another town.','近くの人に話すように',.6),
('S007','語り','帰る日が二度延びたころ、\nパン屋の店じまいに、仕事がひとつ増えました。','帰る日がにど延びたころ、パン屋の店じまいに、仕事がひとつ増えました。','After his return was put off twice,\nclosing time at the bakery gained one more chore.','「仕事がひとつ」を少し楽しそうに',.8),
('S008','昭和の母','ただいまっ','ただいまっ！','I’m home!','わざと太い声。照れを隠す',.6),
('S009','昭和の娘','ほら、また忘れた','ほら、またわすれた。','See? You forgot again.','あきれ半分',.3),
('S009','昭和の母','なにを？','なにを？','Forgot what?','素の声に戻る',.4),
('S010','昭和の娘','お父さんはね、ここでいっぺん、\nふう、って言うの','おとうさんはね、ここでいっぺん、ふう、っていうの。','Right here, Daddy always goes...\n“Phew.”','「ふう」は大げさに、長く',1.0),
('S011','昭和の母','ふう。……ただいま','ふう。……ただいま。','Phew... I’m home.','今度はうまくやろうとする。笑いを半分こらえる',.8),
('S012','昭和の娘','おとうさん、おかえりなさい','おとうさん、おかえりなさい。','Welcome home, Daddy.','背すじを伸ばし、一語ずつはっきり',1.2),
('S013','昭和の母','ねえ。もういっぺん、いい？','ねえ。もういっぺん、いい？','Hey... can we do it once more?','母のほうがもう一度やりたい',1.0),
('S016','昭和の父','ふう。……あした、帰れるよ','ふう。……あした、かえれるよ。','Phew... I can come home tomorrow.','電話越し。疲れと安堵。最初の本物の「ふう」',1.5),
('S074','語り','今度は、お母さんの目に映った春です。','今度は、お母さんの目に映った春です。','This time, spring as Mother saw it.','ひと呼吸おいて始める',.5),
('S074','語り','令和の、みずいろ商店街へ。','れいわの、みずいろ商店街へ。','To Mizuiro Shopping Street, in the Reiwa era.','次の前奏へ手渡す',.8),
('S125','令和の父','毎晩、練習してたんだって？','まいばん、練習してたんだって？','I hear you practiced every night?','眠る娘に気をつけた小さな声',.6),
('S126','令和の母','うん。その袋が、あなたの鞄。\n持たされてね、何度も外へ出たの','うん。そのふくろが、あなたのかばん。持たされてね、なんどもそとへ出たの。','Mm-hm. That bag was your briefcase.\nShe’d hand it to me and send me out, again and again.','思い出して少し笑う',.7),
('S127','令和の父','そんなに、何度も？','そんなに、なんども？','That many times?','驚きが先',.8),
('S128','令和の母','あなたが、帰ってくるって\n信じたかったのよ','あなたが、帰ってくるって、信じたかったのよ。','Just had to believe you were coming home.','娘のことを話しているように聞こえてよい',1.0),
('S129','令和の父','……この子が？','……このこが？','...She did?','静かに確かめる',1.2),
('S130','令和の母','ううん。わたしが','ううん。わたしが。','No. I did.','泣かない。言えてほっとする。前に長めの間',2.0),
('S133','令和の娘','おとうさん。ちょっと、お外に出て','おとうさん。ちょっと、おそとに出て。','Daddy. Go outside for a minute.','寝起き。用件だけ',.4),
('S133','令和の父','いま？','いま？','Now?','あんパンを見せたい気持ちが残る',.8),
('S135','令和の娘','もういっぺん、帰ってきて','もういっぺん、帰ってきて。','Come home one more time.','命令ではなく、お願い',1.2),
('S136','令和の父','ふう。……ただいま','ふう。……ただいま。','Phew... I’m home.','まねではない、いつもの息',.6),
('S137','令和の娘','おとうさん、','おとうさん、','Daddy,','息を大きく吸ってから',.0),
('S137','令和の母','おかえりなさい','おかえりなさい。','welcome home.','娘よりわずかに先に出てしまう',.0),
('S137','令和の娘','おかえりなさい','おかえりなさい。','welcome home.','母に重なる',1.5),
]
# 歌詞の英語字幕（昭和・令和共通）
LE=['Bread all sold, and shelves gone bare','Little feet dangle in the air','When the last customer turns the corner','She sends me out through the door',
'I drop my shoulders, let out a breath','That habit of yours, she taught to me',
'Practicing “welcome home”','I am always the one playing Dad','“I’m home” is all I’m getting good at','I’ve even begun to sound like you',
'Standing before the shelves of bread','She checks the clock, up on her toes','I tied these strings so they’d never loosen','Little fingers pull them undone',
'All the way to the station, hand in hand','Then through my fingers slips the evening breeze of spring',
'Practicing “welcome home”','Last night was the very last time','She used to say it so perfectly','Before her voice, both arms open wide',
'A bag in one hand, our girl in the other','Then the bag came down with a thump','Our girl in both arms, our girl in both arms','On the sole of her shoe, one cherry petal',
'“I’m home” is all I got good at','And I still haven’t said it, too']
n=lambda s:len(re.sub('\\s','',s))
if __name__=='__main__':
    sc=open(H+'/../../scripts/04_おかえりの練習_v02.md').read().split('## 歌詞')[0].split('### 序')[1]
    N=lambda s:re.sub('[\\s。、]','',s)
    quotes=[N(x) for x in re.findall('「([^」]+)」',sc)]
    for t in T:
        k=N(t[2]);assert any(k in q for q in quotes) , t[2]
    from collections import Counter
    c=Counter();u=Counter()
    for t in T: c[t[1]]+=n(t[3]);u[t[1]]+=1
    tot=sum(c.values());print(len(T),'件',tot,'字',{k:(u[k],c[k]) for k in c},'／1字0.4なら約%.0fクレジット'%(tot*.4))
    tl=json.load(open(H+'/timeline_v02_計画.json')) if os.path.exists(H+'/timeline_v02_計画.json') else json.load(open(H+'/timeline_v01_計画.json'))
    d={s['id']:s['end']-s['start'] for s in tl['shots']};g={}
    for t in T: g[t[0]]=g.get(t[0],0)+n(t[3])*.2+(t[6] if t[0]!='S137' else .3)
    long=[(k,round(v,1),round(d[k],1)) for k,v in g.items() if v>d[k]]
    print('見積もり合計 %.0f秒'%sum(g.values()),'／今の場面より長くなりそう:',long)
    v1=__import__('場面表_v01');assert len(LE)==len(v1.L)==26
    if '--書き出し' in sys.argv:
        J=dict(version='v01',status='音声は未生成。時刻は場面番号だけで、実測後に決める',lines=[dict(no=i+1,shot=a,role=b,ja=j,spoken=s,en=e,direction=x,gap=p) for i,(a,b,j,s,e,x,p) in enumerate(T)],lyrics=[dict(ja=l[0],en=e) for l,e in zip(v1.L,LE)])
        json.dump(J,open(H+'/台詞と字幕_v01.json','x'),ensure_ascii=False,indent=1)
        o=open(H+'/第4話_日英字幕案_v01.md','x')
        o.write('''# 第4話『おかえりの練習』日英字幕案 v01

2026-12-31・Claude。日本語は[脚本 v02](../../scripts/04_おかえりの練習_v02.md)のまま。英語は今回作った案で、**本人の確認前**。時刻は声の実測後に入れる。正本のデータは [台詞と字幕_v01.json](台詞と字幕_v01.json)。

## 訳で決めたこと

- 題は脚本どおり *Practicing “Welcome Home”*。「ただいま」は “I’m home”、「おかえりなさい」は “Welcome home” に全編でそろえる。
- 父の「ふう」は、全部同じ “Phew” にする。娘のまね、母のまね、父本人が同じ息だと伝わるようにするため。
- 「わたしもまだ　言えてない」は「おかえり」とは書かず、it のまま残す。続く場面で意味がわかる。
- 焼き込みは第3話と同じ日英2段。日本語SRTと英語SRTも別に残す。歌詞の時刻は場面表 v02 の `lyrics` を使う。

## 語りと台詞

| 番号 | 場面 | 役 | 日本語 | 英語 |
|---|---|---|---|---|
''')
        for i,t in enumerate(T): o.write('| %d | %s | %s | %s | %s |\n'%(i+1,t[0],t[1],t[2].replace('\n',''),t[4].replace('\n',' ')))
        o.write('\n最後の「おかえりなさい」は二人の声が重なるので、字幕は1枚にまとめ、母の声の出だしで出す。\n\n## 歌詞（昭和・令和共通）\n\n| 行 | 日本語 | 英語 |\n|---|---|---|\n')
        for i,(l,e) in enumerate(zip(v1.L,LE)): o.write('| %d | %s | %s |\n'%(i+1,l[0],e))
