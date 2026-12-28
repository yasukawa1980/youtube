# DOYO04 赤とんぼ　映画版v04用の演奏全景比較 v01

2026-12-28 JST。指先は本人指定で[指先比較v02](DOYO04_赤とんぼ_映画版_指先比較_v02.md)のA（一音）を採用。採用ファイルは `../映画版_v04_指先比較_v02_20261228/指先_DomoAI2.6_A_一音.mp4`。演奏全景のA・Bは別の選択で、両方とも試写用。映画版v04への組み込みは行っていない。

## 生成条件

DomoAI 画像→動画生成、V2.6、Relaxモード、10秒を各1回、16:9、768P、透かしなし、音声オフ。同じ元絵 `../DomoAI試作_v03_20261225/素材/play.png`（826×460）を使用。手を弦から大きく離さず、右手で小さく弾き、左手を弦に沿わせるよう指示。生成前、各受付直後、2件完了後の表示は定期購読分2,200・有料分0。残高差0。

### 左 A　指先中心

受付 `47492a7b-1fda-4f1e-84cc-60849f336570`。原本 `演奏全景_DomoAI2.6_A_指先中心.mp4`。

```text
Both hands stay at the strings for the entire ten seconds. Fixed wide live-action shot, same framing. She is already playing the Japanese koto. Wrists and forearms stay low at the starting height. Only the right fingertips flex in tiny alternating plucks, one string at a time. Left fingertips remain in light contact. Quiet breathing, one blink, eyes lowered. Preserve her face, kimono, bridges and sunset. No hand lifts, arm sweeps, flourishes, pauses, camera movement or cuts.
```

### 右 B　手首の返し

受付 `14a7f903-598a-424a-9d25-4dccab9219f4`。原本 `演奏全景_DomoAI2.6_B_手首の返し.mp4`。

```text
Both hands remain close to the koto strings from first to last frame. Fixed wide live-action shot. She plays softly, right fingertips plucking one string at a time with a tiny sideways wrist roll, always at string level. Left fingertips keep touching the strings with gentle pressure. Elbows low. Subtle sleeve movement, slow breath, eyes on the strings. Keep her face, kimono, bridges and golden fields unchanged. No raised hands, large gestures, bow, flourish, camera move or cut.
```

## 試写メモ

時刻は比較動画の先頭を0秒とする。意図した動きと実際の映像には差がある。

- Aは0.5秒付近と2.25秒付近で両手が弦から離れる。6.0秒付近では手前の手が手首ごと大きく上がる。後半の8.5秒以降は比較的落ち着いている。
- Bは1.0秒、2.25秒、6.25秒、9.5秒付近で両手が同時に浮く。4.8〜5.7秒付近では両手を弦に近く保つ。
- 10秒を通して手が低い状態を維持できた版はない。短く使う場合はAの8.5〜10.0秒を第一候補とする。指先Aへのつなぎや音との同期は次回の編集時に判断する。

## Codex編集引き継ぎ

- DOYO04 赤とんぼ、言語なし、演奏全景比較v01。Mac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_演奏全景比較_v01_20261228/` と指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v04_演奏全景比較_v01_20261228/` に原本2本、比較動画、入力画像 `play.png`、再現用スクリプト、本記録を保存し、作業元とバイト照合。相対パスはこのフォルダを基準に記載。
- [映画版v04](DOYO04_赤とんぼ_映画版_制作結果_v04.md)の編集元は `../映画版_v04_20261228/赤とんぼ_映画版_v04_4カット編集.mp4`（1920×1080、24fps、3,875フレーム、161.458333秒）。本編内AACを維持。SRTなし。題字等の焼き込み、採用済みの4カット、前後の重なりは保つ。
- 同じ本編フォルダの `場面表_v04.csv` の場面2（6.23〜12.35秒、重なり込みの描画範囲 [139,301)）が全景候補。従来の発音候補は本編の6.248、6.826、7.402、7.978、8.556、9.132、9.710、10.286、10.864秒。場面3（12.35〜18.23秒、描画 [293,449)）の寄りは指先Aを使う予定。今回の比較では本編音声との同期、弦と音高の対応、利用条件は未確認。
- 原本はどちらもH.264、1376×768、24fps、243フレーム、10.125秒。比較用 `赤とんぼ_演奏全景_左右比較_v01.mp4` は1920×616、24fps、240フレーム、10.000秒。各原本の [0,240) を等速、同時開始で左右に表示。末尾3コマも各原本に保持。全3本とも音声トラックなし。全編デコード、比較動画の左右各240コマの原本照合と手元の拡大目視を実施。
- 再現時は空の作業フォルダに原本2本と `compare.py`（リポジトリでは `bgm/DOYO04_演奏全景左右比較_v01.py`）を置き、Macで `/usr/bin/python3 -B compare.py` を実行。Pillow、ヒラギノ角ゴシック W5、FFmpeg使用。見出しは比較専用。
