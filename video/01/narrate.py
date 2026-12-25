"""語り3本を朗読と同じ ElevenLabs v4・Satomi で作る → audio/narration1〜3.wav と narration_times.json
  ../../bgm/.venv-tts/bin/python narrate.py [速さ]
合成とキーの扱いは朗読（RDG09）の narrate_satomi.py を使う。合成済みの文は audio/語り_cache から使い回す。"""
import importlib.util,json,sys
from pathlib import Path
import numpy as np,soundfile as sf
H=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location("n",H/"../../bgm/RDG09_中島敦短編集/作業/narrate_satomi.py");n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
n.CACHE=H/"audio/語り_cache";n.SETTINGS={"speed":float(sys.argv[1]) if len(sys.argv)>1 else .95}
# (読ませる文, 字幕, 後ろの間)。字幕が空の文は次の文の字幕に含める
T={1:[("昭和よんじゅうななねん、秋。","",.6),
("みずいろ駅の小さな売店に、すみこという娘がおりました。","駅の小さな売店に、\n澄子という娘がおりました。",.9),
("都会へたつ青年に、すみこが渡したのは、みかんをひとつ。","都会へ発つ青年に、澄子が渡したのは、\nみかんをひとつ。",.9),
("「春には帰る。この二番線に」。","「春には帰る。この二番線に」。",.5),
("青年はそう言って、汽車に乗りました。","青年はそう言って、\n汽車に乗りました。",.9),
("それからすみこは、汽車が着くたびに、顔を上げるのです。","それから澄子は、汽車が着くたびに、\n顔を上げるのです。",.9),
("これは、架空のまちに残された、一枚のレコードの物語。","これは、架空の町に残された、\n一枚のレコードの物語。",0)],
2:[("ここまでが昭和版。","ここまでが昭和版。",.5),
("さびしさを、ぐっとこらえる歌にしました。","さびしさを、ぐっとこらえる歌にしました。",.8),
("同じ歌詞を、今度は令和の音にします。","同じ歌詞を、今度は令和の音にします。",.8),
("変えたのはみっつ。","変えたのは三つ。",.5),
("テンポを上げる。","テンポを上げる。",.5),
("ことを前に出す。","琴を前に出す。",.5),
("そして、こらえていた最後の一行を、思いきり歌い上げる。","そして、こらえていた最後の一行を、\n思いきり歌い上げる。",.9),
("五十年越しの、すみこの本音です。","五十年越しの、澄子の本音です。",0)],
3:[("あの青年は、なぜ帰らなかったのか。","あの青年は、なぜ帰らなかったのか。",.7),
("答えを知っているのは、喫茶店のマスターだけ。","答えを知っているのは、\n喫茶店のマスターだけ。",.9),
("次回、喫茶みずいろ。","次回「喫茶みずいろ」",0)]}
seq=[(a,b,"para",g) for k in T for a,b,g in T[k]];n.plan=lambda:seq
n.synth();out={};i=0
for k in T:
    x=[np.zeros(int(.3*n.SR),"float32")];t=.3;rows=[]
    for a,b,g in T[k]:
        y,_=n.mute_tail_blip(n.decode(n.request(i,seq)[1]));i+=1
        idx=np.flatnonzero(abs(y)>.005);y=y[max(0,idx[0]-n.SR//50):idx[-1]+n.SR//10]
        d=len(y)/n.SR;rows.append([round(t,2),round(t+d,2),b]);x+=[y,np.zeros(int(g*n.SR),"float32")];t+=d+int(g*n.SR)/n.SR
    sf.write(H/f"audio/narration{k}.wav",np.concatenate(x),n.SR);out[k]=rows;print(k,round(t,2),"秒",rows)
json.dump(out,open(H/"narration_times.json","w"),ensure_ascii=False,indent=1)
