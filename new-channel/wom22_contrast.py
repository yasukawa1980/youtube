"""Measure fully lit card contrast in frames extracted from the final encodes."""

import math

import numpy as np
from PIL import Image

from wom22_art import MARKS, viewport
from wom22_graphics import CARDS
from wom22_render import at
from wom22_voice import ROOT, read, save


def measure(lang, tag):
    base = ROOT/lang
    qa = read(base/'records'/f'qa_{tag}.json')
    frame_map = sorted({0,30,60,90,*qa['extracts'].values(),*(f for triplet in qa['frames_reviewed'] for f in triplet)})
    scale = int(tag)
    shots = read(base/'records'/f'render_shots_{tag}.json')
    cards = {'Z04-B','D_table',*CARDS}
    results = []
    for sh, tri in zip(shots,qa['frames_reviewed'],strict=True):
        key = sh['key']
        if key not in cards:
            continue
        name = base/'_work'/f'frame_check_{tag}'/f'{frame_map.index(tri[-1])+1:03}.jpg'
        with Image.open(name) as frame:
            shot = np.asarray(frame,dtype=np.float32)/255
        linear = np.where(shot<=.04045,shot/12.92,((shot+.055)/1.055)**2.4)
        gray = linear @ np.array([.2126,.7152,.0722])
        factor = 2/(3*scale)
        for m in qa['layout']:
            if m['key']!=key:
                continue
            l,t,r,b = m['ink_box']
            roi = gray[math.floor(t*factor):math.ceil(b*factor), math.floor(l*factor):math.ceil(r*factor)]
            ink, paper = np.percentile(roi,[3,90])
            contrast = float((paper+.05)/(ink+.05))
            results.append(dict(key=key,frame=tri[-1],text=m['text'],contrast=contrast,
                                paper=float(paper),ink=float(ink)))
    save(base/'records'/f'decoded_contrast_{tag}.json',results)
    by_key = {sh['key']:sh for sh in shots}
    for key, asset in [('dragon','Z07-C'),('horse_rat','Z07-B'),('fire','Z07-B')]:
        sh = by_key[asset]
        f = qa['extracts'][key]
        viewport_x, viewport_y, _, _ = viewport(asset)
        sx,sy,sw,shgt = at(sh['camera_nodes'],f)
        z = sh['viewport']/sw
        with Image.open(base/'review'/f'{key}_{tag}.jpg') as image:
            for i,(l,t,r,b) in enumerate(MARKS[key],1):
                x1,y1,x2,y2 = [(origin*scale+(value-src)*z)*factor for origin,value,src in
                               [(viewport_x,l,sx),(viewport_y,t,sy),(viewport_x,r,sx),(viewport_y,b,sy)]]
                box = (math.floor(x1)-5,math.floor(y1)-5,math.ceil(x2)+5,math.ceil(y2)+5)
                image.crop(box).save(base/'review'/f'{key}_detail_{tag}_{i}.jpg',quality=97)
    print(lang,tag,min((r['contrast'],r['key'],r['text']) for r in results))


if __name__ == '__main__':
    import sys
    measure(*sys.argv[1:3])
