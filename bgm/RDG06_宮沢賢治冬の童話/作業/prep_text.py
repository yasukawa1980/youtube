"""青空文庫の宮沢賢治3編（雪渡り・水仙月の四日・やまなし）を、読み上げ用の文の並びにする。

RDG05 の prep_text.py を流用。違い：
- 見出し（雪渡りの「その一（小狐の紺三郎）」、やまなしの「一、五月」）は読む（kind='para' の1文）
- 『』は「」と同じに扱う（やまなしの会話・雪渡りの幻燈の字）
- 字下げの歌（雪渡り）は1段落にまとめる（入れ子の16字下げも同じ段落）
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '素材'
OUT = HERE / 'sentences.json'
FIX = HERE / 'reading_fixes.json'   # ルビの無い語の読み直し（検品で足す）

WORKS = [('雪渡り', 'ゆきわたり', 'yukiwatari_utf8.txt'),
         ('水仙月の四日', 'すいせんづきのよっか', 'suisenzuki_utf8.txt'),
         ('やまなし', 'やまなし', 'yamanashi_utf8.txt')]
HEADINGS = {'一、五月': ('一、五月', 'いち、ごがつ。'), '二、十二月': ('二、十二月', 'に、じゅうにがつ。')}
KANJI = r'[一-鿿々〆ヶ※]'


def strip_notes(s):
    return re.sub(r'［＃[^］]*］', '', s)


def inline_quotes(s):
    """文の途中の短い引用（後ろが「と」「、」「。」以外に続くもの）は括弧を外す。"""
    return re.sub(r'「([^「」。]{1,20})」(?=[みな])', r'\1', s)


def to_display(s):
    s = strip_notes(s).replace('｜', '')
    return re.sub(r'《[^》]*》', '', s)


def to_spoken(s, fixes):
    s = strip_notes(s)
    def kata(m):
        r = m.group(1)
        if re.search('[ゃゅょ]', r):   # 拗音をカタカナにすると「ヤ」と読まれる
            return r
        return ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in r)
    s = re.sub(r'｜[^《]+《([^》]+)》', kata, s)
    s = re.sub(rf'{KANJI}+《([^》]+)》', kata, s)
    for a, b in fixes:
        s = s.replace(a, b)
    s = re.sub(r'（([^）]*)）', r'、\1、', s)
    return flat(s)


def flat(s):
    s = s.replace('『', '「').replace('』', '」')
    s = inline_quotes(s)
    s = s.replace('——', '、').replace('―', '').replace('「', '').replace('」', '。')
    return re.sub(r'、+', '、', re.sub(r'。+', '。', s)).strip('　 、')


def split(s):
    return [p.strip('、　') for p in re.split(r'(?<=。)', s) if p.strip('、。　 ')]


def clean_disp(d):
    d = re.sub(r'([、？！])。$', lambda m: '。' if m.group(1) == '、' else m.group(1), d)
    return d   # 字幕に「さあ、。」「？。」を出さない


def main():
    fixes = json.loads(FIX.read_text()) if FIX.exists() else []
    out = []
    for work, kana, name in WORKS:
        lines = (SRC / name).read_text().splitlines()
        body = lines[[i for i, l in enumerate(lines) if l.startswith('-----')][1] + 1:]
        body = body[:next(i for i, l in enumerate(body) if l.startswith('底本：'))]
        out.append({'work': work, 'kind': 'title', 'para': 0, 'display': work, 'spoken': kana + '。'})
        para = 0
        merged, buf, inblock = [], [], False
        for raw in body:
            raw = raw.rstrip()
            if '［＃ここから' in raw:
                inblock = True; continue
            if '［＃ここで字下げ終わり］' in raw:
                inblock = False; merged.append('　'.join(buf)); buf = []; continue
            if inblock:
                buf.append(raw.strip('　')); continue
            merged.append(raw)
        for raw in merged:
            st = strip_notes(raw).strip('　 ')
            if st in HEADINGS or re.match(r'雪渡(《[^》]*》)?り　その', st):
                para += 1
                if st in HEADINGS:
                    d, sp = HEADINGS[st]
                else:
                    d = to_display(st).replace('　', ' ')
                    sp = to_spoken(st.split('　', 1)[1], fixes).replace('（', '').replace('）', '') + '。'
                out.append({'work': work, 'kind': 'para', 'para': para, 'display': d,
                            'sentences': [sp], 'display_sentences': [d]})
                continue
            if '中見出し' in raw or re.fullmatch(r'[　 ]*[一二三四五六七八九十]+[　 ]*', raw):
                out.append({'work': work, 'kind': 'break', 'para': para,
                            'display': strip_notes(raw).strip('　 ')})
                continue
            if not raw.strip() or re.fullmatch(r'［＃[^］]*］', raw.strip('　')):
                continue
            para += 1
            disp = to_display(raw).strip('　 ')
            s_parts = [p if re.search(r'[ぁ-んァ-ヶ一-鿿]', p) else ''
                       for p in split(to_spoken(raw, fixes))]
            d_sent = [clean_disp(d) for d in split(flat(disp))]
            assert len(d_sent) == len(s_parts), (disp, s_parts, d_sent)
            out.append({'work': work, 'kind': 'para', 'para': para, 'display': disp,
                        'sentences': s_parts, 'display_sentences': d_sent})
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1))
    for work, *_ in WORKS:
        ws = [o for o in out if o['work'] == work and o['kind'] == 'para']
        print(f'{work}：段落 {len(ws)}・文 {sum(len(o["sentences"]) for o in ws)}'
              f'・読み字数 {sum(len(s) for o in ws for s in o["sentences"])}')
    left = [s for o in out if o['kind'] == 'para' for s in o['sentences']
            if re.search(r'[〔〕［］《》｜※（）「」]', s)]
    print('記号の残り', left)
    print('読み字数の合計', sum(len(s) for o in out for s in o.get('sentences', [])) + sum(len(o['spoken']) for o in out if o['kind']=='title'))


if __name__ == '__main__':
    main()
