from PIL import Image,ImageDraw,ImageFont
from wom21_voice import HERE,ROOT,ASSETS,save
from shutil import copyfile
def make():
    folder=HERE/'サムネ確認用/wom21';folder.mkdir(exist_ok=True,parents=True)
    crop=(0,500,4528,3047)
    im=Image.open(ASSETS['T01-B']['original']).crop(crop).convert('RGB').resize((1280,720),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',112)
    for y,line in [(18,'WHO'),(115,'STARTED IT?')]:
        d.text((24,y),line,font=f,anchor='lt',fill='#fff9e9',stroke_width=5,stroke_fill='#29251e')
    d.rectangle((726,654,1280,720),fill='#29251e')
    d.text((1003,686),'QUIET ORIGINS',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',40),anchor='mm',fill='#f5eedf')
    stats={}
    for end,size in [('',(1280,720)),('_168px',(168,95))]:
        p=folder/f'wom21_サムネA{end}.jpg'
        im.resize(size,Image.Resampling.LANCZOS).save(p,quality=94,optimize=True)
        assert p.stat().st_size<=1000000
        stats[p.name]=p.stat().st_size;copyfile(p,ROOT/'deliverables'/f'EP021_thumbnail_A{end}_v01.jpg')
    save(ROOT/'records/thumbnail.json',dict(source='T01-B',crop=crop,scale=1280/4528,bytes=stats))
if __name__=='__main__':make()
