"""timeline.json を作る。歌詞の時刻は lyric_times.swift で採用曲を聞き取った値（曲の中の秒）。"""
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
def lyr(off,times,lines):
    """times＝曲の中の[歌い出し,歌い終わり]、off＝動画の秒−曲の秒"""
    for (a,b),l in zip(times,lines,strict=True): t(round(a+off-.2,2),round(b+off+.7,2),l)
# 昭和版は cut_showa.sh でつないだ1本（1番＝曲の10.515秒から、最後のサビ＝曲の175.845秒から）
SV=[(21.96,26.5),(31.32,36.3),(40.86,45.9),(48.3,55),(57.7,64.9),(67.6,74)]
SF=[(177.78,185.3),(187.7,194.7),(197.2,204.4),(207.1,213.8),(216.5,223.7)]
RV=[(141.12,145.9),(150.3,155.4),(159.84,164.7),(167.1,173.7),(176.46,183.3),(186,192.5)]
RF=[(197.22,204.5),(206.7,213.4),(216,222.9),(225.3,231.6),(234.5,241.4)]
shot(0,7.4,"modern","reiwa","petal");shot(7.4,15,"faceS","showa")
t(1,14,"同じ歌を、\n50年後にもう一度。","title")
run(15,55,["kiosk","mikan","leave","faceS","leave"],"showa")
t(16,22,"昭和47年　みずいろ駅（架空）","place")
N=["駅の小さな売店に、\n澄子という娘がおりました。","都会へ発つ青年に、澄子が渡したのは、\nみかんをひとつ。","「春には帰る。この二番線に」。\n青年はそう言って、汽車に乗りました。","それから澄子は、汽車が着くたびに、\n顔を上げるのです。","これは、架空の町に残された、\n一枚のレコードの物語。"]
for i,n in enumerate(N): t(15.3+i*8,22.7+i*8,n,"tell")
run(55,185,["kiosk","kiosk","mikan","faceS","leave","leave","knit","knit","faceS","kiosk","leave","leave"],"showa")
t(56.5,63.5,"二番線の約束\n昭和版","title");lyr(55-10.515,SV,V1);lyr(55+66.485-175.845,SF,F)
run(185,220,["compare"],"plain")
run(220,355,["modern","koto","knit","koto","face","modern","koto","face","koto","face","modern","koto"],"reiwa","petal")
t(221,227.5,"二番線の約束\n令和版","title");lyr(220-131,RV+RF,V2+F)
shot(355,375,"dawn","plain")
t(355.5,361,"あの青年は、なぜ帰らなかったのか。","tell");t(361.4,367,"次回「喫茶みずいろ」","title");t(367.4,374,"あなたは昭和版派？　令和版派？","tell")
# file, 素材の開始秒, 動画上の位置, 長さ, 終わりの消え方(秒)。ファイルが無い行は無音になる
AUDIO=[["reiwa",91.7,0,7.4,.4],["showa",78.7,7.4,7.9,.5],["narration1",0,15.4,39.6,1.2],["showa_main",0,55,130,.3],["narration2",0,185,35,1.2],["reiwa",131,220,135,.3],["narration3",0,355,20,1.2]]
json.dump(dict(fps=24,length=375,shots=shots,text=text,audio=AUDIO),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"timeline.json"),"w"),ensure_ascii=False,indent=1)
