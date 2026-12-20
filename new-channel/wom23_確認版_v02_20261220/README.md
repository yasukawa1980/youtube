# Quiet Origins 第23話 確認版v02 取得案内

SSDの保存先は `/Volumes/ESD-02/新チャンネル/EP023_January1/確認版_v02_20261220/deliverables/`。

[制作結果](../wom23_制作結果_v02_20261220.md)

非公開Draft Release ID 489663027。添付8点を認証済みRESTで再取得し、サイズとSHA-256の一致、匿名アクセス時のHTTP 404を確認。

[非公開Draft Release](https://github.com/yasukawa1980/youtube/releases/tag/untagged-82e0224d7370e42d2546)

Draftの閲覧権限があるアカウントで、各アセットをREST経由で取得できます。

`gh api -H "Accept: application/octet-stream" repos/yasukawa1980/youtube/releases/assets/ASSET_ID`

| ファイル | バイト | SHA-256 | RESTアセットID |
| --- | --- | --- | --- |
| EP023_January1_en_v02_1080p30.mp4 | 227635102 | `59724a3ac7dc31e1b84bee4fa3a7e3851600ec2de81b6ca5d006b4c0c68226aa` | 908811993 |
| EP023_January1_en_v02_2160p30.mp4 | 759027665 | `235e5a4b8951a7b9c5ee9cb06e4ccf54515cf35e1e563dd12273c85202d6dff9` | 908813640 |
| EP023_January1_en_v02_subtitled_review_1080p30.mp4 | 343386244 | `965dbaf1d9d08843f6a5a210776185d6d420943806cd321c26c87d059a5df31d` | 908819675 |
| EP023_January1_ja_v02_1080p30.mp4 | 213952906 | `b890136aad7e2f1f05f9300a2214c9fea1ba5102f848b56bcc145ff98cd6772a` | 908822506 |
| EP023_January1_ja_v02_subtitled_review_1080p30.mp4 | 321693028 | `b2632d4202b74560cd8001ee1d0946af0c00a59de73e7524eafb5b05ccf03474` | 908824458 |
| EP023_QA_records_v02.zip | 1612154 | `67026fde6a30e12c562c559385f5dabc65790b054ae158102a877aa92554b52d` | 908826830 |
| EP023_audio_and_subtitles_v02.zip | 214830917 | `793e0740236715fb035b09b2c9f11927c75fa60a9ae0f0fd71162ff0c8fdd926` | 908826990 |
| EP023_thumbnails_and_metadata_v02.zip | 246505 | `76161773e8ee6664571d6c64aa1c92a952cdcc5f8bb6018ffe0d170387646259` | 908828578 |
