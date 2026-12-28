"""貼り付け用の文言を、リポジトリとMacの投稿用フォルダへ書く。歌詞は 字幕.py から取る。"""
import os,shutil,sys
sys.argv=sys.argv[:1]
from 字幕 import 字幕
R=os.path.dirname(os.path.abspath(__file__))+'/../IROのうた01_貼り付け用/';B=os.path.expanduser('~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/投稿用/')
os.makedirs(R,exist_ok=True)
切=[0,4,6,12,16,18,24,28,34,36]
def 詞(n):return '\n\n'.join('\n'.join(字幕[i][n] for i in range(a,b)) for a,b in zip(切,切[1:]))
題='一行目に、きみがいた。｜犬と暮らす朝のうた';英='One Line In, and There You Were | A Morning Song with My Dog'
日=f'''新しいノートの1ページ目は、晴れた日に、きれいな字で。
そう決めていたのに、一画目で犬のあごが手首にのって、線が大きく曲がってしまいました。

消そうとして、気がつきます。
この線、どこかで見たことがある。

「IROのうた」は、いつものBGMの部屋から生まれた、短い歌の物語です。
となりには、いつものゴールデンレトリバー。
2分48秒、最後の一行までどうぞ。

── 歌詞 ──
{詞(2)}

#IROのうた #オリジナル曲 #ゴールデンレトリバー'''
英文=f'''I wanted the first page of my new notebook to be perfect.
Then a warm chin landed on my wrist, and my very first line went astray.

I was about to rub it out when I noticed something. I had seen that shape before.

"IRO no Uta" (Songs of IRO) tells short stories in song. This first one takes us back to the room you may know from our BGM videos.
An original song in Japanese, with English subtitles. 2 min 48 sec.

── Lyrics ──
{詞(3)}'''
短=lambda t,a,b,h:f'【タイトル】\n{t}\n\n【説明】\n{a}\n{b}\n\n歌の全編（2分48秒）は、関連動画からどうぞ。\n\n{h}\n\n【関連動画】本編を公開したあとに設定'
書={'00_使い方.txt':'★予約は本人の指示の後。IRO Soundsの既定説明文を残し、その上に00の本文を入れる。\n既定説明文に「BGM」「歌は入っていません」などこの歌に合わない文があれば、この動画だけ直す（予約のときに確認）。\n字幕は映像に焼き込み済み。SRTは追加しない（二重に出るため）。',
'00_説明文_これを貼る.txt':日+'\n\n── English ──\n\n'+英文,'01_タイトル_日本語.txt':題,'02_タイトル_英語.txt':英,'05_説明文_日本語.txt':日,'06_説明文_英語.txt':英文,'07_ハッシュタグ.txt':'#IROのうた #オリジナル曲 #ゴールデンレトリバー',
'08_タグ.txt':'IROのうた, オリジナル曲, オリジナルソング, 犬の歌, 犬と暮らす, 朝の歌, ゴールデンレトリバー, 犬 イラスト, 物語のある歌, 癒しの歌, やさしい歌, 新しいノート, 日記, アニメーション, 歌詞付き, 英語字幕, dog song, golden retriever, japanese song, original song, english subtitles, cozy song, morning song, IRO Sounds',
'09_再生リスト_タイトル.txt':'IROのうた（新規の案。作成は本人の了承後）','10_英語ローカライズ_説明文.txt':英+'\n\n'+英文,
'11_固定コメントの案.txt':'まちがえたけど、あえて残したもの。\nあなたにもありますか？\n\nIs there a mistake you decided to keep?',
'13_ショートA_あご.txt':短('犬のあごがのって、一行目をまちがえた。🐕 #shorts','新しいノートの、いちばん最初の線でした。','It was the very first line in my new notebook.','#IROのうた #ゴールデンレトリバー #shorts'),
'14_ショートB_耳.txt':短('まちがえた線に、見覚えがある。🐕 #shorts','どこかで見たよ、そのかたち。','I’ve seen that shape somewhere.','#IROのうた #ゴールデンレトリバー #shorts')}
for n,t in 書.items():
    for d in (R,B):open(d+n,'w').write(t+'\n')
print(len(題),len(英),len(書['00_説明文_これを貼る.txt']),len(書['08_タグ.txt']));print(詞(2))
