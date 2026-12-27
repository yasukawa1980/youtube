# 赤とんぼ　映画版v02　カット①「現在の母娘の帰り道」Relax試作 v01

2026年12月28日（日本時間）。映画版の場面21だけを試写用に依頼。採用判断は本人の確認後。本編、残りの3カット、公開・予約は保留。

## 生成結果と試写

- 2026年12月28日 00:56ごろ、受付済みの履歴と指示文を照合し、完成した1本をダウンロード。受付前・受付直後・完成後ともに定期購読分2,200、有料分0。アカウント画面での残高差は0クレジット。
- 素材の冒頭から約4秒まで、母が娘の方に顔を傾けてから前を向く。娘が小刻みに歩き、母と歩調が異なる。つないだ手は最後まで離れず、足元の拡大確認でも大きな滑りは見当たらない。後ろ姿で娘の表情や握った指の細部は判別困難。
- 6〜10秒は手前の柿の枝葉が大きく画面に入り、夕日の明るさも変わる。固定カメラの指定に対して画角が動き、画面下端に足元が近づく。本編への採否と前後のつながりは試写後に判断する。

## 素材と演出

- [映画版v02の引き継ぎ](DOYO04_赤とんぼ_映画版_アップロード情報_v02.md) と [場面表](DOYO04_赤とんぼ_映画版/場面表.csv) を基準にする。場面21は切り替え中心 2:16.90〜2:24.79。両端の重なりを含めると 2:16.25〜2:25.24。採用区間は未定。
- 入力は Mac の `~/youtube/bgm/DOYO04_赤とんぼ_映画版/絵/s21_michi.png` 1枚（1664×936）。母は左、娘は右。過去の母娘と衣装を混同しない。
- DomoAI 2.5「画像から動画」、Relaxオン、10秒、16:9、720p、オーディオオフ、ウォーターマークなし。1件のみ。高速化・再生成・高画質化なし。
- 本編に採用する場合はv02の和楽器音声と場面20の離弦、22の赤とんぼの飛び立ちを保つ。歩行の逆再生や反復は避ける。

## 送信した指示文

```text
One continuous locked-off live-action wide shot from behind, in real time. The mother on the left and little daughter on the right walk steadily away down the narrow path toward the Japanese village, gradually receding. Her right hand gently holds the child’s left hand throughout. Natural alternating steps, weight shifting from one foot to the other, heels lifting and planted feet staying grounded. The mother takes small measured steps in her kimono, the girl takes slightly quicker shorter steps. Their joined hands sway gently. Midway the mother inclines her head slightly toward her daughter, then looks ahead. A light breeze stirs the golden rice, kimono sleeves and yellow dress. Keep both figures fully visible, their clothing, hair, warm sunset, shadows, mountains and houses consistent. Fixed camera, no zoom, no cuts, no extra people, no text.
```

## Codex編集引き継ぎ

- DOYO04「赤とんぼ」映画版v02の場面21用、Relax試作v01。言語なし。本人試写待ち。本編未変更。
- Macの `~/Desktop/BGM/` と指定SSDの `/Volumes/ESD-02/BGM/` 以下に同じ相対パスで保存。両方ともダウンロード原本とバイト一致。
- `1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v02_カット01_Relax試作_v01_20261228/DOYO04_赤とんぼ_現在の母娘の帰り道_S21_Relax_v01.mp4`
- H.264、1280×720、24fps、全241フレーム [0,241)、実測10.041667秒。音声・字幕トラックなし。再圧縮・尺調整なし。全編デコード正常、全区間の抜き取り画像で動作を確認。
- 8,909,566バイト。SHA-256 `a5cc5a4a7a74a729f345c57c86525776a898d92266185850464e1518f5aab5b6`。
- 本編は `bgm/DOYO04_赤とんぼ_映画版/完成/赤とんぼ_映画版_v02.mp4`。同作品の `work/master_v02.wav` と本編内の和楽器音声、焼き込みの題字・クレジットを維持。場面表・元絵・設定は上記参照。素材の利用条件の再確認、本編への挿入と音合わせは未実施。
