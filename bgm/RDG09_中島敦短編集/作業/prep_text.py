"""青空文庫の中島敦3編（山月記・文字禍・名人伝）を、読み上げ用の文の並びにする。

RDG08の prep_text.py を流用。違い：
- 外字（※［＃…］）は Unicode の字に置き換える（GAIJI）。袁傪など
- 山月記の七言律詩（4行）は1段落にまとめ、画面は白文・読みは書き下し（POEM）
- 章見出しは無い
画面用の表記（display）と、合成に渡す読み（spoken）を分けて持つ。作品名は読み上げる（kind='title'）。
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / '素材'
FULL_RUBY = {}   # 全語ルビの作品（ruby_oj.py で処理）
OUT = HERE / 'sentences.json'
FIX = HERE / 'reading_fixes.json'   # ルビの無い語の読み直し（検品で足す）

WORKS = [('山月記', 'さんげつき', 'sangetsuki_utf8.txt'),
         ('文字禍', 'もじか', 'mojika_utf8.txt'),
         ('名人伝', 'めいじんでん', 'meijinden_utf8.txt')]
GAIJI = {'※［＃「にんべん＋參」、第4水準2-1-79］': '傪',
         '※［＃「口＋皐」の「白」に代えて「自」、第4水準2-4-33］': '嘷',
         '※［＃「埒のつくり＋虎」、第3水準1-91-48］': '虢',
         '※［＃「車＋召」、第3水準1-92-44］': '軺',
         '※［＃「にんべん＋爾」、第3水準1-14-45］': '儞',
         '※［＃「奚＋隹」、第3水準1-93-66］': '雞',
         '※［＃「棊」の「木」に代えて「糸」、第3水準1-90-9］': '綦',
         '※［＃「竹かんむり／幹」、第3水準1-89-75］': '簳',
         '※［＃「羽／廾」、第3水準1-90-29］': '羿'}
# 山月記の詩。画面は白文の1行、読みは書き下し
POEM = [('偶因狂疾成殊類　災患相仍不可逃', 'たまたま、きょうしつによりて、しゅるいとなる。さいかん、あいよりて、のがるべからず。'),
        ('今日爪牙誰敢敵　当時声跡共相高', 'こんにちのそうが、たれかあえててきせん。とうじのせいせき、ともにあいたかし。'),
        ('我為異物蓬茅下　君已乗軺気勢豪', 'われはいぶつとなる、ほうぼうのもと。きみはすでに、ようにのりて、きせいごうなり。'),
        ('此夕渓山対明月　不成長嘯但成嘷', 'このゆうべ、けいざん、めいげつにたいし、ちょうしょうをなさずして、ただこうをなす。')]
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


NAMES = {'埃及', '李徴', '袁傪', '紀昌', '飛衛', '甘蠅', '邯鄲', '隴西'}
RUBY_OF = {}
CUR = ['']
# ルビの無い「己」：山月記は李徴の語りの「おれ」（「己の珠」などはおのれ）、ほかの2編は「おのれ／おのが」
ONORE = {'山月記': [('己の珠なるべき', 'オノレの珠なるべき'), ('己の運命をふりかえ', 'オノレの運命をふりかえ'), ('己', 'オレ')],
         '文字禍': [('己', 'オノレ')],
         '名人伝': [('己が', 'オノが'), ('己', 'オノレ')]}   # 作品ごとの「2字以上の語→ルビ」。初出だけにルビのある名前（李徴・紀昌など）を後の出現にも渡す


def propagate(s):
    for b in sorted(RUBY_OF, key=len, reverse=True):
        pat = (rf'(?<!｜){re.escape(b)}(?!《)' if b in NAMES   # 人名は「李徴子」「老紀昌」のように漢字と続いても渡す
               else rf'(?<![一-鿿々｜]){re.escape(b)}(?![《一-鿿々])')
        s = re.sub(pat, f'｜{b}《{RUBY_OF[b]}》', s)
    return s


def to_spoken(s, fixes):
    s = strip_notes(s)
    s = propagate(s)
    def kata(m):
        r = m.group(1)
        if re.search('[ゃゅょ]', r):   # 拗音をカタカナにすると「ヤ」と読まれる
            return r
        return ''.join(chr(ord(c) + 96) if 'ぁ' <= c <= 'ゖ' else c for c in r)
    s = re.sub(r'｜[^《]+《([^》]+)》', kata, s)
    s = re.sub(rf'{KANJI}+《([^》]+)》', kata, s)
    for a, b in fixes:
        s = s.replace(a, b)
    for a, b in ONORE[CUR[0]]:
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
        CUR[0] = work
        full = FULL_RUBY.get(work)
        pair = json.loads((HERE / full).read_text()) if full else None
        text = (SRC / name).read_text()
        for a, b in GAIJI.items():
            text = text.replace(a, b)
        text = re.sub(r'(［＃地から１字上げ］)?（昭和[^）]*年[^）]*月）', '', text)   # 末尾の執筆年月は読まない
        assert '※［' not in text.split('底本：')[0], name
        lines = text.splitlines()
        RUBY_OF.clear()
        for m in re.finditer(r'(?:｜([^《]+)|([一-鿿々]+))《([^》]+)》', text.split('底本：')[0]):
            b = m.group(1) or m.group(2)
            if len(b) >= 2:
                RUBY_OF.setdefault(b, m.group(3))
        body = lines[[i for i, l in enumerate(lines) if l.startswith('-----')][1] + 1:]
        body = body[:next(i for i, l in enumerate(body) if l.startswith('底本：'))]
        out.append({'work': work, 'kind': 'title', 'para': 0, 'display': work, 'spoken': kana + '。'})
        para = 0
        merged = []
        for raw in join_runs([r.rstrip() for r in body]):
            merged.append(raw)
        poem = {p[0]: p[1] for p in POEM}
        for raw in merged:
            if raw.strip('　 ') in poem:
                if not (out[-1].get('poem')):
                    para += 1
                    out.append({'work': work, 'kind': 'para', 'para': para, 'poem': True, 'display': '',
                                'sentences': [], 'display_sentences': []})
                o = out[-1]
                for sp in split(poem[raw.strip('　 ')]):
                    o['sentences'].append(sp)
                # 字幕は句ごとに白文の半分
                halves = raw.strip('　 ').split('　')
                o['display_sentences'] += halves
                o['display'] += raw.strip('　 ') + '\n'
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
                       for p in split(to_spoken_full(raw, pair) if full else to_spoken(raw, fixes))]
            d_sent = []
            for d in split(flat(disp)):
                if d_sent and not re.search(r'[ぁ-んァ-ヶ一-鿿]', d):   # 文をまたぐ括弧の閉じ「）」は前の文へ
                    d_sent[-1] += d
                else:
                    d_sent.append(clean_disp(d))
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
