"""Bilingual EP019 text cards. Coordinates are on the 1080p canvas."""
import re
from PIL import Image
from wom15_boards import Plate, PAPER, INK, SOFT, RULE
from wom19_voice import HERE
REQUEST=(HERE/'wom19_制作依頼_20261205.md').read_text()
def spec(starts):
    return next(x for x in re.findall(r'`([^`\n]+)`', REQUEST) if x.startswith(starts))
WORDS={key:spec(prefix) for key,prefix in {
'question':'WHY 108?｜','one':'108 DELUSIONS｜','two':'ONE YEAR｜','three':'WORDPLAY｜',
'why':'WHY WAS 108','unknown':'FIRST REASON:','zen':'1330s ·','year':'16TH C.','radio':'1927–28','broadcast':'1929 ·',
'answer1':'ANSWER 1 ·','answer2':'ANSWER 2 ·','answer3':'ANSWER 3 ·','source':'LANG YING ·','breakdown':'12 MONTHS +','sum':'12 + 24',
'shiku':'四苦八苦 ·','ku':'苦 KU','math':'4 × 9','origin':'WHEN THIS BEGAN','studio_date':'1 JANUARY','studio':'A BELL STRUCK','temple_date':'31 DECEMBER','nation':'BROADCAST NATIONWIDE','order':'1941 ·','give':'MANY TEMPLE','cast':'AFTER THE WAR','tv':'RADIO, THEN'}.items()}
ROWS={'D_card_langying':['source','breakdown','sum'],'D_card_shikuhakku':['shiku','ku','math','origin'],'D_card_radio':['studio_date','studio','temple_date','nation'],'D_card_metal':['order','give','cast','tv']}
def pair(p,key,b,en=56,ja=28,edge=True):
    val=WORDS.get(key,key);x,y,r,z=b
    if edge:p.box(b,PAPER,RULE,2)
    i=len(p.metrics);parts=val.split('｜');mid=y+(z-y)*.59
    face='ja' if re.search('[一-龯]',parts[0]) else 'main'
    p.text(parts[0],(x+18,y+7,r-18,mid if len(parts)>1 else z-7),en,face)
    if len(parts)>1:p.text(parts[1],(x+18,mid,r-18,z-7),ja,'ja')
    if edge:p.padding(i,b)
def board(k,s,active):
    p=Plate(s);p.text('TEXT CARD｜文字カード',(40,12,358,52),24,'ja',SOFT)
    if k.startswith('D_three'):
        intro=k=='D_three_intro'
        if intro and 'question' in active:pair(p,'question',(380,65,1540,194),64,35,False)
        if (intro and 'empty' in active) or ('all' in active or 'all_tl' in active):
            for i,key in enumerate(['one','two','three']):
                x=342+432*i; top=216 if intro else 75
                box=(x,top,x+368,top+418)
                p.box(box,PAPER,RULE,2);at=len(p.metrics)
                p.text(str(i+1),(x+30,top+30,x+338,top+98),36,'small',SOFT)
                if not intro:pair(p,key,(x+9,top+148,x+359,top+285),43,31,False)
                p.padding(at,box)
        if 'why' in active:pair(p,'why',(210,549,1710,706),60,32,False)
        if k=='D_three_tl':
            if 'unknown' in active:pair(p,'unknown',(220,525,1700,675),57,32,False)
            p.line([(70,738),(1847,738)],RULE,2)
            items=[('zen',70,660,['1330s · ZEN MONASTERY RULE ·','3 × 36 = 108']),('year',680,1090,['16TH C. · LANG YING ·','THE YEAR']),('radio',1116,1452,['1927–28 ·','RADIO STUDIO']),('broadcast',1474,1850,['1929 · SENSŌ-JI ·','NATIONWIDE'])]
            for key,x,r,lines in items:
                if key not in active:continue
                box=(x,755,r,887);p.box(box,PAPER,RULE,2);at=len(p.metrics)
                en,ja=WORDS[key].split('｜');assert ' '.join(lines)==en
                for i,line in enumerate(lines):p.text(line,(x+10,763+i*37,r-10,802+i*37),36)
                p.text(ja,(x+10,841,r-10,878),25,'ja',minimum=20);p.padding(at,box)
    else:
        if k in ('D_card_langying','D_card_shikuhakku'):
            lbl='answer2' if k=='D_card_langying' else 'answer3'
            if lbl in active:pair(p,lbl,(62,60,838,157),34,24)
        rows=ROWS[k];h=124 if len(rows)==4 else 145
        top=173 if k in ('D_card_langying','D_card_shikuhakku') else 88
        for i,key in enumerate(rows):
            if key in active:pair(p,key,(85,top+i*(h+12),1835,top+i*(h+12)+h),58,29)
    return p
def credits(s):
    p=Plate(s);pair(p,'QUIET ORIGINS｜クワイエット・オリジンズ',(140,90,1780,250),66,35,False)
    for i,(v,face) in enumerate([('Kokoro / Heart (af_heart)  ·  VOICEVOX:冥鳴ひまり','ja'),('The Metropolitan Museum of Art','header'),('National Diet Library Digital Collections','header'),('Thumbnail · Tokyo Fuji Art Museum','small'),('Music · QO_THEME_A02 / Suno','small')]):
        p.text(v,(110,280+101*i,1810,362+101*i),41,face)
    return p
