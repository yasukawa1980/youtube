"""Artwork compositions measured on the archived originals, in source pixels."""
from functools import lru_cache
from PIL import Image,ImageDraw
from wom19_graphics import pair,spec
from wom15_art import block
from wom15_boards import Plate,PAPER,INK,SOFT,RULE
from wom19_voice import ASSETS
MARK='#F14E2D'
# Located on the two original columns, including the terminal 一百 and the next 八下.
MARKS=[(6512,2840,6726,4586),(6336,1024,6512,1384)]
PAGE={'J03-A':(.852,.169,.904,.769),'J04-D':(.16,.19,.49,.52),'J07-B':(.54,.185,.846,.413)}
LABEL={'J01-D':'WOODBLOCK PRINT｜浮世絵','J03-A':spec('PRINTED BOOK (MUROMACHI'),'J04-D':spec('PRINTED BOOK (1915'),'J05-A':spec('SUTRA, JAPAN'),'J07-B':spec('PRINTED CALENDAR'),'J08-B':'WOODBLOCK PRINT｜浮世絵','J11-B':'WOODBLOCK PRINT｜浮世絵'}
NOTE={k:spec(t) for k,t in [('J03-A','Rules of Purity of Baizhang, ch.'),('J04-D','Engaku-ji, a Zen temple'),('J05-A','Buddhist sutra (example)'),('J07-B','A Japanese calendar for 1735')]}
TITLE={'J03-A':'Rules of Purity of Baizhang · Great Bell','J04-D':'Shinpen Kamakura-shi · Engaku-ji','J05-A':'Fragment of Vol. 157 of Sutra of the Perfection of Wisdom','J07-B':'Ise calendar for 1735','J08-B':ASSETS['J08-B']['catalog_title'],'J11-B':ASSETS['J11-B']['catalog_title']}
@lru_cache(maxsize=1)
def orig(k):return Image.open(ASSETS[k]['original']).convert('RGB')
def panel(k,s):
    p=Plate(s);a=ASSETS[k]
    label=LABEL[k].split('｜');y=48
    if k in ('J05-A','J07-B'):y=176
    y=block(p,label[0],40,y,602,29,'main')
    y=block(p,label[1],40,y+3,602,24,'ja',SOFT)+18
    p.line([(40,y),(639,y)]);y+=27
    if k in NOTE:
        en,ja=NOTE[k].split('｜')
        y=block(p,en,40,y,606,29,'header')
        y=block(p,ja,40,y+8,606,24,'ja')+25
    y=block(p,TITLE[k],40,y,603,33,'header')
    y=block(p,a['title'],40,y+8,602,23,'ja')
    y=block(p,a['date'],40,y+10,602,24,'ja',SOFT)
    institution=a['institution'] if k not in PAGE or k=='J01-D' else 'National Diet Library Digital Collections'
    y=block(p,institution,40,y+8,603,23,'small',SOFT)
    y=block(p,a['object_number']+(' · CC0' if 'Metropolitan' in institution else ' · PDM'),40,y+5,604,20,'ja',SOFT)
    assert y<921,(k,y)
    return p
def badge(s,k):
    p=Plate(s);b=(0,0,615,112);pair(p,'answer1' if k=='J05-A' else 'answer2',b,34,25)
    return p.im.crop((0,0,615*s,112*s))
def opening_tags(s):
    p=Plate(s);p.box((0,0,980,121),INK)
    y=block(p,'WOODBLOCK PRINT｜浮世絵   Utagawa Hiroshige · Evening Bell at Miidera Temple',16,12,953,22,'ja',PAPER)
    block(p,'Eight Views of Ōmi · ca. 1834–35 · The Metropolitan Museum of Art, JP1192 (CC0)',16,y+8,953,22,'small',PAPER)
    tag=p.im.crop((0,0,980*s,121*s))
    p=Plate(s);p.box((0,0,1600,169),INK)
    p.text('WHY DO JAPANESE TEMPLES RING THE BELL 108 TIMES?',(14,9,1586,92),59,'main',PAPER)
    p.text('除夜の鐘は、なぜ108回つくのか',(14,100,1586,158),37,'ja',PAPER)
    return tag,p.im.crop((0,0,1600*s,169*s))
def cameras(k,s):
    im=orig(k);iw,ih=im.size;w=(1920 if k=='J01-D' else 1230)*s;h=1080*s
    def pos(scale,cx,cy):
        W=w/scale;H=h/scale
        def start(c,n,limit):return max(0,min(c-n/2,limit-n)) if n<=limit else (limit-n)/2
        return [start(cx*iw,W,iw),start(cy*ih,H,ih),W,H]
    fit=min(1,w/iw,h/ih)
    if k=='J01-D':
        cover=w/iw
        if s==2:return pos(cover,.5,.40),pos(cover,.5,.60)
        return pos(cover,.5,.52),pos(.78,.71,.57)
    if k in PAGE:
        l,t,r,b=PAGE[k];zoom=min(1,w/(iw*(r-l)*1.12),h/(ih*(b-t)*1.10))
        return pos(fit,.5,.5),pos(zoom,(l+r)/2,(t+b)/2)
    if k=='J05-A':return pos(fit,.5,.5),pos(min(1,fit*1.34),.27,.50)
    if k=='J08-B':
        scale=min(1,max(w/iw,h/ih)*1.08)
        return pos(scale,.39,.56),pos(scale,.62,.56)
    return pos(min(1,fit*1.25),.52,.50),pos(fit,.5,.5)
def inset(k,s,u,cams,marked=False):
    w=(1920 if k=='J01-D' else 1230)*s;h=1080*s
    l,t,W,H=[a+(b-a)*u for a,b in zip(*cams)]
    im=orig(k).transform((w,h),Image.Transform.AFFINE,(W/w,0,l,0,H/h,t),Image.Resampling.BICUBIC,fillcolor=PAPER)
    if marked:
        d=ImageDraw.Draw(im)
        for x,y,r,b in MARKS:d.rectangle(((x-l)*w/W,(y-t)*h/H,(r-l)*w/W,(b-t)*h/H),outline=MARK,width=2*s)
    return im
