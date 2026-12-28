"""貼り付け用の文言を、リポジトリとMacの投稿用フォルダへ書く。歌詞は 歌詞.tsv から。投稿文.py 2"""
from 芯 import *
n=int(sys.argv[1]);m=設定(n)
P={
2:dict(題='寄り道の犯人は、きみ。｜犬と歩く雪の朝のうた',英='Who Keeps Stopping? | A Snowy Morning Song with My Dog',
日='''雪の積もった朝、角のパン屋が開くころに、犬と出かけました。
まっすぐ行って、まっすぐ帰る。そう決めていたのに、振り向くたびに座っている。
これでは、パンが売り切れてしまいます。

帰り道、雪に残ったふたつの足あとを見て、立ち止まりました。
あれ。曲がっているのは、どっちだろう。''',
英文='''A pure white morning, and a bakery about to open. Straight there, straight back: that was the deal.
But every time I looked back, my dog was sitting in the snow again.

On the way home, I saw our two trails of prints and stopped.
Wait. Which of us was it that kept wandering off?''',
タ='雪の歌, 冬の歌, 雪の朝, 犬の散歩, 足あと, パン屋, snow song, winter song, snowy morning, dog walk',コ='散歩の途中で、つい立ち止まってしまうのは、どんな場所ですか？\n\nWhat always makes you stop on a walk?',
A=('寄り道の犯人は、きみ？🐾 #shorts','まっすぐ行こうって、決めたのに。','We agreed to walk straight there.','ショートA_犯人'),B=('足あとが、犯人を知っていた。🐾 #shorts','まっすぐ歩いたつもりでした。','I really thought I was walking straight.','ショートB_足あと')),
3:dict(題='きみの写真に、わたしがいない。｜犬と暮らす夜のうた',英='I’m Not in Any of These Photos | A Bedtime Song with My Dog',
日='''眠る前に、壁に飾る写真を一枚だけ選ぶことにしました。
海のきみ、春のきみ。どれもいい顔です。

めくっていて、気がつきました。
こんなに一緒にいるのに、わたしがどこにも写っていない。
いつも、撮っているほうだから。

いちばん好きな一枚を、机の灯りに近づけてみます。''',
英文='''Before going to sleep, I decided to choose one photo for the wall.
My dog by the sea, my dog in the spring. They were all lovely.

Then I noticed something. We are together all the time, and yet I wasn’t in any of the photos.
I’m always the one holding the camera.

So I took my favorite, and held it a little closer to the lamp.''',
タ='夜の歌, 寝る前に聴く歌, 写真, 犬の写真, カメラ, 思い出, bedtime song, dog photos, pet photography, memories',コ='大切な子といっしょに写った写真、ありますか？\n\nDo you have a photo of the two of you together?',
A=('犬の写真に、わたしがいない。📷 #shorts','いつも、撮っているほうだから。','I’m always the one with the camera.','ショートA_いない'),B=('犬の瞳を、拡大してみたら。📷 #shorts','いちばん好きな一枚を、灯りに近づけてみました。','I held my favorite photo closer to the lamp.','ショートB_瞳')),
4:dict(題='冷めたコーヒーが、ふたつ。｜犬とカフェで待つ日のうた',英='Two Cups of Cold Coffee | A Café Song with My Dog',
日='''誘いを二度断ってしまった友だちへ、カフェの窓ぎわで文を書いています。
「ごめんね」から始めると、いつも長くなって、また消してしまう。
そのあいだに、コーヒーの湯気が細くなっていきます。

足もとの犬が立ち上がって、向かいの空いた椅子にあごをのせました。''',
英文='''I turned a friend down twice, and a whole season went by.
Now I’m at a window seat, trying to write to her. It starts with “I’m sorry,” grows too long, and I erase it again.
Meanwhile, the steam from my coffee is getting thin.

Then my dog gets up, and rests a chin on the empty chair.''',
タ='カフェの歌, 友だちの歌, 仲直り, コーヒー, 喫茶店, 友情, cafe song, friendship song, coffee, reunion',コ='ひとことだけ送りたい人、いますか？\n\nIs there someone you’d like to send just one line to?',
A=('コーヒーが冷める前に、送りたい。☕ #shorts','でも、送るところで指が止まる。','But my finger stops above the send button.','ショートA_送れない'),B=('犬は、言い訳をしない。☕ #shorts','会いたい人を、ただ待っている。','No excuses. Just waiting for someone dear.','ショートB_待つ'))}[n]
T=round(m.尺);尺日,尺英=f'{T//60}分{T%60}秒',f'{T//60} min {T%60} sec'
def 詞(q):
    o=[];前=None
    for k,v in m.歌.items():
        g=k.rsplit('-')[0]
        if 前 and g!=前:o.append('')
        o.append(v[q]);前=g
    return '\n'.join(o)
H='#IROのうた #オリジナル曲 #ゴールデンレトリバー'
日=f'''{P['日']}

「IROのうた」は、いつものBGMの部屋から生まれた、短い歌の物語です。
となりには、いつものゴールデンレトリバー。
{尺日}、最後の一行までどうぞ。

── 歌詞 ──
{詞(2)}

{H}'''
英文=f'''{P['英文']}

"IRO no Uta" (Songs of IRO) tells short stories in song, set in the world of our BGM videos.
An original song in Japanese, with English subtitles. {尺英}.

── Lyrics ──
{詞(3)}'''
def 短(p):return f'【タイトル】\n{p[0]}\n\n【説明】\n{p[1]}\n{p[2]}\n\n歌の全編（{尺日}）は、関連動画からどうぞ。\n\n#IROのうた #ゴールデンレトリバー #shorts\n\n【関連動画】本編を公開したあとに設定'
書={'00_使い方.txt':open(R+'IROのうた01_貼り付け用/00_使い方.txt').read().strip(),'00_説明文_これを貼る.txt':日+'\n\n── English ──\n\n'+英文,'01_タイトル_日本語.txt':P['題'],'02_タイトル_英語.txt':P['英'],'05_説明文_日本語.txt':日,'06_説明文_英語.txt':英文,'07_ハッシュタグ.txt':H,
'08_タグ.txt':'IROのうた, オリジナル曲, オリジナルソング, 犬の歌, 犬と暮らす, ゴールデンレトリバー, 物語のある歌, やさしい歌, 歌詞付き, 英語字幕, dog song, golden retriever, japanese song, original song, english subtitles, cozy song, IRO Sounds, '+P['タ'],
'09_再生リスト_タイトル.txt':'IROのうた（第1作の予約時に作成済み）','10_英語ローカライズ_説明文.txt':P['英']+'\n\n'+英文,'11_固定コメントの案.txt':P['コ'],f"13_{P['A'][3]}.txt":短(P['A']),f"14_{P['B'][3]}.txt":短(P['B'])}
for d in(f'{R}IROのうた0{n}_貼り付け用/',m.B+'投稿用/'):
    os.makedirs(d,exist_ok=True)
    for k,t in 書.items():open(d+k,'w').write(t+'\n')
a=len(書['00_説明文_これを貼る.txt']);g=len(書['08_タグ.txt']);print(n,'題',len(P['題']),'英題',len(P['英']),'説明',a,'タグ',g,尺日);assert a<4500 and g<480
