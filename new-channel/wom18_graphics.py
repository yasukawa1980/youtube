"""Approved bilingual copy with cumulative chronological positions and word cues."""
import re
from PIL import ImageColor
from wom15_boards import Plate, font, PAPER, INK, SOFT, RULE
from wom15_art import lines
from wom18_voice import HERE

REQUEST=(HERE/'wom18_制作依頼_20261204.md').read_text()
def literals(prefix):
    line=next(l for l in REQUEST.splitlines() if l.lstrip().startswith(prefix))
    return [v for v in re.findall(r'`([^`]+)`',line) if '｜' in v]

CARDS={k:literals('- **'+k+'**') for k in ('D_card_gjermundbu','D_card_vekso','D_card_three','D_card_bayreuth')}
TL={}
for key,shot,pos in [('bronzeage','vekso',0),('tors','three',0),('viking','gjermundbu',0),('tegner','bayreuth',0),('hunding','bayreuth',1)]:
    TL[key]=literals('| **D_card_'+shot+'**')[pos]
TOP={'D_card_gjermundbu':['farm','date43','iron','nohorns'],
     'D_card_vekso':['vekso','date42','bronze','bog'],
     'D_card_three':['grevens','tors','ose','meaning'],
     'D_card_bayreuth':['bayreuth','ring','costumes','hunding']}
CHRONO=['bronzeage','tors','viking','tegner','hunding']
EDGES=[(35,424),(437,690),(704,1144),(1157,1493),(1507,1885)]
TIMELINE_LINES={
 'bronzeage':(['C. 900 BC · VEKSØ:', 'HORNED BRONZE', 'HELMETS'], ['紀元前900年ごろ・','ヴェクスー：','角のある青銅の兜']),
 'tors':(['C. AD 600 ·','TORSLUNDA'], ['西暦600年ごろ・','トルスルンダ']),
 'viking':(['793–1066 ·','VIKING AGE ·','NO HORNED','HELMET FOUND'], ['793〜1066年・','バイキングの時代・','角の兜は出土なし']),
 'tegner':(['1825 · TEGNÉR:', 'EAGLE WINGS'], ['1825年・テグネール：','鷲の翼']),
 'hunding':(['1876 · BAYREUTH:', "HUNDING'S HORNS"], ['1876年・バイロイト：','フンディングの角']),
}
def intensity(f,e):
    return max(0.,min(1.,(f-e)/7.5))
def mix(col,amount):
    a,b=ImageColor.getrgb(PAPER),ImageColor.getrgb(col)
    return '#%02x%02x%02x'%tuple(round(x+(y-x)*amount) for x,y in zip(a,b))
def paired(p,val,b,sz,jp,ink,edge,manual=None):
    x,y,r,z=b;en,ja=val.split('｜')
    if edge:p.box(b,PAPER,edge,2)
    before=len(p.metrics)
    rows=lines(en,r-x-28,sz,'main',p.s)
    jrows=lines(ja,r-x-28,jp,'ja',p.s)
    eh=54 if sz>=52 else 43
    jh=jp+4;gap=4
    if len(rows)==2 and ' · ' in en:
        options=[(en[:i+1].strip(),en[i+3:].strip()) for i in range(len(en)-2) if en[i:i+3]==' · ']
        options=[(a+' ·',b) for a,b in options if all(p.d.textlength(v,font=font(sz*p.s,'main')) <= (r-x-28)*p.s for v in (a+' ·',b))]
        if options:rows=list(min(options,key=lambda pair:abs(len(pair[0])-len(pair[1]))))
    if manual:
        rows,jrows=manual
        assert ' '.join(rows)==en and ''.join(jrows)==ja
    h=len(rows)*eh+len(jrows)*jh+gap
    assert h <= z-y-6,(val,h,z-y,rows,jrows)
    t=y+(z-y-h)/2
    for row in rows:
        p.text(row,(x+9,t,r-9,t+eh),sz,'main',ink);t+=eh
    t+=gap
    for row in jrows:
        p.text(row,(x+9,t,r-9,t+jh),jp,'ja',ink);t+=jh
    if edge:p.padding(before,b)
def board(k,s,f,ev):
    p=Plate(s);p.label('TIMELINE｜年表')
    p.line([(38,850),(1882,850)],RULE,3)
    p.text('C. 900 BC｜紀元前900年ごろ',(35,854,440,904),26,'ja')
    p.text('1876',(1762,854,1884,904),33,'main')
    for key,(x,r) in zip(CHRONO,EDGES):
        t=ev[key]
        if f<t:continue
        y=562-23*(1-intensity(f,t));bounds=(x,y,r,y+275)
        p.line([((x+r)/2,y+275),((x+r)/2,848)],RULE,2)
        paired(p,TL[key],bounds,42,24,INK,RULE,TIMELINE_LINES[key])
    if k=='D_tl_all' and f>=ev['added']:
        p.text('ADDED IN THE 19TH CENTURY｜19世紀に付け足された',(1080,854,1770,904),24,'ja')
    if k in TOP:
        evt=TOP[k];three=k=='D_card_three'
        for i,(key,val) in enumerate(zip(evt,CARDS[k])):
            t=ev[key]
            if f<t:continue
            alpha=intensity(f,t)
            old=three and i<2 and f>=ev[evt[i+1]]
            ink=mix(SOFT if old else INK,alpha)
            edge=mix(RULE,alpha)
            if three and i==3:
                p.text(val,(90,511,1830,550),30,'ja',ink)
            else:
                y=(46+i*155) if three else 58+i*106
                paired(p,val,(48,y,1872,y+(152 if three else 99)),52,28,ink,edge)
        if k in ('D_card_gjermundbu','D_card_vekso'):
            p.text(CARDS[k][-1],(50,487,1870,533),23,'ja',SOFT)
    return p
