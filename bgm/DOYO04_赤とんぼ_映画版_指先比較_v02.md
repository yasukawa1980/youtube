# DOYO04 赤とんぼ　映画版v04　指先試作・左右比較 v02

2026年12月28日（日本時間）。プランBの残りの指先2本のみを試作。映画版v04・既存の比較v01・音源は変更していない。未採用、未公開。

## 設定と結果

- 同じ元絵 `DomoAI試作_v03_20261225/素材/pick.png`（826×460）を各1枚。手が写った元絵で、背景だけの素材とは別。入力のSHA-256は `e02b8447ae4f009bda6f507d3ff278d2f0265f0acdc0911e80285642f5ecc099`。
- DomoAI 2.6 画像から動画、各5秒、16:9、768P、オーディオオフ、ウォーターマークなし、Relaxオン。受付番号と保存された指示全文、モデル、秒数、画角、Relaxを完成履歴で照合。高速化・再生成・追加購入なし。
- Standardの定期購読分2,200、有料分0。開始前、A受付後、B受付後、両方の完成後に同じ残高を確認。残高差0クレジット。

### 左 A　一音

受付 `045a365c-9385-4217-a799-fe4c1d92bd6d`。原本 `指先_DomoAI2.6_A_一音.mp4`。1.5秒付近で中央の爪だけを動かす意図。実際は1.25秒前後で右端の指が伸び、1.5秒付近で爪が重なる。手全体の大きな浮きはBより少ない。候補は冒頭から約1.5秒。

```text
Fixed macro shot of a Japanese koto. The wrist, palm and knuckles stay low and still at their starting height for all five seconds. Only the middle of the three visible ivory picks moves. At 1.5s its fingertip bends slightly, pushes one string sideways a few millimeters, slips past it once, then rests beside it. Other two picks hover just above their strings. Tiny string vibration. Keep three picks, black bands, strings and bridges intact. No hand lift, sweep, fist or camera motion.
```

### 右 B　交互

受付 `6b11666b-a102-4aed-b063-981f362fb6d4`。原本 `指先_DomoAI2.6_B_交互.mp4`。1.0秒と1.75秒に右端・中央の順で指を動かす意図。1.25秒付近で手を握るように爪が弦から離れ、2秒付近にも浮きがある。後半は落ち着く。いずれも音の位置に正確に弾き抜いたとは判定していない。

```text
Fixed macro shot of a Japanese koto. The wrist, palm and knuckles stay low and still at their starting height throughout. Two tiny plucks: at 1.0s the rightmost ivory pick slips across one string. At 1.75s the center pick does the same on a nearby string. Only one fingertip flexes at a time, a few millimeters. The third pick stays poised by its string. Relax into stillness. Preserve three picks, black bands, strings and bridges. No hand lift, sweep, fist or camera motion.
```

## Codex編集引き継ぎ

- DOYO04 赤とんぼ、言語なし。指先比較v02。Mac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_指先比較_v02_20261228/`、指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_指先比較_v02_20261228/`。両方に原本、比較、元絵、再現用スクリプトと本記録を保存し、作業元と照合。
- 将来の候補は同じ曲フォルダの `映画版_v04_20261228/赤とんぼ_映画版_v04_4カット編集.mp4` の場面03（同フォルダの `場面表_v04.csv` の開始秒12.35〜終了秒18.23）。本編の13.114、13.864、14.614秒等が音の立ち上がり候補。映画版の音声、字幕、題字、既採用4場面を保持。今回は音声・字幕・本編編集なし。音高と運指、元音源との同期、利用条件は未確認。
- A・BはともにH.264、1376×768、24fps、124フレーム、5.166667秒、無音。比較 `赤とんぼ_指先_左右比較_v02.mp4` は1920×616、24fps、120フレーム、5.000秒、無音。左右とも先頭[0,120)を等速で表示し、末尾4コマは各原本に保持。全3本の全編デコード、左右120フレームの原本照合と目視検査を実施。
- 再現時は空の作業フォルダに原本2本と `compare.py`（リポジトリでは `bgm/DOYO04_指先左右比較_v02.py`）を置きMacで `/usr/bin/python3 -B compare.py` を実行。Pillow、ヒラギノ角ゴシック W5、FFmpeg使用。比較版の上部の文字は試写用。
