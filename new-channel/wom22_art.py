"""Restrict every animation to artwork-only source crops."""
from functools import lru_cache

from PIL import Image, ImageEnhance, ImageStat

from wom22_voice import ASSETS, ROOT, read, save

# Source pixel coordinates after rotation, where applicable.
CROPS = {
    'Z01-A': (290, 145, 2100, 3840),
    'Z01-B': (140, 190, 1858, 1514),
    'Z01-C': (90, 200, 4270, 6430),
    'Z02-A': (30, 35, 3820, 2560),
    'Z02-C': (455, 2320, 2525, 3825),
    'Z03-A': (330, 810, 3650, 2000),
    'Z03-C': (475, 260, 3290, 2920),
    'Z04-B': (820, 490, 3020, 2030),
    'Z06-A': (146, 314, 785, 1884),
    'Z06-D': (24, 20, 1980, 1465),
    'Z06-C': (2180, 160, 3790, 2640),
    'Z07-C': (320, 410, 3450, 2504),
    'Z07-B': (2870, 595, 3380, 2585),
    'Z08-A': (225, 209, 3330, 3310),
    'Z09-A': (265, 202, 1270, 1660),
    'Z10-A': (105, 115, 2870, 1855),
    'Z12-C': (105, 180, 2550, 3660),
}
MARKS = {
    'dragon': [(710, 950, 829, 1556)],
    'horse_rat': [(3083, 2188, 3206, 2580), (2911, 598, 3052, 786)],
    'fire': [(2902, 1405, 3046, 2183)],
}
MARK = '#d54736'
BRIGHTNESS = 1.16
JADE_ROWS = [(475, 310, 3290, 1133), (475, 1133, 3290, 1985), (475, 1985, 3290, 2885)]


def viewport(key):
    if key == 'Z04-B':
        return (60, 155, 865, 891)
    if key == 'Z01-A':
        return (60, 133, 1150, 895)
    return (60, 145, 1860, 895)


def geometry(key, scale, shot, events):
    a, b = shot['start'], shot['end'] - 1
    l, t, r, bottom = CROPS[key]
    x, y, x2, y2 = viewport(key)
    w, h = (x2-x)*scale, (y2-y)*scale
    fit = min(w/(r-l), h/(bottom-t), 1.0)

    def cam(magnification, center_x, center_y):
        z = min(1.0, magnification)
        return [center_x-w/z/2, center_y-h/z/2, w/z, h/z]

    def center(mult=1, fx=.5, fy=.5):
        return cam(fit*mult, l+(r-l)*fx, t+(bottom-t)*fy)

    if key == 'Z01-A':
        return [(a, cam(fit*2.2, 1195, 2600)), (b, cam(fit*2.95, 1110, 2650))]
    if key == 'Z01-C':
        return [(a, cam(min(w/1870, h/1070), 1200, 5720)),
                (b, cam(min(w/2950, h/1720), 1490, 5660))]
    if key == 'Z03-A':
        return [(a, center(1.02, .48)), (b, center(1.02, .52))]
    if key == 'Z06-A':
        return [(a, center(1.22, .50, .60)), (events['deer'], center(1.22, .50, .60)),
                (b, center(1.98, .52, .66))]
    if key == 'Z07-C':
        return [(a, center()), (a+60, center()), (a+108, cam(.87*scale, 770, 1255)),
                (b, cam(.87*scale, 770, 1255))]
    if key == 'Z07-B':
        before = center()
        after = cam(.85*scale, 2965, 1795)
        switch = events['fire']
        return [(a, before), (switch, before), (switch+48, after), (b, after)]
    if key == 'Z03-C':
        raise ValueError('Jade animals use three independent row crops')
    if key == 'Z12-C':
        return [(a, center(1.13, .49, .44)), (b, center(1.29, .49, .42))]
    end = {'Z02-C': (1.20, .52, .47), 'Z06-C': (1.12, .52, .44),
           'Z09-A': (1.08, .52, .48), 'Z08-A': (1.11, .50, .48),
           'Z01-B': (1.38, .50, .58)}.get(key, (1.09, .51, .49))
    return [(a, center()), (b, center(*end))]


def prepare():
    folder = ROOT / '_work/native'
    folder.mkdir(parents=True, exist_ok=True)
    measures = {}
    manifest = ROOT/'_work/native_crops.json'
    cached = {} if not manifest.is_file() else read(manifest)
    for key, crop in CROPS.items():
        dest = folder / f'{key}.jpg'
        if dest.exists() and cached.get(key) == list(crop) and key != 'Z01-B':
            continue
        with Image.open(ASSETS[key]['original_path']) as source:
            if key == 'Z10-A':
                source = source.transpose(Image.Transpose.ROTATE_270)
            assert 0 <= crop[0] < crop[2] <= source.width
            assert 0 <= crop[1] < crop[3] <= source.height
            region = source.crop(crop).convert('RGB')
            if key == 'Z01-B':
                enhanced = ImageEnhance.Brightness(region).enhance(BRIGHTNESS)
                boxes = {'white': (760, 650, 905, 785), 'black': (835, 990, 1020, 1110),
                         'surrounding': (570, 710, 730, 840)}
                for name, box in boxes.items():
                    measures[name] = [round(ImageStat.Stat(im.crop(box).convert('L')).mean[0], 3)
                                      for im in (region, enhanced)]
                region = enhanced
            region.save(dest, quality=98, subsampling=0)
    save(manifest, CROPS)
    save(ROOT / 'records/kitten_luma.json', {'brightness': BRIGHTNESS, 'boxes': boxes,
                                            'mean_luma_before_after': measures})


@lru_cache(maxsize=1)
def intermediate(key):
    with Image.open(ROOT / f'_work/native/{key}.jpg') as source:
        return source.convert('RGB')
