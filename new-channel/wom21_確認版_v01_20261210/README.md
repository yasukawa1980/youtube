# Quiet Origins 第21話 確認版v01 取得案内

完成ファイルは `/Volumes/ESD-02/新チャンネル/EP021_ChristmasTree/確認版_v01_20261210/deliverables`。

英語と日本語それぞれの `subtitled_review_1080p30.mp4` が字幕入り試聴用。通常版は英日1080pと英語4K。音声ZIPには英日SRT・WAV・M4Aと試聴位置、メタデータZIPには案A・英日投稿情報・出典、QA ZIPには検品表と復号フレームを収録。

非公開Draft Release ID 475404763。8点をRelease IDから列挙し、RESTで再取得してサイズとSHA-256が一致。認証なしの取得は404。[GitHubで確認版を開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-c71ba8d7c6858ca2fc88)

認証済みGitHub CLIで `gh api repos/yasukawa1980/youtube/releases/475404763 --jq '.assets[] | [.id,.name] | @tsv'` を実行してasset IDを取得。

`gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/ASSET_ID > ファイル名` で保存できます。

| 完成ファイル | バイト | SHA-256 |
| --- | --- | --- |
| EP021_ChristmasTree_en_v01_1080p30.mp4 | 200144300 | b781f511c01e64f8aecd002e80e23fdb9c4bee5b741e1f5b279f8b1e15331a09 |
| EP021_ChristmasTree_en_v01_2160p30.mp4 | 456132262 | 2566cb229c475c10755bd51cfa266c074010d0cd9bac17178130c15b8fe49eb9 |
| EP021_ChristmasTree_ja_v01_1080p30.mp4 | 212496879 | a1eeb4f91438aac0adc7d2d901fa1eb51573045f705328963bd5cabfcc8af62f |
| EP021_ChristmasTree_en_v01_subtitled_review_1080p30.mp4 | 134611254 | 517f2683204d7a2eba243a89a3e49c88a0f3dbe9bc3f82172e42ed16d0afa221 |
| EP021_ChristmasTree_ja_v01_subtitled_review_1080p30.mp4 | 145261840 | 90fdd38dd0aae848969a961c89e2420b0eece855cf252953d76a6f906f0481f3 |
| EP021_audio_and_subtitles_v01.zip | 181552109 | 4de43832d71e96a28e6b8a2ef7723a12f0723c977a43139718bc9f86b840ab7c |
| EP021_thumbnails_and_metadata_v01.zip | 443195 | eaa78ca8a0bd08d50d413d558a57b5b87848ccb64fdd553206e4471afac35ba7 |
| EP021_QA_records_v01.zip | 12520556 | 8a73e187117d1dad72a70a95e75ada5e16dd49e9aa2b2713e9c7b24375b5f56b |

[制作結果と検品記録](../wom21_制作結果_v01_20261210.md)
