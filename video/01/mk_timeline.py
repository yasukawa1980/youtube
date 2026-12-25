"""timeline.json を作る。歌詞の時刻は lyric_times.swift で採用曲を聞き取った値（曲の中の秒）。"""
import json,os
shots=[];text=[]
def shot(a,b,img,look,fx=None): shots.append(dict(start=a,end=b,img=img,look=look,fx=fx))
def t(a,b,s,style="lyric"): text.append(dict(start=a,end=b,text=s,style=style))
F=["二番線の約束 もう古びても","時刻表の春は 破れないまま","泣いてなんかいません 嘘をつきました","汽車よ一度 遅れておいで","あの人乗せて 遅れておいで"]
V1=["売店の灯り ひとつ残して","釣り銭かぞえる 指がかじかむ","あなたにあげた 青いみかんは","どこの町まで 香ったかしら","ベルが鳴るたび 髪をなおして","知らない人に 頭をさげる"]
V2=["編みかけの袖 片方だけで","季節がひとつ 先に着いたわ","あなたの訛り まねてみたなら","ガラスに映る わたしが笑う","ベルが鳴るたび 胸をおさえて","違う背中を 見送っている"]
def lyr(off,times,lines):
    """times＝曲の中の[歌い出し,歌い終わり]、off＝動画の秒−曲の秒"""
    for (a,b),l in zip(times,lines): t(round(a+off-.2,2),round(b+off+.7,2),l)
# 昭和版は cut_showa.sh でつないだ1本（1番＝曲の10.515秒から、最後のサビ＝曲の175.845秒から）
SV=[(21.96,26.5),(31.32,36.3),(40.86,45.9),(48.3,55),(57.7,64.9),(67.6,74)]
SF=[(177.78,185.3),(187.7,194.7),(197.2,204.4),(207.1,213.8),(216.5,223.7)]
RV=[(141.12,145.9),(150.3,155.4),(159.84,164.7),(167.1,173.7),(176.46,183.3),(186,192.5)]
RF=[(197.22,204.5),(206.7,213.4),(216,222.9),(225.3,231.6),(234.5,241.4)]
shot(0,7.4,"modern","reiwa","petal");shot(7.4,15,"faceS","showa")
t(1,14,"同じ歌を、\n50年後にもう一度。","title")
NT={int(k):v for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"narration_times.json"))).items()}
# 区切りの秒：語り1 / 昭和版(130秒) / 語り2 / 令和版(135秒) / 語り3 / 問いかけ。語りの枠は声の長さに合わせて決まる
N1=15;SH=round(N1+.4+NT[1][-1][1]+1.2,1);N2=SH+130;RE=round(N2+.2+NT[2][-1][1]+1.2,1);N3=RE+135;Q=round(N3+NT[3][-1][1]+1.2,1);END=round(Q+6.5,1)
def tell(off,rows):
    """語りの字幕。空の字幕は次の文と一緒に出す"""
    s=None
    for i,(a,b,x) in enumerate(rows):
        s=a if s is None else s
        if x:
            nx=rows[i+1][0]-.1 if i+1<len(rows) else b+.8
            t(round(off+s-.15,2),round(off+min(b+.8,nx-.05),2),x,"title" if x.startswith("次回") else "tell");s=None
def cuts(a,b,rows,look,fx=None):
    """rows＝[(絵, その絵に替わる秒)]。最初の絵は a から。切り替えは0.6秒かけて、歌い出し・語り出しに重なる"""
    s=[a]+[round(x[1]+.15,2) for x in rows[1:]]+[b]
    for i,x in enumerate(rows): shot(s[i],s[i+1],x[0],look,fx)
n1=[N1+.4+x[0] for x in NT[1]]
cuts(N1,SH,[("kiosk",0),("mikan",n1[2]),("leave",n1[3]),("faceS",n1[5]),("leave",n1[6])],"showa")
t(N1+1,N1+7,"昭和47年　みずいろ駅（架空）","place")
tell(N1+.4,NT[1])
v=[SH-10.515+x[0] for x in SV]+[SH+66.485-175.845+x[0] for x in SF]
cuts(SH,N2,[("kiosk",0),("faceS",v[1]),("mikan",v[2]),("leave",v[3]),("faceS",v[4]),("kiosk",v[5]),("leave",v[6]),("knit",v[7]),("faceS",v[8]),("kiosk",v[9]),("leave",v[10]),("knit",v[10]+10)],"showa")
t(SH+1.5,SH+8.5,"二番線の約束\n昭和版","title");lyr(SH-10.515,SV,V1);lyr(SH+66.485-175.845,SF,F)
shot(N2,RE,"compare","plain");tell(N2+.2,NT[2])
w=[RE-131+x[0] for x in RV+RF]
cuts(RE,N3,[("modern",0),("knit",w[0]),("koto",w[1]),("face",w[2]),("modern",w[3]),("face",w[4]),("modern",w[5]),("koto",w[6]),("knit",w[7]),("face",w[8]),("modern",w[9]),("koto",w[10]),("face",w[10]+9),("modern",w[10]+17)],"reiwa","petal")
t(RE+1,RE+7.5,"二番線の約束\n令和版","title");lyr(RE-131,RV+RF,V2+F)
shot(N3,END,"dawn","plain");tell(N3,NT[3])
t(Q,END-1,"あなたは昭和版派？　令和版派？","tell")
# file, 素材の開始秒, 動画上の位置, 長さ, 終わりの消え方(秒)。ファイルが無い行は無音になる
AUDIO=[["reiwa",91.7,0,7.4,.4],["showa",78.7,7.4,7.9,.5],["narration1",0,N1+.4,SH-N1-.4,.1],["showa_main",0,SH,130,.3],["narration2",0,N2+.2,RE-N2-.2,.1],["reiwa",131,RE,135,.3],["narration3",0,N3,Q-N3,.1]]
print("区切り",dict(昭和版=SH,語り2=N2,令和版=RE,語り3=N3,終わり=END))
json.dump(dict(fps=24,length=END,shots=shots,text=text,audio=AUDIO),open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"timeline.json"),"w"),ensure_ascii=False,indent=1)
