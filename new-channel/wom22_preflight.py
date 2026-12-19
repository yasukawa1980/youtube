"""Make low-resolution snapshots from the same camera and labels before encoding."""
from PIL import Image, ImageDraw

from wom22_art import CROPS, MARK, MARKS, geometry, intermediate, prepare, viewport
from wom22_graphics import PAPER, CARDS, TABLE, plate
from wom22_render import at, jade_stages
from wom22_voice import ROOT, read


def main():
    prepare()
    base = ROOT/'en'
    shots = read(base/'records/shot_plan.json')
    events = {event['key']:event['frame'] for event in read(base/'records/phrase_events.json')}
    keys = [sh for sh in shots if sh['key'] not in ('opening','endcard')]
    for offset in range(0,len(keys),6):
        chosen = keys[offset:offset+6]
        sheet = Image.new('RGB',(1280,250*((len(chosen)+1)//2)), '#29251e')
        draw = ImageDraw.Draw(sheet)
        for i,sh in enumerate(chosen):
            k,a,b = sh['key'],sh['start'],sh['end']
            active = set(events)|{'start',*(ev for ev,_ in TABLE)}
            if k == 'Z01-A':
                active.remove('title_off')
            canvas = plate(k,1,active).im
            if k == 'Z03-C':
                canvas = next(jade_stages(sh,1))[1]
            elif k in CROPS:
                x,y,X,Y = viewport(k)
                l,t,_,_ = CROPS[k]
                f = {'Z07-B': events['fire']-2,'Z07-C': a+110}.get(k,(a+b-1)//2)
                cx,cy,cw,ch = at(geometry(k,1,sh,events),f)
                w,h = X-x,Y-y
                art = intermediate(k).transform((w,h), Image.Transform.AFFINE,
                    (cw/w,0,cx-l,0,ch/h,cy-t),Image.Resampling.BILINEAR,fillcolor=PAPER)
                m = {'Z07-B':'horse_rat','Z07-C':'dragon'}.get(k)
                if m:
                    for L,T,R,B in MARKS[m]:
                        ImageDraw.Draw(art).rectangle(((L-cx)*w/cw,(T-cy)*h/ch,
                            (R-cx)*w/cw,(B-cy)*h/ch),outline=MARK,width=2)
                canvas.paste(art,(x,y))
            x,y=i%2*640,i//2*250
            sheet.paste(canvas.resize((400,225),Image.Resampling.LANCZOS),(x+120,y+22))
            draw.text((x+120,y+4),k,fill='white')
        sheet.save(ROOT/'review'/f'preflight_{offset//6+1}.jpg',quality=91)


if __name__=='__main__':
    main()
