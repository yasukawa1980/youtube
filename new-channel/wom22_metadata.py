"""Preserve approved subtitle text and prepare localized upload descriptions."""
import re
import shutil
import sys

from wom01_subtitles import to_srt
from wom22_graphics import JA_TITLES, MUSIC, VOICE, museum_label
from wom22_timing import alignment, configure
from wom22_voice import ASSETS, EPISODE, ROOT, read, save, voice

OUT = ROOT / 'deliverables'
INTRO = {
    'en': 'A famous tale blames the rat for the missing cat. Bamboo daybooks, a letter, and a study of ancient bones tell a different story about how the twelve animals took shape. The character 羊 can refer to both sheep and goats.',
    'ja': '十二支に猫がいない理由を、有名な昔話は鼠のせいだと語ります。竹の札に書かれた日書、昔の手紙、古い猫の骨の研究から、十二の動物がそろうまでをたどります。「羊」の字は、ヒツジにもヤギにも使われます。',
}
TERMS = {
    'en': ['Jade Emperor', '1975', 'Shuihudi', '217 BC', 'Fangmatan', 'first century',
           'Wang Chong', '564', 'Yuwen Hu', 'Northern Qi', '2025', 'Han dynasty',
           'Tang dynasty', 'eighth century', 'Vietnam', '1651', 'mão', 'mèo'],
    'ja': {
        '玉皇大帝': 'ギョクコオタイテエ', '子、丑、寅、卯': 'ネウシトラウ',
        '甲骨': 'コオコツ', '1975年': 'センキュウヒャクナナジュウゴネン',
        '睡虎地': 'スイコチ', '紀元前217年': 'キゲンゼン', '人相': 'ニンソオ',
        '午の日': 'ウマノヒ', '未の日': 'ヒツジノヒ', '放馬灘': 'ホオバタン',
        '王充': 'オウジュウ', '五行': 'ゴギョオ', '564年': 'ゴヒャクロクジュウヨネン',
        '宇文護': 'ウブンゴ', '北斉': 'ホクセエ', '2025年': 'ニセンニジュウゴネン',
        '漢の時代': 'カンノジダイ', '八世紀': 'ハッセエキ', '唐の時代': 'トオノジダイ',
        'ベトナム': 'ベトナム', '1651年': 'センロッピャクゴジュウイチネン',
        '卯を表す': 'ウオアラワス', 'マオ': 'マオ', 'メオ': 'メオ',
    },
}


def tc(seconds):
    return f'{int(seconds)//60}:{int(seconds)%60:02d}'


def file_stem(lang):
    return f'{EPISODE}_{lang}_v01_1080p30'


def checks(cues, script, maxwidth):
    joiner = ' ' if maxwidth == 42 else ''
    joined = joiner.join(c['text'].replace('\n',joiner) for c in cues)
    expected = joiner.join(segment['text'] for segment in script['segments'])
    assert joined == expected
    count = len(cues)
    shortest = min(round((c['end']-c['start'])*1000) for c in cues)
    longest_line = max(len(line) for c in cues for line in c['text'].splitlines())
    most_lines = max(len(c['text'].splitlines()) for c in cues)
    overlaps = sum(a['end'] > b['start'] + 1e-9 for a, b in zip(cues, cues[1:]))
    assert shortest >= 1400 and longest_line <= maxwidth and most_lines <= 2 and overlaps == 0
    return dict(count=count, shortest_ms=shortest, longest_line=longest_line,
                most_lines=most_lines, overlaps=overlaps, script_matches=True)


def ja_on_en(masters):
    ja = read(ROOT / 'ja/records/subtitle_cues_ja.json')['cues']
    mapped = []
    for en, jp in zip(masters['en']['segments'], masters['ja']['segments'], strict=True):
        assert en['id'] == jp['id']
        start, end = [round(t*1000) for t in (en['start'], en['speech_end'])]
        group = [c for c in ja if c['sentence_id'].startswith(jp['id']+'-')]
        assert end-start >= len(group)*1400
        ratio = (end-start) / (jp['speech_end']-jp['start'])
        cursor = start
        for i, cue in enumerate(group):
            limit = end - (len(group)-i-1)*1400
            a = min(limit-1400, max(cursor, start+round((cue['start']-jp['start'])*ratio)))
            b = min(limit, max(a+1400, start+round((cue['end']-jp['start'])*ratio)))
            mapped.append(dict(cue, start=a/1000, end=b/1000))
            cursor = b
    (OUT / f'{EPISODE}_ja_on_en_v01_1080p30.srt').write_text(to_srt(mapped))
    return checks(mapped, voice.content('ja'), 23)


def metadata():
    masters = {lang: read(ROOT / lang / 'records/master_timeline.json') for lang in ('en', 'ja')}
    save(ROOT/'records/source_assets.json', [ASSETS[key] for key in JA_TITLES])
    credits = []
    for key in JA_TITLES:
        a = ASSETS[key]
        en, ja = museum_label(key)
        credits.append(f"## {key}　{en}\n\n{ja}\n\n{a['license']} · {a['accession_number']}\n\n"
                       f"{a['object_url']}\n\n{a['license_evidence_url']}")
    (OUT / 'EP022_source_credits.md').write_text('# Quiet Origins EP022\n\n'+'\n\n'.join(credits)+'\n')
    stats = {}
    for lang in masters:
        master = masters['en']
        script = voice.content(lang)
        chapters = []
        for ch in script['chapters']:
            seg = next(s for s in master['segments'] if s['chapter'] == ch['id'])
            chapters.append(tc(0 if seg['id'] == 'P01' else seg['start'])+' '+ch['title'])
        refs = '\n'.join(a['title'] for a in script['sources'])
        assets = []
        for key in JA_TITLES:
            a = ASSETS[key]
            label = museum_label(key)[lang == 'ja']
            if key == 'Z01-D':
                label = f"Teasing the Cat · {label}（サムネイル）" if lang == 'ja' else label+' (thumbnail)'
            assets.append(f"{label} · {a['license']}\n{a['object_url']}")
        if lang == 'en':
            sources_header, asset_header = 'Sources and further reading', 'Image credits'
        else:
            sources_header, asset_header = '出典・参考資料', '素材クレジット'
        text = '\n\n'.join(['# '+script['title'], INTRO[lang], '\n'.join(chapters),
                              sources_header+'\n'+refs, asset_header+'\n'+'\n'.join(assets),
                              'Narration / ナレーション · '+VOICE, 'Music / 音楽 · '+MUSIC])+'\n'
        assert len(text) < 5000, (lang,len(text))
        (OUT / f'EP022_upload_info_{lang}.md').write_text(text)
        local = ROOT / lang / 'deliverables'
        for p in (local / (file_stem(lang)+'.srt'), *(local / f'EP022_audio_{lang}.{e}' for e in ('wav','m4a'))):
            shutil.copyfile(p, OUT / p.name)
        cues = read(ROOT / lang / f'records/subtitle_cues_{lang}.json')['cues']
        assert (local / (file_stem(lang)+'.srt')).read_text() == to_srt(cues)
        stats[lang] = checks(cues, script, 42 if lang == 'en' else 23)
    stats['ja_on_en'] = ja_on_en(masters)
    save(ROOT / 'records/subtitle_checks.json', stats)
    (OUT / 'EP022_audio_README.txt').write_text(f'Quiet Origins EP022\n{VOICE}\n{MUSIC}\n')


def listening(lang):
    configure()
    tts = alignment.model() if lang == 'en' else None
    rows = []
    for segment in read(ROOT / lang / 'records/master_timeline.json')['segments']:
        for cue in segment['cues']:
            for term in TERMS[lang]:
                for match in re.finditer(re.escape(term), cue['text']):
                    kana = '' if tts else TERMS[lang][term]
                    seconds = cue['start'] + alignment.offset(cue, match.start(), tts, kana)
                    assert cue['start'] <= seconds < cue['end'], (term, seconds, cue['id'])
                    reading = voice.REPLACEMENTS[lang].get(term, term) if tts else kana
                    rows.append((seconds, cue['id'], term, reading))
    rows.sort()
    assert set(TERMS[lang]) == {row[2] for row in rows}
    save(ROOT / lang / 'records/word_locators.json', rows)
    lines = [f'{tc(t)}　{t:.3f}s　{cid}　{term}　{reading}' for t,cid,term,reading in rows]
    (OUT / f'EP022_pronunciation_{lang}.txt').write_text(
        'Quiet Origins EP022　本人試聴用\n英語は音響照合、日本語はモーラ長から推定した語頭。\n\n'
        + '\n'.join(lines) + '\n')


if __name__ == '__main__':
    listening(sys.argv[1]) if len(sys.argv) > 1 else metadata()
