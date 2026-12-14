"""青空文庫の新美南吉の童話11編を、読み上げ用の文の並びにする。

RDG05の prep_text.py を流用。違い：
- 章見出しは無い。「一年生たちとひよめ」の歌は、行を1段落・1文にまとめる
- 「子どものすきな神さま」の番号（一ッ〜十二ッ）は、1行ずつ間を置かず1文にまとめる
画面用の表記（display）と、合成に渡す読み（spoken）を分けて持つ。作品名は読み上げる（kind='title'）。
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '素材'
FULL_RUBY = {'花のき村と盗人たち': 'reading_fixes_hananoki.json'}   # 全語ルビの作品（ruby_oj.py で処理）
OUT = HERE / 'sentences.json'
FIX = HERE / 'reading_fixes.json'   # ルビの無い語の読み直し（検品で足す）

WORKS = [('子どものすきな神さま', 'こどものすきなかみさま', 'kodomo_no_sukina_kamisama_utf8.txt'),
         ('赤い蝋燭', 'あかいろうそく', 'akai_rosoku_utf8.txt'),
         ('飴だま', 'あめだま', 'amedama_utf8.txt'),
         ('一年生たちとひよめ', 'いちねんせいたちとひよめ', 'ichinensei_to_hiyome_utf8.txt'),
         ('売られていった靴', 'うられていったくつ', 'urareteitta_kutsu_utf8.txt'),
         ('木の祭り', 'きのまつり', 'ki_no_matsuri_utf8.txt'),
         ('去年の木', 'きょねんのき', 'kyonen_no_ki_utf8.txt'),
         ('里の春、山の春', 'さとのはる、やまのはる', 'sato_no_haru_utf8.txt'),
         ('ひとつの火', 'ひとつのひ', 'hitotsu_no_hi_utf8.txt'),
         ('花のき村と盗人たち', 'はなのきむらとぬすびとたち', 'hananoki_mura_utf8.txt'),
         ('二ひきの蛙', 'にひきのかえる', 'nihiki_no_kaeru_utf8.txt')]
KANJI = r'[一-鿿々〆ヶ※]'


def strip_notes(s):
    return re.sub(r'［＃[^］]*］', '', s)


def inline_quotes(s):
    """文の途中の短い引用（後ろが「と」「、」「。」以外に続くもの）は括弧を外す。"""
    return re.sub(r'「([^「」。]{1,20})」(?=[みな])', r'\1', s)


def to_display(s):
    s = strip_notes(s).replace('｜', '')
    return re.sub(r'《[^》]*》', '', s)


def to_spoken_full(s, pair):
    import ruby_oj
    nums, fixes = pair
    s = strip_notes(s)
    for a, b in nums:          # 五｜人組《にんぐみ》 など、数字にルビが無い語
        s = s.replace(a, b)
    s = ruby_oj.apply_ruby(s)
    for a, b in fixes:
        s = s.replace(a, b)
    return flat(s)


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
    s = inline_quotes(s)
    s = s.replace('——', '、').replace('―', '').replace('「', '').replace('」', '。')
    return re.sub(r'、+', '、', re.sub(r'。+', '。', s)).strip('　 、')


def split(s):
    return [p.strip('、　') for p in re.split(r'(?<=。)', s) if p.strip('、。　 ')]


def clean_disp(d):
    d = re.sub(r'([、？！])。$', lambda m: '。' if m.group(1) == '、' else m.group(1), d)
    return d   # 字幕に「さあ、。」「？。」を出さない


def join_runs(lines):
    """番号（「一ッ。」…）と歌（空行に挟まれた字下げの短い行）を、それぞれ1行にまとめる。"""
    out, i = [], 0
    num = re.compile(r'「[一二三四五六七八九十]+ッ。」')
    song = re.compile(r'　(ひイよめ、|ひよめ、|だんごやアるに|だんご、やらないけれど、|くウぐウれッ)[、。]?$')
    while i < len(lines):
        plain = strip_notes(lines[i])
        for pat, wrap in ((num, 'num'), (song, 'song')):
            if not pat.fullmatch(plain):
                continue
            j = i
            while j < len(lines) and pat.fullmatch(strip_notes(lines[j])):
                j += 1
            if j - i < 2:
                continue
            parts = [strip_notes(x).strip('　「」。、') for x in lines[i:j]]
            out.append('、'.join(parts) + '。')
            i = j
            break
        else:
            out.append(lines[i])
            i += 1
    return out


def main():
    fixes = json.loads(FIX.read_text()) if FIX.exists() else []
    out = []
    for work, kana, name in WORKS:
        full = FULL_RUBY.get(work)
        pair = json.loads((HERE / full).read_text()) if full else None
        lines = (SRC / name).read_text().splitlines()
        body = lines[[i for i, l in enumerate(lines) if l.startswith('-----')][1] + 1:]
        body = body[:next(i for i, l in enumerate(body) if l.startswith('底本：'))]
        out.append({'work': work, 'kind': 'title', 'para': 0, 'display': work, 'spoken': kana + '。'})
        para = 0
        merged = []
        for raw in join_runs([r.rstrip() for r in body]):
            merged.append(raw)
        for raw in merged:
            if '中見出し' in raw or re.fullmatch(r'[　 ]*[一二三四五六七八九十]+[　 ]*', raw):
                out.append({'work': work, 'kind': 'break', 'para': para,
                            'display': strip_notes(raw).strip('　 ')})
                continue
            if not raw.strip() or re.fullmatch(r'［＃[^］]*］', raw.strip('　')):
                continue
            para += 1
            disp = to_display(raw).strip('　 ')
            s_parts = [p if re.search(r'[ぁ-んァ-ヶ一-鿿]', p) else ''
                       for p in split(to_spoken_full(raw, pair) if full else to_spoken(raw, fixes))]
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


if __name__ == '__main__':
    main()
