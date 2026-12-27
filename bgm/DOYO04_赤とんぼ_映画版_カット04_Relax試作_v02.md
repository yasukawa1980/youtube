# 赤とんぼ　映画版v02　カット④「主人公と現在の娘」Relax試作 v02

2026年12月28日（日本時間）。場面19のみを対象とし、[試作v01](DOYO04_赤とんぼ_映画版_カット02-04_Relax試作_v01.md) の娘が箏に顔を近づけすぎる動きを修正する。本編・試作v01・カット①〜③は維持。

## 生成結果

- DomoAI 2.5「画像から動画」で1件。16:9、720p、10秒、オーディオオフ、ウォーターマークなし、Relaxオンを送信直前に確認。生成ボタンに必要クレジットの表示なし。生成前・受付時ともに定期購読分2,200、有料分0。
- 受付番号・指示文全文・生成設定が一致する履歴から完成原本をダウンロード。再送なし。完了後のアカウント画面で定期購読分2,200／2,200、有料分0を確認。残高差は0クレジット。
- 入力画像は現行版と共通の `bgm/DOYO04_赤とんぼ_映画版/絵/s19_tonari.png`（1664×936）。SHA-256 `5a83dc914b95fad7827c45eb6b1833fa50b30a7164106e79cf4db7596f62734d`。

## 送信した指示文

```text
The girl in yellow stays upright, head at its starting height, face well above the koto throughout. Her eyes alone follow the strings with quiet curiosity. At 4s she looks up at her mother. They meet eyes and exchange gentle closed-mouth smiles. At 8s both glance back at the strings. Subtle blinks and breathing. Keep hands resting still, backs straight, no bending or plucking. Preserve faces, kimono, koto bridges, sunset and village. Fixed camera, one realistic shot, no speech or text.
```

## 左右比較の試写結果

- 1〜3.5秒　左の現行版では娘が身を乗り出し、あごが母の手近くまで下がる。右の修正版は背筋を保ち、2秒付近で母を見上げる。2.5秒が比較しやすい。
- 2〜7秒　修正版は指示より約2秒早く視線が合い、娘の笑顔が長く続く。母が手を引くのは現行版の6秒台から修正版の冒頭約1秒に変化。手を止めたままにはなっていない。
- 7.5〜10秒　修正版の母娘は微笑みながら箏に視線を戻す。場面20とのつながりと演奏音への同期は本編未編集のため未確認。

## Codex編集引き継ぎ

- DOYO04「赤とんぼ」映画版v02の場面19（2:02.80〜2:09.91）。素材の試作v02は未採用。本編の映像・音声・題字・クレジットを変更しない。
- [映画版の引き継ぎ](DOYO04_赤とんぼ_映画版_アップロード情報_v02.md)、[場面表](DOYO04_赤とんぼ_映画版/場面表.csv) を参照。Mac制作側とMac・ESD-02の本編控えはSHA-256一致。既存のカット④試作v01も両方で照合済み。
- Macの `~/Desktop/BGM/` とESD-02の `/Volumes/ESD-02/BGM/` 共通で `1_Whispers of Japan/童謡単曲/02_赤とんぼ/` 以下を使う。
- 比較用の現行版は `映画版_v02_カット02-04_Relax試作_v01_20261228/DOYO04_赤とんぼ_04_主人公と現在の娘_S19_Relax_v01.mp4`。1280×720、24fps、241フレーム、無音。左右比較は現行版を左、修正版を右に置く。
- 両方の `映画版_v02_カット04_Relax試作_v02_20261228/` に次の2本を保存。原本はダウンロードと、比較動画は作成元とそれぞれバイト一致。どちらもH.264、24fps、241フレーム [0,241)、10.041667秒、音声・字幕トラックなし。全編デコード正常。全区間の抜き取りと冒頭の手元を拡大確認。映画版v02本編のSHA-256は作業前と一致。
- 修正版原本 `DOYO04_赤とんぼ_04_主人公と現在の娘_S19_Relax_v02.mp4` は1280×720、2,557,069バイト。再圧縮なし。SHA-256 `1d6b288616a593ea8491c46119b91c37ccb2327e11c66a9204529a8a617d6abd`。
- 試写用 `DOYO04_カット04_左右比較_v01-v02.mp4` は2560×800、6,813,427バイト。FFmpegで両版を先頭から等速・等倍で横並びにし、上部80pxに版名を付記。libx264、CRF 15、yuv420p。左右の映像部分と対応する各原本の全241フレームを照合（平均SSIMは左0.995352、右0.995136）。SHA-256 `34c71d13b5da03d98d57fe4d61467ddec5a0b1c9507544577c249e61b5e88395`。
