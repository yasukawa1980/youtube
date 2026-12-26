# 赤とんぼ　映画版　アップロード情報（2026-12-26・Claude・本人の試写待ち／未予約）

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

## 検品（2026-12-26）

- 1920×1080・24fps・3,875フレーム・161.458秒・約288MB。−16.3 LUFS・最大−1.9 dBFS。全編デコードでエラーなし、途中の黒画面・静止なし（最後のフェードアウトのみ）。
- 全24場面を静止画で目視。未確認：音を耳で聴いた印象、指と音の合い方の見え方（本人の試写で確認）。
- 場面20の弦、21の歩き、22・23の赤とんぼは、絵を分けて計算で動かした。DomoAIの映像は使っていない。追加の課金なし。

## Codex編集引き継ぎ

- 作品ID・版：DOYO04 赤とんぼ 映画版 v01（日本語・文字は題字とクレジットだけ）
- 完成MP4：`~/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v01_20261226/赤とんぼ_映画版_v01.mp4`（作業側の同じファイル：`bgm/DOYO04_赤とんぼ_映画版/完成/`）
- 音声：`bgm/DOYO04_赤とんぼ_映画版/work/master.wav`（48kHz・24bit）。作り方は `音.py`、区切りは `音の区切り.json`。声なし
- 場面表：`bgm/DOYO04_赤とんぼ_映画版/場面表.csv`（開始・終了・重なり・元絵）。切り替えの中心が開始秒
- 元絵：`絵/`16枚（1664×936）。動く場面は `work/rig/素材/`（試作v02の素材の写し）と `../DOYO04_演奏と回想_v02.py`
- 再出力：`映像.py`（`part 番号 分割数`）、サムネイル：`サムネ.py`
- 字幕：なし。題字（19.2〜24.9秒）とクレジット（155.2〜160.4秒）は焼き込み。文字なし版は未作成
- 音に合わせたい時刻：場面2・3の爪（`映像.py` の hits）、場面20の弦 131.07／132.79／134.87秒、場面22の飛び立ち 146.35秒
- 差し替え候補：場面6・15・9（元が826×460で、新しい絵より細部がやや甘い）
- SSDの控え：未作成
