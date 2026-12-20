# Quiet Origins 第23話 確認版v01 取得案内

SSDの保存先は `/Volumes/ESD-02/新チャンネル/EP023_January1/確認版_v01_20261220/deliverables/`。

[制作結果](../wom23_制作結果_v01_20261220.md)

非公開Draft Release ID 489648516。8点をRESTで再取得し、サイズとSHA-256の一致と、未認証アクセスのHTTP 404を確認。

英語映像に日本語字幕を付ける場合は `ja_on_en` を使用。日本語映像には日本語版専用のSRTを使用。

| ファイル | バイト | SHA-256 | RESTアセットID |
| --- | --- | --- | --- |
| EP023_January1_en_v01_1080p30.mp4 | 148257224 | `51523a11f5044f44d8483a178d124c482d33aa514ae54caa50f330779d7d431a` | 908738234 |
| EP023_January1_en_v01_2160p30.mp4 | 434402468 | `62221d675ddd92391ff9833d248199fbc0bfa6e580b10b87df64ca36f3f80e92` | 908739429 |
| EP023_January1_en_v01_subtitled_review_1080p30.mp4 | 132968654 | `04859c11c0786989922831fa29be79ea9bf8c616cdbef61256d8a4cff9feb4c4` | 908742514 |
| EP023_January1_ja_v01_1080p30.mp4 | 169077453 | `7ce11ce3c4b5cf132ecf108a87c34b34826c0e8272b4bb1bce0afb1b0c3b9c69` | 908743656 |
| EP023_January1_ja_v01_subtitled_review_1080p30.mp4 | 148713117 | `3dceb1818ecf772b7d45b88efe5372a3be69e972a6871ffdb58528f12b109773` | 908745128 |
| EP023_QA_records_v01.zip | 17212482 | `a8f0e5d29280e12a974b5d935a7f5d17f908b37a1a8fcf711d5fa5ac69dfd7a2` | 908746528 |
| EP023_audio_and_subtitles_v01.zip | 214830917 | `9a7a33d01337ed5866dad17ff50289def818e4c91fc1a208a924e26d78d1fe6a` | 908746798 |
| EP023_thumbnails_and_metadata_v01.zip | 246514 | `f62f033601a2083428c46a93ffadd1db3fe1e518a963c88c4ec835c70cd7d2a6` | 908748484 |

[非公開Draft Release](https://github.com/yasukawa1980/youtube/releases/tag/untagged-2f87e3545357e163563c)

取得権限のあるアカウントで `gh api -H "Accept: application/octet-stream" repos/yasukawa1980/youtube/releases/assets/ASSET_ID` を使用。
