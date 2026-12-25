"""timeline.json を作る。曲が届いたら AUDIO と各行の開始秒を実際の歌に合わせる。"""
import json,os
shots=[];text=[]
def shot(a,b,img,look,fx=None): shots.append(dict(start=a,end=b,img=img,look=look,fx=fx))
def t(a,b,s,style="lyric"): text.append(dict(start=a,end=b,text=s,style=style))
def run(a,b,imgs,look,fx=None):
    d=(b-a)/len(imgs)
    for i,m in enumerate(imgs): shot(a+i*d,a+(i+1)*d,m,look,fx)
F=["二番線の約束 もう古びても","時刻表の春は 破れないまま","泣いてなんかいません 嘘をつきました","汽車よ一度 遅れておいで","あの人乗せて 遅れておいで"]
V1=["売店の灯り ひとつ残して","釣り銭かぞえる 指がかじかむ","あなたにあげた 青いみかんは","どこの町まで 香ったかしら","ベルが鳴るたび 髪をなおして","知らない人に 頭をさげる"]
V2=["編みかけの袖 片方だけで","季節がひとつ 先に着いたわ","あなたの訛り まねてみたなら","ガラスに映る わたしが笑う","ベルが鳴るたび 胸をおさえて","違う背中を 見送っている"]
def lyr(a,b,lines):
    d=(b-a)/len(lines)
    for i,l in enumerate(lines): t(a+i*d+.2,a+(i+1)*d-.2,l)
shot(0,7,"modern","reiwa","petal");shot(7,15,"faceS","showa")
t(1,14,"同じ歌を、\n50年後にもう一度。","title")
run(15,55,["kiosk","mikan","leave","faceS","leave"],"showa")
t(16,22,"昭和47年　みずいろ駅（架空）","place")
N=["駅の小さな売店に、\n澄子という娘がおりました。","都会へ発つ青年に、澄子が渡したのは、\nみかんをひとつ。","「春には帰る。この二番線に」。\n青年はそう言って、汽車に乗りました。","それから澄子は、汽車が着くたびに、\n顔を上げるのです。","これは、架空の町に残された、\n一枚のレコードの物語。"]
for i,n in enumerate(N): t(15.3+i*8,22.7+i*8,n,"tell")
run(55,185,["kiosk","kiosk","mikan","faceS","leave","leave","knit","knit","faceS","kiosk","leave","leave"],"showa")
t(56.5,63.5,"二番線の約束\n昭和版","title");lyr(66,178,V1+F)
run(185,220,["compare"],"plain")
run(220,355,["modern","koto","knit","koto","face","modern","koto","face","koto","face","modern","koto"],"reiwa","petal")
t(221,227.5,"二番線の約束\n令和版","title");lyr(230,348,V2+F)
shot(355,375,"dawn","plain")
t(355.5,361,"あの青年は、なぜ帰らなかったのか。","tell");t(361.4,367,"次回「喫茶みずいろ」","title");t(367.4,374,"あなたは昭和版派？　令和版派？","tell")
# file, 素材の開始秒, 動画上の位置, 長さ。ファイルが無い行は無音になる
AUDIO=[["reiwa",60,0,7],["showa",60,7,8],["narration1",0,15,40],["showa",0,55,130],["narration2",0,185,35],["reiwa",0,220,135],["narration3",0,355,20]]
json.dump(dict(fps=24,length=375,shots=shots,text=text,audio=AUDIO),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"timeline.json"),"w"),ensure_ascii=False,indent=1)
