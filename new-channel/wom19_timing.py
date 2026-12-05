"""Align picture events with each language's own recording and mix at EP018 settings."""
import re
import sys
import numpy as np
import soundfile as sf
import wom14_timeline as timeline
import wom17_timing as prior
from wom19_voice import ROOT, EPISODE, read, save, voice

# Japanese kana anchors match the first mora in the recorded speech query.
CUES={
'P01':[('title_off','On the last night','一年の最後','')],
'P02':[('empty','the three answers','三つの答え','ミッツ')],
'P03':[('marks','three rounds of thirty-six','三十六回ずつを三度','')],
'P06':[('D_card_langying','Twelve, plus twenty-four','12と24と72を足すと','')],
'P07':[('shiku','shiku hakku','「四苦八苦」','シクハック'),('ku','The word for suffering','日本語では',''),('math','Four times nine','4かける9と',''),('origin','No one knows','この説明が','')],
'P08':[('why','But neither tells us','けれど、どちらも','')],
'P10':[('studio_date','As nineteen twenty-seven','1927年から28年へ',''),('studio','sounded a temple bell','放送室で鐘を','ホオソオシツ'),('temple_date','Two years later','その2年後の',''),('nation','listeners across Japan','全国へ中継が','ゼンコク')],
'P11':[('give','many temples gave up','多くのお寺が','オオク'),('cast','After the war','戦後',''),('tv','In time','やがて','')],
'P12':[('zen','goes back at least','少なくとも中国の禅寺の規則にまで','スクナクトモ'),('year','as the shape of one year','一年の形として','イチネン'),('unknown','None of these','どれが最初の理由なのかは',''),('radio','is younger than we might think','思ったより新しいものです','オモッタ'),('broadcast','It grew with radio','それは、100年足らず前','')]
}
def ja_offset(cid,anchor):
    q=read(ROOT/f'audio/ja/sentences/{cid}.json')
    times=[];parts=[];elapsed=q['pre_phoneme_length']
    for phrase in q['accent_phrases']:
        for m in phrase['moras']:
            parts.append(m['text']);times.extend([elapsed]*len(m['text']))
            elapsed+=((m.get('consonant_length') or 0)+m['vowel_length'])/q['speed_scale']
        pause=phrase.get('pause_mora')
        if pause:elapsed+=pause['vowel_length']/q['speed_scale']
    kana=''.join(parts);return times[kana.index(anchor)]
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
    return float(origin[np.argmin(prev)]*.01)
def build(lang):
    timeline.ROOT=ROOT;timeline.content=voice.content;prior.ROOT=ROOT
    timeline.build(lang,holds={**dict.fromkeys(('P02','P07','P08','P10','P11'),.9),'P12':1.5})
    dst=ROOT/lang
    (dst/f'deliverables/EP014_Oni_{lang}_v01_1080p30.srt').replace(dst/f'deliverables/{EPISODE}_{lang}_v01_1080p30.srt')
    model=None
    if lang=='en':
        import onnxruntime as ort
        from kokoro_onnx import Kokoro
        opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
        folder=voice.MODELS/'Kokoro82M_v1'
        model=Kokoro.from_session(ort.InferenceSession(str(folder/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider']),str(folder/'voices-v1.0.bin'))
    master=read(dst/'records/master_timeline.json');events=[];shots=[]
    for seg in master['segments']:
        pid=seg['id'];a=0 if pid=='P01' else round(seg['start']*30);b=round(seg['end']*30)
        def add(key,frame,words):events.append(dict(key=key,frame=frame,seconds=frame/30,words=words,segment=pid))
        for key,en,ja,anchor in CUES.get(pid,[]):
            words=en if lang=='en' else ja
            c=next(c for c in seg['cues'] if words in c['text'])
            ix=c['text'].index(words);offset=0
            if ix>0 and lang=='en':
                text=c['text'][ix:]; ref,_=model.create(text,voice='af_heart',speed=.82,lang='en-us',sentence_pause=.3,clause_pause=.12)
                sig,_=sf.read(ROOT/c['audio_file'])
                offset=dtw_onset(ref,sig);assert 0<offset<len(sig)/24000,(key,offset)
            if ix>0 and lang=='ja':offset=ja_offset(c['id'],anchor)
            add(key,round((c['start']+offset)*30),words)
        if pid=='P06':
            cut=events[-1]['frame'];add('breakdown',cut+24,'切替 + 0.8 s')
        for key in {'P02':['question'],'P05':['answer1'],'P06':['answer2'],'P07':['answer3'],'P08':['all'],'P11':['order'],'P12':['all_tl']}.get(pid,[]):add(key,a,pid+' start')
        keys=seg['visuals'];ev={x['key']:x['frame'] for x in events}
        bounds=[a,*[ev[k] for k in keys[1:]],b]
        for k,i,j in zip(keys,bounds,bounds[1:]):shots.append(dict(key=k,segment=pid,start=i,end=j,frames=j-i))
        brand={'P02':'opening','P14':'endcard'}.get(pid)
        if brand:
            i,j=[round(t*30) for t in master['brand_intervals'][brand]]
            shots.append(dict(key=brand,segment=brand,start=i,end=j,frames=j-i))
    assert all(a['end']==b['start'] for a,b in zip(shots,shots[1:])) and shots[-1]['frames']==300
    save(dst/'records/shot_plan.json',shots);save(dst/'records/phrase_events.json',events)
    prior.audio(lang)
    for ext in ('wav','m4a'):
        p=dst/f'deliverables/EP017_audio_{lang}.{ext}';p.replace(p.with_name(p.name.replace('017','019')))
if __name__=='__main__':build(sys.argv[1])
