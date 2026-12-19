"""Bilingual labels and evidence cards on the series paper palette."""

from wom15_boards import INK, PAPER, RULE, SOFT, Plate
from wom22_voice import ASSETS

TITLE = 'WHY IS THERE NO CAT IN THE CHINESE ZODIAC?｜十二支に、なぜ猫がいないのか'
JA_TITLES = {
    'Z01-A': '虚谷《猫と蝶》', 'Z01-B': '《二匹の子猫》',
    'Z01-C': '歌川国芳《其まま地口 猫飼好五十三疋》下',
    'Z02-A': '《三匹の鼠と宝船》', 'Z02-C': '《牧童と水牛》',
    'Z03-A': '《十二支の陶俑》', 'Z03-C': '《玉の十二支》', 'Z04-B': '《甲骨片》',
    'Z06-A': '《鹿と松》', 'Z06-D': '韓幹《照夜白》', 'Z06-C': '趙孟頫《二羊図》',
    'Z07-C': '『論衡』巻二十三「言毒」', 'Z07-B': '『論衡』巻三「物勢」',
    'Z08-A': '《花唐草と十二支の鏡》', 'Z09-A': '《武装騎馬俑》',
    'Z10-A': '《ベンガルヤマネコ（アムール系）》', 'Z12-C': '歌川広重《武蔵 金沢の満月》',
    'Z01-D': '月岡芳年《猫をじゃらす》',
}
JA_DATES = {
    'Z01-A': '19世紀', 'Z01-B': '制作年不詳', 'Z01-C': '1847〜1850年',
    'Z02-A': '1816年・子年', 'Z02-C': 'おそらく15世紀', 'Z03-A': '唐・8世紀',
    'Z03-C': '清・18〜19世紀', 'Z04-B': '商・紀元前1600〜1046年ごろ',
    'Z06-A': '19世紀', 'Z06-D': '750年ごろ', 'Z06-C': '元・1300年ごろ',
    'Z07-C': '1748年序の刊本', 'Z07-B': '1748年序の刊本',
    'Z08-A': '6世紀末〜7世紀初め', 'Z09-A': '6世紀', 'Z10-A': '1871年',
    'Z12-C': '1857年', 'Z01-D': '1888年',
}
JA_MUSEUMS = {
    'The Metropolitan Museum of Art': 'メトロポリタン美術館',
    'Princeton University Art Museum': 'プリンストン大学美術館',
    'Rijksmuseum': 'アムステルダム国立美術館',
    'Smithsonian National Museum of Asian Art': 'スミソニアン国立アジア美術館',
    '国立国会図書館': '国立国会図書館',
    'Cleveland Museum of Art': 'クリーブランド美術館',
    'Natural History Museum Library, London ／ Biodiversity Heritage Library': 'ロンドン自然史博物館図書館／BHL',
}
SHORT_EN = {
    'Z01-C': 'Utagawa Kuniyoshi, Cats for the Fifty-three Stations of the Tōkaidō (lower sheet)',
    'Z06-C': 'Zhao Mengfu, Sheep and Goat',
    'Z07-C': 'Lunheng, Book 23, Yandu',
    'Z07-B': 'Lunheng, Book 3, Wushi',
    'Z10-A': 'Felis euptilura, Proceedings of the Zoological Society of London, pl. LXXVI',
}
QUALIFIERS = {
    'Z02-A': 'New Year print — not an illustration of the race｜正月の摺物・競走の挿絵ではない',
    'Z02-C': 'Not an illustration of the race｜競走の挿絵ではない',
    **dict.fromkeys(('Z06-A', 'Z06-D', 'Z06-C'), 'A later painting｜後の時代の絵'),
    'Z09-A': 'Not a portrait of Yuwen Hu｜宇文護の像ではない',
    'Z10-A': 'Leopard cat (Amur form), 1871 — not a specimen from the study｜ベンガルヤマネコ（アムール系）の図・研究の標本ではない',
}
CARDS = {
    'D_card_tomb': [
        ('start', 'SHUIHUDI, CENTRAL CHINA｜睡虎地・中国中部'),
        ('buried', 'BURIED AROUND 217 BC｜紀元前217年ごろの墓'),
        ('almanac', 'AN ALMANAC ON BAMBOO STRIPS｜竹の札に書かれた日書'),
        ('thief', 'WHAT DID THE THIEF LOOK LIKE?｜泥棒の人相を占う'),
    ],
    'D_card_rat': [
        ('start', '子　DAY OF THE RAT｜鼠の日'), ('mouth', 'POINTED MOUTH｜とがった口'),
        ('whiskers', 'THIN WHISKERS｜薄いひげ'), ('hands', 'BLACK HANDS｜黒い手'),
    ],
    'D_card_ox': [
        ('start', '丑　DAY OF THE OX｜牛の日'), ('nose', 'LARGE NOSE｜大きな鼻'),
        ('neck', 'LONG NECK｜長い首'),
    ],
    'D_card_vietnam': [
        ('vietnam', 'VIETNAM TODAY: THE CAT｜いまのベトナム：猫'),
        ('dictionary', '1651: "HOUR OF THE CAT"｜1651年の辞書「猫の時刻」'),
        ('sound', 'mão = THE SIGN 卯　·　mèo = CAT｜マオ＝卯　·　メオ＝猫'),
        ('theory', 'ONE THEORY, NOT CERTAIN｜一つの説・確かではない'),
    ],
}
FOOTNOTES = {
    'D_card_rat': 'Shuihudi Daybook A, slip 69 verso｜睡虎地『日書』甲種 69背',
    'D_card_ox': 'Shuihudi Daybook A, slip 70 verso｜睡虎地『日書』甲種 70背',
    'D_table': 'among the animals that can be identified｜読み取れる動物の中で',
}
TABLE = [
    ('row_0', ['SHUIHUDI｜睡虎地', 'DEER｜鹿', 'HORSE｜馬']),
    ('row_1', ['FANGMATAN｜放馬灘', 'HORSE｜馬', 'SHEEP｜羊']),
    ('row_2', ['TODAY｜いま', 'HORSE｜馬', 'SHEEP｜羊']),
]
MUSEUMS = list(dict.fromkeys(ASSETS[k]['institution'] for k in JA_TITLES))
VOICE = 'Kokoro / Heart (af_heart) · VOICEVOX: 冥鳴ひまり'
MUSIC = 'QO_THEME_A02 · Suno'


def museum_label(key):
    a = ASSETS[key]
    title = SHORT_EN[key] if key in SHORT_EN else a['title']
    date = {'Z01-B': 'date unknown', 'Z07-C': 'edition with preface dated 1748',
            'Z07-B': 'edition with preface dated 1748', 'Z01-C': '1847–1850',
            'Z06-C': 'ca. 1300, Yuan', 'Z10-A': '1871'}.get(key, a['date'])
    museum = {'国立国会図書館': 'National Diet Library, Japan',
              'Natural History Museum Library, London ／ Biodiversity Heritage Library':
              'Natural History Museum Library, London / BHL'}.get(a['institution'], a['institution'])
    return (f"{title} · {date} · {museum}",
            f"{JA_TITLES[key]} · {JA_DATES[key]} · {JA_MUSEUMS[a['institution']]}")


def pair(p, text, box, size=60, jp=34, edge=False, color=INK):
    x, y, r, b = box
    en, ja = text.split('｜')
    mid = y + (b-y)*.57
    first = len(p.metrics)
    if edge:
        p.box(box, PAPER, RULE, 2)
    en_font = 'ja' if any(c in en for c in '子丑卯') else 'main'
    p.text(en, (x+20, y+5, r-20, mid), size, en_font, color, minimum=min(48, size))
    p.text(ja, (x+20, mid, r-20, b-5), jp, 'ja', color)
    if edge:
        p.padding(first, box)


def plate(key, scale, active):
    p = Plate(scale)
    if key in JA_TITLES:
        en, ja = museum_label(key)
        p.text(en, (45, 8, 1875, 44), 29, 'small', INK, minimum=24)
        p.text(ja, (45, 46, 1875, 81), 24, 'ja', INK)
        if key in QUALIFIERS:
            en, ja = QUALIFIERS[key].split('｜')
            p.text(en, (45, 82, 1875, 111), 23, 'small', SOFT)
            p.text(ja, (45, 112, 1875, 141), 21, 'ja', SOFT)
    if key == 'Z01-A' and 'title_off' not in active:
        p.box((1180, 341, 1840, 632), PAPER, RULE, 2)
        for text, y in [('WHY IS THERE NO CAT IN', 362), ('THE CHINESE ZODIAC?', 423)]:
            p.text(text, (1195, y, 1825, y+61), 56)
        p.text('十二支に、なぜ猫がいないのか', (1190, 524, 1830, 595), 34, 'ja')
    if key == 'Z04-B':
        p.box((917, 230, 1837, 753), PAPER, RULE, 2)
        p.text('子 丑 寅 卯 辰 巳 午 未 申 酉 戌 亥', (933, 320, 1821, 440), 51, 'ja')
        if 'count' in active:
            pair(p, 'TWELVE SIGNS FOR COUNTING DAYS｜日を数える十二のしるし',
                 (933, 508, 1821, 675), 53)
        p.padding(2, (917, 230, 1837, 753))
    if key in CARDS:
        p.box((200, 110, 1720, 853), PAPER, RULE, 2)
        first = len(p.metrics)
        for i, (event, text) in enumerate(CARDS[key]):
            if event in active:
                y = 156 + 155*i
                pair(p, text, (223, y, 1697, y+125), 61)
        if key in FOOTNOTES:
            pair(p, FOOTNOTES[key], (224, 760, 1696, 835), 29, 23, color=SOFT)
        p.padding(first, (200, 110, 1720, 853))
    if key == 'D_table':
        p.box((170, 77, 1750, 875), PAPER, RULE, 2)
        p.text('午', (820, 109, 1180, 202), 68, 'ja')
        p.text('未', (1260, 109, 1620, 202), 68, 'ja')
        for i, (event, entries) in enumerate(TABLE):
            y = 209+i*144
            p.line([(200, y), (1720, y)], RULE, 1)
            if event in active:
                for text, (x, r) in zip(entries, [(200, 750), (800, 1200), (1240, 1640)]):
                    pair(p, text, (x, y+6, r, y+138), 60)
        if 'neither' in active:
            pair(p, 'NO CAT IN EITHER LIST｜どちらにも猫はいない', (230, 651, 1690, 773), 58)
        pair(p, FOOTNOTES[key], (230, 778, 1690, 856), 29, 23, color=SOFT)
        p.padding(0, (170, 77, 1750, 875))
    if key == 'credits':
        p.text('QUIET ORIGINS', (90, 78, 1830, 197), 86, 'header')
        pair(p, 'SYNTHETIC NARRATION｜合成音声', (90, 215, 1830, 310), 47, 26)
        p.text(VOICE, (100, 311, 1820, 363), 29, 'ja')
        pair(p, 'COLLECTIONS｜所蔵館', (90, 395, 1830, 486), 47, 26)
        for i, museum in enumerate(MUSEUMS):
            p.text(museum.replace(' ／ ', ' / '), (90, 495+39*i, 1830, 533+39*i), 25, 'ja')
        p.text('Music / 音楽 · '+MUSIC, (90, 800, 1830, 877), 29, 'ja')
    return p
