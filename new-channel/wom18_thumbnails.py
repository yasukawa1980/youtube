"""Thumbnail A uses the approved head-and-shoulders crop at original pixel size."""
from PIL import Image,ImageDraw
from wom15_thumbnails import centered
from wom18_art import original
from wom18_voice import ROOT,HERE,save
import shutil
def make():
    folder=HERE/'サムネ確認用/wom18';out=ROOT/'deliverables'
    im=Image.new('RGB',(1280,720),'#201a16')
    crop=(1305,826,1965,1473)
    im.paste(original('H08-C').crop(crop),(0,0))
    draw=ImageDraw.Draw(im)
    centered(draw,'NO\nHORNS?',(665,42,1275,578),119)
    centered(draw,'QUIET ORIGINS',(0,650,1280,714),47)
    for suffix,plate in [('',im),('_168px',im.resize((168,95),Image.Resampling.LANCZOS))]:
        file=folder/('wom18_サムネA'+suffix+'.jpg');plate.save(file,quality=94,optimize=True)
        assert file.stat().st_size<=1_000_000
        shutil.copy2(file,out/('EP018_thumbnail_A'+suffix+'_v01.jpg'))
    save(ROOT/'records/thumbnail.json',dict(source='H08-C',source_px=crop,output_px=[660,647],scale=1,thumbnail_bytes=(folder/'wom18_サムネA.jpg').stat().st_size))
if __name__=='__main__':make()
