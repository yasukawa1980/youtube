"""Upload descriptions, selected artwork credits and recording-based audition times."""
import re,shutil,sys
from wom20_voice import ROOT,ASSETS,read,save,voice
from wom20_timing import model,offset
OUT=ROOT/'deliverables'
USED='M01-B M03-A M03-B M04-A M05-A M05-B M06-A M07-A M09-A M10-A M11-A M12-B M01-C'.split()
REFERENCES=[
'Gospel of Matthew 2:1–12. Erasmus, Novum Instrumentum omne, Basel, 1516, pp. 3–4. King James Version, 1611. Luke 2:8–20.',
'Herodotus, Histories 1.107–108.',
'Origen, Homilies on Genesis 14.3 (Latin translation by Rufinus).',
'Psalm 72:10–11. Isaiah 60:3, 6.',
'Tertullian, Against Marcion III.13.',
'Excerpta Latina Barbari, Bibliothèque nationale de France, lat. 4884, fol. 51v.',
'Agnellus of Ravenna, Liber pontificalis ecclesiae Ravennatis 88.',
'Solomon of Basra, The Book of the Bee 39.',
'Raffaele Garrucci, Storia della arte cristiana (1873–1879), pls. LVIII.2, XXXVI.1 and CCCXI.4.',
'Cologne Cathedral, Die Heiligen Drei Könige and Dreikönigenschrein (online collection). https://www.koelner-dom.de/kunstwerke/dreikoenigenschrein',
'J. Paul Getty Museum, Balthazar: A Black African King in Medieval and Renaissance Art (exhibition).',
'Oxford Classical Dictionary, “magus” (online edition).']
INTROS={'en':"Matthew describes travellers from the east, a house, and three gifts. Where did the crowns and names come from? A Greek printed Gospel, Roman catacomb drawings and a medieval chronicle let us follow those details as they enter the story.",'ja':'東から来た旅人たちが家を訪れ、三つの贈り物をささげる。マタイが伝える訪問に、冠と名前はいつ加わったのでしょう。1516年のギリシャ語刊本、ローマの地下墓地の壁画を写した図版、ラテン語の年代記を手がかりにたどります。'}
SHORT={'M05-A':'Two magi, catacomb of Saints Peter and Marcellinus','M05-B':'Four magi, catacomb of Domitilla','M06-A':'Sarcophagus of Isaac, Ravenna'}
def tc(t):
    return f'{int(t)//60}:{int(t)%60:02d}'
def make():
    master=read(ROOT/'en/records/master_timeline.json')
    voices='English narration · Kokoro / Heart (af_heart)\n日本語ナレーション · VOICEVOX:冥鳴ひまり\nMusic · QO_THEME_A02 / Suno'
    (OUT/'EP020_audio_README.txt').write_text(voices+'\n')
    assets=[];notes=[]
    for k in USED:
        rec=ASSETS[k];title=SHORT.get(k,rec['title']);rights=rec['rights']
        author='Titian and Workshop' if k=='M11-A' else rec['creator']
        use=' (thumbnail)' if k=='M01-C' else ''
        assets.append(f"{title}{use} · {rec['date']} · {rec['institution']} ({'CC0' if 'CC0' in rights else 'PDM'})\n{rec['source_page']}")
        notes.append(f"## {k}{use}　{title}\n\n{author} · {rec['date']} · {rec['institution']} · {rec['object_number']}\n\n{rights}\n\n{rec['source_page']}\n\n{rec['rights_url']}")
    (OUT/'EP020_source_credits.md').write_text('# Quiet Origins EP020 · Image credits\n\n'+'\n\n'.join(notes)+'\n')
    for lang in ('en','ja'):
        en=lang=='en';script=voice.content(lang);ch=[]
        for c in script['chapters']:
            seg=next(s for s in master['segments'] if s['chapter']==c['id'])
            ch.append(tc(seg['start'] if seg['id']!='P01' else 0)+' '+c['title'])
        body='\n\n'.join(['# '+script['title'],INTROS[lang],'\n'.join(ch),('Sources and further reading' if en else '出典・参考資料')+'\n'+'\n'.join(REFERENCES),('Image credits' if en else '素材クレジット')+'\n'+'\n'.join(assets),voices])+'\n'
        assert len(body)<5000
        (OUT/f'EP020_upload_info_{lang}.md').write_text(body)
        for p in (ROOT/lang/'deliverables').glob('EP020*'):
            if p.suffix in ('.srt','.wav','.m4a'):shutil.copyfile(p,OUT/p.name)

JA=dict(zip('乳香 没薬 博士 降誕 地下墓地 詩編 携え 崇められた 綴り 聖遺物箱 遺骨 東方 幼子 3世紀 13世紀 3世紀の初め 10世紀 9世紀 12世紀 1164年 ヘロドトス オリゲネス テルトゥリアヌス シェバ ラヴェンナ バルタザール メルキオール カスパール ケルン ミラノ ベツレヘム ヘロデ'.split(),'ニュウコオ モツヤク ハカセ コオタン チカボチ シヘン タズサエ アガメラレタ ツズリ セエイブツバコ イコツ トオホオ オサナゴ サンセエキ ジュウサンセエキ サンセエキノハジメ ジュッセエキ キュウセエキ ジュウニセエキ センヒャクロクジュウヨネン ヘロドトス オリゲネス テルトゥリアヌス シェバ ラベンナ バルタザアル メルキオオル カスパアル ケルン ミラノ ベツレヘム ヘロデ'.split(),strict=True))
EN='magi Herod Herodotus Origen Tertullian Sheba Syriac Ravenna Balthassar Melchior Gaspar Cologne Bethlehem Milan'.split()
def listening(lang):
    en=lang=='en';tts=model() if en else None
    voice.REPLACEMENTS=read(ROOT/'records/approved_reading_corrections.json')
    voice.PHONEMES=read(ROOT/'records/english_phoneme_corrections.json')
    rows=[]
    for seg in read(ROOT/lang/'records/master_timeline.json')['segments']:
        for c in seg['cues']:
            for term in EN if en else JA:
                pattern=r'\b'+term+r'\b' if en else (r'(?<!\d)' if term[0].isdigit() else '')+term
                for m in re.finditer(pattern,c['text'],re.I):
                    kana=JA.get(term,'')
                    t=c['start']+offset(c,m.start(),tts,kana)
                    assert c['start']<=t<c['end']
                    rows.append(dict(term=term,sentence=c['id'],seconds=round(t,3),reading=kana if kana else voice.REPLACEMENTS[lang].get(term,term)))
    assert set(r['term'] for r in rows)==set(EN if en else JA)
    rows.sort(key=lambda r:r['seconds'])
    save(ROOT/lang/'records/word_locators.json',rows)
    text='\n'.join(f"{tc(r['seconds'])}　{r['seconds']:.3f}s　{r['sentence']}　{r['term']}　{r['reading']}" for r in rows)
    (OUT/f'EP020_pronunciation_{lang}.txt').write_text('Quiet Origins EP020 · 本人試聴用\n'+('英語は最終音声と同じ声で語以降を合成し、末尾を合わせて語頭を推定。' if en else '日本語はVOICEVOX合成時のモーラ、話速、休止から求めた語頭。右端は合成クエリの読み。')+'\n\n'+text+'\n')
if __name__=='__main__':
    if len(sys.argv)>1:listening(sys.argv[1])
    else:make()
