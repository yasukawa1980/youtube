"""Source crops, viewport geometry and motion for the ten licensed originals."""
from pathlib import Path
from functools import lru_cache
from PIL import Image
from wom21_voice import ROOT,ASSETS
Image.MAX_IMAGE_PIXELS=110_000_000

# Source pixel coordinates after the clockwise rotation for T02-A.
CROPS={
 'T01-A':(125,116,2310,1838),'T02-A':(0,0,2527,1865),
 'T03-B':(1450,1620,4050,3980),'T04-B':(50,50,2588,3640),
 'T06-B':(350,1050,7060,3200),'T07-A':(0,0,2000,2393),
 'T08-A':(1392,2147,2440,2993),'T09-A':(100,115,2800,3710),
 'T12-A':(2240,3940,3722,4849),'T13-D':(850,580,8990,7530)}
MARKS={'tree':(608,1469,1314,1522),'play':(527,1603,727,1654)}
MARK='#ff512a'
def viewport(k):
    if k=='T03-B':return (900,130,1890,905)
    if k=='T06-B':return (60,225,1860,661)
    return (40,227 if k in ('T04-B','T07-A','T08-A','T09-A','T12-A') else 126,1880,905)
def geometry(k,s,sh,ev):
    a,b=sh['start'],sh['end']-1
    l,t,r,bt=CROPS[k];x,y,X,Y=viewport(k)
    w,h=(X-x)*s,(Y-y)*s
    fit=min(1,w/(r-l),h/(bt-t))
    def cam(scale,fx=.5,fy=.5):
        scale=min(1,scale)
        cx=l+(r-l)*fx;cy=t+(bt-t)*fy
        return [cx-w/scale/2,cy-h/scale/2,w/scale,h/scale]
    if k=='T07-A':
        end=cam(min(1,.94*s),.455,.645)
        return [(a,cam(fit)),(a+60,cam(fit)),(min(ev['tree'],a+108),end),(b,end)]
    if k=='T02-A':
        return [(a,cam(fit)),(ev['family1843'],cam(fit)),(b,cam(fit*1.59,.51,.48))]
    if k=='T06-B':
        scale=min(1,max(w/(r-l),h/(bt-t))*1.21)
        return [(a,cam(scale,.42,.52)),(b,cam(scale,.58,.52))]
    # Keep the entire small December engraving visible, including its outline.
    if k=='T08-A':
        return [(a,cam(fit*.90)),(b,cam(fit))]
    factors={
        'T01-A':(1.32,2.17,.46,.31),'T03-B':(1,1.20,.54,.51),
        'T04-B':(1,1.18,.50,.54),'T09-A':(1,1.52,.49,.36),
        'T12-A':(.93,1.03,.48,.5),'T13-D':(1.65,2.15,.58,.42)}
    m,n,fx,fy=factors[k]
    return [(a,cam(fit*m)),(b,cam(fit*n,fx,fy))]
def prepare():
    folder=ROOT/'_work/native';folder.mkdir(parents=True,exist_ok=True)
    for k,box in CROPS.items():
        target=folder/(k+'.jpg')
        if target.exists():continue
        with Image.open(ASSETS[k]['original']) as src:
            if k=='T02-A':src=src.transpose(Image.Transpose.ROTATE_270)
            region=src.crop(box).convert('RGB')
            if k=='T13-D':region.thumbnail((5080,4800),Image.Resampling.LANCZOS)
            region.save(target,quality=98,subsampling=0)
@lru_cache(maxsize=1)
def intermediate(k):
    with Image.open(ROOT/f'_work/native/{k}.jpg') as f:return f.convert('RGB')

