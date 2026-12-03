"""EP018 artwork panels and the two approved opening cameras."""
import re
from functools import lru_cache
from PIL import Image, ImageDraw
from wom15_boards import Plate,font,PAPER,INK,SOFT,RULE,VERMILION
from wom15_art import block
from wom18_graphics import REQUEST
from wom18_voice import ASSETS

FOCUS={'H02-A':(.20,.22,.88,.77),'H11-A':(321/2074,845/3208,1889/2074,1020/3208),
       'H10-A':(.27,.60,.92,.66),'H08-H':(.21,.30,.80,.33),'H09-X':(.39,.22,.67,.32),
       'H08-A':(.77,.43,.83,.49),'H08-C':(1547/2397,997/3249,1713/2397,1187/3249)}
PAGES={'H11-A','H10-A','H08-H','H09-X'}
LABEL={k:'PAINTING｜絵画' for k in ('H08-C','H08-D','H12-A','H12-B')}
LABEL.update({'H08-A':'PRINT (1877)｜版画（1877）','H02-A':'BOOK ILLUSTRATION (1889)｜刊本の図版（1889）','H13-C':'NEWSPAPER PRINT (1876)｜新聞の版画（1876）'})
NOTE={}
for line in REQUEST.splitlines():
    match=re.match(r'- \*\*(H\d+-[A-Z])\*\*',line)
    if not match:continue
    k=match[1]
    for v in re.findall(r'`([^`]+｜[^`]+)`',line):
        if v.startswith(('PRINTED','ADVERTISEMENT')):LABEL[k]=v
        elif k not in NOTE:NOTE[k]=v
NOTE['H11-A']=next(v for v in re.findall(r'`([^`]+)`',REQUEST) if v.startswith('Saga of Saint Olaf, ch. 216 '))
TITLES={
    'H02-A':'The Viking Age I, p. 58, fig. 1','H11-A':'The Viking Age II, p. 106',
    'H10-A':'Bibliothecae historicae libri XV, V.30, p. 144','H08-H':"Frithiof’s Saga, p. 176",
    'H09-X':'Börsenblatt, no. 279, p. 6450','H13-C':'Das Bühnenfestspielhaus zu Baireuth · Neue Illustrirte Zeitung, 6 August 1876',
}
DATES={'H02-A':'1889','H11-A':'1889','H10-A':'1559','H08-H':'1871','H09-X':'30 November 1889',
       'H13-C':'6 August 1876','H08-A':'1877','H08-C':'1880s','H08-D':'1880s','H12-A':'Undated · before 1935','H12-B':'Undated · before 1935'}
CREATORS={'H08-A':'Lorenz Frølich (drawing) / F. Hendriksen (engraving)','H08-C':'August Malmström','H08-D':'August Malmström','H12-B':'Anna Boberg','H02-A':'P. B. Du Chaillu','H11-A':'P. B. Du Chaillu','H08-H':'Esaias Tegnér / W. L. Blackley','H10-A':'Diodorus of Sicily','H09-X':'Berliner Kunstdruck- u. Verlags-Anstalt'}
@lru_cache(maxsize=1)
def original(k):
    return Image.open(ASSETS[k]['ssd_path']).convert('RGB')

def panel(k,s,u=0,marked=False):
    p=Plate(s);a=ASSETS[k];im=original(k);iw,ih=im.size
    w,h=1230*s,1080*s
    initial=min(w/iw,h/ih,1);scale=initial;cx=iw*.5;cy=ih*.5
    target=FOCUS.get(k);rect=None
    if k=='H09-X' and u>0:
        # Locate the whole advertisement before tightening on the title and plate count.
        ad=(.39,.08,.67,.68)
        if u<=.45:
            target=ad;u=u/.45
        else:
            l,t,r,b=ad
            initial=min(1,w/((r-l)*iw*1.065),h/((b-t)*ih*1.13))
            scale=initial;cx=iw*(l+r)/2;cy=ih*(t+b)/2
            u=(u-.45)/.55
    if target:
        l,t,r,b=target
        dest=min(1,w/((r-l)*iw*1.065),h/((b-t)*ih*1.13))
        scale+=(dest-scale)*u;cx+=(iw*(l+r)/2-cx)*u;cy+=(ih*(t+b)/2-cy)*u
    def origin(c,span,dim):
        return max(0,min(c-span/2,dim-span)) if span<dim else (dim-span)/2
    left=origin(cx,w/scale,iw);top=origin(cy,h/scale,ih)
    if k=='H09-X' and s==2:
        # At native magnification both details fit inside the viewport. Keep the
        # cited lines centred as the camera travels up the narrow advertisement.
        top=cy-h/(2*scale)
    tile=im.transform((w,h),Image.Transform.AFFINE,(1/scale,0,left,0,1/scale,top),Image.Resampling.BICUBIC,fillcolor=PAPER)
    p.im.paste(tile,(690*s,0))
    if marked and target:
        rect=[round(690*s+(l*iw-left)*scale),round((t*ih-top)*scale),round(690*s+(r*iw-left)*scale),round((b*ih-top)*scale)]
        if k in PAGES:p.d.rectangle(rect,outline=VERMILION,width=2*s)
    en,ja=LABEL[k].split('｜')
    y=block(p,en,36,52,614,27,'main')
    y=block(p,ja,36,y+4,614,22,'ja',SOFT)+17
    p.line([(36,y),(645,y)])
    if k in NOTE:
        en,ja=NOTE[k].split('｜')
        y=block(p,en,36,y+22,615,30,'header')
        y=block(p,ja,36,y+9,615,22,'ja')
    title=TITLES.get(k,a['title'])
    y=block(p,title,36,y+32,610,32,'header')
    if k in CREATORS:y=block(p,CREATORS[k],36,y+9,610,23,'small')
    y=block(p,DATES[k],36,y+12,610,23,'small')
    y=block(p,a['institution'],36,y+15,610,23,'small',SOFT)
    y=block(p,a['accession']+' · '+a['rights'].split('（')[0],36,y+5,614,20,'small',SOFT)
    assert y<925,(k,y)
    return p,dict(scale=scale,source_box=target,output_box=rect)
def credits(s):
    p=Plate(s);p.pair('QUIET ORIGINS｜クワイエット・オリジンズ',(70,45,1850,183),62,30,None)
    rows=['English voice: Kokoro / Heart (af_heart)    ·    日本語の声　VOICEVOX:冥鳴ひまり','Nationalmuseum, Stockholm    ·    Statens Museum for Kunst','Biodiversity Heritage Library    ·    Library of Congress    ·    Internet Archive','Universitätsbibliothek Basel / e-rara    ·    SLUB Dresden','Österreichische Nationalbibliothek / ANNO','Music: QO_THEME_A02 / Suno']
    for i,text in enumerate(rows):p.text(text,(55,215+101*i,1865,283+101*i),34,'ja' if i==0 else 'small')
    return p
def opening_layer(s,folder):
    title=Plate(s);title.box((0,0,1520,170),INK)
    title.pair('DID VIKINGS REALLY WEAR HORNED HELMETS?｜バイキングは本当に角のある兜をかぶっていたのか',(0,0,1520,170),64,36,None,PAPER)
    title.im.crop((0,0,1520*s,170*s)).save(folder/'title.png')
    tag=Plate(s);tag.box((0,0,790,107),INK)
    block(tag,'PAINTING｜絵画   Anna Boberg · Beach. Study from North Norway',15,16,762,20,'ja',PAPER)
    block(tag,'Undated, before 1935 · Nationalmuseum, NM 4323 (Public Domain)',15,60,762,22,'small',PAPER)
    tag.im.crop((0,0,790*s,107*s)).save(folder/'tag.png')
