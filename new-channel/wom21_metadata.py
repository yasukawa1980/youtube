"""Chapter marks, credits, and native narration audition indices for EP021."""
import re
import shutil
import sys
from wom21_voice import ROOT,read,save,voice
from wom21_timing import alignment
from wom21_graphics import REQUEST,NOTES
OUT=ROOT/'deliverables'
INTROS={
 'en':'A town paid a forester four shillings to guard its trees. Nearly three centuries later, a London engraving showed a royal family around one. Follow the Christmas tree from the records of Alsace to a picture redrawn for American homes.',
 'ja':'森番に支払われた4シリングから、ウィンザー城の一家を描いた版画まで。アルザスの会計簿や手記に残る木の姿と、アメリカで描き直されたクリスマスの絵をたどります。'}
def tc(t):return f'{int(t)//60}:{int(t)%60:02d}'
def make():
    master=read(ROOT/'en/records/master_timeline.json')
    voices='English narration · Kokoro / Heart (af_heart)\n日本語ナレーション · VOICEVOX:冥鳴ひまり\nMusic · QO_THEME_A02 / Suno'
    (OUT/'EP021_audio_README.txt').write_text(voices+'\n')
    refs=next(x for x in REQUEST.splitlines() if x.startswith('- 概要欄の出典：')).split('：',1)[1].split('。参照')[0].replace('*','').split('；')
    refs+=['The Kalends of January, pp. 173–218, note 51.','Christophe Chaguinian (ed.), The Jeu d’Adam: MS Tours 927 and the Provenance of the Play, pp. 30–31.',
          'Lays Farra, pp. 49, 52–54, 94.','Frederike Middelhoff, pp. 254–256.']
    assetnotes=[];short={'en':[],'ja':[]}
    for a in read(ROOT/'records/source_assets.json'):
        title=a['title']+(' (thumbnail)' if a['id']=='T01-B' else '')
        if a['id']=='T01-B':
            captions=['Joseph Scholz, Noel / Christmas / Weihnachten, 1829–1880 (thumbnail) — Rijksmuseum (PDM)','Joseph Scholz社刊《Noel / Christmas / Weihnachten》1829〜1880年（サムネ）']
        else:captions=NOTES[a['id']].split('｜')
        for lang,caption in zip(('en','ja'),captions):
            licence=(' · '+a['institution']+' · '+a['rights']) if lang=='ja' or a['id']=='T07-A' else ''
            short[lang].append(caption+licence+'\n'+a['object_url'])
        assetnotes.append(f"## {a['id']}　{title}\n\n{a['artist']} · {a['date']} · {a['institution']} · {a['accession']}\n\n{a['rights']}\n\n{a['object_url']}\n\n{a['rights_evidence']}")
    (OUT/'EP021_source_credits.md').write_text('# Quiet Origins EP021 · Image credits\n\n'+'\n\n'.join(assetnotes)+'\n')
    for lang in ('en','ja'):
        script=voice.content(lang);chapters=[]
        for ch in script['chapters']:
            seg=next(s for s in master['segments'] if s['chapter']==ch['id'])
            chapters.append(tc(seg['start'] if seg['id']!='P01' else 0)+' '+ch['title'])
        body='\n\n'.join(['# '+script['title'],INTROS[lang],'\n'.join(chapters),
            ('Sources and further reading' if lang=='en' else '出典・参考資料')+'\n'+'\n'.join(refs),
            ('Image credits' if lang=='en' else '素材クレジット')+'\n'+'\n'.join(short[lang]),voices])+'\n'
        assert len(body)<5000
        (OUT/f'EP021_upload_info_{lang}.md').write_text(body)
        for p in (ROOT/lang/'deliverables').glob('EP021*'):
            if p.suffix in ('.srt','.wav','.m4a'):shutil.copyfile(p,OUT/p.name)

JA=dict(zip(
 '常緑 異教 戸口 月桂樹 着想 森番 聖トマスの日 色紙 金色の箔 説教者 妃 大きな桶 髪飾り 胸の星の章 ルター アルザス セレスタ ストラスブール ダンハウアー ゲーテ シャーロット ジョージ3世 ウィンザー ヴィクトリア アルバート イラストレイテッド・ロンドン・ニュース ゴーディーズ・レディーズ・ブック 1521年 1605年 1654年 1774年 1800年 1843年 1848年 16世紀と17世紀 300年 4シリング'.split(),
 'ジョオリョク イキョオ トグチ ゲッケエジュ チャクソオ モリバン セイトマスノヒ イロガミ キンイロノハク セッキョオシャ キサキ オオキナオケ カミカザリ ムネノホシノショオ ルタア アルザス セレスタ ストラスブウル ダンハウアア ゲエテ シャアロット ジョオジサンセエ ウィンザア ビクトリア アルバアト イラストレイテッドロンドンニュウス ゴオディイズレディイズブック センゴヒャクニジュウイチネン センロッピャクゴネン センロッピャクゴジュウヨネン センナナヒャクナナジュウヨネン センハッピャクネン センハッピャクヨンジュウサンネン センハッピャクヨンジュウハチネン ジュウロクセエキトジュウナナセエキ サンビャクネン ヨンシリング'.split(),strict=True))
EN="Alsace Sélestat Strasbourg Dannhauer Goethe Godey's yew shillings Rhine Luther Charlotte Albert Victoria Windsor 1521 1605 1654 1774 1800 1843 1848".split()+['Johann Conrad','George the Third']
def listening(lang):
    alignment.ROOT=ROOT
    alignment.voice=voice
    voice.REPLACEMENTS=read(ROOT/'records/approved_reading_corrections.json')
    voice.PHONEMES=read(ROOT/'records/english_phoneme_corrections.json')
    tts=alignment.model() if lang=='en' else None
    rows=[]
    for seg in read(ROOT/lang/'records/master_timeline.json')['segments']:
        for c in seg['cues']:
            for term in EN if tts else JA:
                pattern=r'\b'+re.escape(term)+r'\b' if tts else ('(?<!王)' if term=='妃' else '')+re.escape(term)
                for m in re.finditer(pattern,c['text'],re.I):
                    kana=JA.get(term,'')
                    if not tts:
                        q=read(ROOT/f"audio/ja/sentences/{c['id']}.json")
                        moras=''.join(mora['text'] for phrase in q['accent_phrases'] for mora in phrase['moras'])
                        if kana not in moras:
                            alternatives={'聖トマスの日':['セエトマスノヒ'],'妃':['ヒ']}
                            kana=next((alt for alt in alternatives.get(term,[]) if alt in moras),kana)
                        assert kana in moras,(term,kana,moras)
                    t=c['start']+alignment.offset(c,m.start(),tts,kana)
                    assert c['start']<=t<c['end']
                    rows.append(dict(term=term,sentence=c['id'],seconds=round(t,3),reading=kana or voice.REPLACEMENTS['en'].get(term,term)))
    assert {r['term'] for r in rows}==set(EN if tts else JA)
    rows.sort(key=lambda r:r['seconds'])
    save(ROOT/lang/'records/word_locators.json',rows)
    lines=[f"{tc(r['seconds'])}　{r['seconds']:.3f}s　{r['sentence']}　{r['term']}　{r['reading']}" for r in rows]
    (OUT/f'EP021_pronunciation_{lang}.txt').write_text('Quiet Origins EP021 · 本人試聴用\n'+('英語は同じ声の区間末尾との音響照合による語頭の推定時刻。' if tts else '日本語は最終合成のモーラ長と休止による語頭の推定時刻。')+'\n\n'+'\n'.join(lines)+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:listening(sys.argv[1])
    else:make()
