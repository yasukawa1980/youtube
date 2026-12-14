"""全語ルビの本文（花のき村と盗人たち）用。RDG07の prep_text.py のルビ処理を切り出した。

OpenJTalkの読みがルビと同じなら漢字のまま、違えばルビを渡す（カナだらけにしない）。
"""
import re

from voicevox_core.blocking import OpenJtalk

R = '/Users/ryo/Desktop/BGM/_共通/音声モデル/VOICEVOX_core_0.17.0_model_0.16.4'
OJ = OpenJtalk(R + '/dict/open_jtalk_dic_utf_8-1.11')
KANJI = r'[一-鿿々〆]'
_cache, kept = {}, {}

# 文脈で読みが割れやすい字・語は、OpenJTalkと一致してもルビを渡す
ALWAYS_RUBY = set('何家方後間日月上下中風色生明行入出開空頭体金人私今床辺表面角時分前');
ALWAYS_RUBY |= set('棲烟巷臆礎暦唄匂漂彩楽真片着降細抱戦我年')
ALWAYS_RUBY |= {'葉蔭', '雑沓', '茫然', '鬼門', '縦横', '黒目勝', '皇子', '幾人', '幾日', '当座', '間柄', '一株', '楽々', '心持', '年寄', '見入', '一人', '二人', '今日', '明日', '昨日', '大人', '一日', '一時', '上手', '下手', '何時', '何人', '一言', '自身', '人気', '大事', '大切', '工夫', '仕事'}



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


def apply_ruby(s):
    def sub(m):
        base, ruby, okuri = m.group(1), m.group(2), m.group(3)
        rd, nr = norm(oj_read(base + okuri)), norm(ruby)
        if base not in ALWAYS_RUBY and rd.startswith(nr) and len(rd) - len(nr) == len(okuri):
            return base + okuri
        kept.setdefault(f'{base}《{ruby}》{okuri}', oj_read(base + okuri))
        return (ruby if re.search('[ゃゅょ]', ruby) else h2k(ruby)) + okuri
    s = re.sub(r'｜([^《]+)《([^》]+)》([ぁ-ゖ]{0,3})', sub, s)
    return re.sub(rf'({KANJI}+)《([^》]+)》([ぁ-ゖ]{{0,3}})', sub, s)
