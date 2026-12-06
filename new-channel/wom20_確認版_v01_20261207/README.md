# Quiet Origins 第20話 確認版v01 取得案内

完成ファイルは `/Volumes/ESD-02/新チャンネル/EP020_ThreeKings/確認版_v01_20261207/deliverables`。

英語と日本語それぞれの `subtitled_review_1080p30.mp4` が字幕入り試聴用。通常版は英日1080pと英語4K。音声ZIPには英日SRT・WAV・M4Aと試聴位置、メタデータZIPには案A・英日投稿情報・出典、QA ZIPには検品表と復号フレームを収録。

非公開Draft Release ID 471295695。8点をRelease IDから列挙し、RESTで再取得してサイズとSHA-256が一致。認証なしの取得は404。[GitHubで確認版を開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-227316bf59bde04e50c8)

認証済みGitHub CLIで `gh api repos/yasukawa1980/youtube/releases/471295695 --jq '.assets[] | [.id,.name] | @tsv'` を実行してasset IDを取得。

`gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/ASSET_ID > ファイル名` で保存できます。

| 完成ファイル | バイト | SHA-256 |
| --- | --- | --- |
| EP020_ThreeKings_en_v01_1080p30.mp4 | 124654649 | 31dd7f78f497f0ac54cc4c9538a6a3133e449dae3676e1656ddc7dc41501c302 |
| EP020_ThreeKings_en_v01_2160p30.mp4 | 353973028 | 77fc1618143fde1d923c946c64ebc39a37de3e43526e0de8410d166769b247d6 |
| EP020_ThreeKings_ja_v01_1080p30.mp4 | 123540996 | ca8c61f15829900f91fbe03c387bd9bfe05659c880cd51f22e928e8615f3e805 |
| EP020_ThreeKings_en_v01_subtitled_review_1080p30.mp4 | 84347376 | a2d300e7ba5d993565618031ef42f562bbc6794bf056eca4f4aadbd0b1c863e0 |
| EP020_ThreeKings_ja_v01_subtitled_review_1080p30.mp4 | 83849859 | 3fc17339da8c2b501ff6b6a0a1d7e02116debdd1cbcd55d426e85dd6a99878ad |
| EP020_audio_and_subtitles_v01.zip | 173819578 | dd54482e2b49d29f3055ca70b7623e2487fb29bd31751b5a2b9fda5d1b907023 |
| EP020_thumbnails_and_metadata_v01.zip | 407127 | 52b737cce93dc6351dfa912939513f3a7f868868257d4adabdd099882e67980b |
| EP020_QA_records_v01.zip | 16666593 | b39a0e65918be7fe0600dac85955fb9e398369cef237dccf3b8187927c8ea8fe |

[制作結果と検品記録](../wom20_制作結果_v01_20261207.md)
