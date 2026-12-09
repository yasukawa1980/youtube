"""Bilingual cards and the seven dates specified in the approved EP021 brief."""
import re
from wom15_boards import Plate,PAPER,INK,RULE,SOFT,font
from wom21_voice import HERE
REQUEST=(HERE/'wom21_制作依頼_20261210.md').read_text()
def spec(prefix):
    return next(x for x in re.findall(r'`([^`\n]+)`',REQUEST) if x.startswith(prefix))
YEARS='1521 1605 1654 1774 1800 1848 1850'.split()
CAPTIONS={y:spec(y+'｜').split('｜')[1:] for y in YEARS}
WORDS={k:spec(prefix) for k,prefix in {
    'laurel':'ROMAN NEW YEAR','tertullian':'TERTULLIAN,','selestat':'SÉLESTAT, 1521',
    'shillings':'4 SHILLINGS','guard':'TO GUARD','source':'Town accounts,','roses':'PAPER ROSES',
    'note':'Strasbourg, note','1848':'LONDON, DEC','1850':'PHILADELPHIA, DEC',
    'family':'THE QUEEN ·','gone':'GONE:','items':'WINDSOR · HAIR',
    'london_title':'"CHRISTMAS TREE AT','us_title':'"THE CHRISTMAS TREE"','title':'WHERE DID THE CHRISTMAS TREE'
}.items()}
NOTES={k:spec(prefix) for k,prefix in {
    'T01-A':'Peter Carl Geissler','T02-A':'Carl August Schwerdgeburth','T03-B':'December calendar',
    'T04-B':'Lucas van Leyden','T06-B':'Wenceslaus Hollar','T07-A':'Johann Conrad Dannhauer',
    'T08-A':'Eugen Napoleon','T09-A':'Thomas Gainsborough','T12-A':'Petit,','T13-D':'Edvard Munch'
}.items()}
TAGS={k:spec(tag) for k,tag in zip(NOTES,['BOOK ILLUSTRATION｜','19TH-CENTURY IMAGINING｜','MANUSCRIPT｜','PRINT｜','PRINT｜','PRINTED BOOK (1654)｜','BOOK ILLUSTRATION｜','PAINTING｜','BOOK ILLUSTRATION｜','PAINTING｜'])}
def pair(p,key,b,size=55,ja=29,edge=True):
    p.pair(WORDS.get(key,key),b,size,ja,RULE if edge else None)

def draw_band(p,active,intro=False):
    y=477 if intro else 0
    left=80 if intro else 206
    span=(1872-left)/7
    p.line([(left,y+47),(1872,y+47)],RULE,1)
    if not intro and 'medieval' in active:
        p.text('MEDIEVAL',(12,8,192,51),27)
        p.text('中世',(12,52,192,85),23,'ja')
    for i,year in enumerate(YEARS):
        a=left+span*i;b=a+span
        on=('preview'+year if intro else year) in active
        size=64 if intro else 35
        p.text(year,(a,y-41 if intro else y+1,b,y+43),size,'small',color=INK if on else '#b8b1a5')
        if not on:
            # Keep the thirty-percent ink fill and give its outline a readable contrast.
            row=p.metrics[-1];f=font(size*p.s,'small')
            l,top,_,_=p.d.textbbox((0,0),year,font=f)
            x0,y0,_,_=row['ink_box']
            p.d.text((x0-l,y0-top),year,font=f,fill='#b8b1a5',stroke_width=p.s,stroke_fill=SOFT)
            row['outline']=SOFT
        p.line([((a+b)/2,y+43),((a+b)/2,y+52)],RULE,1)
        if on and not intro:
            en,ja=CAPTIONS[year]
            p.text(en,(a,y+51,b,y+74),24)
            p.text(ja,(a,y+74,b,y+99),22,'ja')

def plate(k,s,active):
    p=Plate(s)
    if k=='intro':
        draw_band(p,active,True)
        return p
    band=k in ('T04-B','selestat','T06-B','T07-A','T08-A','T09-A','london','godeys','T12-A')
    if band:draw_band(p,active)
    if k in NOTES:
        y=110 if band else 8
        p.text(TAGS[k],(42,y+2,1878,y+30),23,'ja',SOFT)
        en,ja=NOTES[k].split('｜')
        p.text(en,(32,y+32,1888,y+72),30,'header',minimum=19)
        p.text(ja,(40,y+74,1880,y+107),25,'ja')
    if k in ('london','godeys','selestat'):
        p.text('TEXT CARD｜文字カード',(1420,113,1880,152),25,'ja',SOFT)
    if k=='T03-B':
        for i,key in enumerate(['laurel','tertullian']):
            if key in active:
                en,ja=WORDS[key].split('｜')
                parts=en.split(': ') if i==0 else en.split(', ')
                first=parts[0]+(':' if i==0 else ',')
                b=(40,220+i*208,876,408+i*208)
                p.box(b,PAPER,RULE,2);idx=len(p.metrics)
                p.text(first,(55,b[1]+9,861,b[1]+65),55)
                p.text(parts[1],(55,b[1]+68,861,b[1]+124),55)
                p.text(ja,(55,b[1]+132,861,b[3]-10),28,'ja')
                p.padding(idx,b)
    if k=='selestat':
        for i,key in enumerate(['selestat','shillings','guard']):
            if key in active:pair(p,key,(90,160+142*i,1830,290+142*i))
        if 'guard' in active:pair(p,'source',(90,594,1830,700),31,26,False)
    if k=='T06-B' and 'roses' in active:
        pair(p,'note',(62,664,1858,745),31,23,False)
        pair(p,'roses',(62,751,1858,882),53,28)
    if k in ('london','godeys'):
        for i,key in enumerate(['1848','1850']):
            if key not in active:continue
            x=52+i*918
            box=(x,180,x+898,421);p.box(box,PAPER,RULE,2);idx=len(p.metrics)
            pair(p,key,(x+8,189,x+890,310),54,29,False)
            title=WORDS['london_title' if i==0 else 'us_title']
            p.text(title,(x+14,325,x+884,399),53,minimum=50)
            p.padding(idx,box)
        if k=='london' and 'family' in active:pair(p,'family',(52,449,1868,611))
        if k=='godeys' and 'gone' in active:
            pair(p,'gone',(52,437,1868,535),54,29,False)
            en,ja=WORDS['items'].split('｜')
            names=en.split(' · ');namesja=ja.split('・')
            keys=['windsor','ornament','moustache','star']
            # Use fixed columns so previously revealed words stay in place.
            xs=[48,388,905,1340,1872]
            for i,key in enumerate(keys):
                if key in active:
                    pair(p,names[i]+'｜'+namesja[i],(xs[i],554,xs[i+1]-8,700),54,31)
                    if i and keys[i-1] in active:p.text('·',(xs[i]-15,593,xs[i]+5,634),34)
    if k=='credits':
        for i,line in enumerate(['QUIET ORIGINS','Kokoro / Heart (af_heart)   ·   VOICEVOX:冥鳴ひまり','Staatsbibliothek zu Berlin   ·   J. Paul Getty Museum','The Metropolitan Museum of Art   ·   Rijksmuseum','Herzog August Bibliothek Wolfenbüttel','Music   ·   QO_THEME_A02 / Suno']):
            y=90+i*108;p.text(line,(50,y,1870,y+80),63 if i==0 else 38,'ja' if i==1 else 'header')
    return p
