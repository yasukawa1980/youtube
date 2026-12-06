"""Map both editions to their native narration onsets at 30 fps."""
import re
import sys
import soundfile as sf
import onnxruntime as ort
from kokoro_onnx import Kokoro
import wom14_timeline as timeline
import wom17_timing as prior
import numpy as np
from wom20_voice import ROOT, EPISODE, read, save, voice

# Key, EN, JA, kana anchor (used only when mid-sentence).
CUES = {
    'P01': [('title_off','Every Christmas','毎年クリスマス','')],
    'P02': [('three','the number','人数と','ニンズウ'),('kings','the crowns','冠と','カンムリ'),('names','the names','名前を','ナマエ')],
    'P03': [('magi','Wise men, or magi','東の方から',''),('house','in a house','家の中に','イエノ'),('M03-B','gold, frankincense, and myrrh','黄金と乳香と没薬','オオゴン'),('way','another way','別の道を通って','ベツノ')],
    'P05': [('M05-B','and even as four','四人のことも','ヨニン'),('D_card_count','A Syriac book','13世紀のシリア語の書物は','')],
    'P06': [('psalm','In the Psalms','詩編では',''),('isaiah','In Isaiah','イザヤ書では',''),('sheba','people from Sheba','シェバの人々が','シェバ'),('tertullian','In the early third century','3世紀の初め',''),('M06-A','In the oldest pictures','いちばん古い絵のマギは',''),('M07-A','By the tenth century','10世紀には','')],
    'P07': [('latin','a Latin chronicle','ラテン語の年代記が','ラテン'),('mosaic','A mosaic in Ravenna','イタリアのラヴェンナのモザイクには',''),('writer','A ninth-century writer','9世紀の書き手も','')],
    'P08': [('M10-A','Artists gave the three','画家たちは','')],
    'P09': [('first','The Gospel does not say','福音書には書かれていません',''),('second','The Gospel does not say','福音書には書かれていません',''),('later','They come from traditions','何世紀ものちの伝承',''),('stable','Even the stable','馬小屋さえ','')],
}

def model():
    opt=ort.SessionOptions()
    opt.intra_op_num_threads=2
    opt.inter_op_num_threads=1
    folder=voice.MODELS/'Kokoro82M_v1'
    session=ort.InferenceSession(str(folder/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider'])
    return Kokoro.from_session(session,str(folder/'voices-v1.0.bin'))

def dtw_onset(ref,signal):
    ref=ref[max(0,np.flatnonzero(abs(ref)>.012)[0]-120):]
    cost=1-prior.spectrum(ref)@prior.spectrum(signal).T
    prev=np.zeros(cost.shape[1]+1);origin=np.arange(len(prev))
    for row in cost:
        curr=np.full_like(prev,np.inf);starts=origin.copy()
        for j,v in enumerate(row,1):
            options=(prev[j-1],prev[j]+.023,curr[j-1]+.023)
            k=min(range(3),key=options.__getitem__)
            curr[j]=v+options[k];starts[j]=(origin[j-1],origin[j],starts[j-1])[k]
        prev,origin=curr,starts
    # Both clips end on the same word. Constrain the endpoint to the actual
    # end of speech so that an earlier similar vowel cannot win a short match.
    active=np.flatnonzero(abs(signal)>.012)
    first=max(1,int(active[-1]/240)-7);last=min(len(prev),int(active[-1]/240)+12)
    endpoint=first+int(np.argmin(prev[first:last]))
    return float(origin[endpoint]*.01)

def offset(c,ix,tts,kana=''):
    if not c['text'][:ix].strip():return 0
    if tts:
        text=voice.spoken(c['text'][ix:],'en')[0]
        parts=re.split('('+'|'.join(map(re.escape,voice.PHONEMES))+')',text) if voice.PHONEMES else [text]
        phones=' '.join(voice.PHONEMES.get(p,tts.tokenizer.phonemize(p,'en-us')) for p in parts if p.strip())
        ref,_=tts.create(phones,voice='af_heart',speed=.82,lang='en-us',is_phonemes=True,sentence_pause=.3,clause_pause=.12)
        signal,_=sf.read(ROOT/c['audio_file'])
        return dtw_onset(ref,signal)
    q=read(ROOT/f"audio/ja/sentences/{c['id']}.json")
    elapsed=q['pre_phoneme_length']
    chars=[];times=[]
    for phrase in q['accent_phrases']:
        for m in phrase['moras']:
            chars.extend(m['text']);times.extend([elapsed]*len(m['text']))
            elapsed+=((m.get('consonant_length') or 0)+m['vowel_length'])/q['speed_scale']
        if phrase['pause_mora']:elapsed+=phrase['pause_mora']['vowel_length']/q['speed_scale']
    pos=[m.start() for m in re.finditer(kana,''.join(chars))] if kana else []
    if not pos:raise ValueError((c['id'],kana,''.join(chars)))
    return times[min(pos,key=lambda j:abs(j/len(chars)-ix/len(c['text'])))]

def build(lang):
    timeline.ROOT=ROOT;timeline.content=voice.content;prior.ROOT=ROOT
    timeline.build(lang,holds=dict.fromkeys(('P02','P07','P09'),.9))
    dst=ROOT/lang
    gap_file=dst/'records/voice_gaps.json'
    gaps=read(gap_file)
    gaps['policy']='0.92 s segment gaps at 30 fps; P02, P07 and P09 hold at least 0.9 s after speech. Opening follows P02. Independent native narration timings.'
    save(gap_file,gaps)
    (dst/f'deliverables/EP014_Oni_{lang}_v01_1080p30.srt').replace(dst/f'deliverables/{EPISODE}_{lang}_v01_1080p30.srt')
    master=read(dst/'records/master_timeline.json')
    tts=model() if lang=='en' else None
    voice.REPLACEMENTS=read(ROOT/'records/approved_reading_corrections.json')
    voice.PHONEMES=read(ROOT/'records/english_phoneme_corrections.json')
    shots=[];events=[]
    for seg in master['segments']:
        pid=seg['id'];a=0 if pid=='P01' else round(seg['start']*30);b=round(seg['end']*30)
        def add(key,frame,words):events.append(dict(key=key,frame=frame,seconds=frame/30,words=words,segment=pid))
        for key,en,ja,kana in CUES.get(pid,[]):
            words=en if tts else ja
            cues=[c for c in seg['cues'] if words in c['text']]
            c=cues[1 if key=='second' else 0]
            ix=c['text'].index(words)
            dt=offset(c,ix,tts,kana)
            assert 0<=dt<c['end']-c['start']
            add(key,round((c['start']+dt)*30),words)
        if pid=='P05':add('numbers',round(seg['speech_end']*30),'counts twelve. / 十二人と数えています。 終端')
        for key in {'P02':['checklist'],'P05':['check1'],'P06':['check2'],'P07':['check3'],'P09':['questions']}.get(pid,[]):add(key,a,pid+' start')
        keys=seg['visuals'];ev={x['key']:x['frame'] for x in events}
        bounds=[a,*[ev[k] for k in keys[1:]],b]
        for k,i,j in zip(keys,bounds,bounds[1:]):
            assert j>i
            shots.append(dict(key=k,segment=pid,start=i,end=j,frames=j-i))
        brand={'P02':'opening','P12':'endcard'}.get(pid)
        if brand:
            i,j=[round(t*30) for t in master['brand_intervals'][brand]]
            shots.append(dict(key=brand,segment=brand,start=i,end=j,frames=j-i))
    assert all(a['end']==b['start'] for a,b in zip(shots,shots[1:])) and shots[-1]['frames']==300
    save(dst/'records/shot_plan.json',shots);save(dst/'records/phrase_events.json',events)
    if "--events-only" in sys.argv:return
    prior.audio(lang)
    for ext in ('wav','m4a'):
        p=dst/f'deliverables/EP017_audio_{lang}.{ext}'
        p.replace(p.with_name(p.name.replace('017','020')))
if __name__=='__main__':build(sys.argv[1])
