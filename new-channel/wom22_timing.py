"""Independent native narration timings and bilingual shot events for EP022."""

import sys

import wom20_timing as alignment
from wom22_voice import EPISODE, ROOT, read, save, voice

SHOTS = [
    ['Z01-A'], ['Z03-A'], ['Z02-A', 'Z02-C', 'Z01-C'], ['Z04-B'],
    ['D_card_tomb', 'D_card_rat', 'D_card_ox'],
    ['Z06-A', 'Z06-D', 'Z06-C', 'D_table'], ['Z07-C', 'Z07-B'],
    ['Z08-A', 'Z09-A'], ['Z10-A', 'Z01-B'], ['D_card_vietnam'],
    ['Z03-C'], ['Z12-C'], ['credits'],
]

CUES = {
    'P01': [('title_off', 'There is a rat', '鼠がいて', '')],
    'P03': [('Z02-C', 'It rode across', '牛の背に乗って', ''),
            ('Z01-C', 'The cat arrived too late', '猫は間に合わず', '')],
    'P04': [('count', 'to count the days', '日を数えました', 'ヒオカゾエ')],
    'P05': [('buried', '217 BC', '紀元前217年', 'キゲンゼン'),
            ('almanac', 'almanac', '日の吉凶', 'ヒノキッキョオ'),
            ('thief', 'what the thief looked like', '泥棒の人相', 'ドロボオノ'),
            ('D_card_rat', 'The day of the rat', '鼠の日なら', ''),
            ('mouth', 'pointed mouth', '口がとがり', 'クチガ'),
            ('whiskers', 'thin whiskers', 'ひげが薄く', 'ヒゲガ'),
            ('hands', 'black hands', '手が黒い', 'テガクロイ'),
            ('D_card_ox', 'The day of the ox', '牛の日なら', ''),
            ('nose', 'large nose', '鼻が大きく', 'ハナガ'),
            ('neck', 'long neck', '首が長い', 'クビガ')],
    'P06': [('deer', 'a deer', '鹿がいます', 'シカガ'),
            ('Z06-D', 'Where we expect the sheep', '羊がいるはずの', ''),
            ('Z06-C', 'Another almanac', '北西の放馬灘', ''),
            ('D_table', 'The two lists', '二つの書物で', ''),
            ('neither', 'neither one', '猫はどちらにも', 'ネコワ')],
    'P07': [('Z07-B', 'Some said', '動物の強い弱いは', ''),
            ('fire', 'If water overcomes fire', '水が火に勝つのなら', '')],
    'P08': [('Z09-A', 'It was written', '母の名で書かれた', '')],
    'P09': [('Z01-B', 'The earliest house cat', 'この研究で確かめられた', '')],
    'P10': [('vietnam', 'usually not the rabbit', 'ふつう、兎ではなく', 'フツウ'),
            ('dictionary', '1651', '1651年', ''),
            ('sound', 'The name of the sign', '卯を表す', ''),
            ('theory', 'Nobody knows', '確かなことは', 'タシカナ')],
}


def configure():
    alignment.ROOT = alignment.prior.ROOT = alignment.timeline.ROOT = ROOT
    alignment.voice = voice
    alignment.timeline.content = voice.content
    voice.REPLACEMENTS = read(ROOT / 'records/approved_reading_corrections.json')
    voice.PHONEMES = read(ROOT / 'records/english_phoneme_corrections.json')


def build(lang):
    configure()
    alignment.timeline.build(lang, holds={'P05': 1.18, 'P06': 1.18, 'P10': 1.18})
    base = ROOT / lang
    out = base / 'deliverables'
    (out / f'EP014_Oni_{lang}_v01_1080p30.srt').replace(out / f'{EPISODE}_{lang}_v01_1080p30.srt')
    master = read(base / 'records/master_timeline.json')
    tts = alignment.model() if lang == 'en' else None
    shots, events = [], []
    for segment, keys in zip(master['segments'], SHOTS, strict=True):
        pid = segment['id']
        start = 0 if pid == 'P01' else round(segment['start'] * 30)
        end = round(segment['end'] * 30)
        when = {}
        for key, en, ja, kana in CUES.get(pid, []):
            word = en if tts else ja
            cue = next(c for c in segment['cues'] if word in c['text'])
            seconds = cue['start'] + alignment.offset(cue, cue['text'].index(word), tts, kana)
            assert cue['start'] <= seconds < cue['end'], (key, seconds, cue)
            frame = when[key] = round(seconds * 30)
            events.append(dict(key=key, segment=pid, frame=frame, seconds=frame / 30, words=word))
        cuts = [start, *(when[k] for k in keys[1:]), end]
        for key, a, b in zip(keys, cuts, cuts[1:]):
            assert b > a, (key, a, b)
            shots.append(dict(key=key, segment=pid, start=a, end=b, frames=b-a))
        brand = {'P02': 'opening', 'P13': 'endcard'}.get(pid)
        if brand:
            a, b = [round(t * 30) for t in master['brand_intervals'][brand]]
            shots.append(dict(key=brand, segment=brand, start=a, end=b, frames=b-a))
    assert all(a['end'] == b['start'] for a, b in zip(shots, shots[1:]))
    assert shots[-1]['frames'] == 300
    save(base / 'records/shot_plan.json', shots)
    save(base / 'records/phrase_events.json', events)
    alignment.prior.audio(lang)
    for ext in ('m4a', 'wav'):
        (out / f'EP017_audio_{lang}.{ext}').replace(out / f'EP022_audio_{lang}.{ext}')


if __name__ == '__main__':
    build(sys.argv[1])
