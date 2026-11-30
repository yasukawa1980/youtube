"""Approved source compositions and bilingual claim cards for the sacred cats episode."""
from functools import lru_cache
import re
from PIL import Image, ImageDraw, ImageFilter
from wom15_boards import Plate, PAPER, INK, SOFT, RULE, VERMILION
from wom15_art import block
from wom17_voice import HERE, read
MANIFEST = {a['id']:a for a in read(HERE/'research/wom17_素材台帳_20261130.json')['assets']}
SCRIPT = (HERE/'wom17_制作依頼_20261130.md').read_text()
USED = {v for seg in read(HERE/'episodes/EP017_SacredCats/records/content_en.json')['segments'] for v in seg['visuals']}
ASSETS = {k:a for k,a in MANIFEST.items() if k in USED}
# Tight rectangles located by reading the original within the ledger's search area.
BOXES = {
 'C05-A':[(.229,.477,.969,.497),(.230,.550,.710,.570)],
 'C09-C':[(.194,.161,.916,.257)],
 'C10-A':[(.146,.722,.944,.797),(.148,.818,.479,.837)],
 'C09-B':[(.162,.430,.792,.453),(.163,.505,.795,.576)],
 'C14-A':[(.337,.129,.755,.178)],
 'C08-B':[(.064,.343,.901,.373)],
 'C08-C':[(.251,.765,.565,.786)],
 'C08-D':[(.091,.489,.906,.529)]}
NOTES={};LABELS={}
for line in SCRIPT.splitlines():
    m=re.match(r'^- \*\*(C\d+-[A-Z])\*\*',line)
    if not m:continue
    k=m[1]
    # Match only literal approved bilingual captions.
    for phrase in re.findall(r'`([^`]+)`',line):
        if '｜' not in phrase:continue
        if phrase.startswith(('PRINTED','MAGAZINE')):LABELS[k]=phrase
        elif k in BOXES or k in ['C02-A','C16-W']:NOTES[k]=phrase
LABELS['C08-D']=LABELS['C08-C']
for k in ASSETS:
    if k in ('C04-A','C11-A'):LABELS[k]='TOMB PAINTING, MODERN COPY｜墓の壁画・近代の模写'
    elif k.startswith(('C13','C17')):
        year=ASSETS[k]['date'];LABELS[k]=f'PRINT ({year})｜版画（{year}）'
    elif k=='C16-W':LABELS[k]='COIN｜硬貨'
    else:LABELS.setdefault(k,'OBJECT｜器物')
CLAIMS=['Cats were gods｜猫は神だった','Killing a cat meant death｜猫を殺すと死刑','Cats were mummified out of love｜猫は愛されてミイラになった']
STAMPS=['GODS IN CAT FORM｜猫の姿の神々','A CROWD, NOT A LAW｜決まりでなく群衆','HALF TRUE｜半分だけ本当']
KEYS=['D_check_list','D_check_1','D_check_2','D_check_all']
def board(s,active,count,pop=1,all_lit=False):
    p=Plate(s);p.label('CHECK｜点検')
    for i,(claim,stamp) in enumerate(zip(CLAIMS,STAMPS)):
        y=115+i*238; bounds=(65,y,1110,y+207)
        p.pair(claim,bounds,62,38,RULE,INK if i==active or all_lit else SOFT)
        if i<count:
            scale=pop if i==count-1 else 1
            dx=314*scale;dy=79*scale;cx=1508;cy=y+103
            b=(cx-dx,cy-dy,cx+dx,cy+dy)
            p.box(b,PAPER,VERMILION,4);p.pair(stamp,b,round(54*scale),round(31*scale),None,VERMILION)
            p.padding(len(p.metrics)-2,b)
    return p
@lru_cache(maxsize=1)
def source(k):return Image.open(MANIFEST[k]['original']).convert('RGB')
def opening(s):
    p=Plate(s);im=source('C17-C');w,h=p.im.size
    bg_scale=min(w/im.width,h/im.height,1/1.1)
    tile=im.resize(tuple(round(n*bg_scale) for n in im.size),Image.Resampling.LANCZOS)
    p.im.paste(Image.blend(Image.new('RGB',tile.size,PAPER),tile,.28),((w-tile.width)//2,(h-tile.height)//2))
    cat=source('C01-B')
    # Trace the outline on the museum photo. Retain source pixels inside the contour.
    outline=[(118,53),(122,55),(133,68),(144,68),(154,64),(159,51),(163,51),(173,64),(177,78),(181,82),(184,94),(183,106),(180,114),(173,118),(177,130),(181,146),(193,162),(204,175),(216,191),(225,211),(232,231),(236,249),(236,280),(233,301),(229,307),(208,312),(177,312),(167,319),(150,324),(139,321),(138,316),(146,308),(138,307),(136,303),(137,297),(144,292),(148,288),(150,277),(153,261),(154,252),(152,234),(149,213),(146,200),(138,183),(131,167),(127,151),(125,138),(125,121),(130,111),(123,106),(118,100),(116,89),(119,79)]
    mask=Image.new('L',cat.size);ImageDraw.Draw(mask).polygon([(round(x*cat.width/348),round(y*cat.height/340)) for x,y in outline],fill=255)
    scale=min(.50*s,1/1.1);size=tuple(round(n*scale) for n in cat.size)
    pos=(int(w*.56-size[0]*.5),round(h*.5-size[1]*.549))
    p.im.paste(cat.resize(size,Image.Resampling.LANCZOS),pos,mask.filter(ImageFilter.GaussianBlur(2)).resize(size,Image.Resampling.LANCZOS))
    p.box((0,0,710,157),INK)
    for text,y,sz,font in [('OBJECT｜器物    Cat · Egypt, 664–30 BC',13,31,'ja'),('The Cleveland Museum of Art · 1942.776 (CC0)',58,24,'small'),('PRINT (1846)｜版画（1846） · Nile from Luxor',100,23,'ja'),('Wellcome Collection · V0049319',131,17,'small')]:
        block(p,text,20,y,680,sz,font,PAPER)
    return p,dict(key='C01-B',scale=scale,background_scale=bg_scale,opacity=.28,source_size=cat.size,output_box=None)
def art(k,s,u=0,idx=0,mark=False):
    if k=='C01-B':return opening(s)
    p=Plate(s);a=ASSETS[k];im=source(k);iw,ih=im.size;w=1230*s;h=1080*s
    scale=min(w/iw,h/ih,1);cx=iw/2;cy=ih/2;rect=None;source_box=None
    if k in BOXES:
        l,t,r,b=BOXES[k][idx];dest=min(1,w/((r-l)*iw*1.09),h/((b-t)*ih*1.3))
        scale+=(dest-scale)*u;cx+=(iw*(l+r)/2-cx)*u;cy+=(ih*(t+b)/2-cy)*u
        source_box=[l,t,r,b]
    elif k in ['C06-A','C11-A'] and u:
        focus=({'C06-A':[(.54,.048,.89,.32)],'C11-A':[(.055,.72,.29,.985),(.18,.27,.50,.56)]})[k][idx]
        l,t,r,b=focus
        im=im.crop((round(l*iw),round(t*ih),round(r*iw),round(b*ih)))
        iw,ih=im.size;cx=iw/2;cy=ih/2;scale=min(w/iw,h/ih,1);source_box=focus
    def origin(c,span,dim):
        return min(max(c-span/2,0),dim-span) if dim>span else (dim-span)/2
    left=origin(cx,w/scale,iw);top=origin(cy,h/scale,ih)
    panel=im.transform((w,h),Image.Transform.AFFINE,(1/scale,0,left,0,1/scale,top),Image.Resampling.BICUBIC,fillcolor=PAPER)
    p.im.paste(panel,(690*s,0))
    if mark and k in BOXES:
        rect=[round(690*s+(l*iw-left)*scale),round((t*ih-top)*scale),round(690*s+(r*iw-left)*scale),round((b*ih-top)*scale)]
        p.d.rectangle(rect,outline=VERMILION,width=2)
    en,ja=LABELS[k].split('｜')
    y=block(p,en,38,45,610,26,'main');y=block(p,ja,38,y+5,610,22,'ja',SOFT)+20;p.line([(38,y),(637,y)])
    if k in BOXES:
        en,ja=NOTES[k].split('｜');y=block(p,en,38,y+22,610,30,'header');y=block(p,ja,38,y+10,610,23,'ja')
    titles={'C04-A':'Wall painting of a cat killing a serpent, copy by Charles K. Wilkinson, 1920–21','C11-A':'Ipuy and Wife Receive Offerings from Their Children, copy by Norman de Garis Davies','C13-B':'Entrance to the Caves of Beni-Hasan｜ベニ・ハサンの岩窟墓の入口','C16-W':'Tetradrachm of Ptolemy XII'}
    title=titles.get(k,a['title'])
    def face(text):return 'ja' if re.search(r'[ぁ-龯]',text) else 'header'
    for line in title.split('｜'):y=block(p,line,38,y+26,608,28 if k in BOXES else 37,face(line))
    y=block(p,a['date'],38,y+20,608,23,'ja')
    accession=a['accession'].split('/ 原寸')[0]
    y=block(p,a['museum']+' · '+accession,38,y+13,605,19,'ja',SOFT)
    if k=='C16-W':y=block(p,'Photo: Marc Philipp Wahl',38,y+8,605,21,'small')
    if k not in BOXES and k in NOTES:
        en,ja=NOTES[k].split('｜');y=max(y+20,645)
        y=block(p,en,38,y,608,29,'header');y=block(p,ja,38,y+12,608,24,'ja')
    assert y<918,(k,y)
    return p,dict(key=k,scale=scale,source_size=a['dimensions'],source_box=source_box,output_box=rect)
def credits(s):
    p=Plate(s);p.pair('QUIET ORIGINS｜クワイエット・オリジンズ',(100,55,1820,220),65,32,None)
    rows=['English voice: Kokoro / Heart (af_heart)     ·     日本語の声　VOICEVOX:冥鳴ひまり','The Metropolitan Museum of Art     ·     The Cleveland Museum of Art','Wellcome Collection     ·     Universität Würzburg, Martin von Wagner Museum','Internet Archive     ·     Google Books     ·     U.S. National Library of Medicine / PubMed Central','Music: QO_THEME_A02 / Suno']
    for i,row in enumerate(rows):p.text(row,(60,267+i*109,1860,345+i*109),32,'ja' if i==0 else 'small')
    return p
