# 赤とんぼ　映画版 v03　アップロード情報（2026-12-27・本人の試写待ち）

- 試写対象は「赤とんぼ_映画版_v03.mp4」。本人の承認後にClaudeが投稿・予約を担当。Codexは投稿・予約を行っていない。v01・v02と元素材・設定を保持。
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

## 試写のポイント

- 24枚を固定した静止画版。指先、歩行、瞬き、赤とんぼ、降雪、粒子、ズーム、パンの動きを外した。場面間のクロスフェードと、冒頭・末尾・文字のフェードだけを残した。
- 1:01の音を含め、v02で確定した音声をそのまま使用。公開候補は本編のみ。スマホ試写は確認用。

## Codex編集引き継ぎ

- DOYO04「赤とんぼ」映画版 v03、日本語題字、歌声・語りなし。本人の確認待ち。投稿と予約はClaude担当。
- Mac基点は /Users/ryo/youtube/bgm/DOYO04_赤とんぼ_映画版/ 。完成/赤とんぼ_映画版_v02.mp4 が編集元、完成/赤とんぼ_映画版_v03.mp4 が本編。末尾 _スマホ試写 は960×540。
- 本編と従来のサムネイルは ~/Desktop/BGM/ と /Volumes/ESD-02/BGM/ の 1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v03_20261227/ に保存。両方でバイト一致確認済み。元版と制作素材は従来位置に保持。
- 1920×1080、24fps、3,875コマ、映像161.458333秒、音声161.458秒。元版と同一。H.264、AAC 48kHzステレオ。本編・試写版とv02で圧縮音声のSHA-256一致。元PCMは work/master_v02.wav。
- 字幕・SRTなし。題字とクレジットは映像.pyの設定で従来どおり焼き込み。文字なし版は未作成。
- 場面表_v03.csv の開始秒・終了秒は従来の切り替え中心。実際のコマは開始コマ、中心コマ、フェード完了コマ、終了コマ_含まずを参照。前後の場面を重ねるため範囲が重複する。コマは0始まり。絵/ と work/rig/素材/ の既存画像、場面17・23はv02の2712・3612コマを使用。2、3、6、7、9、15は元の分割絵から切り出すため細部はやや柔らかい。新規素材生成・課金なし。確認時点で素材の利用条件は再調査していない。
- 再出力は別の作業コピーで /usr/bin/python3 -B 映画版_v03.py を実行。映像.py、../DOYO04_演奏と回想_v02.py、../DOYO04_赤とんぼ試作.py、../bgmkit/patch24.py と既存の作業素材を保持。
- 将来の動きの検証は別試作で行う。候補は場面2・3の箏、場面20の娘の指先（131.07、132.79、134.87秒）、場面21の母娘。今回のv03は静止画で維持。
- 本編と試写版を全編デコード。全24場面と23か所の切り替え、題字・末尾を目視。本人試写・実機での再生は未確認。
