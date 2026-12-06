from PIL import Image,ImageDraw,ImageFont
from wom20_voice import HERE,ROOT,ASSETS,save
from shutil import copyfile
def make():
    folder=HERE/'サムネ確認用/wom20';folder.mkdir(exist_ok=True,parents=True)
    crop=(0,1890,6376,5476)
    im=Image.open(ASSETS['M01-C']['original']).crop(crop).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',112)
    for y,line in [(18,'THREE'),(119,'KINGS?')]:
        d.text((1236,y),line,font=f,anchor='rt',fill='#fff9e9',stroke_width=5,stroke_fill='#29251e')
    d.rectangle((726,654,1280,720),fill='#29251e')
    d.text((1003,686),'QUIET ORIGINS',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',40),anchor='mm',fill='#f5eedf')
    stats={}
    for end,size in [('',(1280,720)),('_168px',(168,95))]:
        p=folder/f'wom20_サムネA{end}.jpg'
        im.resize(size,Image.Resampling.LANCZOS).save(p,quality=94,optimize=True)
        assert p.stat().st_size<=1000000
        stats[p.name]=p.stat().st_size;copyfile(p,ROOT/'deliverables'/f'EP020_thumbnail_A{end}_v01.jpg')
    save(ROOT/'records/thumbnail.json',dict(source='M01-C',crop=crop,scale=1280/6376,bytes=stats))
if __name__=='__main__':make()
