# Claudeへの依頼｜「二番線の約束」全編レビューと令和版の新曲3案

「みずいろ商店街の歌」第1話『二番線の約束』について、まず初見の視聴者として作品全体を確認し、その後、令和版の歌をSunoでA・B・Cの3方向で試作してください。私が聴き比べて選びます。今回は全編レビューと試作までです。既存の昭和版・令和版、動画、語り、字幕、イラストはそのまま残してください。

## 1　最初に全編を確認する

作業先は GitHub の `yasukawa1980/youtube`、ブランチは `bgm/production` です。最新版は **日本語・編集版v04、5分58秒、41場面**。実際の映像と音声にアクセスできる場合、初めに先入観なしで冒頭から次回予告・最後の問いかけまで一度通して視聴してください。最初の15秒で何を期待したか、誰が誰を待っているように見えたか、どこで気持ちが動いたか、分かりにくかった場面をメモしてください。

- Macの基準フォルダは `/Users/ryo/youtube/video/01/`。本編は `build/二番線の約束_編集版_v04.mp4`。添付の `二番線の約束_編集版_v04_全編確認用.mp4` も同じ時刻で確認できます。映像が読めない場合、添付の全場面一覧があれば併用してください。
- GitHubに動画や音源はありません。アクセスできないときは下の資料で全編を追い、映像・音声・資料のどれを確認できたかを明記してください。映像の印象、声、音質など未確認の点は分けてください。資料のみでもレビューと試作の準備を進めてください。
- 全体の構成は `ideas/昭和オリジナル曲シリーズ企画書.md` と `scripts/01_二番線の約束.md`、現行の時刻と場面は `video/01/timeline_v04.json` の shots・text と `video/01/字幕_語りと歌詞.srt` を優先。旧台本の6分15秒は企画時の尺です。
- 制作経緯は `video/01/引き継ぎ_20261225.md` 末尾のv03・v04、`video/01/令和の澄子_配役候補.md`、`video/01/曲の生成記録.md`、`video/01/手順書.md` を参照。過去のCover手順は現行曲の記録です。今回の指示は下記です。

## 2　意図と照らし合わせ、時間を添えて評価する

昭和47年の売店で働く24歳の澄子を、昭和版と令和版で別の女性が演じます。令和版は同じ役の現代リメイクです。澄子が50歳年を取った設定ではありません。歌は澄子の心の声。舞台上の歌唱や和楽器演奏の映像は入れません。青年の顔と帰らなかった理由は第3話まで伏せます。

| 本編の位置 | 確認してほしいこと |
|---|---|
| 0:00〜0:15 | 令和→昭和の順の聴き比べで、続きが見たくなるか。「50年後」が人物の年齢に聞こえないか |
| 0:15〜0:48.5 | 売店、青いみかん、春に帰る約束が初見で伝わるか |
| 0:48.5〜2:58.5 | 昭和版の余韻、絵の繰り返し、歌詞と仕草。1:03の小音、1:09の「釣り銭」、1:55付近のつなぎを聴ければ確認 |
| 2:58.5〜3:24.6 | 編曲の比較表が物語を中断していないか。「同じ歌詞」「五十年越し」の伝わり方、3:12付近の「琴」の聞こえ方 |
| 3:24.6〜4:10 | 春の駅、髪の桜、手をつなぐ商店街、喫茶みずいろのクリームソーダ、駅のガラスの笑顔。回想と現在が区別できるか。3:54付近の「訛り」も確認 |
| 4:10〜4:40 | v04で振り返る中年男性はカット済み。背中→期待→遠ざかる背中→伏し目→無人のホームで、人違いだと分かるか。青年本人が帰ったと誤読しないか |
| 4:40〜5:39.6 | 強がりと涙、空の線路、秋の別れ、涙をぬぐう仕草、みかんを分けた記憶と一つ残す結末がつながるか |
| 5:39.6〜5:58 | 第2話「喫茶みずいろ」への興味が残るか。最後の問いかけが余韻を損ねないか |

作品の長所を三つ、優先度の高い改善点を最大五つ挙げ、各項目に時刻・観察した事実・提案を添えてください。現在のサムネイルやタイトル、概要欄も確認できる範囲で見て、配役や音楽との食い違いを指摘してください。修正案の提示までで、本編の編集はCodexが担当します。

## 3　Sunoで令和版を3方向試作する

現行の令和版は、採用した昭和版2番を元にしたCoverで、琴入りシンフォニックメタルの1番です。私の感想は「まだ歌謡曲っぽい」。今回は**歌詞と物語を共通にして、歌の旋律・譜割り・リズムから新しく作曲**してください。昭和版の歌い回しが残らないか、特に歌い出しとサビの最初の一行で比較します。カバー元の音源、既存の歌い手の声、実在のアーティスト名は使いません。

- Sunoの「二番線の約束」ワークスペースで、歌詞とスタイルを個別入力できる新規作成を使ってください。参照音源・Cover・Personaは使わず、日本語の女性ソロ、歌詞全文、同じモデルと共通設定で比較します。下のBPMは狙いの目安です。
- 3案とも各1回の生成で止めてください。1回で複数曲できる場合はすべて残し、A1・A2のように整理します。実行前に画面で使用可能な残高と消費見込みを確認し、既存残高の範囲内で行ってください。追加購入、プラン変更、公開、無断の再生成はしません。
- Sunoを直接操作できない場合は、実行状況と不足するアクセスだけを明記し、全編レビューとコピー用入力一式を返してください。生成・試聴していない曲を評価しないでください。
- 曲全体を自然に完結させます。本編では2番から最後のサビと余韻を使う予定です。2番直前に短く明瞭な器楽の入り口、最後の歌の後に静かな余韻を残してください。現行の使用枠135秒は編集の目安です。無理に尺を合わせて歌を急がせないでください。

### A　和風シネマティックJ-POP

Title　`二番線の約束｜令和試作A・春のホーム`

狙いは、笑いかけた記憶が頬を伝う涙に変わる瞬間。歌声が近く、最後だけ景色が大きく開く現代の恋愛映画主題歌。

Styles

```text
Contemporary cinematic Japanese pop, 112 BPM, intimate Japanese female lead, clear natural diction, straight tone, close conversational verses with syncopated pickups and space between phrases. Felt piano and a crisp plucked koto motif answering the voice, warm sub bass, tight electronic kick and rim clicks. A short instrumental pickup into verse two. Let the vocal smile briefly in the memory, then pull back to near silence before the confession in the final chorus. An open, soaring original pop hook with wide strings, modern drums and subtle vocal doubles. One unforced high point on the last line. End with a spacious piano and koto coda.
```

### B　和風エモーショナルロック

Title　`二番線の約束｜令和試作B・ベルのあと`

狙いは、到着ベルで駆け出しそうになる鼓動。「違う背中」で勢いを引き、最後の願いで一気に解放する。

Styles

```text
Modern Japanese alternative pop rock, 154 BPM, energetic half-time verses and a driving full-time chorus. Young adult Japanese female lead, clear agile syllables, short offbeat phrases, tender low register moving to a bright clean mixed voice. Muted electric guitar pulses, melodic moving bass, live snare, dry koto plucks trading rhythmic accents with the guitar. A compact drum pickup opens verse two. Build like a racing heartbeat, drop the band out for a breath at the end of the second pre-chorus. A memorable angular vocal hook, open guitars and urgent drums in the final chorus. Let the last plea ring out, then clean guitar harmonics and a solitary koto decay.
```

### C　和風エレクトロポップ

Title　`二番線の約束｜令和試作C・窓に映る春`

狙いは、夜の窓に映る自分の顔と、ふと戻る思い出。近い声と遠い響きの対比を聴かせる。

Styles

```text
Contemporary Japanese electronic pop, 126 BPM, understated UK garage two-step swing, soft sub bass, crisp shuffled percussion and glassy synth pulses. Airy close-miked Japanese female solo, lucid consonants, intimate straight tone, irregular phrase lengths and gentle rests. A real koto pluck becomes a delicate recurring electronic texture, echoed like a reflection in train glass. Leave a clear instrumental opening into verse two. A short, instantly singable original hook floats above the broken beat. Strip down to voice and bass for the confession, expand with luminous harmonies on the last plea. Let the rhythm dissolve into a quiet koto and synth tail.
```

### 共通の除外指定

除外欄が使える場合に入力してください。歌詞欄には入れません。

```text
enka, retro kayokyoku, Showa revival, vintage cabaret, kobushi ornaments, wide sustained vibrato, exaggerated scoops, melodramatic crooning, symphonic metal, growls, operatic choir, spoken narration, English ad-libs
```

### 共通Lyrics

手順書の歌唱用表記を3案ともそのまま使います。1番のサビと最終サビは別の歌詞です。指示文、曲名、訳詞を混ぜないでください。

```text
[Intro]

[Verse 1]
ばいてんの灯り ひとつ残して
つりせんかぞえる 指がかじかむ
あなたにあげた 青いみかんは
どこの町まで 香ったかしら

[Pre-Chorus]
ベルが鳴るたび 髪をなおして
知らない人に 頭をさげる

[Chorus]
にばんせんの約束 まだ捨てられず
時刻表の春に 折り目をつけた
泣いてなんかいません ゆげがしみるの
汽車は今日も 定刻どおり

[Verse 2]
編みかけの袖 片方だけで
季節がひとつ 先に着いたわ
あなたのなまり まねてみたなら
ガラスに映る わたしが笑う

[Pre-Chorus]
ベルが鳴るたび 胸をおさえて
違うせなかを 見送っている

[Final Chorus]
にばんせんの約束 もう古びても
時刻表の春は 破れないまま
泣いてなんかいません 嘘をつきました
汽車よ一度 遅れておいで
あのひと乗せて 遅れておいで

[Outro]
```

## 4　聴き比べと引き継ぎ

1. まず全編のレビュー。次に各テイクの試聴先と実測尺、聴きどころの曲中時刻、良い点・懸念を一覧にしてください。非公開曲のリンクは私への返信またはMac内だけに残し、公開GitHubには載せないでください。
2. 実際に聴けたテイクは、①歌謡曲からどれだけ離れたか、②昭和版との物語のつながり、③日本語の明瞭さと歌詞の欠落、④人違いから涙までの抑揚、⑤みかんの余韻と編集のしやすさ、を同じ基準で比較。各案のベストと総合推奨1曲、決め手と弱点を教えてください。Aを優先採用する前提はありません。
3. 推奨曲について、冒頭0〜7.4秒に使うサビ候補、2番前の開始点、最後の歌と余韻の終了点を曲中時刻で示してください。令和版の現行枠204.6〜339.6秒との差と、歌詞に合わせ直す場面を整理してください。今の台詞「テンポを上げる」「琴を前に出す」「最後の一行を思いきり歌い上げる」が新曲と合うか、比較表・語り・題字・投稿文の修正案も添えてください。新しい旋律を採用する場合、「同じ歌を、50年後にもう一度。」に代わる表現も一つ提案してください。
4. 使用モデル、設定、実行回数、結果数、実消費、歌詞の読み違いを記録してください。採用は私が決めます。選曲前に映像への組み込み、ナレーション再収録、公開や予約はしません。採用後にCodexへ渡す際は、原音、入力した歌詞とStyles、各行の歌い出し・歌い終わり、使用候補区間を残してください。
