"""Independent 30 fps timelines with narration-synchronous bilingual graphics."""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf
import wom14_timeline
import wom17_timing as prior
from wom18_voice import ROOT, EPISODE, read, save, voice, sha

# Relative to each sentence; the English inner phrases are aligned acoustically.
INNER = {
    'date43': ('P03-02','nineteen forty-three','nˈaɪntiːn','セン'),
    'farm': ('P03-02','at a farm called Gjermundbu','æ','ノルウェ'),
    'vekso': ('P06-03','at Veksø','æt','ヴェ'),
    'ring': ('P10-02','The Ring of the Nibelung','ðə ɹˈɪŋ','ニイベル'),
}
def english_inner():
    from kokoro_onnx import Kokoro
    import onnxruntime as ort
    opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
    models=voice.MODELS/'Kokoro82M_v1'
    tts=Kokoro.from_session(ort.InferenceSession(str(models/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider']),str(models/'voices-v1.0.bin'))
    result={}
    for key,(cid,words,token,_) in INNER.items():
        cfg=read(ROOT/f'audio/en/sentences/{cid}.json')
        phones=cfg.get('phonemes',cfg['diagnostic_phonemes'])
        if key=='farm': start=phones.index(',',phones.index('θɹ'))+1
        elif key=='ring':start=phones.index('ɹˈɪŋ');start=phones.rfind(',',0,start)+1
        elif key=='vekso':start=phones.rindex('æt')
        else:start=phones.index(token)
        tail=phones[start:].strip()
        ref,_=tts.create(tail,voice='af_heart',lang='en-us',speed=.82,sentence_pause=.3,clause_pause=.12,is_phonemes=True)
        sig,_=sf.read(ROOT/f'audio/en/sentences/{cid}.wav')
        ref=ref[max(0,np.flatnonzero(abs(ref)>.012)[0]-120):]
        cost=1-prior.spectrum(ref)@prior.spectrum(sig).T
        prev=np.zeros(cost.shape[1]+1);origin=np.arange(len(prev))
        for row in cost:
            curr=np.full_like(prev,np.inf);starts=origin.copy()
            for j,value in enumerate(row,1):
                choices=(prev[j-1],prev[j]+.023,curr[j-1]+.023)
                n=min(range(3),key=choices.__getitem__)
                curr[j]=value+choices[n];starts[j]=(origin[j-1],origin[j],starts[j-1])[n]
            prev,origin=curr,starts
        result[key]=float(origin[np.argmin(prev)]*.01)
        assert .2<result[key]<len(sig)/24000-.3,(key,result[key],tail)
    return result

CUES = {
 'P01': [('title_off',2,2)],
 'P03': [('iron',3,3),('nohorns',4,4)],
 'P05': [('whitecross',4,4)],
 'P06': [('date42',3,3),('bronze',4,4),('bog',5,5)],
 'P07': [('grevens',2,2),('tors',3,4),('ose',4,5),('meaning',5,6)],
 'P08': [('gauls',3,3)],
 'P09': [('poem',3,3),('H08-A',4,4),('H08-C',6,6)],
 'P10': [('costumes',3,3),('hunding',4,4),('H09-X',6,6)],
 'P12': [('added',5,5)],
}
def timeline(lang,offsets):
    prior.ROOT=ROOT;wom14_timeline.ROOT=ROOT;wom14_timeline.content=voice.content
    # Leave 0.9 s after the final spoken costume line before cutting to the ad.
    path=ROOT/f'records/narration_segments_{lang}.json'
    data=read(path);s=next(s for s in data['segments'] if s['id']=='P10')
    if 'card_hold_seconds' not in s:
        pcm,sr=sf.read(ROOT/s['audio_file'],dtype='int16')
        last=s['cues'][-1];gap=last['start']-s['cues'][-2]['end']
        extra=max(0,round((.9-gap)*sr));at=round(last['start']*sr)
        pcm=np.concatenate((pcm[:at],np.zeros(extra,dtype='int16'),pcm[at:]))
        out=ROOT/f'audio/{lang}/P10_card_hold.wav';sf.write(out,pcm,sr)
        s.update(audio_file=str(out.relative_to(ROOT)),duration_seconds=len(pcm)/sr,card_hold_seconds=gap+extra/sr)
        last['start']+=extra/sr;last['end']+=extra/sr;save(path,data)
    wom14_timeline.build(lang,holds={**dict.fromkeys(['P02','P03','P06','P07','P10'],.9),'P12':1.5})
    dst=ROOT/lang
    (dst/f'deliverables/EP014_Oni_{lang}_v01_1080p30.srt').replace(dst/f'deliverables/{EPISODE}_{lang}_v01_1080p30.srt')
    master=read(dst/'records/master_timeline.json');events=[];shots=[]
    for seg in master['segments']:
        pid=seg['id'];start=round(seg['start']*30) if pid!='P01' else 0
        def event(key,t,words):
            events.append(dict(key=key,frame=round(t*30),seconds=round(t*30)/30,words=words,segment=pid))
        for key,i,j in CUES.get(pid,[]):
            cue=seg['cues'][(i if lang=='en' else j)-1];event(key,cue['start'],cue['text'])
        for key,(cid,words,_,token) in INNER.items():
            if not cid.startswith(pid):continue
            cue=next(c for c in seg['cues'] if c['id']==cid)
            off=offsets[key] if lang=='en' else prior.japanese_offset(cid,token)
            event(key,cue['start']+off,words if lang=='en' else {'date43':'1943年','farm':'ノルウェーのイェルムンブー','vekso':'ヴェクスー','ring':'ニーベルングの指環'}[key])
        heads={'P03':'viking','P06':'bronzeage','P10':'tegner'}
        if pid in heads:event(heads[pid],start/30,pid+' start')
        if pid=='P10':event('bayreuth',start/30,pid+' start')
        keys=seg['visuals'];ev={e['key']:e['frame'] for e in events}
        bounds=[start,*[ev[k] for k in keys[1:]],round(seg['end']*30)]
        for key,a,b in zip(keys,bounds,bounds[1:]):shots.append(dict(key=key,segment=pid,start=a,end=b,frames=b-a))
        for at,name in [('P02','opening'),('P15','endcard')]:
            if pid==at:
                a,b=[round(t*30) for t in master['brand_intervals'][name]];shots.append(dict(key=name,segment=name,start=a,end=b,frames=b-a))
    assert all(a['end']==b['start'] for a,b in zip(shots,shots[1:])) and all(x['frames']>0 for x in shots)
    save(dst/'records/shot_plan.json',shots);save(dst/'records/phrase_events.json',sorted(events,key=lambda x:x['frame']))
    gaps=read(dst/'records/voice_gaps.json');gaps['policy']='0.92 s between segments, P12 at least 1.5 s; P10 card hold before advertisement at least 0.9 s';save(dst/'records/voice_gaps.json',gaps)
if __name__=='__main__':
    offsets=english_inner();save(ROOT/'records/en_inner_seconds.json',offsets)
    for lang in ('en','ja'):
        timeline(lang,offsets);prior.ROOT=ROOT;prior.audio(lang)
        for ext in ('wav','m4a'):
            p=ROOT/lang/f'deliverables/EP017_audio_{lang}.{ext}';p.replace(p.with_name(p.name.replace('017','018')))
