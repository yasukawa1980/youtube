"""Time the approved EP021 shot changes to each language's own synthesized audio."""
import re
import sys
import wom20_timing as alignment
from wom21_voice import ROOT, EPISODE, read, save, voice

CUES = {
    'P01': [('title_off','Every December','毎年12月','')],
    'P02': [('preview1521','from the first trees','最初の木から','サイショ'),('preview1848','to the picture','一枚の絵まで','イチマイ')],
    'P03': [('family1843','In 1843','1843年','センハッピャク')],
    'P04': [('laurel','At the Roman New Year','ローマの新年には','')],
    'P06': [('1521','In 1521','1521年',''),('shillings','four shillings','4シリング','ヨンシリング'),('guard','to guard the trees','木を見張る','キオミハル'),('1605','A note dated to early 1605','1605年初め',''),('roses','hung with roses','色紙で切ったバラ','イロガミ')],
    'P07': [('1654','In a sermon printed in 1654','1654年に刊行',''),('tree','called the Christmas tree','クリスマスの木を','クリスマスノキオ'),('play',"child\'s play",'子どもの遊び','コドモノアソビ'),('december','The note from 1605','1605年の手記',''),('1774','1774','1774年に出た','センナナヒャク')],
    'P08': [('1800','At Windsor in 1800','1800年','')],
    'P09': [('1848','in December 1848','1848年12月','センハッピャク'),('family','the queen, the prince','女王と公と子ども',''),('1850','Two years later','2年後',''),('gone','But the title no longer named Windsor','題からウィンザーの名','ダイカラ'),('windsor','Windsor.','ウィンザーの名','ウィンザ'),('ornament','ornament in the queen','髪飾り','カミカザリ'),('moustache','moustache','口ひげ','クチヒゲ'),('star','star on his chest','胸の星','ムネノホシ')],
}
SHOTS = [
    [('T01-A',None)], [('intro',None)], [('T02-A',None)], [('T03-B',None)],
    [('T04-B',None)], [('selestat',None),('T06-B','1605')],
    [('T07-A',None),('T08-A','december')], [('T09-A',None)],
    [('london',None),('godeys','1850')], [('T12-A',None)], [('T13-D',None)], [('credits',None)]
]

def build(lang):
    alignment.ROOT = ROOT
    alignment.voice = voice
    alignment.timeline.ROOT = ROOT
    alignment.timeline.content = voice.content
    alignment.prior.ROOT = ROOT
    alignment.timeline.build(lang, holds={'P06':.9, 'P09':.9})
    folder = ROOT/lang
    old = folder/f'deliverables/EP014_Oni_{lang}_v01_1080p30.srt'
    old.replace(old.with_name(f'{EPISODE}_{lang}_v01_1080p30.srt'))
    gapfile=folder/'records/voice_gaps.json'
    gaps=read(gapfile)
    gaps['policy']='Native sentence pacing, 0.92s segment gaps rounded to 30fps. P06 and P09 hold at least 0.9s. 4s opening after P02.'
    save(gapfile,gaps)
    master = read(folder/'records/master_timeline.json')
    tts=alignment.model() if lang=='en' else None
    alignment.voice.REPLACEMENTS=read(ROOT/'records/approved_reading_corrections.json')
    alignment.voice.PHONEMES=read(ROOT/'records/english_phoneme_corrections.json')
    shots=[]; events=[]
    for seg,parts in zip(master['segments'], SHOTS, strict=True):
        pid=seg['id']
        start=0 if pid=='P01' else round(seg['start']*30)
        end=round(seg['end']*30)
        def event(key,f,words):
            events.append(dict(key=key,frame=f,seconds=f/30,segment=pid,words=words))
        for key,en,ja,kana in CUES.get(pid,[]):
            word=en if tts else ja
            cue=next(c for c in seg['cues'] if word in c['text'])
            dt=alignment.offset(cue,cue['text'].index(word),tts,kana)
            event(key,round((cue['start']+dt)*30),word)
            if key=='laurel':event('tertullian',round(cue['end']*30),'end of sentence')
        if pid=='P05':event('medieval',start,'segment start')
        if pid=='P06':event('selestat',start,'segment start')
        when={r['key']:r['frame'] for r in events}
        bounds=[start,*[when[ev] for k,ev in parts[1:]],end]
        for (key,_),a,b in zip(parts,bounds,bounds[1:]):
            shots.append(dict(key=key,segment=pid,start=a,end=b,frames=b-a))
        brand={'P02':'opening','P12':'endcard'}.get(pid)
        if brand:
            a,b=[round(t*30) for t in master['brand_intervals'][brand]]
            shots.append(dict(key=brand,segment=brand,start=a,end=b,frames=b-a))
    assert all(a['end']==b['start'] for a,b in zip(shots,shots[1:])) and shots[-1]['frames']==300
    save(folder/'records/shot_plan.json',shots)
    save(folder/'records/phrase_events.json',events)
    alignment.prior.audio(lang)
    for ext in ('wav','m4a'):
        p=folder/f'deliverables/EP017_audio_{lang}.{ext}'
        p.replace(p.with_name(p.name.replace('017','021')))
if __name__=='__main__':build(sys.argv[1])
