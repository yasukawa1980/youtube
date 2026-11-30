"""Produce the review report from the delivered files and measurements."""
import re,subprocess,shutil,sys
from pathlib import Path
from wom17_art import ASSETS,MANIFEST,BOXES,KEYS,STAMPS,CLAIMS,SCRIPT
from wom17_voice import ROOT,HERE,read,save,sha,content
from wom16_report import table,audio_hash,time
OUT=ROOT/'deliverables'
GUIDE=HERE/'wom17_確認版_v01_20261130'
REPORT=HERE/'wom17_制作結果_v01_20261130.md'
def validate_inputs():
    script_hashes={}
    for name in ['content_en.json','content.json']:
        rel='new-channel/episodes/EP017_SacredCats/records/'+name
        assert (ROOT/'records'/name).read_bytes()==subprocess.check_output(['git','-C',HERE.parent,'show','1838fc8:'+rel])
        script_hashes[name]=sha(ROOT/'records'/name)
    assert len(MANIFEST)==27 and all(sha(Path(a['original']))==a['sha256'] for a in MANIFEST.values())
    save(ROOT/'records/input_validation.json',dict(commit='1838fc8',scripts=script_hashes,assets={k:a['sha256'] for k,a in MANIFEST.items()}))
def srt_check(lang):
    file=OUT/f'EP017_SacredCats_{lang}_v01_1080p30.srt'
    blocks=file.read_text().strip().split('\n\n')
    wordsep=' ' if lang=='en' else ''
    text=wordsep.join(wordsep.join(b.splitlines()[2:]) for b in blocks)
    assert text==wordsep.join(s['text'] for s in content(lang)['segments'])
    durations=[]
    def ms(t):
        h,m,s,milli=map(int,re.split('[:,]',t))
        return ((h*60+m)*60+s)*1000+milli
    for b in blocks:
        a,z=b.splitlines()[1].split(' --> ');durations.append(ms(z)-ms(a))
        lines=b.splitlines()[2:]
        assert len(lines)<=2 and max(map(len,lines))<=(42 if lang=='en' else 23)
    assert min(durations)>=1400
    return min(durations)/1000
def metrics():
    validate_inputs()
    assert all(x in SCRIPT for x in STAMPS+CLAIMS)
    body=['# Quiet Origins 第17話「古代エジプト人は本当に猫を崇拝していたのか」確認版v01','',
          '2026-11-30承認の v02（1838fc8）。SSD素材27点の原寸SHA-256と英日台本JSONのバイト列を照合。英日各15区間は独立した語り・字幕時刻で編集。','',
          '## 完成ファイルの実測','']
    versions=[('en','',1),('ja','',1),('en','_4k',2)]
    av=[['版','総尺','目安6:40との差（秒）','フレーム','ショット','LUFS','dBTP','ED開始']]
    layouts=[['版','字幕件数','最短秒','最大字数/行','点検カード枠と字幕の間隔px','原典注記等の最小間隔px','セクメト注記の最小間隔px']]
    cards=[['版','文字色／紙の最小比','復号した最終一覧の最小文字比','罫線／紙の実測比','最小箱内余白px','主要行の最小字高px']]
    card_rows=[['版','表示','最小文字比','箱の最小内余白px','主要行の最小字高px']]
    motion=[['版','ショット','隣接フレーム差中央値','p95','p95÷中央値']]
    scales={k:[] for k in ASSETS}
    height=[['版','冒頭の像高（%）','引き終わりの像高（%）']]
    for lang,suffix,s in versions:
        d=ROOT/lang;rec=d/'records';q=read(rec/f'technical_qc{suffix}.json');shots=read(rec/f'render_shots{suffix}.json')
        subs=read(rec/'subtitle_validation.json');subtop=read(rec/'subtitle_layout_validation.json')['minimum_top']*s
        label=f'{lang} {1080*s}p';total=q['decoded_frames']/30
        allow=(set(ASSETS)-{'C17-C'})|set(KEYS)|{'opening','endcard','credits'}
        assert {a['key'] for a in shots}==allow and len(shots)==len(allow)
        assert audio_hash(d/'deliverables'/q['file'])==audio_hash(OUT/f'EP017_audio_{lang}.m4a')
        if s==1:assert audio_hash(d/'deliverables'/read(rec/'subtitled_review.json')['file'])==audio_hash(OUT/f'EP017_audio_{lang}.m4a')
        av.append([label,time(total),f'{total-400:+.3f}',q['decoded_frames'],len(shots),q['loudness']['input_i'],q['loudness']['input_tp'],time(total-10)])
        h=read(rec/f'opening_height{suffix}.json')['frames'];height.append([label,h[0]['height_percent'],h[-1]['height_percent']])
        g=q['layout']
        layouts.append([label,subs['count'],f'{srt_check(lang):.3f}',subs['max_line'],subtop-798*s,min(it['gap'] for it in g if it['key'] in BOXES),min(it['gap'] for it in g if it['key']=='C02-A')])
        main={t.split('｜')[0] for t in CLAIMS+STAMPS}
        cards.append([label,min(it['contrast'] for it in g if it['key'] in KEYS+['credits']),min(it['ratio'] for it in read(rec/f'decoded_contrast{suffix}.json')),round(q['decoded_board_colors']['contrast'],3),min(it['padding'] for it in g if it['padding'] is not None),min(it['ink_height'] for it in g if it['text'] in main)])
        for key in KEYS:
            entries=[it for it in g if it['key']==key and it['padding'] is not None]
            card_rows.append([label,key,min(it['contrast'] for it in entries),min(it['padding'] for it in entries),min(it['ink_height'] for it in entries if it['text'] in main)])
        for k in ASSETS:
            if k=='C17-C':
                opening=next(x for x in shots if x['key']=='C01-B')
                val=read(Path(opening['stages'][0]['meta']))['geometry']['background_scale']*1.10
            else:val=max(x['scale'] for x in q['scales'] if x['key']==k)
            assert val<=1.000001;scales[k].append(f'{val:.4f}')
        for v in q['motion']:
            assert v['ratio']<=2.5
            motion.append([label,v['key'],f"{v['median']:.4f}",f"{v['p95']:.4f}",f"{v['ratio']:.3f}"])
    body+=table(av)+['','通常3本は各ショット（OP・EDを含む）を個別デコードし、非圧縮フレームを1つのエンコーダーに渡した。H.264 High・yuv420p・30fps CFR。字幕入り2本を含む計5本の全編デコードで警告0。通常3本は−60 dB以下で1秒を超える無音0件。共通OPはP02直後の4秒、共通EDは末尾10秒。BGMはQO_THEME_A02。','',
        '## 字幕とカード','']+table(layouts)+['']+table(cards)+['','SRTファイルの本文を改行・キュー境界を復元して承認台本と照合。最大2行。字幕上端は全キューを確認版と同じlibass設定で描画して測った。','']
    body+=table(card_rows)+['']
    events=[['画面','英語の合図・時刻','日本語の合図・時刻']]
    for k in ['light0','light1','light2','stamp1','stamp2','stamp3','C15-A','C15-B','C07-A','C08-B','C08-D']:
        row=[k]
        for lang in ['en','ja']:
            x=next(v for v in read(ROOT/lang/'records/phrase_events.json') if v['key']==k)
            row.append(x['words']+' · '+time(x['frame']/30))
        events.append(row)
    body+=table(events)+['','札は8フレームで等倍に戻す。打音なし。P12最初の岩窟墓を両言語で3.000秒表示。','']
    for lang in ('en','ja'):
        m=read(ROOT/lang/'records/master_timeline.json')
        gaps=[x['id']+f" {x['end']-x['speech_end']:.3f}秒" for x in m['segments'] if x['id'] in ('P02','P06','P09','P13')]
        s=next(x for x in m['segments'] if x['id']=='P03');body.append(lang+' 語り後の保持は'+ '、'.join(gaps)+'。セクメトの注はP03全体 '+time(s['start'])+'〜'+time(s['end'])+'。')
    body+=['','## 素材ごとの使用と拡大率','','P01は青銅の猫の写真の輪郭を切り出し、ルクソールの版画を紙色に不透明度28%で重ねた。器物・絵・原典頁は各1回。点検カードは同じ3つの話に札を順に加えるため、P02・06・09・13で再掲。','']
    body+=table([['素材','本編回数／言語','英1080p','日1080p','英4K'],*[[k,'1（背景）' if k=='C17-C' else '1',*v] for k,v in scales.items()],*[[k,'0（サムネAのみ）' if k=='C01-A' else '0','—','—','—'] for k in MANIFEST if k not in scales]])
    body+=['','完成映像から抽出した1280×720の画像で、中央の猫のシルエット上端と下端を測定した。','']+table(height)
    body+=['','冒頭の画面高75%以上は0秒で測定。英語4Kは猫の写真を最大で原寸表示し、指定の1.10→1.00倍で引くと、終端で画面高75%を下回る。']
    body+=['','C05-Aは猫と木の行、次にラー自身と同定する行を囲んだ。C08-Cの枠は重量の語句だけ。C11-Aは妻の椅子の下の猫からイプイの膝の子猫へ切り替えた。C06-Aは包帯を巻いた外観の同一写真から全体・顔の布を表示。QA ZIPに各ショットの先頭・中央・末尾、冒頭0・1・2・3秒、原文の朱枠、包帯の切り出しを収録。','',
    '## 動きの検品','','連続したカメラ移動のあるショットについて、完成映像の隣接フレームの輝度差を集計。原典頁の2秒保持・静止状態の切り替えはこの統計の対象外。','']+table(motion)
    body+=['','## 読みと本人確認','','英日とも初回の無置換合成と最終クエリをSSDに保存。変更した合成入力・対象語を含む文の開始時刻・日本語の数詞の読みは各言語の試聴用TXTに記録。台本文は承認版のまま。本人試聴（固有名・テンポ・札・ミイラの見え方・通し再生）、サムネA/Bの選択、Claudeの内容確認を残す。']
    return '\n'.join(body)+'\n'
def write_guide():
    GUIDE.mkdir(exist_ok=True)
    for pattern in ['*.md','*.txt']:
        for p in OUT.glob(pattern):shutil.copy2(p,GUIDE/p.name)
    credits=GUIDE/'EP017_source_credits.md'
    credits.write_text('\n'.join(line.removesuffix(' · ') for line in credits.read_text().splitlines())+'\n')
    state=read(ROOT/'records/sharing.json')
    assert state['draft'] and state['status']=='verified' and len(state['assets'])==8
    info=f"非公開Draft Release ID `{state['release_id']}`。8添付をRESTで再取得し、全件のバイト数とSHA-256がSSD原本と一致。"
    docs=['# Quiet Origins 第17話 確認版v01 取得案内','',info,'',f"GitHubにログインして[確認版を開く]({state['release_url']})。",'','SSD原本は `'+str(OUT)+'`。','',
          '字幕入りの英日1080pは subtitled_review の2本。通常版は英語1080p／4Kと日本語1080p。音声とSRT、サムネと投稿情報、検品画像と測定記録は3つのZIPに分けて収録。','']
    docs+=table([['ファイル名','REST asset ID','バイト数','SHA-256'],*[[a['name'],a['asset_id'],a['bytes'],a['sha256']] for a in state['assets']]])
    sample=next(a for a in state['assets'] if '_en_' in a['name'] and 'subtitled_review' in a['name'])
    docs+=['','## GitHub CLIで英語字幕入り版を取得','','リポジトリにアクセスできるアカウントで実行。他の添付は上表のasset IDとファイル名に置き換える。','','```sh',
           f"gh api repos/yasukawa1980/youtube/releases/{state['release_id']} --jq '.assets[] | [.id, .name, .size] | @tsv'",
           f"gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/{sample['asset_id']} > {sample['name']}",
           f"shasum -a 256 {sample['name']}",'```']
    (GUIDE/'README.md').write_text('\n'.join(docs)+'\n')
    REPORT.write_text((ROOT/'records/technical_review.md').read_text()+'\n## 納品\n\n'+info+' [取得案内](wom17_確認版_v01_20261130/README.md)。\n')
    shutil.copy2(GUIDE/'README.md',ROOT/'README.md')
    shutil.copy2(REPORT,ROOT/REPORT.name)
if __name__=='__main__':
    if 'guide' in sys.argv:write_guide()
    else:(ROOT/'records/technical_review.md').write_text(metrics())
