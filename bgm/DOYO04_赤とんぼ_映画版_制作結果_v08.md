# DOYO04「赤とんぼ」映画版v08　映像の細部修正

2026年12月28日。[v07](DOYO04_赤とんぼ_映画版_制作結果_v07.md) の映像に限定した編集。音声の加工、歌唱版の制作、投稿・予約は行っていない。旧版・旧素材・設定は保持。内蔵画像生成でトンボの合成用素材を1点作成。DomoAIの新規生成0件、消費0クレジット。

## 採用区間

|場面|切替中心間の秒数|v08の変更|
|---|---|---|
|01、16|0〜6.23、99.98〜107.36|稲穂と竿の上の6脚はv07のまま。奥の翅を残りの翅の後ろに重ね、4枚の輪郭を区別できるようにした。|
|02|6.23〜12.35|柱12個に1個追加。右手の革輪と箏爪の見え方を直し、場面03はv07の手元を継続。|
|09|50.07〜55.25|少女の視線の先を6脚・4枚の翅に置換。|
|11|61.60〜68.75|箏を教える回想。柱11個に2個追加。|
|19|122.80〜129.91|柱9個に4個追加。元の動画の柱の位置を200フレーム追跡し、母娘の表情と動作を維持。|
|22、23|144.79〜154.00|竹竿周辺の空を補完。3対の脚を離陸後に畳み、4枚の翅を前後で位相をずらして投影。146.35秒の指定に対し最初の離陸フレームは3513（146.375秒）。|

柱の修正は全景3カットに限る。画面外の柱や弦と柱の一対一の対応、実物どおりの調弦や奏法、昆虫の運動について専門家の監修は受けていない。小さくなる飛翔中は脚や翅が重なり、常時本数を視認できるわけではない。

## 内蔵画像生成の記録

補助素材 `素材/wing_source.png`。元のまま使うと脚が5本に見えるため、胴と翅の質感を使い、脚は別に映像合成した。

```text
Create a single photorealistic visual effects cutout for compositing into a Japanese film, transparent background, one complete autumn Japanese red darter dragonfly (Sympetrum frequens) hovering alone in the air facing LEFT. Landscape 3:2. Dark ruby compound eyes on left, horizontal slender vivid vermilion red segmented abdomen tapering to the right. Exactly FOUR individual clearly separated outstretched translucent glass wings with a very fine golden vein network and small dark red pterostigmas. Slightly elevated camera, three quarter side view with the far wings reaching diagonally up and the near wings foreshortened toward camera, splayed and separated so that all FOUR rounded wing tips are individually visible, not merged. Exactly SIX distinct short thin bent jointed dark brown legs held under the thorax in three pairs, a little apart, clearly legible against transparency. Warm late afternoon golden sunlight from behind and left, subtle amber rim, rich dark brown thorax with russet highlights, pin sharp macro wildlife cinematography. No plants, no perch, no ground, no shadow, no text, no blur, no border. Entire insect visible with margin, transparent clean alpha.
```

## 検査

- 本編とスマホ試写を音声込みで全編デコード。本編は全尺を順に音声でも確認し、映像を1秒間隔で点検。修正箇所は拡大し、離陸付近は2フレームおきにも確認した。前脚と竿の接点、飛び立ち後の空と竹の外縁、箏の柱13個を確認。聴取時の明らかな音切れなし。全フレーム個別の目視ではない。
- 全3,875フレームの表示時刻を照合。本編で映像をコピーした [500,1000)、[1750,2250)、[3750,3875) の合計1,125フレームはv07とデコード後も一致。ほかは合成前後のキーフレーム単位で再出力。
- v07と両出力の全7,570音声パケットのデータ・PTS・DTS・長さが一致。24bit PCMのSHA-256は `8c25a53890ceadd5b360370a9be45ea5313c21f1c370c18c5c61570d1df570a2`。
- 本編SHA-256は `be21ca40a20d1e2a8be01f22b0c43fac0f608c7977829dc6c39ebceb394641ec`、試写は `2a66f3840798f1dc7bd55b98b1f44a5d35c891c4ab386e059d87d99c6d12c541`。
- `赤とんぼ_映画版_v08_修正箇所.jpg` は本編からの抜粋。上段は3秒、52秒、103.5秒。中段は146.25秒、146.75秒、147.5秒。下3段は9秒、65秒、125秒。

## Codex編集引き継ぎ

- 作品IDはDOYO04「赤とんぼ」映画版v08。日本語題字、和楽器演奏。歌詞・歌唱・語りなし。本人試写待ち。
- 基準フォルダはMac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v08_20261228/` と指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v08_20261228/`。編集元は各親フォルダ内の `映画版_v07_20261228/赤とんぼ_映画版_v07.mp4`。旧版の両保存先、v06再現資料、採用動画3点を照合した。
- 本編 `赤とんぼ_映画版_v08.mp4` は1920×1080、`赤とんぼ_映画版_v08_スマホ試写.mp4` は960×540。H.264、24fps、3,875フレーム、161.458333秒。音声はv07内蔵AAC 48kHzステレオをそのままコピー。別音声なし。SRTなし。題字19.2〜24.9秒、作曲者・チャンネル名155.2〜160.4秒と登録案内156.2〜160.4秒は焼き込み。
- [場面表](DOYO04_赤とんぼ_映画版/場面表_v08.csv) は24場面。開始・終了秒は切替の中心、重なりを含む範囲は描画開始fから描画終了f除外まで（0起算）。元絵、映像素材、素材開始fと終了f除外、演出、画角、v08映像合成、補助素材を参照。場面06・19・21の等速動画は曲フォルダ基準。出典と来歴はv04〜v07制作結果を参照。利用条件の再確認と実機スマホでの確認は未実施。
- [再出力用スクリプト](DOYO04_映画版_v08.py) は別制作コピーで `/usr/bin/python3 -B bgm/DOYO04_映画版_v08.py`。制作側の `bgm/DOYO04_赤とんぼ_映画版/_work/映画版_v08/納品/素材/` に補助素材を置く。v06のスクリプトと再現資料、Macのv04場面表・v07フォルダ・採用動画3点に依存。既存の書き出しを上書きしない。FFmpeg、OpenCV、NumPy、Pillow、従来のMac用フォントと描画環境を利用。
- 母娘の3場面、雪、カメラの寄り引き、場面03の切替12.35秒、指先と弦の構図を保持。歌唱版の作業は保留。
