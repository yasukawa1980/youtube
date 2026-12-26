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
T={1:[("昭和よんじゅうはちねん、年の暮れ。","昭和四十八年、年の暮れ。",.6),
("みずいろ駅の前に、小さな喫茶店がありました。","みずいろ駅の前に、\n小さな喫茶店がありました。",.9),
("窓ぎわの席には、仕事を終えたすみこが、いつも一人。","窓ぎわの席には、仕事を終えた澄子が、\nいつも一人。",.9),
("雪の夜、店の電話が鳴りました。","雪の夜、店の電話が鳴りました。",.8),
("「売店の灯りは、まだついていますか」。","「売店の灯りは、まだついていますか」。",.8),
("名乗らなくても、マスターには、誰だかわかりました。","名乗らなくても、マスターには、\n誰だかわかりました。",.9),
("「あのこには、言わないでください」。","「あの娘には、言わないでください」。",.8),
("電話は、それきりでした。","電話は、それきりでした。",0)],
2:[("ここまでが昭和版。","ここまでが昭和版。",.5),
("言えない秘密を、低い声にしまいました。","言えない秘密を、低い声にしまいました。",.8),
("同じ歌詞を、今度は令和の夜の音にします。","同じ歌詞を、今度は令和の夜の音にします。",0)],
3:[("年が明けた朝、店の前に、レモンソーダのあきびんが、ひとつ。","年が明けた朝、店の前に、\nレモンソーダの空き瓶がひとつ。",.9),
("あの青年は、帰ってきていたのでしょうか。","あの青年は、帰ってきていたのでしょうか。",.9),
("次回、終電のレモンソーダ。","次回「終電のレモンソーダ」",0)]}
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
