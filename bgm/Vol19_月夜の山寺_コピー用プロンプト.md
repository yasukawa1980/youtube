# Vol.19 Moonlit Cliff Temple — コピー用プロンプト集

月夜の山寺／テーマ「宿る」。**22曲・60分。新しく作るのは ③ピアノ・⑦笙 の2種・16テイク。**
設定は `volumes/vol19.yaml`、画像の全文は `Vol19_月夜の山寺_画像プロンプト/`（22枚・合成済み）。

## 在庫（Vol.18の未採用・2026-12-03実数）

| 種 | 残り | この巻 | 作る |
|---|---|---|---|
| ①箏 | 9 | 2〜3 | 在庫 |
| ②尺八 | 34（息0.034以上は v11_尺八の独奏３・v13_尺八の独奏７ の2本） | 1 | 作らない（本人「あまりいらない」） |
| ③ピアノ | **5**（Vol.18のピアノA 4本・B-3） | 2〜3 | ○ 8（A D minor／B G major） |
| ④金属打 | 7 | 2〜3 | 在庫 |
| ⑥胡弓 | 7 | 2〜3 | 在庫 |
| ⑦笙 | **2**（v11_笙のみ５・v12_笙のみ９） | 2 | ○ 8（A F#／B B） |
| ⑧龍笛 | 8 | 1〜2 | 在庫 |
| ⑨琵琶 | 14 | 3〜4 | 在庫 |
| ⑩フル編成 | 11 | 2〜3 | 在庫 |

線引きは「未使用が6本を切った種だけ作る」（Vol.15から）。

## 守ること（Vol.18と同じ）

1. 長さを縮める語（short・stop・brief・staccato 等）を書かない
2. 人声の合図（mouth・breath・voice・sing）を書かない
3. `chime`・`wind`・`bell` を書かない（この巻は鐘の音の期待を呼ばない）
4. 末尾の定型句と否定語8つは削らない
5. 保存名は `v19_ピアノA-1.wav` の形（` (1)` を付けない）
6. 長さはカスタム 3:30（スライダーに focus→ArrowRight）
7. 取得は Studio → Export。全本 volumedetect（無音検出）と vocalcheck。**笙は人声が混ざりやすい**（Vol.9・Vol.16）ので全テイクを機械検査し、選ばれたら本人試聴

## ピアノA（D minor・高音の単音）

Vol.18で採用された3本はすべて「高音の単音」型（ピアノB）だった。その型をキーを変えて取り直す。

```
Japanese ambient in D minor, 44 BPM, for solo felt piano alone — no strings, no flute, no koto, no synth pad, no drone. Single notes high in the upper register, struck very softly, thin and clear, each one left alone to ring out and fade away completely, with a long, patient space around every phrase. Cold, clear and still, like moonlight on bare rock.
Recorded close, in a quiet wooden room, very little reverberation.
A long, continuous, slowly unfolding piece with no clear sections and no ending.
It continues in this same way for many minutes.
For relaxation, reading, meditation and study.
Pure instrumental. No lyrics. No vocals. No vocalise. No choir. No humming. No wordless singing. No aahs. Instruments only.
```

## ピアノB（G major・中低音の開いた五度）

```
Japanese ambient in G major, 46 BPM, for solo felt piano alone — no strings, no flute, no koto, no synth pad, no drone. Open fifths and single low notes in the lower and middle register, struck gently, the felt softening every attack, each one allowed to ring out and fade completely before the next. Spacious, steady and grounded, like old timber standing on rock.
Recorded close, in a quiet wooden room, very little reverberation.
A long, continuous, slowly unfolding piece with no clear sections and no ending.
It continues in this same way for many minutes.
For relaxation, reading, meditation and study.
Pure instrumental. No lyrics. No vocals. No vocalise. No choir. No humming. No wordless singing. No aahs. Instruments only.
```

## 笙A（F#・高く明るい合竹）

在庫の笙は Cm/Dm に偏っている。Vol.16の新規（E/A）は歪み・人声の疑いで全部外したので、キーをさらにずらす。

```
Solo Japanese sho, seventeen slender bamboo pipes sounding together in shimmering aitake tone clusters, high, bright and glassy. Each cluster swells slowly out of nothing, holds, and changes into the next by moving one pipe at a time, a long, patient crossfade between chords. Centered on F sharp. Luminous and still.
Completely dry, close recording, no reverb.
No drums, no strings, no flute, no piano, no other instruments.
A long, continuous, slowly unfolding piece with no clear sections and no ending.
It continues in this same way for many minutes.
For relaxation, reading, meditation and study.
Pure instrumental. No lyrics. No vocals. No vocalise. No choir. No humming. No wordless singing. No aahs. Instruments only.
```

## 笙B（B・細い二〜三本の線）

```
Solo Japanese sho, only two or three pipes sounding at a time, a thin, pale thread of reed tone centered on B. Each sound rises very slowly from nothing, holds, and fades away completely, and then returns after a long, patient space. Very soft, cool and transparent.
Completely dry, close recording, no reverb.
No drone underneath, no drums, no strings, no other instruments.
A long, continuous, slowly unfolding piece with no clear sections and no ending.
It continues in this same way for many minutes.
For relaxation, reading, meditation and study.
Pure instrumental. No lyrics. No vocals. No vocalise. No choir. No humming. No wordless singing. No aahs. Instruments only.
```

各4テイク（Sunoは1回で2本出るので、各2回）。

## 結果（2026-12-03）

- 笙Aの2回目（A-3・A-4）は文面を次に変えたが、ギターに判定されて不合格。**笙Aは4本とも不採用**（Sunoのタグが Alternative Rock になった）。合竹の笙は次から作らない。笙を作るなら笙Bの「細い二〜三本の線」型だけにする。

```
Japanese gagaku ambient for solo sho, the traditional Japanese mouth organ of slender bamboo pipes, playing soft sustained aitake chords, high and luminous. Each chord swells slowly out of nothing, holds, and changes into the next by moving one pipe at a time, a long, patient crossfade between chords. Centered on F sharp. Calm, sacred and still.
Completely dry, close recording, no reverb.
No drums, no guitar, no strings, no flute, no piano, no other instruments.
（以下、定型句は同じ）
```

- 笙B-2も人声の値（Humming 0.070）で不採用。使えるのはピアノ8本と笙B-1・B-3・B-4。
