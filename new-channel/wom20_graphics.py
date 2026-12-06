"""Checklist rows and bilingual evidence cards from the approved brief."""
import re
from wom15_boards import Plate, PAPER, INK, RULE, SOFT
from wom20_voice import HERE
REQUEST=(HERE/'wom20_制作依頼_20261207.md').read_text()
def spec(prefix):
    return next(v for v in re.findall(r'`([^`\n]+)`',REQUEST) if v.startswith(prefix))
WORDS={k:spec(v) for k,v in dict(checklist='CHECKLIST｜',three='THREE?｜',kings='KINGS?｜',names='NAMES?｜',first='NOT IN MATTHEW｜',second='NOT IN MATTHEW｜',later='CENTURIES LATER｜',stable='STABLE?｜',house_answer='A HOUSE (',check1='CHECK 1 ·',check2='CHECK 2 ·',check3='CHECK 3 ·',roman='ROMAN CATACOMB',syriac='SYRIAC BOOK',numbers='2? 3? 4?',psalm='PSALM 72:',isaiah='ISAIAH 60:3',sheba='ISAIAH 60:6',tertullian='TERTULLIAN ·',latin='LATIN CHRONICLE',latin_names='BITHISAREA ·',mosaic='RAVENNA MOSAIC',mosaic_names='BALTHASSAR ·',writer='A 9TH-CENTURY').items()}
def pair(p,key,b,en=58,ja=28,edge=True):
    x,y,r,z=b;start=len(p.metrics)
    if edge:p.box(b,PAPER,RULE,2)
    a,*j=WORDS[key].split('｜');mid=y+(z-y)*.60
    p.text(a,(x+12,y+4,r-12,mid if j else z-4),en)
    if j:p.text(j[0],(x+12,mid,r-12,z-4),ja,'ja')
    if edge:p.padding(start,b)
def badge(p,key):
    pair(p,key,(42,47,650,148),40,26)
def board(k,s,active):
    p=Plate(s)
    p.text('TEXT CARD｜文字カード',(1480,10,1880,53),24,'ja',SOFT)
    if 'check' in k:
        if 'checklist' in active:pair(p,'checklist',(100,45,1820,158),55,30,False)
        review=k=='D_check_all'
        top=72 if review else 187
        for i,(q,ans) in enumerate(zip(('three','kings','names','stable'),('first','second','later','house_answer'))):
            if i==3 and 'stable' not in active:continue
            if not review and q not in active:continue
            if review and 'questions' not in active:continue
            y=top+152*i;b=(92,y,1828,y+136);index=len(p.metrics)
            p.box(b,PAPER,RULE,2);p.line([(659,y),(659,y+136)],RULE,2)
            pair(p,q,(92,y,659,y+136),51,31,False)
            if review and (ans in active or i==3):pair(p,ans,(659,y,1828,y+136),50,30,False)
            p.padding(index,b)
        return p
    if k=='D_card_names':
        if 'check3' in active:pair(p,'check3',(85,60,1835,179),59,27)
        for y,key,nm in [(190,'latin','latin_names'),(367,'mosaic','mosaic_names')]:
            if key in active:
                b=(85,y,1835,y+166);p.box(b,PAPER,RULE,2);at=len(p.metrics)
                pair(p,key,(85,y+2,1835,y+99),56,26,False)
                pair(p,nm,(85,y+101,1835,y+163),54,26,False);p.padding(at,b)
        if 'writer' in active:pair(p,'writer',(85,544,1835,687),58,28)
    else:
        tag='check1' if k=='D_card_count' else 'check2'
        if tag in active:badge(p,tag)
        keys=('roman','syriac','numbers') if tag=='check1' else ('psalm','isaiah','sheba','tertullian')
        for i,key in enumerate(keys):
            if key in active:
                y=166+135*i;pair(p,key,(85,y,1835,y+124))
    return p
def credits(s):
    p=Plate(s)
    rows=['QUIET ORIGINS','Kokoro / Heart (af_heart)  ·  VOICEVOX:冥鳴ひまり','The Cleveland Museum of Art  ·  The Metropolitan Museum of Art','J. Paul Getty Museum  ·  Universitätsbibliothek Basel (e-rara)','Universitätsbibliothek Heidelberg  ·  Wellcome Collection','Music · QO_THEME_A02 / Suno']
    for i,row in enumerate(rows):
        y=90+112*i;p.text(row,(85,y,1835,y+90),64 if i==0 else 37,'ja' if i==1 else 'header')
    return p
