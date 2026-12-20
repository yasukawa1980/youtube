# Quiet Origins 第23話 確認版v03 取得案内

SSDの保存先は `/Volumes/ESD-02/新チャンネル/EP023_January1/確認版_v03_20261220/deliverables/`。

[制作結果](../wom23_制作結果_v03_20261220.md)

非公開Draft Release ID 489673363。添付8点を認証済みRESTで再取得し、サイズとSHA-256の一致、匿名アクセス時のHTTP 404を確認。

[非公開Draft Release](https://github.com/yasukawa1980/youtube/releases/tag/untagged-081811ee57a5291bcbd3)

Draftの閲覧権限があるアカウントで、各アセットをREST経由で取得できます。

`gh api -H "Accept: application/octet-stream" repos/yasukawa1980/youtube/releases/assets/ASSET_ID`

| ファイル | バイト | SHA-256 | RESTアセットID |
| --- | --- | --- | --- |
| EP023_January1_en_v03_1080p30.mp4 | 228266445 | `e06062339133c162f782958d4fe9f5f10a67a82553d81f11ce1ecd68d302eeac` | 908868823 |
| EP023_January1_en_v03_2160p30.mp4 | 761384177 | `eafce763ff996e53f5d5ae3c207690d5afa5b5e68559c63aaf98025da22ec7c5` | 908870712 |
| EP023_January1_en_v03_subtitled_review_1080p30.mp4 | 344013520 | `d3ec0a5670145d1ec94c21b685dc2398d9ba0dcacfb525acc9a3f59371846bfe` | 908876415 |
| EP023_January1_ja_v03_1080p30.mp4 | 214417469 | `81bac862d228c343ed8db96a838fc6040e7429a74691f33e01625fb2ada6178d` | 908878344 |
| EP023_January1_ja_v03_subtitled_review_1080p30.mp4 | 322155263 | `9ab1ecce3758c2e4c4ee813a10189ec2d82f6b3351274428354b9ffd1f98d018` | 908879723 |
| EP023_QA_records_v03.zip | 3543832 | `028ec6435b2cf4178f62668fb700b65a5c038e8081692bc12d8eac6b6da15e98` | 908881572 |
| EP023_audio_and_subtitles_v03.zip | 214830917 | `34b21f712858756f27862c122fbc8203197366ffecd06c20eb855e4f23494887` | 908881854 |
| EP023_thumbnails_and_metadata_v03.zip | 246505 | `6d452764e9f22061537737208ca7a803bfac6fda2104288946b65e484fdcffe5` | 908883271 |
