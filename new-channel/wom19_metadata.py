"""EP019 upload text, edition-specific credits and pronunciation review times."""
import re, shutil, sys
from wom19_voice import ROOT, ASSETS, read, save, voice
OUT=ROOT/'deliverables'
USED=['J01-D','J03-A','J04-D','J05-A','J07-B','J08-B','J11-B','J01-A2']
REFERENCES=[
 ('Chixiu Baizhang qinggui, fasc. 8, “Great Bell”. Muromachi printed edition, NDL WA6-58, frame 66.','『勅修百丈清規』巻八「大鐘」、室町刊本・国立国会図書館 WA6-58、66コマ。',ASSETS['J03-A']['source_page']),
 ('Da zhidu lun, fasc. 7.','『大智度論』巻七。','https://www.baus-ebs.org/sutra/fan-read/008/1509/007.htm'),
 ('Lang Ying, Qixiu leigao, fasc. 41, “Bell Sounds and Rosary Beads”, vol. 13, fol. 9v.','郎瑛『七修類稿』巻四十一「鐘聲數珠」、第十三冊、九丁裏。','https://archive.org/details/02095570.cn/page/n18/mode/1up'),
 ('Saitō Gesshin, Tōto saijiki (1838), fasc. 4, frames 24–27.','斎藤月岑『東都歳事記』巻四（1838）、24〜27コマ。','https://dl.ndl.go.jp/pid/14672670/1/27'),
 ('Metal Collection Order, Imperial Ordinance no. 835 (1941), National Archives of Japan.','金属類回収令、昭和16年勅令第835号、国立公文書館。','https://www.digital.archives.go.jp/file/145126'),
 ('Ishii Kenji (2001), p. 27, on the first broadcasts.','石井研士（2001）、p.27、年越しの放送。','https://www2.kokugakuin.ac.jp/ishii-rabo/data/pdf/200112.pdf#page=5'),
 ('Tanahashi Masamichi, “Joya no kane”, Ōme City Cultural Property News 182 (2002), p. 1.','棚橋正道「除夜の鐘」『青梅市文化財ニュース』182号（2002）、表面。','https://www.city.ome.tokyo.jp/uploaded/attachment/10268.pdf#page=1'),
 ('Urai Sachiko, “Edo no joya no kane ni tsuite”, Edo chōnin no kenkyū 6, pp. 299–323.','浦井祥子「江戸の除夜の鐘について」『江戸町人の研究』第六巻、pp.299–323。','https://crd.ndl.go.jp/reference/entry/index.php?id=1000042254&page=ref_view')]
INTROS={'en':"A Chinese monastery rule counts three rounds of thirty-six. A Buddhist treatise, a calendar and a Japanese play on words each offer a way to reach 108. Which explanation came first? Follow the number from a monastery’s daily bell to the radio broadcasts that let distant households hear the same stroke.",'ja':'朝夕の鐘を三十六回ずつ三度つく。中国の禅寺には、そう記した規則が残っています。煩悩、暦、四苦八苦という言葉遊び。どれも百八になりますが、最初の理由は分かるのでしょうか。寺の日課から、離れた家々に鐘の音を届けたラジオ放送までをたどります。'}
def clock(t):
    n=int(t);return f'{n//60}:{n%60:02}'
def make():
    m=read(ROOT/'en/records/master_timeline.json')
    credits=[]
    for k in USED:
        a=ASSETS[k];credits.append(f"## {k}　{a['title']}\n\n{a['catalog_title']} · {a['creator']} · {a['date']}\n\n{a['institution']} · {a['object_number']} · {a['rights']}\n\n{a['source_page']}\n\n{a['rights_url']}")
    (OUT/'EP019_source_credits.md').write_text('# Quiet Origins EP019 · Artwork and printed sources\n\n'+'\n\n'.join(credits)+'\n\nJ01-A2 is used only in thumbnail A.\n')
    voices='English narration · Kokoro / Heart (af_heart)\n日本語ナレーション · VOICEVOX:冥鳴ひまり\nMusic · QO_THEME_A02 / Suno'
    (OUT/'EP019_audio_README.txt').write_text(voices+'\n')
    for lang in ('en','ja'):
        en=lang=='en';s=read(ROOT/'records'/('content_en.json' if en else 'content.json'))
        ch=[]
        for chapter in s['chapters']:
            seg=next(x for x in m['segments'] if x['chapter']==chapter['id'])
            ch.append(clock(0 if seg['id']=='P01' else seg['start'])+' '+chapter['title'])
        refs=[(r[0] if en else r[1])+'\n'+r[2] for r in REFERENCES]
        imgs=[]
        for k in USED:
            a=ASSETS[k];thumb=k=='J01-A2'
            name=a['catalog_title'] if en and 'Metropolitan' in a['institution'] else a['title']
            museum=('Tokyo Fuji Art Museum' if thumb else 'National Diet Library Digital Collections' if a['institution']=='国立国会図書館' else a['institution']) if en else a['institution']
            usage=('Thumbnail only · ' if en else 'サムネのみ・') if thumb else ''
            rights=('original PDM, image CC0' if en else '原作品PDM・画像CC0') if thumb else ('CC0' if 'Metropolitan' in museum else 'Public Domain Mark')
            imgs.append(f"{usage}{name} · {museum}, {a['object_number']} ({rights})\n{a['source_page']}")
        body='\n\n'.join(['# '+s['title'],INTROS[lang],'\n'.join(ch),('Sources and further reading' if en else '出典・参考資料')+'\n'+'\n'.join(refs),('Image credits' if en else '素材クレジット')+'\n'+'\n'.join(imgs),'Voice · Kokoro / Heart (af_heart)\nMusic · QO_THEME_A02 / Suno'])+'\n\n---\n\n'+('Editor note. Japanese audio credit' if en else '投稿担当者用・日本語音声も公開する場合の追加クレジット')+' · VOICEVOX:冥鳴ひまり\n'
        assert len(body)<5000
        (OUT/f'EP019_upload_info_{lang}.md').write_text(body)
        for p in (ROOT/lang/'deliverables').glob('EP019*'):
            if p.suffix in ('.srt','.wav','.m4a'):shutil.copyfile(p,OUT/p.name)
EN={'Baizhang':'bˈaɪdʒɑːŋ','Song China':'sˈɔŋ','Kamakura':'kɑmˈɑkuɹɑ','Kyoto':'kjˈoʊtoʊ','Lang Ying':'lˈæŋ jˈɪŋ','shiku hakku':'ʃˈiːkuː hˈɑkkuː','ku':'kˈuː','Edo':'ˈɛdoʊ','Sensō-ji':'sˈɛnsoʊdʒiː','Asakusa':'ɑsˈɑkusɑ'}
JA={'勅修百丈清規':'チョクシュウヒャクジョオシンギ','宋':'ソオ','銘':'メエ','鎌倉時代':'カマクラジダイ','郎瑛':'ロオエイ','論書':'ロンショ','二十四節気':'ニジュウシセッキ','七十二候':'シチジュウニコウ','四苦八苦':'シクハック','「く」':'ク','「苦」':'ク','「九」':'ク','煩悩':'ボンノオ','年の瀬':'トシノセ','祓':'ハラエ','浅草寺':'センソオジ','境内':'ケイダイ','鋳た':'イタ','大晦日':'オオミソカ','108回':'ヒャクハチカイ','百八回':'ヒャクハチカイ','三十六回':'サンジュウロッカイ','十、':'ジュウ','九十八':'キュウジュウハチ','12と24と72':'ジュウニトニジュウヨントナナジュウニ','4かける9':'ヨンカケルキュウ','8かける9':'ハチカケルキュウ','1330年代':'センサンビャクサンジュウネンダイ','698年':'ロッピャクキュウジュウハチネン','16世紀':'ジュウロクセエキ','1927年から28年':'センキュウヒャクニジュウナナネンカラニジュウハチネン','2年後':'ニネンゴ','100年足らず':'ヒャクネンタラズ','市が立ち':'イチガタチ','百八':'ヒャクハチ'}
def listening(lang):
    import wom18_listening as align
    align.ROOT=ROOT
    tts=None
    if lang=='en':
        import onnxruntime as ort
        from kokoro_onnx import Kokoro
        opt=ort.SessionOptions();opt.intra_op_num_threads=2;opt.inter_op_num_threads=1
        m=voice.MODELS/'Kokoro82M_v1'
        tts=Kokoro.from_session(ort.InferenceSession(str(m/'kokoro-v1.0.onnx'),opt,providers=['CPUExecutionProvider']),str(m/'voices-v1.0.bin'))
    rows=[]
    for seg in read(ROOT/lang/'records/master_timeline.json')['segments']:
        for c in seg['cues']:
            for term,pat in (EN if tts else JA).items():
                rx=r'\b'+re.escape(term)+r'\b' if tts else re.escape(term)
                for match in re.finditer(rx,c['text'],re.I):
                    pos=match.start()/len(c['text'])
                    offset=align.en_offset(tts,c['id'],pat,pos) if tts else align.ja_offset(c['id'],pat,pos)
                    rows.append(dict(term=term,seconds=c['start']+offset,sentence=c['id']))
    rows.sort(key=lambda x:x['seconds']);save(ROOT/lang/'records/word_locators.json',rows)
    corr=read(ROOT/'records/approved_reading_corrections.json')[lang]
    (OUT/f'EP019_pronunciation_{lang}.txt').write_text('Quiet Origins EP019 · '+lang+'\n語頭の推定時刻（'+('同じKokoro音素で再合成した音声と実音声の照合' if tts else 'VOICEVOXのモーラ長・速度・休止に基づく')+'）\n\n'+'\n'.join(f"{clock(r['seconds'])}　{r['seconds']:.3f} s　{r['sentence']}　{r['term']}" for r in rows)+'\n\n読み上げ入力の置換\n'+'\n'.join(f'{a} → {b}' for a,b in corr.items())+'\n')
if __name__=='__main__':
    if len(sys.argv)==1:make()
    else:listening(sys.argv[1])
