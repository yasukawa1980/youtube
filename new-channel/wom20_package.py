"""Verify release inputs, build the review report, and bundle the five films plus three ZIPs."""
from pathlib import Path
import shutil,sys,re,zipfile,json,subprocess
from PIL import Image,ImageDraw,ImageFont
from wom20_voice import ROOT,HERE,EPISODE,ASSETS,read,save,sha,voice
from wom20_art import DRAW,FOCUS,MARKS,MARK,cropbox
from wom20_graphics import WORDS
from wom20_metadata import USED
from wom19_package import table,tc
OUT=ROOT/'deliverables';REPORT=HERE/'wom20_制作結果_v01_20261207.md'
GUIDE=HERE/'wom20_確認版_v01_20261207/README.md'
SETS=[('en',1),('ja',1),('en',2)]
BOARDS={
'D_check_intro':'checklist three kings names','D_check_all':'three first kings second names later stable house_answer',
'D_card_count':'check1 roman syriac numbers','D_card_verses':'check2 psalm isaiah sheba tertullian',
'D_card_names':'check3 latin latin_names mosaic mosaic_names writer'}
# Map repeated entries to their actual visual keys.
DISPLAY=dict(title_off='題を消す',magi='μάγοι ἀπὸ ἀνατολῶν',house='οἰκίαν',way='2:12 帰路',questions='THREE? ／ KINGS? ／ NAMES?',stable=WORDS['stable']+' ／ '+WORDS['house_answer'],latin=WORDS['latin']+' ／ '+WORDS['latin_names'],mosaic=WORDS['mosaic']+' ／ '+WORDS['mosaic_names'],**{'M03-B':'M03-B　σμύρναν','D_card_count':WORDS['roman']+' ／ '+WORDS['syriac']})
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
def mark_sheet(lang,s):
    folder=ROOT/lang/'review';im=Image.new('RGB',(1050,680),'#f5eedf')
    d=ImageDraw.Draw(im);font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf',22)
    for i,(key,name) in enumerate([('M03-A','magi'),('M03-A','house'),('M03-B','myrrh'),('M03-B','way')]):
        x=i%2*525;y=i//2*340
        d.text((x+12,y+10),f'{key} · {name}',font=font,fill='#29251e')
        with Image.open(folder/f'{key}_mark_{name}_{s}.jpg') as tile:
            tile.thumbnail((505,277));im.paste(tile,(x+(525-tile.width)//2,y+40+(277-tile.height)//2))
    im.save(folder/f'M03_marks_{s}.jpg',quality=94)
def report():
    q={key:read(ROOT/key[0]/f'records/technical_qc_{key[1]}.json') for key in SETS}
    ev={l:read(ROOT/l/'records/phrase_events.json') for l in ('en','ja')}
    lines=['# Quiet Origins 第20話「東方の三博士は、本当に三人の王だったのか」確認版v01',
           '承認コミット `321a08ff`、台本v02、サムネ案A。英日各12区間、英583語、日1,664字（全角空白4字を含めると1,668字）。ESD-02の原寸28点のSHA-256を素材台帳と照合。OPはP02直後4秒、EDは末尾10秒。英日独立の原音・30fps時間割で制作した。',
           '## 完成動画',
           table(['版','総尺','フレーム','ショット数（OP・EDを含む）','LUFS','dBTP','ED開始','連続復号警告'],[(f'{l} {1080*s}p',tc(v['seconds']),v['frames'],len(read(ROOT/l/'records/shot_plan.json')),v['levels']['input_i'],v['levels']['input_tp'],tc(v['endcard_start']),v['decode_warnings']) for (l,s),v in q.items()]),
           '通常3版はH.264 High・yuv420p・30fps CFR。各ショットを個別に復号し、YUV420p非圧縮フレームを1つのエンコーダーへ順に渡した。全フレームの解像度・形式・PTS（512/15360秒刻み）を確認。英日字幕入り1080pも先頭から末尾まで復号した。通常3版とも−60 dB以下の1秒以上の無音は0件。',
           '## 声・BGM・字幕',
           'Kokoro Heart（0.82倍）とVOICEVOX 冥鳴ひまり（第19話の役割別設定）。QO_THEME_A02、語り中の音量差18 dB、共通OP・EDは元の音。尺合わせの速度変更は行っていない。',
           table(['言語','SRT数','最短秒','最長字数/行','最大行数'],[srtcheck(l) for l in ('en','ja')]),
           '書き出したSRTの改行・キュー境界をつなぎ、承認JSONの本文と完全一致。日本語の全角空白・英語の句読点も比較した。']
    for l in ('en','ja'):
        master=read(ROOT/l/'records/master_timeline.json')
        wav=sum(x['duration_seconds'] for x in master['segments'])
        samples=round(master['duration_seconds']*48000)
        for ext,codec in [('m4a','aac'),('wav','pcm_s24le')]:
            info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',OUT/f'EP020_audio_{l}.{ext}']))['streams']
            assert len(info)==1 and (info[0]['codec_name'],info[0]['sample_rate'],info[0]['channels'],info[0]['duration_ts'])==(codec,'48000',2,samples)
        lines.append(f'{l} 納品音声は48 kHzステレオ、WAV・M4Aとも {samples:,} サンプル。')
        gaps=[s['end']-s['speech_end'] for s in master['segments']]
        holds=[f"{s['id']} {s['end']-s['speech_end']:.3f}秒" for s in master['segments'] if s['id'] in ('P02','P07','P09')]
        assert min(float(h.split()[1][:-1]) for h in holds)>=.9
        lines.append(f"{l} 区間WAV計 {wav:.3f}秒。"+(f"語りの目安260秒との差 {wav-260:+.3f}秒。" if l=='en' else '')+f"区間末の間 {min(gaps):.3f}〜{max(gaps):.3f}秒。"+'、'.join(holds)+'。')
    lines+=['## 点灯・切替時刻','点灯は0.25秒。P05は依頼書4のショット割りに従い、シリア語の書物の語頭でカードに切り替え、ローマの行とシリア語の行を同時に表示。問いの表はP02で問いを置き、P09で同じ行に答えを記入した。',
            table(['区間','画面・文言','英語の語頭と時刻','日本語の語頭と時刻'],[(r['segment'],DISPLAY.get(r['key'],WORDS.get(r['key'],r['key'])),tc(r['seconds'])+' '+r['words'],tc(j['seconds'])+' '+j['words']) for r in sorted(ev['en'],key=lambda e:e['frame']) for j in ev['ja'] if j['key']==r['key']])]
    grid=[];geo={};motions=[]
    for (l,s),v in q.items():
        shots=read(ROOT/l/f'records/render_shots_{s}.json')
        keys=[sh['key'] for sh in shots if sh['key'].startswith('M')]
        assert keys==USED[:-1] and len(keys)==len(set(keys))
        assert set(sh['key'] for sh in shots if sh['key'].startswith('D'))==set(BOARDS)
        geo[l,s]={g['key']:g for g in v['geometry']}
        for k,vals in BOARDS.items():
            group=[r for r in v['layout'] if r['key']==k]
            text=[r['text'] for r in group]
            expected=[part for key in vals.split() for part in WORDS[key].split('｜')]
            assert text==['TEXT CARD｜文字カード',*expected],(k,text,expected)
            main=[WORDS[key].split('｜')[0] for key in vals.split() if key not in ('check1','check2')]
            height=min(r['height'] for r in group if r['text'] in main)
            assert height >= (40 if 'check' in k else 52)*s,(k,height)
            lower={'D_check_intro':627,'D_check_all':664,'D_card_count':560,'D_card_verses':695,'D_card_names':687}[k]*s
            gap=min(v['subtitle_top']-lower,min(r['gap'] for r in group));assert gap>0
            grid.append([f'{l} {1080*s}p',k,min(r['contrast'] for r in group),min(r['padding'] for r in group if r.get('padding') is not None),height,gap])
        notes=[r['gap'] for r in v['layout'] if r['key'].startswith('M')]
        grid.append([f'{l} {1080*s}p','作品・原文の注','—','—','—',min(notes)])
        for r in v['motion']:
            assert 0<r['ratio']<=2.5,(l,s,r)
            motions.append([f'{l} {1080*s}p',r['key'],r['frames'],f"{r['median']:.4f}",f"{r['p95']:.4f}",f"{r['ratio']:.3f}"])
        mark_sheet(l,s)
    lines+=['## 使用回数・倍率',table(['素材','用途・回数','英1080p','日1080p','英4K'],[[k,'各版1回',*[f"{geo[v][k]['scale']:.5f}" for v in SETS]] for k in USED[:-1]]),
            'M01-Cはサムネのみ。未採用素材の本編使用は0回。M03-AとM03-Bは、同じ刊本の連続する別々の頁。D_check_introとD_check_allは同じ表の問い・答えを示す二つの段階。',
            '## 原文と図版','1516年刊本の原寸2878×4009、左上原点（左・上・右・下）。囲みは明るい朱 '+MARK+'、1080pで2px、4Kで4px。全頁を2秒見せて寄る。復号画面の囲み4組をQA ZIP内の英日 review/M03_marks_*.jpg に収録。',
            table(['頁・箇所','原寸画素の囲み'],[[k,str(v)] for k,v in MARKS.items()]),
            table(['19世紀の図版','原寸切り出し（左・上・右・下）','英1080p 配置終端 幅×高','日1080p','英4K'],[[k,str(cropbox(k)),*[f"{round((cropbox(k)[2]-cropbox(k)[0])*geo[v][k]['scale'])}×{round((cropbox(k)[3]-cropbox(k)[1])*geo[v][k]['scale'])}" for v in SETS]] for k in DRAW]),
            table(['素材','版','寄り終端の原寸画角（左、上、幅、高さ）'],[[k,f'{l} {1080*s}p',', '.join(f'{x:.1f}' for x in geo[l,s][k]['end'])] for k in FOCUS for l,s in SETS]),
            '## 字の大きさ・字幕との間隔',table(['版','画面','復号文字コントラスト最小','内側余白px','主行字高px','字幕との最小間隔px'],grid),
            '文字コントラストはフェード完了後の完成映像から計測。字高・余白は原版の文字境界。字幕上端は実際のlibassスタイルで全キューを描画して計測し、4K欄は対応する位置に換算。P05・P06の素材上の札は同じ位置でショットをまたいで保持。',
            '## 動きの滑らかさ',table(['版','素材','検査フレーム数','輝度差中央値','p95','p95÷中央値'],motions),
            '完成動画の絵の固定領域を測定。頁は静止保持を除き、それぞれの移動を個別に測定。QA ZIPに各ショット先頭・中央・末尾の一覧と冒頭0・1・2・3秒を収録。']
    corr=read(ROOT/'records/approved_reading_corrections.json')
    lines+=['## 読み・本人試聴',
            table(['言語','字幕表記','読み上げ入力'],[['en',k,v] for k,v in corr['en'].items()]+[['ja','全区間','置換なし']]),
            '読み替え前の英日WAVと合成クエリはSSDの audio/first_pass_unmodified/ に保存。英語は初回の音素列を確認し、該当する5語だけを補正。日本語は合成モーラを照合。作品の読みを本人が聴き比べられるよう、全出現位置をEP020_pronunciation_en.txtと同ja.txtに記録。']
    loc=read(ROOT/'ja/records/word_locators.json')
    lines.append(table(['日本語','合成クエリの読み','出現位置'],[[t,next(r['reading'] for r in loc if r['term']==t),'、'.join(tc(r['seconds']) for r in loc if r['term']==t)] for t in dict.fromkeys(r['term'] for r in loc)]))
    thumb=read(ROOT/'records/thumbnail.json')
    lines+=['## サムネイル・本人確認',f"案AはM01-C（Konrad Laib、early 1440s）を原寸 {thumb['crop']} で切り出し、横倍率 {thumb['scale']:.5f} で縮小。上の二人の冠と、ひざまずいた王の顔を一緒に収めるため、縦位置を原寸に合わせた。見出しは右上の屋根に2行で配置。"+'、'.join(f'{k} {v:,}バイト' for k,v in thumb['bytes'].items())+'。168pxで見出しと冠を目視確認。',
            '本人試聴は英日の固有名と年、表・カードのテンポ、19世紀図版の見やすさ、語りの間、168pxのサムネ、通し再生。']
    result='\n\n'.join(lines)+'\n';(ROOT/'records/technical_review.md').write_text(result);return result
def archive(name,members):
    f=OUT/f'EP020_{name}_v01.zip';temp=f.with_suffix('.part.zip')
    with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for p,n in sorted(members,key=lambda v:v[1]):z.write(p,n)
    with zipfile.ZipFile(temp) as z:assert z.testzip() is None
    temp.replace(f);return f
def pack():
    from wom20_voice import prepare
    prepare()
    GUIDE.parent.mkdir(parents=True,exist_ok=True)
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
    GUIDE.write_text(f'# Quiet Origins 第20話 確認版v01 取得案内\n\n完成ファイルは `{OUT}`。\n\n英語と日本語それぞれの `subtitled_review_1080p30.mp4` が字幕入り試聴用。通常版は英日1080pと英語4K。音声ZIPには英日SRT・WAV・M4Aと試聴位置、メタデータZIPには案A・英日投稿情報・出典、QA ZIPには検品表と復号フレームを収録。\n\n'+network+download+'\n\n'+table(['完成ファイル','バイト','SHA-256'],[(i['name'],i['bytes'],i['sha256']) for i in manifest])+f'\n\n[制作結果と検品記録](../{REPORT.name})\n')
    shutil.copyfile(REPORT,ROOT/REPORT.name)
    (ROOT/'README.md').write_text(GUIDE.read_text().replace(f'../{REPORT.name}',REPORT.name))
if __name__=='__main__':{'pack':pack,'guide':guide}[sys.argv[1]]()
