"""Review tables built from final picture, audio, cue and subtitle measurements."""
import hashlib,re,shutil
from pathlib import Path
from wom18_voice import ROOT,HERE,read,save,sha
from wom18_art import FOCUS
from wom18_graphics import CARDS,TL,TOP
from wom18_metadata import stamp
from wom18_readings import ENGLISH,JAPANESE

REPORT=HERE/'wom18_制作結果_v01_20261204.md'
GUIDE=HERE/'wom18_確認版_v01_20261204/README.md'
def mm(t):
    return f'{int(t)//60}:{t%60:06.3f}'
def table(head,rows):
    return '\n'.join(['|'+'|'.join(head)+'|','|'+'|'.join(['---']*len(head))+'|',*['|'+'|'.join(map(str,r))+'|' for r in rows]])
def verify_srt(lang):
    dest=next((ROOT/lang/'deliverables').glob('*.srt'))
    cues=read(ROOT/lang/f'records/subtitle_cues_{lang}.json')['cues']
    script=read(ROOT/'records'/('content_en.json' if lang=='en' else 'content.json'))
    def millis(stamp):
        h,m,s,ms=map(int,re.split('[:,]',stamp))
        return ((h*60+m)*60+s)*1000+ms
    rows=[];durations=[];last=0
    for index,(block,cue) in enumerate(zip(dest.read_text().strip().split('\n\n'),cues,strict=True),1):
        num,span,*lines=block.splitlines()
        assert int(num)==index and '\n'.join(lines)==cue['text']
        start,end=map(millis,span.split(' --> '))
        assert last<=start and end-start>=1400 and len(lines)<=2
        assert max(map(len,lines))<=(42 if lang=='en' else 23)
        durations.append(end-start);rows.extend(lines);last=end
    sep=' ' if lang=='en' else ''
    assert sep.join(rows)==sep.join(s['text'] for s in script['segments'])
    result=dict(file=dest.name,sha256=sha(dest),original_script_text_matches=True,
                count=len(cues),min_milliseconds=min(durations),max_chars=max(map(len,rows)))
    save(ROOT/lang/'records/srt_file_validation.json',result)
    return result

def make():
    out=ROOT/'deliverables';notes=[]
    def h(t):notes.append('## '+t)
    def q(lang,s):return read(ROOT/lang/('records/technical_qc'+('_4k' if s==2 else '')+'.json'))
    data=[(l,s,q(l,s)) for l,s in [('en',1),('ja',1),('en',2)]]
    notes+=['# Quiet Origins 第18話「バイキングは本当に角のある兜をかぶっていたのか」確認版v01',
            '承認台本v02（91bc8238）と本人回答（797dda0a）を使用。両言語とも15区間。H11-Aの画面注・概要欄は1889年刊本の216章。英語4Kの冒頭は原寸幅3,750pxから3,840pxへ1.024倍で固定し、P01全長で上から下へ移動。1080pは1.10→1.00倍で引く。']
    h('完成動画')
    rr=[]
    for l,s,a in data:
        dur=a['decoded_frames']/30;rr.append([l,1080*s,mm(dur),a['decoded_frames'],20,a['loudness']['input_i'],a['loudness']['input_tp'],mm(dur-10),a['decode_warnings']])
        assert len(read(ROOT/l/'records/shot_plan.json'))==20
    notes.append(table(['言語','高さpx','総尺','フレーム','ショット','LUFS','dBTP','ED開始','全編デコード警告'],rr))
    notes.append('各ショットと共通OP・EDを個別にデコードし、生のYUVフレームを順に単一エンコーダーへ入力した。通常版3本は全フレームのPTSが512ずつ増加し、形式はH.264 High／yuv420p／30 fps CFR。字幕入り英日1080pも全編デコードで警告0。通常版で−60dB以下が1秒以上続く箇所は0件。BGMはQO_THEME_A02。4Kもショット単位でチェックポイントを保存。')
    h('語り・字幕')
    rr=[]
    for l,s in [('en',1),('ja',1)]:
        d=verify_srt(l);m=read(ROOT/l/'records/master_timeline.json')
        secs=sum(sg['duration_seconds'] for sg in m['segments']);rr.append([l,len(m['segments']),sum(len(x['cues']) for x in m['segments']),f'{secs:.3f}',d['count'],f"{d['min_milliseconds']/1000:.3f}",d['max_chars'],read(ROOT/l/'records/subtitle_layout_validation.json')['minimum_top']])
        if l=='en':delta=secs-335
    notes.append(table(['言語','区間','文','区間WAV合計秒','字幕数','最短秒','最大字数/行','字幕上端px'],rr))
    notes.append(f'区間WAVは文間と広告前のカード保持を含む。英語の語り目安335秒との差は{delta:+.3f}秒。P02の後に共通OP4秒、末尾に共通ED10秒。P12の末尾は1.5秒以上、P10は広告に切り替わる前にも0.9秒の間を確保。英日ともSRTは各2行以内。全字幕を再読込して本文一致と表示時間を照合した。')
    h('カードの時刻')
    notes.append('30fpsのフレーム境界。上の札は指定の位置に固定し、語りで触れた項目から灯す。P03・P06は両言語とも発見年を先に、地名を後に読む。年表の落下と上の札のフェードは0.25秒（30fpsで8フレーム間隔）。')
    keys={key:v for k,events in TOP.items() for key,v in zip(events,CARDS[k])}
    keys.update({k:('年表 '+t if k not in keys else keys[k]+' ／ 年表 '+t) for k,t in TL.items()})
    keys['added']='ADDED IN THE 19TH CENTURY｜19世紀に付け足された';keys['whitecross']='216章の囲み'
    en=read(ROOT/'en/records/phrase_events.json');ja={e['key']:e for e in read(ROOT/'ja/records/phrase_events.json')}
    notes.append(table(['区間','表示・切替','英 時刻／該当語','日 時刻／該当語'],[(e['segment'],keys.get(e['key'],e['key']),mm(e['seconds'])+'　'+e['words'],mm(ja[e['key']]['seconds'])+'　'+ja[e['key']]['words']) for e in en]))
    notes.append(table(['年表全体の表示','英','日'],[(k,*[mm(next(sh['start'] for sh in read(ROOT/l/'records/shot_plan.json') if sh['key']==k)/30) for l in ('en','ja')]) for k in ('D_tl_intro','D_tl_all')]))
    h('字幕間隔・コントラスト・内側の余白')
    notes.append('文字の指標は最終表示状態で測定。出現フェード中の中間色は除く。各欄は、その画面内での最小値。字高はフォント指定値と別にインクの外接矩形で測った。字幕の上端は同じlibass・同じスタイルで全件を描画して検出。字幕焼き込みは1080p、4K欄は同一配置の2倍換算。')
    rr=[]
    for l,s,a in data:
        for k in ['D_card_gjermundbu','D_card_vekso','D_card_three','D_card_bayreuth','D_tl_all']:
            layout=[t for t in a['layout'] if t['key']==k]
            ratios=[v['contrast'] for v in a['decoded_contrast'] if v['key']==k]
            main=[t['ink_height'] for t in layout if t['font_px']==52*s and t['padding'] is not None]
            tl=[t['ink_height'] for t in layout if t['font_px']==42*s and t['padding'] is not None]
            rr.append([l+' '+str(s*1080),k,f'{min(ratios):.2f}',next(v['contrast'] for v in a['line_checks'] if v['key']==k),min(t['padding'] for t in layout if t['padding'] is not None),min(main) if main else '—',min(tl),a['timeline_subtitle_clearance']])
    notes.append(table(['版','画面','復号文字比','年表線の復号比','枠内余白px','上の主要行px','年表主要行px','年表下端と字幕px'],rr))
    notes.append(table(['版','原典注・出典から字幕までの最小px'],[(l+' '+str(s*1080),min(t['gap'] for t in a['layout'] if t['key'] in FOCUS)) for l,s,a in data]))
    h('原寸倍率と使用回数')
    from collections import Counter
    counts={l:Counter(sg['key'] for sg in read(ROOT/l/'records/shot_plan.json')) for l in ('en','ja')}
    for k in data[0][2]['scales']:assert counts['en'][k]==counts['ja'][k]==1
    notes.append(table(['絵・頁','各言語の回数','英1080p','日1080p','英4K'],[[k,counts['en'][k],*[f"{a['scales'][k]:.4f}" for _,_,a in data]] for k in sorted(data[0][2]['scales'])]))
    notes.append('H12-A 4Kのみ約1.024倍（幅を埋めるため）。採用11点のSHA-256は台帳と一致。絵・頁の本編ショットは各版で各1回、H08-Cはサムネ案Aにも使用。年表6ショットは同じ線上に史料の年代を積み上げるため、既出カードを引き継ぐ。')
    h('原文と寄りの確認')
    notes.append(table(['素材','原寸に対する［左, 上, 右, 下］％','確認箇所'],[(k,', '.join(f'{x*100:.2f}' for x in v),{'H11-A':'白い十字の3行。p.106の引用末尾に c. 216','H08-A':'画面右で座る人物、短い角','H08-C':'中央右のフリチョフ、兜の翼','H08-H':'And lowly bent the eagle-wings upon his helm','H09-X':'広告の作品名と40 Figurinen。広告全体 [39,8,67,68] 経由','H10-A':'ディオドロスの青銅兜・角・鳥獣の箇所','H02-A':'ゴットランドの絵石の刊本図'}[k]) for k,v in FOCUS.items()]))
    notes.append('原文4頁の囲みは1080pで2px。検品ZIPに原文・角・翼の復号切り出し、各ショットの頭・中央・末尾、冒頭0・1・2・3秒、字幕入り画面を収録。サムネは1280×720、原寸等倍の頭と肩。168pxでは横向きの頭部と兜の翼の明るい縁が小さく見える。')
    thumb=read(ROOT/'records/thumbnail.json')
    notes.append(f"サムネAは{thumb['thumbnail_bytes']:,}バイト。切り出しはH08-C原寸の{thumb['source_px']}px。 [1280px版](サムネ確認用/wom18/wom18_サムネA.jpg)・[168px版](サムネ確認用/wom18/wom18_サムネA_168px.jpg)。")
    h('カメラ移動の滑らかさ')
    notes.append('最終動画の各移動区間で、文字を避けた絵の領域の連続フレーム輝度差を測定。静止保持は除く。')
    rr=[]
    for l,s,a in data:
        for m in a['motion']:rr.append([l+' '+str(s*1080),m['key'],m['frames'],f"{m['median']:.4f}",f"{m['p95']:.4f}",f"{m['ratio']:.3f}" if m['ratio'] else '—'])
    notes.append(table(['版','素材','測定フレーム','中央値','p95','p95÷中央値'],rr))
    h('声と本人試聴')
    notes.append('置換前の英65文・日70文は初回WAVとクエリをSSDに保全。合成の入力のみ調整。語別の推定時刻、文の開始時刻、置換前後の一覧、日本語の合成クエリは英日それぞれの試聴用TXTに収録。固有名・年代、上の札のテンポ、年表の見やすさ、サムネの翼は本人の試聴・確認項目。')
    h('保存先と共有')
    notes.append(f'SSDの完成物は `{out}`。非公開Draft Release ID `468029713`。リモートへの反映状況と添付のチェックサムは[取得案内]({GUIDE.parent.name}/README.md)を参照。')
    report='\n\n'.join(notes)+'\n'
    REPORT.write_text(report);(ROOT/'records/technical_review.md').write_text(report);shutil.copy2(REPORT,ROOT/'records'/REPORT.name)
if __name__=='__main__':make()
