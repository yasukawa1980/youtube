from PIL import Image,ImageDraw,ImageFont
from wom19_voice import HERE,ROOT,ASSETS,save
from shutil import copyfile
def make():
    folder=HERE/'サムネ確認用/wom19';folder.mkdir(exist_ok=True,parents=True)
    crop=(0,284,950,818)
    im=Image.open(ASSETS['J01-A2']['original']).crop(crop).resize((1280,720),Image.Resampling.LANCZOS)
    d=ImageDraw.Draw(im)
    f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf',132)
    d.text((43,16),'WHY 108?',font=f,anchor='lt',fill='#fff9e9',stroke_width=5,stroke_fill='#29251e')
    d.rectangle((0,651,1280,720),fill='#29251e')
    d.text((640,685),'QUIET ORIGINS',font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',40),anchor='mm',fill='#f5eedf')
    stats={}
    for end,size in [('',(1280,720)),('_168px',(168,95))]:
        p=folder/f'wom19_サムネA{end}.jpg'
        im.resize(size,Image.Resampling.LANCZOS).save(p,quality=94,optimize=True)
        assert p.stat().st_size<=1000000
        stats[p.name]=p.stat().st_size;copyfile(p,ROOT/'deliverables'/f'EP019_thumbnail_A{end}_v01.jpg')
    save(ROOT/'records/thumbnail.json',dict(source='J01-A2',crop=crop,scale=1280/950,bytes=stats))
if __name__=='__main__':make()
