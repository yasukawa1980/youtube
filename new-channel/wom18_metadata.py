"""Bilingual descriptions, artwork credits and listening locators for EP018."""
import re,shutil
from wom18_voice import ROOT,HERE,ASSETS,voice,read
from wom18_readings import ENGLISH,JAPANESE
from wom15_metadata import stamp

SOURCES=[
 ('Diodorus of Sicily, Library of History, V.30 (Basel Latin edition, 1559), p. 144','H10-A'),
 ("Njáls saga, ch. 30, translated by G. W. Dasent","https://www.gutenberg.org/cache/epub/17919/pg17919-images.html"),
 ('Saga of Saint Olaf, ch. 216 (as numbered in Du Chaillu, 1889), The Viking Age II, p. 106','H11-A'),
 ("Esaias Tegnér, Frithiof’s Saga (1825), canto 24; English translation by W. L. Blackley (1871), p. 176",'H08-H'),
 ('Börsenblatt für den Deutschen Buchhandel, no. 279 (30 November 1889), p. 6450','H09-X'),
 ('Neue Illustrirte Zeitung, 6 August 1876, no. 32','H13-C'),
 ('Museum of Cultural History, University of Oslo · Gjermundbu helmet (C27317)','https://www.vikingtidsmuseet.no/english/viking-age/power-and-weapons/the-gjermundbu-helmet.html'),
 ('National Museum of Denmark · Veksø helmets (B13552–B13553)','https://samlinger.natmus.dk/do/asset/2061'),
 ('National Museum of Denmark · Vinkler på vikingetiden, p. 14','https://natmus.dk/fileadmin/user_upload/Editor/natmus/undervisning/dokumenter/Vinkler_paa_vikingetiden_Vikingeantologi_undervisning.pdf#page=15'),
 ('Swedish History Museum · Lindby figure','https://historiska.se/besok-oss/se-vikingaforemal-pa-riktigt/'),
 ('H. Vandkilde et al. (2022), Viksø helmet deposition, pp. 136–137','https://pure.au.dk/portal/files/333328219/10.1515_pz_2021_2012.pdf#page=7'),
 ('S. L. Albris, Ritual Performance in the Viking Age, fig. 6','https://en.unipress.dk/media/caapcoon/ritual-performance-in-the-viking-age_open-access.pdf#page=26'),
 ('R. Frank, The Invention of the Viking Horned Helmet','https://ingebretsens-blog.com/wp-content/uploads/2018/07/51267328-frank-invention-of-horned-helmet.pdf')]
CREDIT='Nationalmuseum, Stockholm · Statens Museum for Kunst · Biodiversity Heritage Library / Internet Archive · Library of Congress / Internet Archive (Public Domain)\nUniversitätsbibliothek Basel / e-rara · SLUB Dresden · Österreichische Nationalbibliothek / ANNO (Public Domain Mark)'
INTRO={'en':"The helmet found at Gjermundbu has a rounded iron cap and a guard for the eyes and nose. Where did the familiar pair of horns come from? Bronze finds, a line of poetry and an 1876 opera costume tell different parts of the story.",'ja':'ノルウェーのイェルムンブーで見つかった鉄の兜には、丸い鉢と目や鼻を守る覆いがあります。では、おなじみの二本の角はどこから来たのでしょう。青銅の出土品、詩の一節、1876年のオペラ衣装を順にたどります。'}
JA_TERMS='イェルムンブー ヴェクスー グレーヴェンスヴェンゲ トルスルンダ オーセベリ リンディスファーネ リンドビ ニャール グンナル 聖オーラヴ ディオドロス ガリア人 テグネール フリチョフ マルムストレーム バイロイト ニーベルング デプラー ワルキューレ フンディング ニーリング 頭覆い 泥炭 四足獣 一対 鉢 角 兜 献立表 8世紀 11世紀 1943年 1942年 1779年 紀元前900年ごろ 西暦600年ごろ 1,700年ほど 1876年8月 1880年代 約20年 およそ800年'.split()
EN_TERMS=list(ENGLISH)+['Lindby','Saint Olaf','Lindisfarne','Gauls','Hunding']
def make():
    out=ROOT/'deliverables';m=read(ROOT/'en/records/master_timeline.json')
    credits=['# Quiet Origins EP018 · Artwork and printed sources']
    for k,a in ASSETS.items():
        credits.append(f"## {k}　{a['title']}\n\n{a['creator']} · {a['date_and_evidence']}\n\n{a['institution']} · {a['accession']} · {a['rights']}\n\n{a['object_url']}\n\n{a['rights_url']}")
    (out/'EP018_source_credits.md').write_text('\n\n'.join(credits)+'\n')
    (out/'EP018_audio_README.txt').write_text('Quiet Origins EP018\nEnglish voice: Kokoro / Heart (af_heart)\n日本語の声: VOICEVOX:冥鳴ひまり\nMusic: QO_THEME_A02 / Suno\n')
    for lang in ('en','ja'):
        en=lang=='en';script=voice.content(lang);timeline=read(ROOT/lang/'records/master_timeline.json')
        chapters=[]
        for ch in script['chapters']:
            sg=next(s for s in m['segments'] if s['chapter']==ch['id'])
            chapters.append(stamp(0 if sg['id']=='P01' else sg['start'])+' '+ch['title'])
        refs=[]
        for name,ref in SOURCES:
            if not en and ref=='H11-A':name='『聖オーラヴのサガ』216章（1889年刊本の章番号）・Du Chaillu, The Viking Age 第II巻 p.106'
            refs.append(name+'\n'+(ASSETS[ref]['object_url'] if ref in ASSETS else ref))
        title='Did Vikings Really Wear Horned Helmets?' if en else 'バイキングは本当に角のある兜をかぶっていたのか'
        body='\n\n'.join(['# '+title,INTRO[lang],'\n'.join(chapters),('Sources and references' if en else '出典・参考資料')+'\n'+'\n\n'.join(refs),('Image credits' if en else '素材クレジット')+'\n'+CREDIT,'Voice: Kokoro / Heart (af_heart)\nMusic: QO_THEME_A02 / Suno.'])
        assert len(body)<5000 and '216' in body
        (out/f'EP018_upload_info_{lang}.md').write_text(body+'\n\n---\n\n'+('Editor note. Credit both voices if publishing the Japanese audio.' if en else '投稿担当者用。日本語音声を公開する場合は、英日両方の概要欄に両方の声を記載。')+' Kokoro / Heart (af_heart) · VOICEVOX:冥鳴ひまり\n')
        rows=['Quiet Origins EP018 · '+lang,'試聴時刻は該当語を含む文の頭。字幕の表記は承認台本のまま。','']
        for term in dict.fromkeys(EN_TERMS if en else JA_TERMS):
            for seg in timeline['segments']:
                for c in seg['cues']:
                    hit=(re.search(r'\b'+re.escape(term)+r'\b',c['text'],re.I) if en else term in c['text'])
                    if hit:rows.append(f"{stamp(c['start'])}   {c['start']:.3f}s   {c['id']}   {term}　{c['text']}")
        corr=read(ROOT/'records/approved_reading_corrections.json')[lang]
        rows+=['','読み上げ入力の置換',*[f'{a} → {b}' for a,b in corr.items()]]
        if not en:
            rows+=['','VOICEVOXの合成クエリ（全70文）']
            for sg in timeline['segments']:
                for c in sg['cues']:rows.append(c['id']+'  '+read(ROOT/f"audio/ja/sentences/{c['id']}.json")['kana'])
        (out/f'EP018_pronunciation_{lang}.txt').write_text('\n'.join(rows)+'\n')
        for p in (ROOT/lang/'deliverables').glob('EP018*'):
            if p.suffix in ('.m4a','.wav','.srt'):shutil.copy2(p,out/p.name)
if __name__=='__main__':make()
