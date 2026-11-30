"""Thumbnails use only the approved Met photographs and the series type treatment."""
from PIL import Image,ImageDraw,ImageFont,ImageOps
from wom15_thumbnails import centered,FONT
from wom17_art import MANIFEST
from wom17_voice import HERE
def run():
    dst=HERE/'サムネ確認用/wom17'
    panel=Image.new('RGB',(360,122),'#eee5cd')
    for i,(key,k,crop,words,size) in enumerate([
        ('A','C01-A',(.29,.096,.86,.52),'GODS?\nNOT QUITE',95),
        ('B','C06-A',(.45,.042,.93,.38),'TONS OF\nCAT MUMMIES',73)]):
        im=Image.new('RGB',(1280,720),'#201a16');src=Image.open(MANIFEST[k]['original']).convert('RGB')
        source=src.crop(tuple(round(v*n) for v,n in zip(crop,src.size*2)))
        im.paste(ImageOps.fit(source,(660,647),centering=(.5,.4)))
        draw=ImageDraw.Draw(im);centered(draw,words,(673,55,1274,580),size)
        centered(draw,'QUIET ORIGINS',(0,651,1280,715),47)
        path=dst/f'wom17_サムネ{key}.jpg';im.save(path,quality=93,optimize=True)
        assert path.stat().st_size<1000000
        panel.paste(im.resize((168,95),Image.Resampling.LANCZOS),(5+181*i,24))
        ImageDraw.Draw(panel).text((6+181*i,2),key,font=ImageFont.truetype(FONT,16),fill='#201a16')
    panel.save(dst/'wom17_サムネAB_168px.jpg',quality=95)
if __name__=='__main__':run()
