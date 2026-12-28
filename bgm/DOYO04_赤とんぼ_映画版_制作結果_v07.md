# DOYO04 赤とんぼ 映画版v07　箏の手元

2026年12月28日。13秒で指が余分に見えるとの指摘を受け、[映画版v06](DOYO04_赤とんぼ_映画版_制作結果_v06.md) の場面03のみ修正。元の全版、素材、設定を保持した。DomoAIの新規生成とクレジット消費は0。公開・予約なし。

## 調整と検品

- v06の手の下に見える突起や、指の間からのぞく別の指先を消した。革輪を着けた3つの指先と白い箏爪、弦の接点に画角を絞った。残りの指は奥に隠れる構図。動きを加えず、画角だけを1.58から1.705倍に変えた。
- 本編とスマホ試写の全編を音声込みでデコード。13秒のフレームと両端のフェードを目視し、10〜20秒を音付きで確認。全3,875フレームの時刻を確認し、両版のAAC全7,570パケットの内容・PTS・DTS・長さがv06と一致。24bit PCMのSHA-256も同じ（`8c25a53890ceadd5b360370a9be45ea5313c21f1c370c18c5c61570d1df570a2`）。
- 本編の [250,500) のみ再出力。外側の3,625フレームはv06とデコード後に完全一致。再出力内の手元以外の94フレームはSSIM最小0.991437。v07本編のSHA-256は `64fa20ce31134730c429b9297466b4d0a812da82d939c852c31a891eac7eb032`。

## 内蔵画像生成で使用した修正指示

元画像は `../映画版_v06_20261228/素材/s03_pick.png`。下記の修正後、映像出力時に画角を調整した。

```text
A precise anatomical correction for this cinematic still from a Japanese koto performance. Preserve the composition, light, kimono maple sleeve, position of the three dark leather finger bands and three ivory rectangular plectra resting flat UNDER the flesh of the fingertips, separate pink natural nails on top, and the parallel strings of the koto. Remove the two distracting stray flesh-colored protrusions in shadow entirely: one pokes down into the open gap between the nearest two plucking digits at x=785 y=424 and the other extends downwards under the palm near x=560 y=490. Fill these two areas with clean dark blurred obi background. The underside of the palm should just be a smooth, unbroken contour flowing into the thumb, no protrusion. Create an elegant low, side-on macro photo showing ONLY THREE visible fingertips total, the thumb, index and middle of one adult woman's anatomically correct right hand. The nearest digit to the camera is a broad, slightly shorter natural thumb, the other two clearly articulated fingers are behind it. The remaining ring finger and pinky are COMPLETELY OCCLUDED by the hand on the far side in this view. Do not show any unbanded fingertips, dangling digits, extra knuckles on top, or any skin in the negative spaces between the three visible digits. Precisely three separate visible fingers, each with one dark leather strap and one white pick extending from the pad. Natural hand structure. Preserve the same 16:9 landscape crop. No text.
```

## Codex編集引き継ぎ

- DOYO04 赤とんぼ 映画版v07、歌詞・歌唱・語りなし。本人試写待ち。Mac `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v07_20261228/`、指定SSD `/Volumes/ESD-02/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v07_20261228/`。各10点を照合。旧版の再現資料もそのまま使用。
- 編集元は `../映画版_v06_20261228/赤とんぼ_映画版_v06.mp4` と同フォルダの試写版。本編 `赤とんぼ_映画版_v07.mp4` は1920×1080、スマホ試写は960×540、ともにH.264、24fps、3,875フレーム、161.458333秒。v06内蔵AAC 48kHzステレオを無加工でコピー。SRTなし。焼き込み題字、クレジット、登録案内、母娘の3場面、雪と飛翔は維持。
- [場面表](DOYO04_赤とんぼ_映画版/場面表_v07.csv) の場面3、12.35〜18.23秒。前後の重なり込み [293,449) を `素材/s03_pick_v07.png` に差し替え。0始まり、終端を含まない。赤とんぼの2枚はv06と同じ。母娘の動画は曲フォルダ基準。出典はv06記録参照。装着法の専門家監修・利用条件の再確認・スマホ実機試写は未実施。
- 確認用の静止画は完成本編13秒から抽出。手元確認MP4は本編10〜20秒、映像240コマ。AAC区切りにより抜粋音声の末尾のみ映像より0.010秒長い。
- 再出力は制作環境の別コピーで `/usr/bin/python3 -B bgm/DOYO04_映画版_v07.py`。依存先はv06のスクリプト・再現資料、v04場面表、Mac上のv06本編と試写。今回の素材フォルダは制作側 `bgm/DOYO04_赤とんぼ_映画版/_work/映画版_v07/素材/` に置く。既存出力の上書きなし。
