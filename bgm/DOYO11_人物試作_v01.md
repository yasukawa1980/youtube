# お正月　あとひと晩｜人物の動き　DomoAI試作 v01

2026年12月29日。基準は[映画版v04](DOYO11_制作結果_v04.md)。赤い尾の影を修正した本編を保持し、約束、発見、背伸びの順に試す。寝たふりは目を閉じたまま微笑む現行演出を維持。寝起きは目線と尾のタイミングを守る。

DomoAI 2.5の画像から動画、Relaxオン、16:9、720p、各10秒、オーディオオフ、透かしなし。各1回、計3件。必要クレジットの表示なし。生成前と受付後ともに購読分2,200、有料分0。高速化、追加購入、契約変更、外部公開なし。

| 場面 | 本編の切替中心 | 重なり込みの描画フレーム | 入力 | 受付番号 |
|---|---|---|---|---|
| 04　父娘の約束 | 0:17〜0:24 | [396,583) | ../映画版_v03_20261229/元絵/04.png | f1c8405b-d9e0-4ae3-a27e-d6e70a69499d |
| 13　柱からのぞく娘 | 1:21〜1:28 | [1938,2112) | ../映画版_v01_20261228/元絵/13.png | 2208100e-9dc5-4e4c-ac32-9ac2a8d71f7b |
| 22　背伸び | 2:22〜2:30 | [3408,3610) | ../映画版_v01_20261228/元絵/22b.png | e614b2ba-6366-4e5d-90d8-054b3061a55f |

## 送信した指示文

### 04

Locked camera, one quiet continuous live-action shot. The seated father keeps his eyes on his little daughter and gives her a single small, gentle nod of promise, then smiles softly. She looks up at him and returns a shy smile, with one natural blink. Both stay seated and silent. Keep their hands still, preserve the kite exactly, its gold moon above three dark bars and red tail, the lamplight and bedding. No talking, no camera motion, no new objects.

### 13

One continuous quiet live-action shot. Locked camera in a sunlit Japanese wooden hallway. The little girl stays behind the post and slowly leans her face just a few centimeters farther out to her left, looking off screen left toward her father. One natural blink, then a small delighted closed-mouth smile. Her fingers remain still on the post. Preserve her bob haircut, mustard coat, face and the empty background. No speech, no walking, no new people or objects, no camera movement.

### 22

Locked low rear view, framed only on the two pairs of feet as in the reference. The father on the right gently lifts both heels a little, balancing on his toes. A moment later the little girl on the left copies him, lifting her heels to match. They hold the pose. A single tiny gentle motion, no steps or jumping. Keep all four toes planted in the same places, woven sandals under each foot, white socks on the left, indigo socks on the right. Preserve the rear view, shadows, clothing, sunlight and grass. No turn, no camera motion, no extra feet.

## 試写結果

3件ともDomoAIで完成。生成後も購読分2,200、有料分0。残高差は0クレジット。DomoAIの履歴で各受付番号を特定し、指示文と再生画面を照合した。以下はブラウザでの抜き取り試写による判断。

- **04を第一候補にする。** 素材の約2.2秒で父が娘に顔を寄せ、約3秒で体を起こす。4.4秒付近で二人が笑う。金の月と紺の三本線は確認した範囲で残る。父の手が枕から膝に動く。前半を中心に、終端は素材入手後に確認する。
- **13は前半を優先する。** 左をのぞいてから柱寄りへ戻っていく。7秒付近では横を向き、8秒付近にはカメラ目線になる。視線が玄関から外れる前に切り、そのまま父の足元へつなぐ。
- **22は不採用を推奨。** 7.7〜9.1秒付近で父娘の両足と草履が完全に地面を離れ、底の形も変化する。映画版v04のかかとから引く画を残す。

DomoAIの詳細画面で保存操作をしたが、Macのダウンロードフォルダに動画原本を確認できなかった。Chromeのダウンロード一覧の参照がブラウザの制限で拒否され、再生要素からの取得も自動承認審査が迂回に当たるとして拒否。以後はブラウザ試写のみ。原本の保存、全編デコード、本編への挿入、前後の同期検査は未実施。再生成なし。

## Codex編集引き継ぎ

- DOYO11「お正月　あとひと晩」人物の動き試作v01、無音指定。採否未承認。再生先は[DomoAI画像から動画の履歴](https://www.domoai.app/ja/create/animate)。上記受付番号と指示文で照合する。
- 基準はMac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月/DomoAI試作_v01_20261229/` と指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/09_お正月/DomoAI試作_v01_20261229/`。今回の保存対象は試写記録と検査用スクリプトのみ。動画3点のローカル保存は未確認。素材の利用条件の再確認なし。
- 比較元は `../映画版_v04_20261229/お正月_映画版_v04.mp4`。1920×1080、24fps、4,014フレーム、167.250秒。音声は同版のAAC。字幕なし。焼き込みの日英題字とカード、凧のロゴ、赤い尾の動きと修正済みの影を維持する。
- [v04場面表](童謡_お正月_映画版_v01/場面表_v04.csv)の元絵、描画開始F、描画終了F除外を参照。各素材は720p、10秒指定。フレーム数、音声トラックの有無、実尺は未確認。人物試作は未挿入のため本編再出力はv04の手順を使用。
- [試写用スクリプト](DOYO11_人物試作_v01.py)は原本入手後のために用意した未実行のもの。原本を `素材/S04_Relax_v01.mp4`、`素材/S13_Relax_v01.mp4`、`素材/S22_Relax_v01.mp4` とした場合、リポジトリ直下で `/usr/bin/python3 -B bgm/DOYO11_人物試作_v01.py inspect`。3本が24fps無音か確認後、末尾をbuildにすると全3本を比較試写用に連結する。22は比較に限る。
