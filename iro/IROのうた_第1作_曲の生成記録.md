# IROのうた 第1作「一行目に、きみがいた。」曲の生成記録

2026-12-28 / Claude。本人「この案で作る」（曲4候補＝2回の生成）。Coverなし・音源の参照なし。

## 歌唱用の歌詞（読みが割れる語をかなにしたもの。字幕は原文どおり）

```text
[Intro]

[Verse 1]
きのうの夜から 決めていた
最初のページは 晴れの日に
カーテンのすきま ほそい朝
つくえにまっすぐ 線をひく

[Pre-Chorus]
右の手首に あったかいあご
あっというまに えんぴつが

[Chorus]
いちぎょうめで まちがえた
まだひともじも 書いてないのに
はれの たてぼう 坂をくだって
くるりと こっちへ もどってきた
どうしよう このせん
きみは もうねてる

[Instrumental Break]

[Verse 2]
けしゴムのかどを 近づけたら
つくえのしたで ぱたん ぱたん
寝たふりだったの こっちを向いて
かたっぽの耳を ゆらしてよ

[Pre-Chorus]
どこかで見たよ そのかたち
ほら けさきの はねるとこ

[Chorus]
いちぎょうめに きみがいた
まだひともじも 書いてないのに
ここに つぶらな 目をひとつ
すこしはなして 鼻をひとつ
消さないよ このせん
きみの 耳だもの

[Bridge]
まっくろにぬった 鼻のさき
ひとつぶぶんだけ けしゴムで
朝のひかりを かえしてあげる
うん そっくりだ

[Final Chorus]
いちぎょうめに きみがいた
まだひともじも 書いてないのに
なんねんたって ひらいても
きっと この手が おぼえてる
きみのあごの おもたさと
あの朝の あたたかさ

[Outro]
にぎょうめに ちいさく はれ
そのしたに きんいろの けが いっぽん

[End]
```

## 指示文

A（指弾き中心）
```text
cozy morning lo-fi pop, intimate warm female lead vocal around 30, close conversational clear Japanese diction, soft fingerpicked ukulele, light brushed lo-fi drums, round warm bass, gentle accordion answers between vocal lines, playful tender melody, sunny major key, 80 BPM
```

B（少し弾む）
```text
bright acoustic morning pop with a lo-fi touch, warm smiling female lead vocal, clear natural Japanese diction, bouncy ukulele strums and fingerpicking, crisp light drums with a gentle swing, melodic round bass, small accordion melody, singable hopeful chorus, light harmonies in the final chorus, sunny major key, 88 BPM
```

除外：`male vocals, rap, heavy autotune, EDM, distorted guitar, big orchestral strings, children's choir`

## 結果（2026-12-28）

Suno v6・女性ボーカル・長さAuto・Maxモード オフ・奇抜さ／スタイルの影響 各50%・バリエーション標準・パーソナライズ オフ。2回の生成で4曲。ワークスペースは「IROのうた01_一行目にきみがいた」。

| 番号 | 案 | 長さ（画面表示） |
|---|---|---|
| 1・2 | A（指弾き中心・80 BPM指定） | 3:10・3:17 |
| 3・4 | B（少し弾む・88 BPM指定） | 2:48・3:19 |

- 設計の4:00より41〜72秒短い。場面の時刻は採用曲から取り直す
- 曲のリンクは Mac の `~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/曲の候補リンク.md`（Git外）
- **本人は3番を選曲（2026-12-28）。** 音源は未取得・未測定。発音、読み、旋律の類似は未確認

## 採用曲（3番）の測定（2026-12-28）

- WAV・48kHz・16bit・ステレオ・168.24秒。ダウンロード枠を1使用（54→53の見込み）。Mac `~/Desktop/BGM/IRO/Songs/01_一行目にきみがいた/音源/候補3_採用.wav`
- 音量 −16.4 LUFS、最大 −4.4 dBTP、音量の幅 3.6 LU。テンポ約89.5 BPM（指定88）
- 歌い出し 12.3秒、間奏 52.7〜63.2秒、歌の終わり 154.9秒、後奏 約13秒
- Mac内蔵の音声認識：36行すべての位置を確認。**「一行目で間違えた」（33.5秒）と「一行目に君がいた」（84.0秒・121.1秒）は区別して聞き取られた**
- 認識が歌詞と違った所（耳での確認が必要）：39.7秒「たてぼう→縦を」、79.5秒「けさき→今先」、108.7秒「ひとつぶぶん→一つ部分」、119.6秒「そっくりだ→そっくりった」、143.5秒「にぎょうめ→2丁目」
- 雑音の検査：振り切れ0。鋭い音の候補は11.7秒と166.9秒（歌の前と後奏の終わり。楽器の音かは耳で未確認）。120.1秒に約0.1秒の無音（「そっくりだ」の途中の止め）
- 読みの確認用の音：Mac `確認用の音/読みの確認_5か所.m4a`（24.6秒）。旋律の類似は未確認
- 場面の時刻は `iro/IROのうた01/場面表_v01.json`。計画に無かった間奏10.5秒には、机の消しゴムへ手が伸びる場面（S09b・差分）を足した
