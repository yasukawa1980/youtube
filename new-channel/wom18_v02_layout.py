"""Approved EP018 revision. Coordinates are in 1080p design pixels."""
from PIL import Image, ImageDraw
from wom15_boards import Plate, font, PAPER, INK, SOFT, RULE
from wom15_art import lines
from wom15_thumbnails import centered
from wom18_graphics import CARDS, TOP, TL, CHRONO, TIMELINE_LINES, intensity, mix
from wom18_voice import ROOT as V1, HERE, save
from wom18_art import original

ROOT = V1.with_name('確認版_v02_20261204')
OUT = ROOT / 'deliverables'
WORK = ROOT / '_work'
RECORD = ROOT / 'records'
EDGES = [(35,426),(440,739),(753,1114),(1128,1456),(1470,1885)]
SHOTS = set(TOP) | {'D_tl_all', 'H08-A'}


def card(p, value, bounds, ink, edge, timeline=None):
    x,y,r,b = bounds
    en,ja = value.split('｜')
    size,jp = (42,23) if timeline else (44,22)
    english,japanese = timeline or (lines(en,r-x-60,size,'main',p.s),
                                    lines(ja,r-x-60,jp,'ja',p.s))
    assert ' '.join(english)==en and ''.join(japanese)==ja
    # Retain the font's native proportions. Measure actual painted glyph pixels.
    rows=[]
    for texts,pt,face in [(english,size,'main'),(japanese,jp,'ja')]:
        for line in texts:
            f=font(pt*p.s,face)
            left,top,right,bottom=f.getbbox(line)
            mask=Image.new('L',(right-left,bottom-top))
            ImageDraw.Draw(mask).text((-left,-top),line,font=f,fill=255)
            mask=mask.crop(mask.getbbox())
            if face=='main':
                # Modest uniform enlargement when the natural cap height is below spec.
                minimum=(33 if timeline else 41)*p.s
                if mask.height<minimum:
                    mask=mask.resize((round(mask.width*minimum/mask.height),minimum),Image.Resampling.LANCZOS)
            rows.append((line,face,pt,mask))
    p.box(bounds,PAPER,edge,2)
    gap=3*p.s
    total=sum(row[-1].height for row in rows)+gap*(len(rows)-1)
    ypos=round((y+b)*p.s/2-total/2)
    for line,face,pt,mask in rows:
        xpos=round((x+r)*p.s/2-mask.width/2)
        p.im.paste(ink,(xpos,ypos,xpos+mask.width,ypos+mask.height),mask)
        box=[xpos,ypos,xpos+mask.width,ypos+mask.height]
        inside=[round(x*p.s)+2*p.s,round(y*p.s)+2*p.s,round(r*p.s)-2*p.s+1,round(b*p.s)-2*p.s+1]
        pads=[box[0]-inside[0],box[1]-inside[1],inside[2]-box[2],inside[3]-box[3]]
        assert min(pads)>=24*p.s,(line,pads,bounds)
        p.metrics.append(dict(text=line,ink_box=box,color=ink,padding=pads,major=face=='main',
                              group='timeline' if timeline else 'upper'))
        ypos+=mask.height+gap


def board(k,s,frame,ev):
    p=Plate(s)
    p.label('TIMELINE｜年表')
    p.line([(38,850),(1882,850)],RULE,3)
    p.text('C. 900 BC｜紀元前900年ごろ',(35,854,440,904),26,'ja')
    p.text('1876',(1762,854,1884,904),33,'main')
    for key,(x,r) in zip(CHRONO,EDGES):
        t=ev[key]
        if frame<t:continue
        y=562-23*(1-intensity(frame,t))
        p.line([((x+r)/2,y+275),((x+r)/2,848)],RULE,2)
        card(p,TL[key],(x,y,r,y+275),INK,RULE,TIMELINE_LINES[key])
    if k=='D_tl_all' and frame>=ev['added']:
        p.text('ADDED IN THE 19TH CENTURY｜19世紀に付け足された',(1080,854,1770,904),24,'ja')
    if k in TOP:
        three=k=='D_card_three'
        for i,(key,val) in enumerate(zip(TOP[k],CARDS[k])):
            if frame<ev[key]:continue
            alpha=intensity(frame,ev[key])
            old=three and i<2 and frame>=ev[TOP[k][i+1]]
            ink=mix(SOFT if old else INK,alpha)
            if three and i==3:
                p.text(val,(90,511,1830,550),30,'ja',ink)
            else:
                y=(48,225,373)[i] if three else (52+122*i)
                card(p,val,(35,y,1885,y+((171,142,137)[i] if three else 119)),ink,mix(RULE,alpha))
        if k in ('D_card_gjermundbu','D_card_vekso'):
            p.text(CARDS[k][-1],(560,16,1860,48),23,'ja',SOFT)
    return p


def thumbnail(scale=1.5):
    OUT.mkdir(parents=True,exist_ok=True)
    RECORD.mkdir(parents=True,exist_ok=True)
    # Original head extends from the plume at y=1001 to the beard at y=1195.
    crop_w,crop_h=round(660/scale),round(647/scale)
    x,y=1629-crop_w//2,1001-round(51/scale)
    crop=(x,y,x+crop_w,y+crop_h)
    canvas=Image.new('RGB',(1280,720),'#201a16')
    canvas.paste(original('H08-C').crop(crop).resize((round(crop_w*scale),round(crop_h*scale)),Image.Resampling.LANCZOS),(0,0))
    d=ImageDraw.Draw(canvas)
    centered(d,'NO\nHORNS?',(665,42,1275,578),119)
    centered(d,'QUIET ORIGINS',(0,650,1280,714),47)
    folder=HERE/'サムネ確認用/wom18'
    for suf,img in [('',canvas),('_168px',canvas.resize((168,95),Image.Resampling.LANCZOS))]:
        name='wom18_サムネA_v02'+suf+'.jpg'
        img.save(folder/name,quality=94,optimize=True)
        data=(folder/name).read_bytes()
        assert len(data)<=1_000_000
        (OUT/('EP018_thumbnail_A_v02'+suf+'.jpg')).write_bytes(data)
    save(RECORD/'thumbnail.json',dict(crop=crop,scale=scale,head_including_helmet_px=round(194*scale)))

if __name__=='__main__':thumbnail()
