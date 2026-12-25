# 赤とんぼ　夕暮れの記憶　DomoAI 試作 v03

2026年12月25日。Whispers of Japan の試写用。YouTube と DomoAI への公開操作は行っていない。[前版 v02](DOYO04_赤とんぼ試作_v02.md) は保持した。

## 15秒版の見どころ

| 時間 | 映像 | 確認したこと |
| --- | --- | --- |
| 0〜5秒 | 演奏全景 | 女性が両手を上げ、視線を落として手を戻す。手が弦から離れている時間が長いため、本編では演奏前の所作に使うと自然。 |
| 5〜10秒 | 箏の指先 | 6.6秒と8.3秒付近で爪が弦に戻る。手全体の上下が大きく、音ごとの独立した指使いにはなっていない。短い挿入向き。 |
| 10〜15秒 | 母娘の帰り道 | 母が子の方を向いてから前を向く。手をつないだまま交互に足を運び、二人が遠ざかる。3場面の中では最も長く使いやすい。 |

## 生成と編集

DomoAI 2.5 の画像から動画、16対9、各5秒、720p、オーディオをオフ。Free Plan 表示で各10クレジット、残高30から0。追加購入なし。透かしを保持した。素材フォルダに入力時の PNG を保存。play.png は奏者を含む合成済み画像。

生成映像は各1280×720、24fps、H.264、121フレーム。母娘の映像は作品詳細の配信MP4から映像ストリームを再圧縮せずに保存した。3本とも先頭120フレームを等速で順に連結。冒頭0.25秒と末尾0.5秒にフェード。v02のMP4から音声の0.220〜15.220秒を使い、冒頭0.04秒と末尾0.45秒にフェードをかけた。手元が下がるタイミングと元音源の6.828秒・8.559秒の音を目安にした。音高や奏法の再現は未検証。

## 保存先と実測

- Mac と ESD-02 の各ルートは `/Users/ryo/Desktop/` と `/Volumes/ESD-02/`。共通の保存先は `BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/DomoAI試作_v03_20261225/`。
- `赤とんぼ_DomoAI_15秒.mp4` と `素材/` のMP4 3本、PNG 3枚の計7件。各12,488,299バイトで作業版と全件バイト一致。
- 確認版は15.000秒、360フレーム、1280×720、24fps、H.264、AAC 48kHz、6,704,532バイト。全編デコード。−16.2 LUFS。0.7秒以上の停止、0.2秒以上の黒画面、0.5秒以上の無音を検出せず。
- SHA-256 `74e5842a943c418fa7b3e9b0e77d7f215dd9685cbf7c10e709aba97a76aa33f6`

## 使用したプロンプト

### 01 演奏全景　play.png

Single locked-off shot with natural live-action motion. The seated koto player keeps her eyes on the instrument. Her right hand plucks individual strings in a gentle measured sequence as the left hand lightly presses strings on the far side of the bridges. Her wrists lead subtle forearm and sleeve movements. A quiet breath, one blink, a slight nod. Backlit autumn rice sways faintly. Preserve her face, clothing and the rigid instrument, continuous warm light, no cuts or text.

### 02 箏の指先　pick.png

Locked macro shot of the koto hand. The three ivory plectra stay attached to the same fingers. The thumb pushes across a string and releases, then the index and middle fingers gently pluck towards the palm in turn. Each fingertip moves independently. A tiny elastic vibration follows each release. The wrist floats just above the strings. Keep the strings straight and parallel, the bridges still, and the anatomy consistent. Real-time movement, no lens change, no cuts, no text.

### 03 母娘の帰り道　path.png

Single steady wide shot from behind. The mother and her little daughter walk away along the narrow path towards the village, holding hands throughout. They take four unhurried steps, heels lifting alternately, each planted foot stays on the ground as their weight shifts. The child takes slightly shorter steps. Their joined hands swing subtly and the dress hems move with each step. Golden rice nods in the breeze. Keep both people in frame, preserve clothing and scenery. No cuts, no text.
