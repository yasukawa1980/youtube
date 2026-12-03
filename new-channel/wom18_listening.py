"""Word-level audition locators from native VOICEVOX moras and same-voice acoustic alignment."""
import re
import numpy as np
import soundfile as sf
from wom18_voice import ROOT,read,save,voice
from wom18_readings import ENGLISH
from wom17_timing import spectrum
from wom18_metadata import JA_TERMS,stamp

JA=dict(zip(JA_TERMS,
 'イェルムンブウ ヴェクスウ グレエヴェンスヴェンゲ トルスルンダ オオセベリ リンディスファアネ リンドビ ニャアル グンナル セイオオラブ ディオドロス ガリアジン テグネエル フリチョフ マルムストレエム バイロイト ニイベルング デプラア ワルキュウレ フンディング ニイリング ズオオイ デエタン シソクジュウ イッツイ ハチ ツノ カブト コンダテヒョオ ハッセエキ ジュウイッセイキ センキュウヒャクヨンジュウサンネン センキュウヒャクヨンジュウニネン センナナヒャクナナジュウキュウネン キゲンゼンキュウヒャクネンゴロ セエレキロッピャクネンゴロ センナナヒャクネンホド センハッピャクナナジュウロクネンハチガツ センハッピャクハチジュウネンダイ ヤクニジュウネン オヨソハッピャクネン'.split(),strict=True))
EN={k:v[1] for k,v in ENGLISH.items() if not k.endswith("'s") or k=="Njál's"}
EN.update({'Lindby':'lˈɪndbi','Saint Olaf':'sˈeɪnt ˈoʊlæf','Lindisfarne':'lˈɪndɪsfˌɑːɹn','Gauls':'ɡˈɔːlz'})
def ja_offset(cid,pattern,pos):
    q=read(ROOT/f'audio/ja/sentences/{cid}.json');t=q['pre_phoneme_length']/q['speed_scale'];chars='';times=[]
    for ap in q['accent_phrases']:
        for m in [*ap['moras'],ap['pause_mora']]:
            if not m:continue
            if m['text']!='、':
                chars+=m['text'];times.extend([t]*len(m['text']))
            t+=((m.get('consonant_length') or 0)+m['vowel_length'])/q['speed_scale']
    starts=[m.start() for m in re.finditer(pattern,chars)]
    assert starts,(cid,pattern,chars)
    return times[min(starts,key=lambda i:abs(i/len(chars)-pos))]
def en_offset(tts,cid,pattern,pos):
    q=read(ROOT/f'audio/en/sentences/{cid}.json');phon=q.get('phonemes',q['diagnostic_phonemes'])
    starts=[m.start() for m in re.finditer(re.escape(pattern),phon)]
    assert starts,(cid,pattern,phon)
    i=min(starts,key=lambda i:abs(i/len(phon)-pos))
    ref,_=tts.create(phon[i:],voice='af_heart',lang='en-us',speed=.82,sentence_pause=.3,clause_pause=.12,is_phonemes=True)
    signal,_=sf.read(ROOT/f'audio/en/sentences/{cid}.wav')
    ref=ref[max(0,np.flatnonzero(abs(ref)>.012)[0]-120):]
    cost=1-spectrum(ref)@spectrum(signal).T
    prev=np.zeros(cost.shape[1]+1);origin=np.arange(len(prev))
    for row in cost:
        curr=np.full_like(prev,np.inf);src=origin.copy()
        for j,v in enumerate(row,1):
            choices=(prev[j-1],prev[j]+.023,curr[j-1]+.023)
            k=min(range(3),key=choices.__getitem__);curr[j]=v+choices[k];src[j]=(origin[j-1],origin[j],src[j-1])[k]
        prev,origin=curr,src
    return float(origin[np.argmin(prev)])*.01
def run(lang):
    if lang=='en':
        from kokoro_onnx import Kokoro
        import onnxruntime as ort
        opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
        m=voice.MODELS/'Kokoro82M_v1'
        tts=Kokoro.from_session(ort.InferenceSession(str(m/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider']),str(m/'voices-v1.0.bin'))
    rows=[]
    for seg in read(ROOT/lang/'records/master_timeline.json')['segments']:
        for c in seg['cues']:
            for term,pattern in (EN if lang=='en' else JA).items():
                rx=(r'\b'+re.escape(term)+r'\b') if lang=='en' else re.escape(term)
                for match in re.finditer(rx,c['text'],re.I):
                    pos=match.start()/len(c['text'])
                    off=en_offset(tts,c['id'],pattern,pos) if lang=='en' else ja_offset(c['id'],pattern,pos)
                    assert -.001<=off<c['end']-c['start'],(c['id'],term,off)
                    rows.append(dict(term=term,sentence=c['id'],seconds=round(c['start']+off,3),sentence_start=c['start']))
    rows.sort(key=lambda x:x['seconds']);save(ROOT/lang/'records/word_locators.json',rows)
    p=ROOT/'deliverables'/f'EP018_pronunciation_{lang}.txt'
    old=p.read_text().split('試聴時刻は該当語を含む文の頭。')[-1]
    p.write_text('Quiet Origins EP018 · '+lang+'\n語の頭の試聴位置（推定）　'+('同じ声で合成した語以降の音声と実音声の照合、10ms単位。' if lang=='en' else 'VOICEVOXのモーラ長・速度・休止から算出。')+'\n'+'\n'.join(f"{stamp(x['seconds'])}   {x['seconds']:.3f}s   {x['term']}   {x['sentence']}" for x in rows)+'\n\n試聴時刻は該当語を含む文の頭。'+old)
if __name__=='__main__':
 import sys
 run(sys.argv[1])
