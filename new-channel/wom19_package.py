"""Build the EP019 report and eight verified delivery files, then record sharing."""
import re,shutil,sys,zipfile
from pathlib import Path
from wom19_voice import ROOT,HERE,EPISODE,read,save,sha
from wom19_graphics import WORDS,ROWS
from wom19_art import MARK,MARKS
from wom19_metadata import USED
OUT=ROOT/'deliverables'
REPORT=HERE/'wom19_制作結果_v01_20261205.md'
GUIDE=HERE/'wom19_確認版_v01_20261205/README.md'
SETS=[('en',1),('ja',1),('en',2)]
def table(columns,rows):
    def row(values):return '| '+' | '.join(str(x).replace('|','／').replace('\n',' ') for x in values)+' |'
    return '\n'.join([row(columns),row(['---']*len(columns)),*(row(r) for r in rows)])
def tc(seconds):
    m=int(seconds//60);return f'{m}:{seconds-60*m:06.3f}'
def report():
    q={key:read(ROOT/key[0]/f'records/technical_qc_{key[1]}.json') for key in SETS}
    for (lang,scale),result in q.items():
        shots=read(ROOT/lang/f'records/render_shots_{scale}.json')
        keys=[sh['key'] for sh in shots]
        assert len(keys)==len(set(keys))==17 and {k for k in keys if k.startswith('J')}==set(USED[:-1])
        for sh in shots:
            key=sh['key']
            if not key.startswith('D_'):continue
            elements=list(ROWS.get(key,[]))
            if key=='D_card_langying':elements+=['answer2']
            if key=='D_card_shikuhakku':elements+=['answer3']
            if key=='D_three_intro':elements=['question']
            if key=='D_three_all':elements=['one','two','three','why']
            if key=='D_three_tl':elements=['one','two','three','zen','year','radio','broadcast','unknown']
            final=' '.join(item['text'] for item in sh['stages'][-1]['text'])
            for element in elements:
                assert all(part in final for part in WORDS[element].split('｜')),(lang,key,element)
        events={r['key']:r['frame'] for r in read(ROOT/lang/'records/phrase_events.json')}
        assert events['breakdown']-events['D_card_langying']==24
        assert events['unknown']<events['radio']<events['broadcast']
    lines=['# Quiet Origins 第19話「除夜の鐘は、なぜ108回つくのか」確認版v01',
    '承認依頼は `8b377458`。初回試作を共有した `8a7a82be` から継続。英日台本は各14区間、SSDの原寸30点は台帳のSHA-256と一致。英語・日本語の時間割は個別の収録音声から作成した。',
    '## 完成動画',
    table(['版','総尺','フレーム','ショット','LUFS','dBTP','エンドカード開始','連続復号警告'],[(f'{l} {1080*s}p',tc(v['seconds']),v['frames'],len(read(ROOT/l/'records/shot_plan.json')),v['levels']['input_i'],v['levels']['input_tp'],tc(v['endcard_start']),v['decode_warnings']) for (l,s),v in q.items()]),
    '共通OPはP02直後の4秒、共通EDは末尾10秒。全ショットを個別に復号し、YUVフレームを単一エンコーダーへ順次入力した。通常版はH.264 High・yuv420p・30fps CFR。全フレームでPTSが512/15360秒ずつ増加した。英日字幕入り1080pも全編を連続復号した。各通常版で−60 dB以下の1秒以上の無音は0件。',
    '## BGMと語り',
    'QO_THEME_A02を使用。音声の末尾を整数サンプル単位で比較した。日本語版24 kHzの終端は7,320,800サンプル。重み検査 `np.all(weights > .99)` とピーク検査を維持。各言語の完成ファイルからもラウドネス・ピーク・無音を再測定した。',
    '## 字幕・長さ']
    srows=[]
    for l in ('en','ja'):
        srt=(OUT/f'{EPISODE}_{l}_v01_1080p30.srt').read_text().strip().split('\n\n');pages=[b.splitlines() for b in srt]
        join=' '.join if l=='en' else ''.join
        def ms(st):
            a,b,c,d=map(int,re.split('[:,]',st));return ((a*60+b)*60+c)*1000+d
        spans=[list(map(ms,b[1].split(' --> '))) for b in pages];chars=max(len(x) for p in pages for x in p[2:]);height=max(len(p)-2 for p in pages)
        text=join(join(p[2:]) for p in pages)
        src=ROOT/'records'/('content_en.json' if l=='en' else 'content.json')
        assert src.read_bytes()==(HERE/'episodes'/EPISODE/'records'/src.name).read_bytes()
        assert text==join(s['text'] for s in read(src)['segments'])
        shortest=min(b-a for a,b in spans);assert height<=2 and chars<=(42 if l=='en' else 23) and shortest>=1400
        voice=sum(x['duration_seconds'] for x in read(ROOT/f'records/narration_segments_{l}.json')['segments'])
        srows.append([l,len(pages),f'{shortest/1000:.3f}',chars,height,f'{voice:.3f}',f'{voice-312:+.3f}' if l=='en' else '—'])
    lines.extend([table(['言語','字幕数','最短秒','最大字数/行','最大行数','区間WAV計（秒）','英語語り目安312秒との差'],srows),'改行を継いだSRT本文は両言語とも承認台本と一致。区間WAV計は文間を含む。予定尺での話速調整は行わず、区間境界に約0.92秒、P12の末尾に1.5秒以上を確保。目安尺と実尺の比較は英語ナレーション同士で計算した。','## 札・文字カードの出現（各言語30fps）'])
    events={}
    for l in ('en','ja'):
        events[l]={r['key']:(r['seconds'],r['words'],r['segment']) for r in read(ROOT/l/'records/phrase_events.json')}
    labels={'all':'3枚の札','all_tl':'3枚の札＋年代の帯','empty':'空の札3枚・番号','title_off':'題を消す','marks':'清規の朱囲み2か所','D_card_langying':WORDS['source']+' ／ '+WORDS['sum']}
    evrows=[]
    for k,(t,word,pid) in sorted(events['en'].items(),key=lambda kv:kv[1][0]):
        tj,wj,_=events['ja'][k];evrows.append((pid,labels.get(k,WORDS.get(k,k)),tc(t)+'　'+word,tc(tj)+'　'+wj))
    lines.extend([table(['区間','表示内容','英語','日本語'],evrows),'P06は出典と式が同じフレームで点灯を開始し、24フレーム後に内訳が加わる。P12の結論は該当の語からショット末まで残す。札の各フェードは0.25秒（30fps上の8フレーム境界）。','## 素材の回数・倍率'])
    counts=[]
    for k in USED:
        if k=='J01-A2':counts.append([k,'サムネのみ','—','—','1.34737']);continue
        c=[sum(sh['key']==k for sh in read(ROOT/l/'records/shot_plan.json')) for l in ('en','ja')];assert c==[1,1]
        scale=[next(g['scale'] for g in q[v]['geometry'] if g['key']==k) for v in SETS]
        counts.append([k,'各言語1回',f'{scale[0]:.5f}',f'{scale[1]:.5f}',f'{scale[2]:.5f}'])
    lines.extend([table(['素材','用途・回数','英1080p','日1080p','英4K／サムネ'],counts),'J01-Dの英4Kだけ幅を埋める最小倍率 3840/3798 で固定し、寺の高さへ縦に移動。三つの札はP02の空札、P08の三説、P12の年代の帯へ続く図解。画像原寸の使用回数から除外した。','## 原寸の寄りと朱囲み',
    f'J03-Aの囲みは左上原点の原寸画素で {MARKS[0]}（「凡三通各三十六下…一百」）、{MARKS[1]}（次行の「八下」）。線は {MARK}、1080pで2px、4Kで4px。復号した囲み2か所を各版の `review/J03-A_marks_*.jpg` で比較できる。'])
    lines += [table(['素材・版','寄り終端の原寸 [左,上,幅,高さ] px'],[(f"{g['key']} {l} {1080*s}p",', '.join(f'{x:.1f}' for x in g['end'])) for (l,s),v in q.items() for g in v['geometry'] if g['key'] in ('J01-D','J03-A','J04-D','J07-B')]),
    '## カードのコントラスト・枠内余白・字幕間隔']
    grid=[]
    for (l,s),v in q.items():
        for k in dict.fromkeys(r['key'] for r in v['layout'] if 'contrast' in r):
            rr=[r for r in v['layout'] if r['key']==k]
            pads=[r['padding'] for r in rr if r.get('padding') is not None]
            if k.startswith('D_card'):
                primary=set(WORDS[key].split('｜')[0] for key in ROWS[k])
            else:primary=set(WORDS[key].split('｜')[0] for key in ['one','two','three','question','why','unknown'])
            card_heights=[r['height'] for r in rr if r['text'] in primary]
            # Include the outer frame of the lowest visible card as well as its ink.
            lower=dict(D_three_tl=887,D_three_all=493,D_three_intro=634,D_card_shikuhakku=705,D_card_langying=632,D_card_radio=620,D_card_metal=620)[k]*s
            gap=min(min(r['gap'] for r in rr),v['subtitle_top']-lower)
            grid.append([f'{l} {1080*s}p',k,min(r['contrast'] for r in rr),min(pads) if pads else '—',min(card_heights) if card_heights else '—',gap])
    lines += [table(['版','画面','復号文字比の最小','枠から文字の最小px','主要文字の字高px（最小）','字幕との最小間隔px'],grid),'コントラストはフェード完了後の復号画素、余白・字高は原版の文字枠で測定。字幕上端は全キューを同じlibass設定で描画して検出。4K欄の字幕位置は1080pの2倍換算。']
    for (l,s),v in q.items():
        notes=[x['gap'] for x in v['layout'] if x['key'].startswith('J')]
        lines.append(f"{l} {1080*s}p　原文の注・パネル文字と字幕の最小間隔 {min(notes)} px。")
    lines += ['## 動きの滑らかさ',table(['版','素材','検査フレーム数','隣接フレーム平均差の中央値','p95','p95÷中央値'],[(f'{l} {1080*s}p',r['key'],r['frames'],f"{r['median']:.3f}",f"{r['p95']:.3f}",f"{r['ratio']:.3f}") for (l,s),v in q.items() for r in v['motion']]),
    '完成動画の固定領域で隣接する輝度フレームの差を測定。静止保持のある頁はカメラ移動区間を対象とした。各版の全ショット先頭・中央・末尾、冒頭0・1・2・3秒、寄りの画像はQA ZIPに収録。','## 読みと試聴']
    corr=read(ROOT/'records/approved_reading_corrections.json')
    lines.append(table(['言語','表示表記','読み上げ入力'],[(l,k,val) for l in ('en','ja') for k,val in corr[l].items()]))
    lines+=['補正前の音声は `audio/first_pass_unmodified/` に保存。英日各語の時刻は `EP019_pronunciation_en.txt`・`EP019_pronunciation_ja.txt`。日本語P07では「苦」「九」「く」は合成クエリで各ク一音。本人試聴項目は、固有名と数、三つの札・年代帯、テンポ、通し再生。','## サムネA',
    'J01-A2（歌川国芳、三枚続の中図）は原寸950×1420から [0,284,950,818] を切り出し、1280×720に拡大。横倍率1.34737。1280px JPGは300,121バイト、168px JPGは7,338バイト。縮小版で WHY 108? と鐘の丸い撞座・帯を視認。']
    report='\n\n'.join(lines)+'\n'
    (ROOT/'records/technical_review.md').write_text(report)
    return report
def archive(name,members):
    f=OUT/f'EP019_{name}_v01.zip';temp=f.with_suffix('.part.zip')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p,n in sorted(members,key=lambda v:v[1]):z.write(p,n)
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(f);return f
def pack():
    report();files=[]
    for lang,key in [('en','technical_qc_1'),('en','technical_qc_2'),('ja','technical_qc_1'),('en','subtitled_review'),('ja','subtitled_review')]:
        q=read(ROOT/lang/f'records/{key}.json');assert q['decode_warnings']==0 and all(0<x['ratio']<=2.5 for x in q.get('motion',[]))
        src=ROOT/lang/'deliverables'/q['file'];assert sha(src)==q['sha256']
        dest=OUT/src.name;shutil.copyfile(src,dest);assert sha(dest)==q['sha256'];files.append(dest)
    for name,pats,total in [('audio_and_subtitles',['*.srt','*.wav','*.m4a','*.txt'],9),('thumbnails_and_metadata',['*.jpg','*.md'],5)]:
        members=[(p,p.name) for pat in pats for p in OUT.glob(pat)];assert len(members)==total
        files.append(archive(name,members))
    evidence=[ROOT/'records/technical_review.md',*[p for p in (ROOT/'records').glob('*.json') if p.name not in ('sharing.json','final_manifest.json')]]
    for lang in ('en','ja'):evidence.extend((ROOT/lang/'records').glob('*.json'));evidence.extend((ROOT/lang/'review').glob('*.jpg'))
    files.append(archive('QA_records',[(p,str(p.relative_to(ROOT))) for p in evidence]))
    save(ROOT/'records/final_manifest.json',[dict(name=p.name,bytes=p.stat().st_size,sha256=sha(p)) for p in files])
    for p in OUT.iterdir():
        if p.suffix in ('.txt','.md','.srt'):shutil.copyfile(p,GUIDE.parent/p.name)
def guide():
    manifest=read(ROOT/'records/final_manifest.json');r=ROOT/'records/sharing.json'
    network='GitHub接続失敗のため、Draft Releaseの作成・添付・REST再取得は未実施。Git共有用bundleは `records/EP019_after_8a7a82be.bundle`（必要な基点 `8a7a82be`）。'
    if r.exists():
        sh=read(r);network=f"非公開Draft Release {sh['release_id']}。照合状況 {sh['status']}。{sh['release_url']}"
    REPORT.write_text((ROOT/'records/technical_review.md').read_text()+'\n## 取得先\n\n'+network+'\n')
    GUIDE.write_text(f'# Quiet Origins 第19話 確認版v01 取得案内\n\n完成ファイルは `{OUT}`。\n\n本人試聴用は英日それぞれの `subtitled_review_1080p30.mp4`。通常版は字幕なし。音声ZIPには英日SRT・M4A・WAV・各語の試聴位置、メタデータZIPにはサムネA・英日投稿情報・出典、QA ZIPには各版の検品表・連続画像・切り出し画像を収録。\n\n'+network+'\n\n'+table(['完成ファイル','バイト','SHA-256'],[(i['name'],i['bytes'],i['sha256']) for i in manifest])+f'\n\n[制作結果と検品記録](../{REPORT.name})\n')
    shutil.copyfile(REPORT,ROOT/REPORT.name)
    (ROOT/'README.md').write_text(GUIDE.read_text().replace(f'../{REPORT.name}',REPORT.name))
if __name__=='__main__':{'pack':pack,'guide':guide}[sys.argv[1]]()
