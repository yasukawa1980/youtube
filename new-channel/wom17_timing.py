"""Fit picture cues to each language's actual speech, including mid-sentence cuts."""
import sys
import numpy as np
import soundfile as sf
import wom14_timeline
import wom14_music
import subprocess
from wom17_voice import ROOT, MODELS, content, read, save
def audio(lang):
    dst=ROOT/lang;wom14_music.ROOT=dst;wom14_music.LANGUAGES=[lang]
    def ff_audio(args):
        command=['ffmpeg','-nostdin','-y','-v','error','-threads','2','-filter_threads','2',*map(str,args[:-1]),'-threads','2',str(args[-1])]
        return subprocess.run(command,check=True,capture_output=True)
    wom14_music.ff=ff_audio
    wom14_music.build_audio()
    for ext in ('wav','m4a'):
        p=dst/f'deliverables/EP014_audio_{lang}.{ext}';p.replace(p.with_name(p.name.replace('014','017')))
# Align a synthetic rendering of the suffix to the same speaker's actual sentence.
# The first acoustically active frame of the best subsequence is the cue.
def spectrum(wave):
    windows=np.lib.stride_tricks.sliding_window_view(wave,600)[::240]
    power=abs(np.fft.rfft(windows*np.hanning(600),n=1024))**2
    edges=np.unique(np.geomspace(1,400,40).astype(int))
    banks=np.stack([power[:,a:b].sum(axis=1) for a,b in zip(edges,edges[1:])],axis=1)
    db=np.log(np.maximum(banks,1e-8));db-=db.mean(axis=1,keepdims=True)
    return db/np.maximum(np.linalg.norm(db,axis=1,keepdims=True),1e-8)
def english_offsets():
    import onnxruntime as ort
    from kokoro_onnx import Kokoro
    cfg=ort.SessionOptions();cfg.intra_op_num_threads=2;cfg.inter_op_num_threads=1
    folder=MODELS/'Kokoro82M_v1'
    tts=Kokoro.from_session(ort.InferenceSession(str(folder/'kokoro-v1.0.onnx'),cfg,providers=['CPUExecutionProvider']),str(folder/'voices-v1.0.bin'))
    result={}
    for cid,phrase in [('P07-05','and the hawk was there no excuse at all.'),('P10-05','and a kitten rests on his lap.'),('P11-04','and worshippers could buy a mummy to dedicate at a temple, as a prayer to the goddess.'),('P12-02','was auctioned in Liverpool, in England.')]:
        ref,_=tts.create(phrase,voice='af_heart',speed=.82,lang='en-us',sentence_pause=.3,clause_pause=.12)
        signal,_=sf.read(ROOT/f'audio/en/sentences/{cid}.wav')
        onset=np.flatnonzero(abs(ref)>.012)[0]
        target=spectrum(signal);template=spectrum(ref[max(0,onset-120):])
        cost=1-template@target.T
        prev=np.zeros(len(target)+1);origin=np.arange(len(target)+1)
        for row in cost:
            curr=np.full_like(prev,np.inf);start=origin.copy()
            for j in range(1,len(curr)):
                n=np.argmin((prev[j-1],prev[j]+.023,curr[j-1]+.023))
                curr[j]=row[j-1]+(prev[j-1],prev[j]+.023,curr[j-1]+.023)[n]
                start[j]=(origin[j-1],origin[j],start[j-1])[n]
            prev,origin=curr,start
        result[cid]=round(origin[np.argmin(prev)]*.01,3)
        assert .35<result[cid]<len(signal)/24000-.4,(cid,result[cid])
    return result
def japanese_offset(cid,token,occurrence=1):
    q=read(ROOT/f'audio/ja/sentences/{cid}.json')
    elapsed=q['prePhonemeLength'] if 'prePhonemeLength' in q else q['pre_phoneme_length']
    for part in q['accent_phrases']:
        text=''.join(m['text'] for m in part['moras'])
        if text.startswith(token):
            occurrence-=1
            if occurrence==0:return elapsed
        for m in [*part['moras'],part['pause_mora']]:
            if m:elapsed+=((m.get('consonant_length') or 0)+m['vowel_length'])/q['speed_scale']
    raise ValueError((cid,token))
def timeline(lang,en_offsets):
    wom14_timeline.ROOT=ROOT;wom14_timeline.content=content
    wom14_timeline.build(lang,holds={'P02':.9,'P06':.9,'P09':.9,'P13':1.5})
    dst=ROOT/lang
    (dst/f'deliverables/EP014_Oni_{lang}_v01_1080p30.srt').replace(dst/f'deliverables/EP017_SacredCats_{lang}_v01_1080p30.srt')
    master=read(dst/'records/master_timeline.json');shots=[];events=[]
    for seg in master['segments']:
        pid=seg['id'];keys=seg['visuals'] if pid!='P01' else ['C01-B']
        start=round(seg['start']*30) if pid!='P01' else 0
        def at(en,ja,inner=False,token=None,occ=1):
            match=en if lang=='en' else ja
            c=next(c for c in seg['cues'] if match in c['text'])
            offset=(en_offsets[c['id']] if lang=='en' else japanese_offset(c['id'],token,occ)) if inner else 0
            return (round((c['start']+offset)*30),match)
        cuts={};extra={}
        if pid=='P02':
            for i,pair in enumerate([('The first claim','一つめは'),('The second','二つめは'),('The third','三つめは')]):extra['light'+str(i)]=at(*pair)
        if pid=='P05':cuts['C04-A']=at('In the tomb','センネジェム')
        if pid=='P06':extra['stamp1']=at('The difference sounds small','小さな違い')
        if pid=='P07':
            cuts['C15-A']=at('Only for the ibis','ただし、トキ')
            cuts['C15-B']=at('and the hawk','ハヤブサ',True,'ハヤブサ')
        if pid=='P08':cuts['C16-W']=at('Even so','それでも')
        if pid=='P09':extra['stamp2']=at('But in the story','けれど、この目撃者')
        if pid=='P10':
            cuts['C11-A']=at('Some cats were','家族の一員')
            extra['lap']=at('and a kitten','イプイの膝',True,'イ',2) if lang=='en' else (round((next(c['start'] for c in seg['cues'] if 'イプイの膝' in c['text'])+japanese_offset('P10-05','ヒザニワ')-.25)*30),'イプイの膝')
            cuts['C14-A']=at('One Egyptian word','エジプトの言葉')
            extra['C09-B_1']=at('He says the cats','猫はブバスティス')
        if pid=='P11':
            cuts['C06-A']=at('Many of the cats examined','サッカラで調べ')
            cuts['C07-A']=at('and worshippers','人々はミイラ',True,'ヒトビトワ')
        if pid=='P12':
            cuts['C08-B']=(start+90,'P12 + 3.000s')
            cuts['C08-C']=at('In February','1890年2月')
            cuts['C08-D']=at('was auctioned','イギリスのリバプール',True,'イギリスノ')
        if pid=='P13':extra['stamp3']=at('And they honored','そして女神を')
        for k,(f,label) in {**cuts,**extra}.items():events.append(dict(key=k,frame=f,words=label,segment=pid))
        bounds=[start,*[cuts[k][0] for k in keys[1:]],round(seg['end']*30)]
        for k,a,b in zip(keys,bounds,bounds[1:]):shots.append(dict(key=k,segment=pid,start=a,end=b))
        brand={'P02':'opening','P15':'endcard'}.get(pid)
        if brand:
            a,b=master['brand_intervals'][brand];shots.append(dict(key=brand,segment=brand,start=round(a*30),end=round(b*30)))
    assert all(x['end']>x['start'] for x in shots) and all(a['end']==b['start'] for a,b in zip(shots,shots[1:]))
    save(dst/'records/shot_plan.json',shots);save(dst/'records/phrase_events.json',events)
if __name__=='__main__':
    if sys.argv[1]=='timeline':
        fn=ROOT/'records/en_midphrase_seconds.json'
        if not fn.exists():save(fn,english_offsets())
        for lang in ['en','ja']:timeline(lang,read(fn))
    else:
        for lang in ['en','ja']:audio(lang)
