"""第3話の語りと台詞（ElevenLabs v4・Satomi・速さ0.95）。第2話の narrate.py と同じ読み方。
  ../../bgm/.venv-tts/bin/python narrate.py          数えるだけ（通信なし・生成なし）
  ../../bgm/.venv-tts/bin/python narrate.py 生成     未合成の文だけを合成（本人の了承後に使う）
第2話と同じ3文は、第2話の合成済み音声を複製して使う。元の音声は変えない。
出力：audio/語り_v01/01.wav〜19.wav、試聴用 audio/語り_v01_試聴.wav、narration_times_v01.json"""
import importlib.util,json,shutil,sys
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent;OLD=H.parent/"02/audio/語り_cache"
# (脚本のまとまり, 話者, 読ませる文, 字幕, 後ろの間, 再利用する第2話の音声)
T=[(1,"語り","この瓶が、まだいっぱいだったころ。","この瓶が、まだいっぱいだったころ。",.9,None),
(2,"語り","はるにはかえる、と約束した、あの青年です。","「春には帰る」と約束した、\nあの青年です。",.6,None),
(2,"語り","電話の先は、喫茶みずいろ。","電話の先は、喫茶みずいろ。",.8,None),
(3,"昭和の青年","「売店の灯りは、まだついていますか」。","売店の灯りは、まだついていますか",.9,"ee8f3d3f0749b442"),
(4,"昭和の青年","「春に、いんさつじょがつぶれたんです」。","春に、印刷所がつぶれたんです",.8,None),
(5,"昭和の青年","「次が決まったら、帰ろうって……」。","次が決まったら、帰ろうって……",.9,None),
(6,"昭和の青年","「そのうち、仕事のことより、黙ってたことのほうが、言えなくなって」。","そのうち、仕事のことより、\n黙ってたことのほうが、言えなくなって",1.0,None),
(7,"昭和のマスター","「汽車が着くたび、あのこ、髪を直すんだよ」。","汽車が着くたび、あの娘、\n髪を直すんだよ",.8,None),
(8,"昭和のマスター","「……わたしから、話そうか」。","……わたしから、話そうか",.9,None),
(9,"昭和の青年","「あのこには、言わないでください」。","あの娘には、言わないでください",1.5,"4f3b6e58dc6a355a"),
(10,"語り","ここまでが昭和版。","ここまでが昭和版。",.5,"d530118a027f8cee"),
(10,"語り","窓に向かって、何度も練習した言葉です。","窓に向かって、\n何度も練習した言葉です。",.8,None),
(10,"語り","同じ歌詞を、今度は令和の終電で。","同じ歌詞を、今度は令和の終電で。",1.5,None),
(11,"語り","年が明けて、最初の汽車が着く前に、すみこは、顔を上げました。","年が明けて、最初の汽車が着く前に、\n澄子は、顔を上げました。",1.5,None),
(12,"令和の青年","「すみこさん。春に、仕事をなくしたんだ」。","澄子さん。春に、仕事をなくしたんだ",1.0,None),
(13,"令和の青年","「……黙ってて、ごめん」。","……黙ってて、ごめん",1.5,None),
(14,"令和の澄子","「春に、聞きたかった」。","春に、聞きたかった",1.0,None),
(15,"令和の青年","「……うん」。","……うん",2.0,None),
(16,"令和の澄子","「座って。わたしの話も、長いから」。","座って。わたしの話も、長いから",0,None)]
if __name__=="__main__":
    new=[t for t in T if not t[5]];c=lambda a:sum(len(t[2]) for t in a)
    print(f"全部 {len(T)}文・{len({t[0] for t in T})}まとまり・{c(T)}字／再利用 {len(T)-len(new)}文・{c([t for t in T if t[5]])}字／新規 {len(new)}文・{c(new)}字")
    print(f"字幕の字数（改行を除く） {sum(len(t[3].replace(chr(10),'')) for t in T)}字／見込み 約{c(new)*.4:.0f}クレジット（1字1なら{c(new)}）")
    assert all((OLD/f"{t[5]}.mp3").exists() for t in T if t[5])
    if sys.argv[1:]!=["生成"]: sys.exit()
    import soundfile as sf
    sp=importlib.util.spec_from_file_location("n",H/"../../bgm/RDG09_中島敦短編集/作業/narrate_satomi.py");n=importlib.util.module_from_spec(sp);sp.loader.exec_module(n)
    n.CACHE=H/"audio/語り_cache";n.SETTINGS={"speed":.95};n.CACHE.mkdir(parents=True,exist_ok=True)
    seq=[(t[2],t[3],"para",t[4]) for t in T];n.plan=lambda:seq
    for i,t in enumerate(T):
        p=n.request(i,seq)[1]
        if t[5] and not p.exists(): shutil.copy2(OLD/f"{t[5]}.mp3",p)
    n.synth();D=H/"audio/語り_v01"
    if D.exists(): sys.exit("audio/語り_v01 が既にある。上書きしないので、別名の版にする")
    D.mkdir();x=[np.zeros(int(.3*n.SR),"float32")];s=.3;rows=[]
    for i,t in enumerate(T):
        y,_=n.mute_tail_blip(n.decode(n.request(i,seq)[1]));k=np.flatnonzero(abs(y)>.005);y=y[max(0,k[0]-n.SR//50):k[-1]+n.SR//10]
        sf.write(D/f"{i+1:02d}.wav",y,n.SR);d=len(y)/n.SR
        rows.append(dict(no=i+1,block=t[0],speaker=t[1],spoken=t[2],subtitle=t[3],seconds=round(d,2),reused_from=t[5],preview=[round(s,2),round(s+d,2)]))
        x+=[y,np.zeros(int(t[4]*n.SR),"float32")];s+=d+int(t[4]*n.SR)/n.SR
    sf.write(H/"audio/語り_v01_試聴.wav",np.concatenate(x),n.SR)
    json.dump(rows,open(H/"narration_times_v01.json","w"),ensure_ascii=False,indent=1);print(round(s,1),"秒")
