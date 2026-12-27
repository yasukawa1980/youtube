# 赤とんぼ　映画版v02　カット②〜④　Relax試作 v01

2026年12月28日（日本時間）。[場面表](DOYO04_赤とんぼ_映画版/場面表.csv) と [映画版v02の引き継ぎ](DOYO04_赤とんぼ_映画版_アップロード情報_v02.md) を照合。映画版v02は制作側、Macの控え、ESD-02の控えでSHA-256が一致。本編には手を加えない。

## 状況

元絵を目視確認済み。3件とも各1回受付済み。各送信前にRelaxオン、透かしなし、生成ボタンに必要クレジットの表示がないことを確認。[①の完了時](DOYO04_赤とんぼ_映画版_カット01_Relax試作_v01.md)、今回の開始時、3件受付直後、全件完了後の残高はいずれも定期購読分2,200、有料分0。3本とも完成。残高差は0クレジット。

## 生成条件と確認項目

DomoAI 2.5の画像から動画、Relaxオンで消費0のときだけ、各1件10秒、720p、16:9、音声なし、透かしなし。高速化、再生成、高画質化は行わない。次の区間は場面表の切り替え中心で、採用区間は未定。

| カット | 場面・本編時刻 | 元絵 | 確認する動き |
|---|---|---|---|
| ② 幼い頃の帰り道 | S06　0:31.05〜0:38.06 | `~/Desktop/BGM/1_Whispers of Japan/童謡単曲/02_赤とんぼ/DomoAI試作_v03_20261225/素材/path.png` | 紺色の服の母が娘を気遣う。小さな歩幅、つないだ手、足の着地、手前の枝を確認。 |
| ③ 母が少女に箏を教える | S11　1:01.60〜1:09.30 | `DOYO04_赤とんぼ_映画版/絵/s11_oshieru.png` | 母が少女の手首にそっと手を添える。少女のうなずき、弦と箏柱の形、指の重なりを確認。 |
| ④ 主人公と現在の娘 | S19　2:02.80〜2:09.91 | `DOYO04_赤とんぼ_映画版/絵/s19_tonari.png` | 黄色い服の娘が箏をのぞき込む。母の微笑みと目線、次の場面で初めて弦に触れるまでの間を確認。 |

## ② 指示文

```text
One continuous live-action rear wide shot in real time. The mother on the left in a dark navy blouse and long skirt walks slowly away along the path with the little girl on the right in a rust-red dress. Her right hand holds the child's left hand throughout. Natural alternating steps, heels lift and feet plant firmly, the child's shorter steps a little quicker. Their joined hands swing gently. Halfway down the path the mother looks down toward the girl for a moment, then faces the village again. A faint breeze ripples the rice and hems. Both figures gradually recede, feet in frame. Still tripod, steady sunset light, stable foreground branches, houses and mountains. Preserve identities and clothes. No cuts, no zoom, no text.
```

## ③ 指示文

```text
One continuous photorealistic shot, fixed camera, real time. A quiet Japanese koto lesson. The mother on the left watches her daughter's right hand and gently settles her fingertips on the girl's sleeve just above the wrist, guiding her with a very small movement. The girl in burgundy concentrates on the strings, gives one small nod, and relaxes her shoulders. At the end both look down at the same hand. Natural blinks, quiet breathing, subtle warm smile, closed lips. Keep the girl's fingers poised at the strings without plucking. Preserve the exact koto, straight strings, fixed white bridges, hands, faces and clothing. Stable golden light and rural background. No extra hands, no talking, no cuts, no zoom or text.
```

## ④ 指示文

```text
One continuous photorealistic shot, fixed camera, real time. The little girl in yellow leans forward slightly, curious about the koto strings beneath her mother's hand. The mother in the cream maple-patterned kimono turns her eyes toward the girl's face, tilts her head and gives a soft closed-mouth smile. The girl briefly looks up at her, then both look back at the strings together, still and expectant. Keep the mother's hand resting calmly in place and the child's hands low. No plucking yet. Natural blinks, breathing, tiny shifts of fabric. Preserve both faces, hair, clothing, the wooden koto, straight strings and fixed white bridges. Stable sunset light and village. No dialogue, no cuts, no zoom, no text.
```

## 試写メモ

時刻は各素材の先頭から。いずれも本編には未使用。

- ② 1〜6秒で母が娘の方を向き、7秒付近で前を向く。歩幅に違いがあり、手はつながったまま。遠ざかるにつれ画角が少し引く。母の足の一部は長いスカートに隠れる。
- ③ 冒頭〜3.5秒は母が袖口にそっと手を添える。4秒前後で上腕に手を移し、少女も弦から手を離す。7.5〜8秒付近で再び手首に触れる。場面12の手元へつなぐ場合は手の位置に注意。箏柱に目立つ崩れは見当たらない。
- ④ 1〜3.5秒で娘が弦のすぐ近くまで身を乗り出し、4〜6秒で母を見上げて目が合う。6秒台で母の手が少し速く引かれ、8秒以降に娘が箏へ視線を戻す。

## Codex編集引き継ぎ

- DOYO04「赤とんぼ」映画版v02の場面6、11、19用。Relax試作v01、言語なし、本人試写待ち。採用範囲は未定。
- Macの `~/Desktop/BGM/` と指定SSDの `/Volumes/ESD-02/BGM/` の両方で `1_Whispers of Japan/童謡単曲/02_赤とんぼ/映画版_v02_カット02-04_Relax試作_v01_20261228/` に保存。3本ともダウンロード原本とバイト一致。
- 各素材はH.264、1280×720、24fps、241フレーム [0,241)、実測10.041667秒。音声・字幕トラックなし。全編デコード正常。全区間の抜き取り画像と足元・手元の拡大画像を目視確認。再圧縮・編集なし。
- 編集元は `bgm/DOYO04_赤とんぼ_映画版/完成/赤とんぼ_映画版_v02.mp4`。同作品の `work/master_v02.wav` と本編内の和楽器音声、焼き込みの題字・クレジットを維持。場面表、元絵と設定は上記。指示文は入力欄で確認した全文。履歴で読み取れたのは冒頭部分で、末尾までモデルに反映されたかは未確認。
- 既存の本編・素材・設定は保持。素材の利用条件の再確認、本編への挿入、演奏との同期確認、公開はしていない。

| カット | 保存ファイル | バイト数 | SHA-256 |
|---|---|---:|---|
| ② | `DOYO04_赤とんぼ_02_幼い頃の帰り道_S06_Relax_v01.mp4` | 5,153,385 | `667a5ddc8d12805211f5ce7e6965052ff7d49b23269e84ff132f85af50b0f8a3` |
| ③ | `DOYO04_赤とんぼ_03_母が少女に箏を教える_S11_Relax_v01.mp4` | 2,112,363 | `0422fce8e5b195803eac5de98073c62359a40a6f57a98f32cc6c06bc40946763` |
| ④ | `DOYO04_赤とんぼ_04_主人公と現在の娘_S19_Relax_v01.mp4` | 1,713,729 | `60295de76175d1c5f9d3e431c4201052e03154493cbd6d33f165b88ca3183b05` |
