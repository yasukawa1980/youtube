"""Source-pixel compositions, manuscript highlights and museum labels."""
import math
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageDraw
from wom15_boards import Plate,PAPER,INK,SOFT
from wom15_art import block
from wom20_graphics import spec,badge as draw_badge
from wom20_voice import ASSETS,ROOT,save
DRAW={'M05-A':(.30,.50,.79,.75),'M05-B':(.31,.26,.80,.35),'M06-A':(.22,.47,.77,.60),'M09-A':(.14,.30,.95,.61)}
FOCUS={'M07-A':(.115,.445,.826,.897),'M10-A':(.31,.245,.887,.813),'M12-B':(.51,.20,.85,.37)}
PAGE={'M03-A','M03-B'}
MARK='#FF512A'
MARKS={'magi':[(763,1252,1104,1320),(345,1326,428,1379)],'house':[(475,2892,594,2953)],'myrrh':[(919,599,1074,660)],'way':[(1131,600,1554,664),(804,670,1552,732),(804,740,1553,797)]}
NOTE={k:spec(v) for k,v in [('M03-A','Gospel of Matthew 2:1–12, Greek text'),('M04-A','Sassetta, The Journey'),('M05-A','Two magi —'),('M05-B','Four magi —'),('M06-A','Magi in soft caps'),('M07-A','Magi with crowns'),('M09-A','Shrine of the Three Kings, Cologne ('),('M10-A','Georges Trubert, The Adoration')]}
NOTE['M03-B']=NOTE['M03-A']
def label(k):
    if k in PAGE:return spec('PRINTED BOOK (1516)')
    if k in DRAW:return spec('ENGRAVING (1855)' if k=='M09-A' else '19TH-C. DRAWING')
    return spec('MANUSCRIPT｜' if k in FOCUS else 'PAINTING｜')
def cropbox(k):
    iw,ih=ASSETS[k]['source_size_px']
    if k in ('M07-A','M11-A'):
        views=[v for s in (1,2) for v in cameras(k,s)]
        return (max(0,math.floor(min(v[0] for v in views))-6),
                max(0,math.floor(min(v[1] for v in views))-6),
                min(iw,math.ceil(max(v[0]+v[2] for v in views))+6),
                min(ih,math.ceil(max(v[1]+v[3] for v in views))+6))
    box=DRAW.get(k,(0,0,1,1))
    if k=='M01-B':box=(0,.23,1,.91)
    return tuple(round(v*(iw if i%2==0 else ih)) for i,v in enumerate(box))
def intermediate(k):
    suffix='-crop' if k in ('M07-A','M11-A') else ''
    return ROOT/f'_work/native/{k}{suffix}.png'

def prepare():
    folder=ROOT/'_work/native';folder.mkdir(exist_ok=True,parents=True)
    for k in ['M01-B',*PAGE,'M04-A',*DRAW,*FOCUS,'M11-A']:
        dst=intermediate(k)
        if not dst.exists():
            with Image.open(ASSETS[k]['original']) as src:
                src.crop(cropbox(k)).convert('RGB').save(dst,compress_level=1)
@lru_cache(maxsize=1)
def orig(k):
    path=intermediate(k)
    if not path.exists():prepare()
    with Image.open(path) as im:return im.convert('RGB')
def panel(k,s):
    p=Plate(s);a=ASSETS[k];y=164 if k in ['M05-A','M05-B','M06-A','M07-A'] else 40
    for t in label(k).split('｜'):
        y=block(p,t,41,y,601,26,'ja',SOFT)
    p.line([(41,y+11),(635,y+11)]);y+=33
    if k in NOTE:
        en,ja=NOTE[k].split('｜')
        y=block(p,en,41,y,600,30,'header')
        y=block(p,ja,41,y+12,600,25,'ja')+18
    else:
        y=block(p,'Titian and Workshop' if k=='M11-A' else a['creator'],41,y,602,30,'header')
        y=block(p,a['title'],41,y+7,600,33,'header')
        y=block(p,a['date'],41,y+8,600,25,'small')
    y=block(p,a['institution'],41,y+15,604,23,'small',SOFT)
    ident=a['object_number']+' · '+('CC0' if 'CC0' in a['rights'] else 'PDM')
    y=block(p,ident,41,y+4,600,20,'ja',SOFT)
    assert y<905,(k,y)
    return p
def opening_tags(s):
    p=Plate(s);w=1100
    p.box((0,0,w,102),INK)
    block(p,'PAINTING｜絵画   Giovanni di Paolo, The Adoration of the Magi',20,12,w-40,26,'ja',PAPER)
    block(p,'1440–45 · The Cleveland Museum of Art, 1942.536 (CC0)',20,57,w-40,23,'small',PAPER)
    tag=p.im.crop((0,0,w*s,102*s))
    p=Plate(s);p.box((0,0,1650,172),INK)
    en,ja=spec('WERE THERE REALLY THREE').split('｜')
    p.text(en,(20,8,1630,99),64,'main',PAPER);p.text(ja,(20,104,1630,162),39,'ja',PAPER)
    return tag,p.im.crop((0,0,1650*s,172*s))
def camera(k,s,scale,cx,cy,clamp=True):
    iw,ih=ASSETS[k]['source_size_px']
    w=(1920 if k in DRAW or k=='M01-B' else 1230)*s
    h=1080*s
    W=w/scale;H=h/scale
    def pos(v,span,limit):
        if not clamp:return v*limit-span/2
        return max(0,min(v*limit-span/2,limit-span)) if span<=limit else (limit-span)/2
    return [pos(cx,W,iw),pos(cy,H,ih),W,H]
def cameras(k,s):
    iw,ih=ASSETS[k]['source_size_px'];w=(1920 if k=='M01-B' or k in DRAW else 1230)*s;h=1080*s
    if k=='M01-B':
        scale=min(1,.79*s);return [camera(k,s,scale,cx,.595) for cx in (.73,.27)]
    if k in DRAW:
        l,t,r,b=cropbox(k);scale=min(1,1730*s/(r-l),585*s/(b-t))
        cx=(l+r)/(2*iw);cy=(t+b)/(2*ih)
        # Reserve the upper caption band and the subtitle-safe lower band.
        return [camera(k,s,v,cx,cy-48*s/(ih*v),False) for v in (scale*.88,scale)]
    fit=min(1,w/iw,h/ih)
    if k in PAGE:
        return [camera(k,s,fit,.5,.5),camera(k,s,min(1,.90*s),.292 if k=='M03-A' else .385,.335 if k=='M03-A' else .17)]
    if k in FOCUS:
        l,t,r,b=FOCUS[k];v=min(1,w/((r-l)*iw*1.05),h/((b-t)*ih*1.1))
        return [camera(k,s,v*.75,(l+r)/2,(t+b)/2),camera(k,s,v,(l+r)/2,(t+b)/2)]
    scale=min(1,max(w/iw,h/ih)*1.21)
    return [camera(k,s,scale,c,.5) for c in (.67,.33)]
def draw_header(k,s):
    p=Plate(s);y=162 if k!='M09-A' else 40
    p.text(label(k),(70,y,1850,y+39),26,'ja',SOFT)
    en,ja=NOTE[k].split('｜')
    p.text(en,(42,y+44,1878,y+88),28,'header')
    p.text(ja,(42,y+95,1878,y+135),26,'ja')
    return p
