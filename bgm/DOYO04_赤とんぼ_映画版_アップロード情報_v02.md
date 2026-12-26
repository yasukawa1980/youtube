# 赤とんぼ　映画版 v02　アップロード情報（2026-12-26・本人の試写待ち）

- 試写対象は「赤とんぼ_映画版_v02.mp4」。本人の承認後にClaudeが投稿・予約を担当。Codexは投稿・予約を行っていない。v01と元素材・設定を保持。
- チャンネル：Whispers of Japan。公開の予定：2026-12-29（火）10:00。
- 10/23公開の「赤とんぼ」（4分14秒・静止画）とは別の作品。題名・サムネ・尺・映像が違う。元の作品は変更しない。
- 合成コンテンツ：**はい**（写実の人物画がAI）／子ども向け：**いいえ**／動画の言語：日本語
- 歌詞・歌声・語りはなし。公開後に自動字幕が出たら消す。

## 題名

日本語
```
赤とんぼ 🍁 母と歩いた夕焼け｜映画のような映像で聴く童謡・箏と尺八
```
英語（翻訳欄）
```
Aka Tombo (Red Dragonfly) 🍁 The Sunset I Walked with My Mother | Koto & Shakuhachi
```

## 説明文（Studioの共通文の先頭に入れる。共通文は消さない）

日本語
```
縁側で箏を弾くと、母と歩いた夕焼けの道を思い出す。
童謡「赤とんぼ」を、箏・尺八・笙の音色と、短い物語の映像でお届けします。歌声はありません。

A woman plays the koto at sunset and remembers the road she once walked with her mother.
"Aka Tombo" (Red Dragonfly) for koto, shakuhachi and sho, told as a short film without words.

0:00 縁側の箏 / Koto on the Veranda
0:31 母と歩いた日 / Walking with Mother
1:01 過ぎた年月 / The Years Between
1:32 帰り道の空 / The Sky on the Way Home
2:02 今度は、私の番 / Now It Is My Turn

あなたが「赤とんぼ」で思い出すのは、誰と見た夕焼けですか。
Whose hand were you holding at sunset? Tell us in the comments.

原曲：赤とんぼ　作曲 山田耕筰（1927年）
※物語と人物は架空です。演奏はコンピューターで合成した音、絵は生成AIによるものです。
The story and characters are fictional. The music is computer-synthesized and the images were created with generative AI.

#赤とんぼ #童謡 #和楽器
```
英語（翻訳欄）
```
A woman plays the koto at sunset and remembers the road she once walked with her mother.
"Aka Tombo" (Red Dragonfly) is one of Japan's best-loved childhood songs. Here it is played on koto, shakuhachi and sho, and told as a short film without words.

0:00 Koto on the Veranda
0:31 Walking with Mother
1:01 The Years Between
1:32 The Sky on the Way Home
2:02 Now It Is My Turn

Whose hand were you holding at sunset? Tell us in the comments.

Original song: "Aka Tombo", composed by Kosaku Yamada (1927)
The story and characters are fictional. The music is computer-synthesized and the images were created with generative AI.

#AkaTombo #JapaneseMusic #Koto
```

## 固定コメント（公開後）
```
「赤とんぼ」を聴いて思い出すのは、誰と見た夕焼けですか。
Whose hand were you holding at sunset?
```

## v02で確認するところ

- 1:01付近で尺八の余韻が一度強くなる部分を抑えた。61.27〜61.80秒のみ。完成版の61.46〜61.69秒の実効値はv01比で約6.0 dB低下。箏の頭はそのまま。
- 場面20で子どもが指を近づけ、弦を押して離す。弦の振動が徐々に収まるようにした。131.07、132.79、134.87秒の3回で最初を大きくした。冒頭の演奏や歩行は変更なし。
- 「完成/赤とんぼ_映画版_v02_修正箇所のみ.mp4」は58〜65秒と129〜138秒の抜粋、計16秒。「_スマホ試写.mp4」は全編960×540。どちらも確認用。

## Codex編集引き継ぎ

- DOYO04「赤とんぼ」映画版 v02、歌声・語りなし。本人試写待ち。
- Mac基点は /Users/ryo/youtube/bgm/DOYO04_赤とんぼ_映画版/ 。既存の「完成/赤とんぼ_映画版_v01.mp4」を基準に「完成/赤とんぼ_映画版_v02.mp4」を作成。
- 本編と既存サムネイルの控えは ~/Desktop/BGM/ と /Volumes/ESD-02/BGM/ の両方で「1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v02_20261226/」に保存。どちらも作業側とバイト一致。設定と中間素材はMacの基点に保持。
- 1920×1080、24fps、3,875コマ、161.458333秒。H.264、AACステレオ48kHz。全編−16.3 LUFS、真のピーク−1.9 dBTP。
- 基準音声は work/master_v02.wav。元の work/master.wav とサンプル数が一致し、指定区間外のPCMも一致。音.py、音の区切り.json とSSD上の原音は維持。
- 場面表.csv の全24場面、開始秒・終了秒・重なり秒・元絵を維持。開始秒は切り替えの中心。場面20の元絵は 絵/s20_yubi.png。129.51〜137.55秒が前後の重なりを含む描画区間。既存の絵と動画を使用、新規生成・外部サービス消費なし。素材の利用条件は今回再確認していない。
- 字幕なし。題字とクレジットは焼き込みのまま。文字なし版は未作成。設定は 映像.py、../DOYO04_演奏と回想_v02.py、work/rig/素材/、work/s21_mask.png を保持。
- 再出力は新しい作業コピーで /usr/bin/python3 -B 映画版_v02.py を実行。共通処理は ../bgmkit/patch24.py。映像はフレーム[3083,3333)のみ再描画し、ほかはv01からコピー。音声は補正済みPCMからAAC化。
- 本編、スマホ試写、抜粋の全編デコード正常。指と弦、前後の切り替えを目視、音のつなぎを試聴。131秒から6秒の元版との比較で音声ずれ0サンプル。本人の試写・実機での再生は未確認。
