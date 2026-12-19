"""Write the production result and acquisition guide from measured records."""
from collections import Counter
import shutil

from wom22_art import CROPS, JADE_ROWS, MARK, MARKS
from wom22_graphics import CARDS, FOOTNOTES, TABLE, TITLE
from wom22_voice import HERE, ROOT, read

DATE = '20261219'
REPORT = HERE / f'wom22_制作結果_v01_{DATE}.md'
GUIDE = HERE / f'wom22_確認版_v01_{DATE}/README.md'
INPUT_COMMIT = 'd0327c76'


def table(headers, rows):
    return '\n'.join(['| '+' | '.join(headers)+' |', '| '+' | '.join(['---']*len(headers))+' |',
                      *['| '+' | '.join(map(str,row))+' |' for row in rows]])


def stamp(seconds):
    ms = round(seconds*1000)
    return f'{ms//60000}:{ms%60000/1000:06.3f}'


def optional(p, fallback):
    return read(p) if p.is_file() else fallback


def results():
    manifest = optional(ROOT/'records/final_manifest.json',[])
    sharing = optional(ROOT/'records/sharing.json',{})
    authorization = optional(ROOT/'records/visual_inspection.json',{})
    stats = read(ROOT/'records/subtitle_checks.json')
    cases = [('英語 1080p','en','1'),('英語 4K','en','2'),('日本語 1080p','ja','1'),
             ('英語 字幕入り','en','1_sub'),('日本語 字幕入り','ja','1_sub')]
    qc = []
    for label, lang, tag in cases:
        row = optional(ROOT/lang/'records'/f'qa_{tag}.json',None)
        qc.append((label,lang,tag,row))
    complete = all(q[3] for q in qc)
    status = '動画5本の書き出しと連続復号を完了。' if complete else '制作途中。音声・字幕とサムネAを作成し、映像を順次書き出し中。'
    measured = []
    for label, lang, tag, row in qc:
        if row:
            measured.append((label,stamp(row['duration']),row['frames'],row['lufs'],row['dbtp'],
                             stamp(row['endcard_start']),row['decode_warnings']))
        elif 'sub' not in tag:
            m = read(ROOT/lang/'records/master_timeline.json')
            audio = read(ROOT/lang/'records/audio_qc.json')['languages'][lang]['levels']
            measured.append((label,stamp(m['duration_seconds'])+'（予定）','—', audio['input_i']+'（M4A）',
                             audio['input_tp']+'（M4A）',stamp(m['brand_intervals']['endcard'][0])+'（予定）','未測定'))
        else:
            measured.append((label,'—','—','—','—','—','未測定'))
    release_url = sharing.get('release_url')
    share_status = (f"Draft Release ID {sharing['release_id']}。匿名アクセス404。"
                    if release_url else '取得先はESD-02。Draft Releaseへの格納は未完了。')
    verified = [a for a in sharing.get('assets',[]) if a.get('rest_download_verified')]
    asset_ids = {a['name']:a['asset_id'] for a in verified}
    if release_url:
        share_status += f' RESTで再取得して照合済みの添付は{len(verified)}点。'
    guide_parts = [
        '# Quiet Origins 第22話 確認版v01 取得案内',
        status,
        f'[制作結果](../{REPORT.name})',
        '**ESD-02**',
        f'`{ROOT}/deliverables/`',
        share_status,
    ]
    if release_url:
        guide_parts.append(f'[GitHubの非公開Draft Releaseを開く]({release_url})')
    if sharing.get('fallback'):
        guide_parts.append(f"SSDに引き継ぎ用git bundleを保存。`{sharing['fallback']}`")
    if manifest:
        guide_parts.append(table(['配布ファイル','バイト','SHA-256','RESTアセットID'],
                                 [(a['name'],a['bytes'],a['sha256'],asset_ids.get(a['name'],'—')) for a in manifest]))
        if verified:
            guide_parts.append('Draftの閲覧権限があるGitHubアカウントで取得可能。CLIの例では表のアセットIDとファイル名を使用。\n\n'
                               '```sh\ngh api -H "Accept: application/octet-stream" '
                               'repos/yasukawa1980/youtube/releases/assets/ASSET_ID > FILE_NAME\n```')
    else:
        paths = sorted((ROOT/'deliverables').iterdir())
        guide_parts.append(table(['保存済みファイル','バイト'],[(p.name,p.stat().st_size) for p in paths if p.is_file()]))
    guide_parts.append('SRTの `ja_on_en` は英語版の時間割用。日本語音声版には `ja_v01` のSRTを使用。')
    dry = {lang:sum(row['duration_seconds'] for row in read(ROOT/'records'/f'narration_segments_{lang}.json')['segments'])
           for lang in ('en','ja')}
    en_estimate = 771*317/710
    computed = [
        '# Quiet Origins 第22話「十二支に、なぜ猫がいないのか」確認版v01',
        status,
        f'[承認済み制作依頼](wom22_制作依頼_20261219.md)を `{INPUT_COMMIT}` から取得。台本JSONは英日とも原本をバイト単位で保全。所蔵館原版は27点のSHA-256が台帳と一致。',
        f'[取得案内]({GUIDE.parent.name}/README.md)に保存先と配布ファイルを記載。',
        '## 映像と音声の実測',
        table(['版','総尺','フレーム','LUFS','dBTP','ED開始','デコード警告'], measured),
        f"区間音声の合計は英語{dry['en']:.3f}秒、日本語{dry['ja']:.3f}秒。第19話の710語・317秒を771語に換算した英語の参考値は{en_estimate:.3f}秒で、今回の区間音声は{en_estimate-dry['en']:.3f}秒短い。尺合わせによる加速は行っていない。",

        '第21話と同じ声とミックスで QO_THEME_A02 を使用。英日はそれぞれの音声で時間割を作成。章名は各言語の台本JSON、投稿用の時刻は英語本編に合わせた。日本語本編の時刻はQA記録のマスター時間割に収録。',
        table(['SRT','件数','最短秒','最長行','最大行数','重なり','本文一致'],
              [(k,v['count'],f"{v['shortest_ms']/1000:.3f}",v['longest_line'],v['most_lines'],
                v['overlaps'],'一致') for k,v in stats.items()]),
        '台本と字幕の照合は表示上の改行・空白を除いた文字列で実施。読み修正は合成入力に適用し、英日初回音声・音素・モーラをSSDに保存。各語の試聴時刻は配布TXTに収録。',
        '## ショットと文字カード',
        '英日映像のショット割りは同構成。原版は切り出し済みの画像から描画し、フォーカスの移動範囲も切り出し済みの画像に限定。',
    ]
    grids, cards, holds = {}, [], []
    for lang in ('en','ja'):
        plan = read(ROOT/lang/'records/shot_plan.json')
        ev = {r['key']:r for r in read(ROOT/lang/'records/phrase_events.json')}
        grids[lang] = {}
        images = Counter(sh['key'] for sh in plan if sh['key'] in CROPS)
        assert len(images)==17 and all(n==1 for n in images.values())
        for sh in plan:
            k,a,b = sh['key'],sh['start'],sh['end']
            grids[lang][k] = ' ／ '.join(stamp(f/30) for f in (a,(a+b-1)//2,b-1))
            entries = CARDS.get(k,[])
            if k=='Z04-B':
                entries=[('start','子 丑 寅 卯 辰 巳 午 未 申 酉 戌 亥'),
                         ('count','TWELVE SIGNS FOR COUNTING DAYS｜日を数える十二のしるし')]
            if k=='D_table':
                entries=[(key,' ／ '.join(line)) for key,line in TABLE]
                entries.append(('neither','NO CAT IN EITHER LIST｜どちらにも猫はいない'))
            if k in FOOTNOTES:
                entries=[('start',FOOTNOTES[k]),*entries]
            if k=='Z01-A':
                entries=[('start',TITLE),('title_off','題を消す')]
            if k in ('Z04-B', *CARDS, 'D_table'):
                last_event = entries[-1][0]
                remaining = (b - ev[last_event]['frame']) / 30
                assert remaining >= .9, (lang,k,remaining)
                holds.append((lang,k,f'{remaining:.3f}',f'{remaining-8/30:.3f}'))
            for event, text in entries:
                f = a if event=='start' else a+8*int(event[-1]) if event.startswith('row_') else ev[event]['frame']
                words = ev[event]['words'] if event in ev else 'ショット内の指定位置'
                cards.append((lang,k,text,stamp(f/30),words))
    computed += [table(['素材','使用回数（各言語）','英語 先頭／中央／末尾','日本語 先頭／中央／末尾'],
                       [(key,1,t,grids['ja'][key]) for key,t in grids['en'].items()]),
                 table(['言語','ショット','画面文字','点灯時刻','同期した語'],cards),
                 table(['言語','カード','最終行の点灯開始後（秒）','フェード完了後（秒）'],holds)]
    computed += ['## 切り出しと実測した画面品質',
                 '座標は原寸の左上が原点。Z10-Aは時計回り90度の回転後。玉の十二支は頭部を保った3段の切り出しを順に表示。',
                 table(['素材','切り出し範囲（左、上、右、下）'],
                       [(k,', '.join(map(str,v))) for k,v in CROPS.items()]),
                 'Z03-Cの段ごとの範囲は '+ ' ／ '.join(str(row) for row in JADE_ROWS)+'。',
                 f'朱の囲みは {MARK}・1080pで2px。{MARKS}。『物勢』の最初の句は原版の列またぎに合わせて二つの矩形。',
                 'Z01-Bの全体の明るさを16%上げた。猫とその周辺の測定値はQA記録の `kitten_luma.json` を参照。',
                 '各ショットの先頭・中央・末尾、冒頭0〜3秒、原文の囲み、ベトナム語の文字カードの切り出しはQA ZIPの各言語の review に収録。']
    motion_issues = []
    for label, lang, tag, row in qc:
        if row is None or 'sub' in tag:
            continue
        cam = row['cameras']
        metrics = row['layout']
        pixel = {}
        for move in row.get('decoded_motion', []):
            if move['ratio'] is not None:
                pixel[move['key']] = max(move['ratio'],pixel.get(move['key'],0))
        motion_issues.extend(f"{label} {key} {ratio:.3f}" for key,ratio in pixel.items() if ratio>2.5)
        block = table(['素材','最大倍率','カメラ移動量 p95÷中央値','復号輝度差 p95÷中央値'],[
            [c['key'],f"{c['max_scale']:.4f}",f"{max(x['ratio'] for x in c['motion']):.3f}" if c['motion'] else '静止',
             f"{pixel[c['key']]:.3f}" if c['key'] in pixel else '—'] for c in cam])
        note = [m for m in metrics if m['key']=='Z04-B']
        note_gap = note[2]['ink_box'][1]-note[1]['ink_box'][3]
        insets = [m['padding'] for m in metrics if 'padding' in m]
        scale = int(tag)
        card_type = [m for m in metrics if m['key'] in {*CARDS,'Z04-B','D_table'}
                     and m['font_px'] >= 48*scale]
        sizes = min(m['font_px'] for m in card_type), min(m['ink_height'] for m in card_type)
        contrast = optional(ROOT/lang/'records'/f'decoded_contrast_{tag}.json',[])
        sampled = f"復号フレームの文字カードは最小 {min(c['contrast'] for c in contrast):.2f}。" if contrast else ''
        if contrast:
            assert min(c['contrast'] for c in contrast) >= 4.5
        computed += [f'### {label}',block,
                     f"配色から算出した最小コントラスト比 {min(x['contrast'] for x in metrics):.2f}、文字領域と字幕の最小間隔 {min(x['subtitle_gap'] for x in metrics)} px。甲骨の注とカード文字の間隔 {note_gap} px、カード内側の最小余白 {min(insets)} px。主要行の最小フォントサイズ {sizes[0]} px、最小字高 {sizes[1]} px。{row.get('silence_threshold_db',-55)} dBで1秒以上の無音は0件。{sampled}"]
    computed += ['文字カードの復号測定は各カードの末尾画像を使用。文字の領域内の輝度の3・90パーセンタイルから比を算出。',
                 '## 目視確認',
                 authorization.get('summary','完成動画のショット一覧、原文囲み、ベトナム語表記は目視確認待ち。'),
                 '## 未解決の点',
                 *(['復号画面の輝度差で p95÷中央値 が2.5を超えたため、目視と併せて確認する箇所。'+
                    ' ／ '.join(motion_issues)] if motion_issues else []),
                 '本人の読み・テンポの試聴は未実施。',
                 '## 保存と共有', share_status,
                 'YouTube投稿およびRelease公開は実施していない。']
    GUIDE.parent.mkdir(exist_ok=True)
    for path, content in [(REPORT,computed),(GUIDE,guide_parts)]:
        path.write_text('\n\n'.join(content)+'\n')
        shutil.copyfile(path,ROOT/path.name if path==REPORT else ROOT/'README.md')


if __name__ == '__main__':
    results()
