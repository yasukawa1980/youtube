# DOYO04 赤とんぼ　映画版v04　場面03 指先の左右比較 v01

2026年12月28日（日本時間）。プランB最初の2件。映画版v04の場面03（12.35〜18.23秒）で一本ずつ爪が弦を離れる動きを検討するための独立した試作。本編、音源、採用済み4カットは変更しない。公開・予約なし。

## 生成設定

DomoAI 画像から動画。両方とも同じ `pick.png`（826×460）1枚、16:9、5秒、オーディオオフ、ウォーターマークなし、Relaxオン。2.5の入力末尾は作品詳細では512文字までだったため、2.6は保存された512文字と一致させた。画像は映画版の指先に使った元絵の切り出し。手が写っていない背景用の `work/rig/素材/pick.png` と区別する。

```text
Locked close-up, one continuous realistic shot. A Japanese koto player makes three quiet, separate plucks at 1.0, 1.75 and 2.5 seconds, then settles. One finger at a time: a white pick touches one string, deflects it slightly, slips past it and rebounds a few millimeters. The released string quivers briefly. Other fingers stay poised close to the strings. Low relaxed wrist, subtle knuckle motion. Keep all three ivory picks and black bands attached, parallel strings, bridges, sleeve and warm light unchanged.
```

- 2.5 受付番号 `ac7e08a0-b468-445d-8dea-13a4f08c1a08`。履歴の表示はV2.5、5s、16:9、720P、Relax。原本 `指先_DomoAI2.5.mp4` は1280×720、24fps、121フレーム、5.041667秒、音声なし。
- 2.6 受付番号 `23d2b5e1-1952-403c-a0ce-7a22fe0e508f`。履歴の表示はV2.6、5s、16:9、768P、Relax。原本 `指先_DomoAI2.6.mp4` は1376×768、24fps、124フレーム、5.166667秒、音声なし。
- Standardの残高は2.5の前、2.5完成後、2.6生成中、2.6完成後ともに定期購読2,200・有料0。残高差0クレジット。再送、高速化、追加購入なし。

## 映像の比較

- 2.5は1.75秒で手が大きく浮き、弦に小さな突起が見える。3.5秒付近は手が左に流れ、三つの爪がまとまって弦を離れる。
- 2.6は0.33秒付近の一指の動きが見やすい。1.33秒と4秒付近で手全体が浮き、3秒付近で奥に余分な爪のような形が現れる。次の検討候補は2.6の冒頭。どちらも三音の時刻通りの離弦は確認できず、5秒通しの採用は保留。

## Codex編集引き継ぎ

- DOYO04『赤とんぼ』言語なし。指先比較v01、試写用、採用未決定。基準フォルダはMac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_指先比較_v01_20261228/` と指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_指先比較_v01_20261228/`。以下の原本・元絵・比較動画・再現用スクリプトの内容を照合。
- 編集対象候補は同じ曲フォルダの `映画版_v04_20261228/赤とんぼ_映画版_v04_4カット編集.mp4`。同フォルダの `場面表_v04.csv` の場面03（開始秒、終了秒、描画開始f、描画終了f除外）参照。今回は独立試作で本編、題字、字幕、元音声に変更なし。本編の音の立ち上がり候補は13.114、13.864、14.614秒。比較は無音で同期編集なし。音高・運指の正確さと利用条件は未確認。
- 元絵 `pick.png` は `DomoAI試作_v03_20261225/素材/pick.png` と同じ。原本は上記2本。比較動画 `赤とんぼ_指先_左右比較_v01.mp4` は1920×608、24fps、120フレーム、5.000秒。左右とも先頭から[0,120)を等速表示。左2.5、右2.6。余った末尾の1、4フレームは原本に保持。全3本を全編デコード、比較の全120フレームを両原本と照合、指定時刻と手指を目視確認。
- 別の空フォルダへ原本2本と `compare.py` をコピーし、Macで `/usr/bin/python3 -B compare.py`（Pillow、Helvetica Neue、FFmpeg）で再現。原本のSHA-256は2.5が `aa77f435ae2b292d056e8c77a370839fffb24b9123e69813366695e1731ee663`、2.6が `e125ee6ae3c1983fe381fca118ec007cdeacd885ad767e9bfac0ec1a57bdf89a`。
