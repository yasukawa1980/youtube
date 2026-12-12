"""青空文庫の小川未明4編（赤いろうそくと人魚・野ばら・眠い町・月夜と眼鏡）を、読み上げ用の文の並びにする。

RDG06 の prep_text.py を流用。違い：
- 小川未明の青空文庫本文は、ほぼ全語にルビがある。全部カナにすると読み字数（＝クレジット）が増えるうえ、
  語の切れ目が分かりにくくなる。そこで **漢字＋送りがなをOpenJTalk（VOICEVOXの辞書）で読ませ、
  ルビと同じ読みなら漢字のまま、違えばルビ（カタカナ）を渡す**。
- 章見出し（一〜五、中見出し）は読まず kind='break'（間だけ）。
- 作品名は読む（kind='title'）。
"""
import json
import re
import sys
from pathlib import Path
from voicevox_core.blocking import OpenJtalk

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '素材'
OUT = HERE / 'sentences.json'
FIX = HERE / 'reading_fixes.json'   # 漢字のまま渡すと誤りそうな語の読み直し（検品で足す）
KEPT = HERE / 'ruby_kept.tsv'       # ルビを使った語（OpenJTalkと読みが違った語）の一覧
R = '/Users/ryo/Desktop/BGM/_共通/音声モデル/VOICEVOX_core_0.17.0_model_0.16.4'
OJ = OpenJtalk(R + '/dict/open_jtalk_dic_utf_8-1.11')

WORKS = [('赤いろうそくと人魚', 'あかいろうそくとにんぎょ', 'akai_rosoku_utf8.txt'),
         ('野ばら', 'のばら', 'nobara_utf8.txt'),
         ('眠い町', 'ねむいまち', 'nemui_machi_utf8.txt'),
         ('月夜と眼鏡', 'つきよとめがね', 'tsukiyo_megane_utf8.txt')]
KANJI = r'[一-鿿々〆ヶ※]'
_cache, kept = {}, {}


def strip_notes(s):
    return re.sub(r'［＃[^］]*］', '', s)


def h2k(s):
    return ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in s)


def norm(s):
    s = h2k(s).replace('ヂ', 'ジ').replace('ヅ', 'ズ')
    s = re.sub(r'([オコソトノホモヨロゴゾドボポョォ])ウ', r'\1オ', s)
    s = re.sub(r'([エケセテネヘメレゲゼデベペェ])イ', r'\1エ', s)
    return s


def oj_read(w):
    if w not in _cache:
        _cache[w] = ''.join(m.text for ap in OJ.analyze(w) for m in ap.moras)
    return _cache[w]


def inline_quotes(s):
    return re.sub(r'「([^「」。]{1,20})」(?=[みながをへのにもで])', r'\1', s)


def to_display(s):
    s = strip_notes(s).replace('｜', '')
    return re.sub(r'《[^》]*》', '', s)


# 数字＋｜ルビ（一｜度《ど》など）は数字にルビが無いので、まとめてかなにする
NUM_RUBY = {'幾《いく》十｜年前《ねんまえ》': 'いくじゅうねんまえ', '幾《いく》百｜人《にん》': 'いくひゃくにん',
            '幾《いく》百｜里《り》': 'いくひゃくり', '一｜度《ど》': 'いちど', '二｜度《ど》': 'にど',
            '一｜字《じ》': 'いちじ', '一｜列《れつ》': 'いちれつ', '一｜本《ぽん》': 'いっぽん',
            '三｜本《ぼん》': 'さんぼん', '一｜部《ぶ》': 'いちぶ', '四｜角《かく》': 'しかく', '一｜心《しん》': 'いっしん'}


# 文脈で読みが割れやすい字・語は、OpenJTalkと一致してもルビを渡す
ALWAYS_RUBY = set('何家方後間日月上下中風色生明行入出開空頭体金人私今床辺表面角時分前');
ALWAYS_RUBY |= set('棲烟巷臆礎暦唄匂漂彩楽真片着降細抱戦我年')
ALWAYS_RUBY |= {'葉蔭', '雑沓', '茫然', '鬼門', '縦横', '黒目勝', '皇子', '幾人', '幾日', '当座', '間柄', '一株', '楽々', '心持', '年寄', '見入', '一人', '二人', '今日', '明日', '昨日', '大人', '一日', '一時', '上手', '下手', '何時', '何人', '一言', '自身', '人気', '大事', '大切', '工夫', '仕事'}


RUBY_TYPO = {'にんぎよ': 'にんぎょ', 'しょうじよ': 'しょうじょ'}   # 底本の小書きでない「よ」


def to_spoken(s, fixes):
    s = strip_notes(s)
    for a, b in NUM_RUBY.items():
        s = s.replace(a, b)
    assert '｜' not in s, s
    def sub(m):
        base, ruby, okuri = m.group(1), m.group(2), m.group(3)
        ruby = RUBY_TYPO.get(ruby, ruby)
        rd, nr = norm(oj_read(base + okuri)), norm(ruby)
        if base in ALWAYS_RUBY:
            kept.setdefault(f'{base}《{ruby}》{okuri}', '（読みが割れやすい字なのでルビ）')
        elif rd.startswith(nr) and len(rd) - len(nr) == len(okuri):   # 送りがなの「は・を・へ」はワ・オ・エになるので頭だけ比べる
            return base + okuri
        kept.setdefault(f'{base}《{ruby}》{okuri}', oj_read(base + okuri))
        r = ruby if re.search('[ゃゅょ]', ruby) else h2k(ruby)   # 拗音をカタカナにすると「ヤ」と読まれる
        return r + okuri
    s = re.sub(r'｜([^《]+)《([^》]+)》([ぁ-ゖ]{0,3})', sub, s)
    s = re.sub(rf'({KANJI}+)《([^》]+)》([ぁ-ゖ]{{0,3}})', sub, s)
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
    return re.sub(r'([、？！])。$', lambda m: '。' if m.group(1) == '、' else m.group(1), d)


def main():
    fixes = json.loads(FIX.read_text()) if FIX.exists() else []
    out = []
    for work, kana, name in WORKS:
        lines = (SRC / name).read_text().splitlines()
        body = lines[[i for i, l in enumerate(lines) if l.startswith('-----')][1] + 1:]
        body = body[:next(i for i, l in enumerate(body) if l.startswith('底本：'))]
        out.append({'work': work, 'kind': 'title', 'para': 0, 'display': work, 'spoken': kana + '。'})
        para = 0
        for raw in body:
            raw = raw.rstrip()
            if '中見出し' in raw:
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
    KEPT.write_text('\n'.join(f'{k}\t{v}' for k, v in sorted(kept.items())) + '\n')
    for work, *_ in WORKS:
        ws = [o for o in out if o['work'] == work and o['kind'] == 'para']
        print(f'{work}：段落 {len(ws)}・文 {sum(len(o["sentences"]) for o in ws)}'
              f'・読み字数 {sum(len(s) for o in ws for s in o["sentences"])}')
    left = [s for o in out if o['kind'] == 'para' for s in o['sentences']
            if re.search(r'[〔〕［］《》｜※（）「」]', s)]
    print('記号の残り', left)
    print('ルビを使った語', len(kept))
    print('読み字数の合計', sum(len(s) for o in out for s in o.get('sentences', [])) + sum(len(o['spoken']) for o in out if o['kind'] == 'title'))


if __name__ == '__main__':
    main()
