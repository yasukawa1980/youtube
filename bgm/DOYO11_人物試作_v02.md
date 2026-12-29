# お正月　あとひと晩｜DomoAI人物試作 v02

2026年12月29日。映画版v04の赤い尾の修正を維持する。本人指定で[前回の試作](DOYO11_人物試作_v01.md)から04と13を採用、22の背伸びは元版を維持。15と20を各1本追加した。DomoAIで生成完了。ブラウザ上で抜き取り試写。

## 素材と本編の位置

| 場面 | 切り替え中心 | 本編描画F | DomoAI履歴の受付番号 |
|---|---|---|---|
| 04　父娘の約束 | 0:17〜0:24 | [396,583) | f1c8405b-d9e0-4ae3-a27e-d6e70a69499d |
| 13　柱からのぞく娘 | 1:21〜1:28 | [1938,2112) | 2208100e-9dc5-4e4c-ac32-9ac2a8d71f7b |
| 15　凧を見せる父 | 1:35〜1:42 | [2280,2448) | 404d43d4-00db-4ade-a00e-cb25c4d7dee1 |
| 20　空を見上げる娘 | 2:08〜2:14 | [3072,3216) | 46bc94cc-1149-454c-9c0b-1fc004bae991 |

フレームは0始まり、終了を除く。重なりを含む計673フレーム。04は入口24F、出口14F。13は入口12F。15と20は直切り。本編内の曲と切り替えは固定。

- 04は父が少し身を寄せ、親子が笑うところを残す。13は娘がカメラへ向く前に父の足元へ切り替える。
- 15は約2.5秒で父が凧を下げて娘に微笑む。画面左下に娘の頭が入る。6.7秒ごろには父が上体を起こし笑顔が消えるため、前半を優先。金色の丸、紺の三本線、手の位置、娘の出入りを再確認する。
- 20は娘が少し顎を上げ、約5秒で口元が閉じて笑顔になる。川面と髪の動きも確認する。

## 追加生成の条件

[DomoAIの画像から動画](https://www.domoai.app/ja/create/animate)で2.5、Relaxオン、16:9、720p、各10秒、オーディオオフ、ウォーターマークなし。2本ともプレーヤー表示は10.041667秒。生成前と完了後は購読分2,200、有料分0。残高差0クレジット。追加購入・高速化・公開・予約なし。

### 15

映画版_v03_20261229/元絵/15.png

Locked camera. A single quiet live-action shot. The smiling father in the doorway looks slightly down toward his daughter, gives her one small affectionate nod and a soft blink, then holds his warm smile. Both hands stay in their original grip on the motionless rectangular kite. Keep the gold circle, three navy lines, bamboo frame and red tail exactly intact. Only subtle breathing. No speaking, no new people, no camera motion.

### 20

映画版_v01_20261228/元絵/20.png

One quiet continuous live-action close-up. The little girl keeps looking up and to screen right, gently tracking the unseen kite just a little higher with her gaze and chin. One relaxed blink, her smile softens with wonder. A faint winter breeze lifts a few loose strands of hair. Keep her eyes soft and naturally sized, same face and same coat. No speech, no turn to camera, no new objects or people. Locked camera, steady background.

## Codex編集引き継ぎ

- DOYO11「お正月　あとひと晩」人物試作v02。器楽、題字は日英。04と13採用指定、15と20追加生成。v05の組み込み準備時点の記録。
- Mac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月/` とSSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/09_お正月/`。映画版v04、場面表の参照素材、v01のWAVを両方で照合した。準備記録とスクリプトの保存先は `DomoAI試作_v02_20261229/`。
- 基準は `映画版_v04_20261229/お正月_映画版_v04.mp4`。1920×1080、24fps、4,014フレーム、167.250秒。AAC 48kHzステレオをコピー。字幕とSRTなし。題字・カード・ロゴ・赤い尾・寝起き・離陸時刻は[映画版v04](DOYO11_制作結果_v04.md)を維持。
- [v04場面表](童謡_お正月_映画版_v01/場面表_v04.csv)の元絵と上表を使用。素材はDomoAI履歴。04と13の入力・指示文は試作v01参照。利用条件の再確認なし。
- この記録の時点ではサイトの保存操作後もMacのダウンロード先に原本未確認。自動承認審査で再生要素からの直接保存はURL制限を迂回する可能性があるとして拒否。動画のローカル検品・本編への反映は未実施。素材の仮範囲は冒頭から等速。編集時に表情を見て確定する。
- [v05編集スクリプト](DOYO11_映画版_v05.py)はv01〜04の制作環境で使用。リポジトリ直下で `/usr/bin/python3 -B bgm/DOYO11_映画版_v05.py match` はMacのダウンロード済みDomoAI動画を元絵と照合。保存先は `bgm/童謡_お正月_映画版_v01/_work/仕上げ_v05/仕上がり/人物素材/S04_Relax_v01.mp4` 等。末尾を inspect に替えて原本を確認後、採用範囲を設定し build、verify の順で実行。準備段階ではv04をテスト入力に差し替え、4場面の前後20フレームの読み出しのみ確認した。
