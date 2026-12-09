"""Validate and collect the five films, native audio, subtitles and review evidence."""
from pathlib import Path
import json,re,shutil,subprocess,sys,zipfile
from wom21_voice import ROOT,HERE,EPISODE,ASSETS,read,save,sha,voice
from PIL import Image,ImageDraw,ImageFont
from wom21_art import CROPS,MARKS,MARK,viewport
from wom21_graphics import WORDS,YEARS,CAPTIONS
from wom19_package import tc,table
OUT=ROOT/'deliverables'
REPORT=HERE/'wom21_制作結果_v01_20261210.md'
GUIDE=HERE/'wom21_確認版_v01_20261210/README.md'
SETS=[('en',1),('ja',1),('en',2)]
DISPLAY={'title_off':'中央の題を消す','family1843':'1843年の口絵に寄る','tree':'Weyhnacht-Baum oder Tannen-Baum','play':'Kinderspiel','december':'12月の小図に切替','medieval':'MEDIEVAL｜中世','preview1521':'予告・1521','preview1848':'予告・1848'}
DISPLAY.update(dict(zip(['windsor','ornament','moustache','star'],['WINDSOR｜ウィンザーの名','HAIR ORNAMENT｜髪飾り','MOUSTACHE｜口ひげ','STAR ON HIS CHEST｜胸の星の章'])))
def report():
    q={key:read(ROOT/key[0]/f'records/technical_qc_{key[1]}.json') for key in SETS}
    lines=['# Quiet Origins 第21話「クリスマスツリーは、どこから来たのか」確認版v01',
           '制作起点 `9e659e9`。英日各12区間、承認済み台本v02とサムネ案A。ESD-02の原寸22点は台帳のSHA-256とすべて一致。英日独立の時間割で制作した。',
           '## T10-Lなし',
           '2026-12-10 JST、指定のLoC作品ページでHTTP 403とボット確認「Just a moment...」を受け、取得を終了。作品票の表示・原寸URL・原寸の画素数とハッシュ・三か所の座標は未取得。P09では紙地にロンドンの欄と家族を表す語を点灯し、次のショットにフィラデルフィアの欄と変化した箇所を順に表示した。LoCを素材クレジットから外した。[対象の作品ページ](https://www.loc.gov/item/96522234/)',
           '## 完成動画',
           table(['版','総尺','フレーム','ショット','LUFS','dBTP','ED開始','連続復号警告'],[(f'{l} {1080*s}p',tc(v['seconds']),v['frames'],len(read(ROOT/l/'records/shot_plan.json')),v['levels']['input_i'],v['levels']['input_tp'],tc(v['endcard_start']),v['decode_warnings']) for (l,s),v in q.items()]),
           '共通OPはP02直後4秒、EDは末尾10秒。通常3版は全ショットを個別に復号し、非圧縮YUV420pを一つのエンコーダーに入力。全フレームの形式、解像度、PTSを照合した。H.264 High、30fps CFR。字幕入り英日2版も通し復号した。3通常版とも−60 dB以下の1秒以上の無音は0件。',
           '## 音と字幕',
           '第20話と同じKokoro Heart（0.82倍）・VOICEVOX 冥鳴ひまり。BGMはQO_THEME_A02。語り中の音量差18 dB。英日それぞれのSRT本文を台本と照合した。',
           table(['言語','SRT数','最短秒','最大行長','最大行数'],[srtcheck(l) for l in ('en','ja')])]
    for l in ('en','ja'):
        m=read(ROOT/l/'records/master_timeline.json')
        n=round(m['duration_seconds']*48000)
        for ext,codec in [('m4a','aac'),('wav','pcm_s24le')]:
            info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',OUT/f'EP021_audio_{l}.{ext}']))['streams']
            assert len(info)==1 and (info[0]['codec_name'],info[0]['sample_rate'],info[0]['channels'],info[0]['duration_ts'])==(codec,'48000',2,n)
        durations=sum(s['duration_seconds'] for s in m['segments'])
        gaps={s['id']:s['end']-s['speech_end'] for s in m['segments']}
        assert min(gaps['P06'],gaps['P09'])>=.9
        lines.append(f"{l} の語りは{durations:.3f}秒。"+(f"英語目安286秒との差は{durations-286:+.3f}秒。" if l=='en' else '')+f"区間末の間は{min(gaps.values()):.3f}〜{max(gaps.values()):.3f}秒。P06は{gaps['P06']:.3f}秒、P09は{gaps['P09']:.3f}秒。WAVとM4Aは各{n:,}サンプル、48 kHzステレオ。")
    events={l:read(ROOT/l/'records/phrase_events.json') for l in ('en','ja')}
    def description(key):
        if key in YEARS:return '｜'.join((key,*CAPTIONS[key]))+'　'+WORDS.get(key,'')
        return DISPLAY.get(key,WORDS.get(key,key))
    lines+=['## 点灯と切替','点灯は0.25秒。P07の小図への切替は依頼書4のショット割りに従い、1605年の手記に戻る文の頭。1774の点灯は年の語頭。P06は英日の語順に従う。P09は1848の点灯でロンドンの題、1850の点灯で米誌の題を併記。',
            table(['区間','表示・動作','英語','日本語'],[(e['segment'],description(e['key']),tc(e['seconds'])+' '+e['words'],tc(j['seconds'])+' '+j['words']) for e in sorted(events['en'],key=lambda v:v['frame']) for j in events['ja'] if j['key']==e['key']])]
    geometry=[];motion=[];layout=[]
    for (l,s),v in q.items():
        fmt=f'{l} {s*1080}p'
        shots=read(ROOT/l/f'records/render_shots_{s}.json')
        assert [sh['key'] for sh in shots if sh['key'] in CROPS]==list(CROPS)
        for g in v['geometry']:
            k=g['key'];fac=g['scale'];assert fac<=1.000001
            l0,t,r,b=g['crop']
            geometry.append([fmt,k,str(g['crop']),f"{fac:.4f}",f"{round((r-l0)*fac)}×{round((b-t)*fac)}",', '.join(f'{x:.0f}' for x in g['end'])])
        for item in v['motion']:
            assert item['ratio'] and item['ratio']<=2.5,item
            motion.append([fmt,item['key'],item['frames'],f"{item['median']:.4f}",f"{item['p95']:.4f}",f"{item['ratio']:.3f}"])
        for k in dict.fromkeys(o['key'] for o in v['layout']):
            group=[o for o in v['layout'] if o['key']==k]
            pad=[o['padding'] for o in group if o['padding'] is not None]
            main=[o['height'] for o in group if o['font_px']>=48*s]
            layout.append([fmt,k,min(o['contrast'] for o in group),min(pad,default='—'),min(main,default='—'),min(o['gap'] for o in group)])
    lines+=['## 原寸・使用回数','原点は左上。T02-Aは時計回り90度の回転後。表の各作品は各版1回。T01-Bはサムネのみ。年代の帯は記録の積み重なりを示すためP02、P05〜P10で継続表示。移動中も原寸の1倍以内。表示寸法は最大倍率時の全切り出し寸法。画角は終端の左・上・幅・高さ。',
            table(['素材','英1080p','日1080p','英4K','サムネ'],[[k,*[sum(sh['key']==k for sh in read(ROOT/l/f'records/render_shots_{s}.json')) for l,s in SETS],int(k=='T01-B')] for k in [*ASSETS,'T10-L']]),
            table(['版','素材','原寸切り出し','最大倍率','配置px','終端の画角'],geometry),
            '## 1654年の刊本','印刷p.649。全頁を2秒見せてから寄る。線色 '+MARK+'、太さ1080pで2px、4Kで4px。QA ZIPに完成映像から切り出した囲みの画像を同梱。',
            table(['該当語','原寸の囲み'],[(DISPLAY[k],str(v)) for k,v in MARKS.items()]),
            '## 文字と余白','最終フレームの復号色を使用。未点灯の数字は約30%墨の塗りと細い墨の縁で表示し、未点灯数字のコントラストは縁で測定した。余白・主行の字高は原版の文字境界、字幕との距離はlibassの全キューで求めた最も高い字幕の上端まで。帯は1080pで上端から100px、作品注は110pxから、作品は227pxから。P02の予告は画面中央。単位は出力画素。',
            table(['版','画面','最小コントラスト','枠内の最小余白','主行最小字高','字幕との最小距離'],layout),
            '## 動き','完成動画の移動中の絵の領域で連続フレームの平均絶対輝度差を測定。静止保持は除く。',
            table(['版','作品／開始フレーム','フレーム','中央値','p95','比'],motion)]
    bands=[]
    for (l,s),v in q.items():
        for title,group in [('中央の予告',[r for r in v['band'] if r['key']=='intro']),('上端の帯',[r for r in v['band'] if r['key']!='intro'])]:
            nums=[r for r in group if r['text'] in YEARS]
            labels=[r for r in group if r['text'] not in YEARS]
            bands.append([f'{l} {1080*s}p',title,min(r['font_px'] for r in nums),min(r['ink_height'] for r in nums),min((r['font_px'] for r in labels),default='—'),min(r['side_padding'] for r in group),min(r['contrast'] for r in group),min(r['subtitle_gap'] for r in group)])
    lines+=['## 年代の帯の実測',table(['版','配置','数字のフォントpx','数字の字高px','見出しのフォントpx','目盛り列の最小左右余白px','最小コントラスト','字幕との最小間隔px'],bands)]
    corr=read(ROOT/'records/approved_reading_corrections.json')
    lines+=['## 読みと本人試聴','初回の音声とクエリはSSDの audio/first_pass_unmodified/ に保存。読み上げ入力のみ修正。英日別TXTに固有名・年・指定語の出現時刻を収録。人による試聴は未実施。',
            table(['言語','原表記','読み上げ入力'],[(lang,k,v) for lang,entries in corr.items() for k,v in entries.items()])]
    th=read(ROOT/'records/thumbnail.json')
    lines+=['## サムネ案A',f"T01-B上段の原寸{th['crop']}を16:9で切り出し。木を中央やや右、見出しを左上に配置。168px幅で木と WHO STARTED IT? を目視確認。"+'、'.join(f'{k} は {v:,} バイト' for k,v in th['bytes'].items())+'。',
            '本人確認は固有名・年の読み、年代の帯、P06・P09のカード、1843年の口絵の大きさ、テンポ、サムネと連続再生。']
    integrity=read(ROOT/'records/previous_episode_integrity.json') if (ROOT/'records/previous_episode_integrity.json').exists() else None
    if integrity:
        assert len(integrity)==14 and all(integrity.values())
        lines.append('制作中に共通音声コードが第20話の保存先を参照し、日本語の中間WAV12点と記録JSON2点を再書き込みした。14点すべて第20話の最終QAアーカイブのハッシュと一致。第21話では独立した音声エンジンの保存先を使用。')
    result='\n\n'.join(lines)+'\n'
    (ROOT/'records/technical_review.md').write_text(result)
    return result
def srtcheck(lang):
    p=next((ROOT/lang/'deliverables').glob('*.srt'))
    parts=p.read_text().rstrip('\n').split('\n\n')
    sep=' ' if lang=='en' else '';body=[];dur=[];lines=[];width=[];last=0
    def ms(t):
        h,m,s,x=map(int,re.split('[:,]',t));return ((h*60+m)*60+s)*1000+x
    for i,part in enumerate(parts,1):
        no,interval,*text=part.split('\n');a,b=map(ms,interval.split(' --> '))
        assert int(no)==i and a>=last
        last=b;dur.append(b-a);lines.append(len(text));width+=list(map(len,text));body.append(sep.join(text))
    assert sep.join(body)==sep.join(s['text'] for s in read(ROOT/'records'/('content_en.json' if lang=='en' else 'content.json'))['segments'])
    assert min(dur)>=1400 and max(lines)<=2 and max(width)<=(42 if lang=='en' else 23)
    return [lang,len(parts),min(dur)/1000,max(width),max(lines)]
def archive(name,members):
    f=OUT/f'EP021_{name}_v01.zip';temp=f.with_suffix('.part.zip')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p,n in sorted(members,key=lambda v:v[1]):z.write(p,n)
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(f);return f
def pack():
    from wom21_voice import prepare
    prepare()
    GUIDE.parent.mkdir(parents=True,exist_ok=True)
    for lang,scale in SETS:
        folder=ROOT/lang/'review'
        sheet=Image.new('RGB',(1200,310),'#f5eedf');draw=ImageDraw.Draw(sheet)
        font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',23)
        for i,(key,label) in enumerate([('tree','Weyhnacht-Baum oder Tannen-Baum'),('play','Kinderspiel')]):
            draw.text((20,14+145*i),f'{label}   {lang} {1080*scale}p',font=font,fill='#29251e')
            with Image.open(folder/f'T07-A_{key}_{scale}.jpg') as crop:
                crop.thumbnail((1150,95),Image.Resampling.LANCZOS)
                sheet.paste(crop,(20,56+145*i))
        sheet.save(folder/f'T07-A_marks_{scale}.jpg',quality=95)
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
    records=ROOT/'records'
    manifest=read(records/'final_manifest.json')
    sh=read(records/'sharing.json') if (records/'sharing.json').exists() else {}
    if sh.get('status')=='verified':
        assert sh['draft'] and len(sh['assets'])==8
        network=f"非公開Draft Release ID {sh['release_id']}。8点をRelease IDから列挙し、RESTで再取得してサイズとSHA-256が一致。認証なしの取得は404。[GitHubで確認版を開く]({sh['release_url']})"
        download=f"\n\n認証済みGitHub CLIで `gh api repos/yasukawa1980/youtube/releases/{sh['release_id']} --jq '.assets[] | [.id,.name] | @tsv'` を実行してasset IDを取得。\n\n`gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/ASSET_ID > ファイル名` で保存できます。"
    else:
        network='Draft Release照合は未完了。経過はSSDのrecords/に記録。'
        download=''
    REPORT.write_text((records/'technical_review.md').read_text()+'\n## 取得先\n\n'+network+'\n')
    GUIDE.write_text(f'# Quiet Origins 第21話 確認版v01 取得案内\n\n完成ファイルは `{OUT}`。\n\n英語と日本語それぞれの `subtitled_review_1080p30.mp4` が字幕入り試聴用。通常版は英日1080pと英語4K。音声ZIPには英日SRT・WAV・M4Aと試聴位置、メタデータZIPには案A・英日投稿情報・出典、QA ZIPには検品表と復号フレームを収録。\n\n'+network+download+'\n\n'+table(['完成ファイル','バイト','SHA-256'],[(i['name'],i['bytes'],i['sha256']) for i in manifest])+f'\n\n[制作結果と検品記録](../{REPORT.name})\n')
    shutil.copyfile(REPORT,ROOT/REPORT.name)
    (ROOT/'README.md').write_text(GUIDE.read_text().replace(f'../{REPORT.name}',REPORT.name))
if __name__=='__main__':{'pack':pack,'guide':guide}[sys.argv[1]]()
