"""Publication copy, image credits, pronunciation table and bilingual review notes."""
from pathlib import Path
import re,shutil
from wom17_voice import ROOT,HERE,read,content
from wom17_art import ASSETS
from wom17_readings import EN,JA
from wom15_metadata import stamp

EN_TERMS=['Bastet','Bubastis','Sekhmet','sistrum','Heliopolis','Ra','Sennedjem','Herodotus','ibis','Diodorus','Ipuy','miu','Saqqara','Beni Hasan']
JA_TERMS='バステト ブバスティス セクメト シストルム ヘリオポリス ラー センネジェム ヘロドトス トキ ディオドロス イプイ ミウ サッカラ ベニ・ハサン 喪 眉 雌ライオン 雄猫 伝本 償い 古王国時代 紀元前1千年紀 紀元前5世紀 約4世紀のち 1888年 1890年2月 19トン半'.split()
SOURCES=[('Herodotus, Histories II.65–67','C09-C'),('Diodorus of Sicily, Library of History I.83','C10-A'),('Book of the Dead, Spell 17 (Budge, The Papyrus of Ani II, 1913), p.390','C05-A'),('W. M. Conway, “The Cats of Ancient Egypt”, English Illustrated Magazine (1889), p.253','C08-B'),('“Mummified Cats”, Hall’s Journal of Health (1890), pp.88–89','C08-C')]
def make():
    out=ROOT/'deliverables';out.mkdir(exist_ok=True)
    research=(HERE/'research/wom17_原典訳文_20261130.md').read_text()
    links=re.findall(r'\[([^\]]+)\]\((https?://(?:[^()\s]|\([^()]*\))+)\)',research)
    refs=[name+'\n'+ASSETS[k]['page'] for name,k in SOURCES]
    for name,label in [('W. A. Herdman (1890), Proceedings and Transactions of the Liverpool Biological Society 4, p.95','原頁 p.95'),('W. Van Neer, B. De Cupere & C. Ottoni, Table 3','Van Neer, De Cupere'),('P. L. Armitage & J. Clutton-Brock (1981)','Armitage & Clutton-Brock'),('E. Teeter (2003), p.92','Teeter p.92'),('C. Elliott (2017), p.40','論文 p.40')]:
        refs.append(name+'\n'+next(url for title,url in links if label in title))
    credits=[]
    from wom17_art import MANIFEST
    for k,a in {**ASSETS,"C01-A":MANIFEST["C01-A"]}.items():
        credits.append(' · '.join([k,a['title'],a['artist'],a['date'],a['museum'],a['accession'],a['rights'],('substantially restored (museum note)｜館の注記：大幅な復元を含む' if k=='C11-A' else 'thumbnail A' if k=='C01-A' else '')])+'\n'+a['page']+'\n'+a['terms'])
    (out/'EP017_source_credits.md').write_text('# Quiet Origins EP017\n\n'+'\n\n'.join(credits)+'\n')
    audio='English voice: Kokoro / Heart (af_heart)\n日本語の声: VOICEVOX:冥鳴ひまり\nMusic: QO_THEME_A02 / Suno'
    (out/'EP017_audio_README.txt').write_text('Quiet Origins EP017\n\n'+audio+'\n')
    m_en=read(ROOT/'en/records/master_timeline.json')
    for lang in ('en','ja'):
        c=content(lang);en=lang=='en';m=read(ROOT/lang/'records/master_timeline.json')
        chapters=[]
        for chapter in c['chapters']:
            sg=next(x for x in m_en['segments'] if x['chapter']==chapter['id'])
            chapters.append(stamp(0 if sg['id']=='P01' else sg['start'])+' '+chapter['title'])
        intro=("A bronze cat, a witness to a crowd in Egypt, and an 1890 auction in Liverpool tell three different stories. Follow the objects and the written records to see what it meant for a cat to be sacred." if en else '一体の青銅の猫、エジプトで群衆を目撃した書き手、そして1890年のリバプールの競売。残された器物と記録から、猫が神聖な動物だったとはどういうことかをたどります。')
        image='The Metropolitan Museum of Art (Open Access, CC0) · The Cleveland Museum of Art (CC0) · Wellcome Collection (Public Domain Mark)\nInternet Archive (individual item rights) · Google Books (Public domain) · U.S. National Library of Medicine / PubMed Central (CC0) · Universität Würzburg, Martin von Wagner Museum (photo: Marc Philipp Wahl, Public Domain Mark).'
        body='\n\n'.join(['# '+c['title'],intro,'\n'.join(chapters),('Sources and references' if en else '出典・参考資料')+'\n'+'\n\n'.join(refs),('Image credits' if en else '素材クレジット')+'\n'+image,'Voice: Kokoro / Heart (af_heart)\nMusic: QO_THEME_A02 / Suno.'])
        assert len(body)<5000 and 'Ta-miu' not in body
        (out/f'EP017_upload_info_{lang}.md').write_text(body+'\n\n---\n\n'+('Editor note. If publishing the Japanese audio, credit both voices in both descriptions.' if en else '投稿担当者用メモ。日本語音声を公開するときは、英日の両概要欄に両方の声を記載。')+' Kokoro / Heart (af_heart) · VOICEVOX:冥鳴ひまり\n')
        txt=['Quiet Origins EP017 · '+lang,'本人試聴用。該当する文の頭からの時刻。','']
        for term in EN_TERMS if en else JA_TERMS:
            for seg in m['segments']:
                for cue in seg['cues']:
                    pattern=r'\b'+re.escape(term)+r'\b'
                    present=re.search(pattern,cue['text'],re.I) if en else term in cue['text']
                    if present:
                        txt.append(f"{stamp(cue['start'])}  {cue['start']:.3f}s  {cue['id']}  {term}  /  {cue['text']}")
        txt+=['','初回の合成から変更した読み上げ入力',*[a+' → '+b for a,b in (EN if en else JA).items()]]
        if not en:
            txt+=['','合成時の読み（VOICEVOXの最終クエリ）']
            for seg in m['segments']:
                for cue in seg['cues']:
                    if any(t in cue['text'] for t in JA_TERMS):
                        query=read(ROOT/f"audio/ja/sentences/{cue['id']}.json")
                        txt.append(cue['id']+'  '+query['kana'])
        (out/f'EP017_pronunciation_{lang}.txt').write_text('\n'.join(txt)+'\n')
        for f in (ROOT/lang/'deliverables').glob('EP017*'):
            if f.suffix in {'.wav','.m4a','.srt'}:shutil.copy2(f,out/f.name)
    for path in (HERE/'サムネ確認用/wom17').glob('wom17_サムネ*.jpg'):shutil.copy2(path,out/path.name)
if __name__=='__main__':make()
