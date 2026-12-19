"""Render the approved A composition from the unmodified museum image."""
from shutil import copyfile

from PIL import Image, ImageDraw, ImageFont

from wom22_voice import ASSETS, HERE, ROOT, save

FONTS = '/System/Library/Fonts/Supplemental/'


def make():
    left, top, right = 3187*.375, 4000*.535, 3187*.805
    crop = (left, top, right, top+(right-left)*9/16)
    with Image.open(ASSETS['Z01-D']['original_path']) as source:
        assert source.size == (3187, 4000)
        image = source.resize((1280, 720), Image.Resampling.LANCZOS, box=crop).convert('RGB')
    draw = ImageDraw.Draw(image)
    bold = ImageFont.truetype(FONTS + 'Arial Bold.ttf', 132)
    for y, label in [(38, 'WHY'), (174, 'NO CAT?')]:
        bounds = draw.textbbox((664, y), label, font=bold, anchor='lt', stroke_width=8)
        assert bounds[2] <= 1270
        draw.text((664, y), label, font=bold, anchor='lt', fill='#fff9e9',
                  stroke_width=8, stroke_fill='#191713')
    draw.rectangle((960, 658, 1280, 720), fill='#191713')
    draw.text((1120, 689), 'QUIET ORIGINS', font=ImageFont.truetype(FONTS + 'Arial Bold.ttf', 32),
              anchor='mm', fill='#fff9e9')
    folder = HERE / 'サムネ確認用/wom22'
    files = {}
    for suffix, size in [('', (1280, 720)), ('_168px', (168, 95))]:
        path = folder / f'wom22_サムネA{suffix}.jpg'
        image.resize(size, Image.Resampling.LANCZOS).save(path, quality=94, optimize=True)
        files[path.name] = path.stat().st_size
        assert files[path.name] <= 1_000_000
        copyfile(path, ROOT / 'deliverables' / f'EP022_thumbnail_A{suffix}_v01.jpg')
    save(ROOT / 'records/thumbnail.json', {'source': 'Z01-D', 'crop': crop,
                                         'scale': 1280 / (right-left), 'bytes': files})


if __name__ == '__main__':
    make()
