# Quiet Origins 第18話　確認版v02 取得案内

英日の確認には字幕入り1080p（ファイル名に `subtitled_review`）を使用。通常版は英語1080p・英語4K・日本語1080p。非公開Draft ReleaseのIDは `468611796`。 [Draft Releaseを開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-069072d16be678fbb8e1)。

SSDの保存先　`/Volumes/ESD-02/新チャンネル/EP018_HornedHelmets/確認版_v02_20261204/deliverables`。

Release ID指定のRESTで添付一覧を取得し、各asset IDから再ダウンロードした。下表の8件はすべてローカルのバイト数・SHA-256と一致。匿名アクセスはRelease・各添付ともHTTP 404。

|ファイル|バイト数|SHA-256|asset ID|
|---|---:|---|---:|
|EP018_HornedHelmets_en_v02_1080p30.mp4|160,166,417|`9fc422b96fce4577bcdb15edb9ba3ce4fa5c4e629e58d28ab0ca162cc5115250`|830123701|
|EP018_HornedHelmets_en_v02_2160p30.mp4|366,655,404|`137784221c80a57a7e1e95e4e191755bf2950dfac4aff2ce6214257b5e5868fe`|830157620|
|EP018_HornedHelmets_en_v02_subtitled_review_1080p30.mp4|177,675,250|`419cf089c419716827f19165551bda1e6ac27c66499bac43aab405f0f0325b34`|830144251|
|EP018_HornedHelmets_ja_v02_1080p30.mp4|173,726,586|`5564cc9f9388942c280fab62d8f57e3c59f0984235c170616df5394b361015f9`|830125199|
|EP018_HornedHelmets_ja_v02_subtitled_review_1080p30.mp4|267,183,713|`1dfed375832232190042db502e668240cdf00849eec0d0445f5a3a1849f36b5f`|830145567|
|EP018_QA_records_v02.zip|22,599,145|`26af06aea365b2123e5254079dd71fad55ed6c4bdcd7e7cea5ed963a4be9d2e7`|830160420|
|EP018_audio_and_subtitles_v02.zip|215,560,285|`91d0b4dfeea3e21d6ac542b4f37443605e3c43eee6bdde7476ddd1a771975701`|830116768|
|EP018_thumbnails_and_metadata_v02.zip|128,984|`65432841823accaed50e0f485001db07045018c029279a542d3d8e39f6b11d76`|830161057|

音声・字幕ZIPにはSRT、WAV、M4Aと試聴用TXTを収録。サムネ・投稿情報ZIPには1280px／168pxのJPGとv01から継承した英日投稿情報・出典を収録。検品ZIPに変更箇所の英日画像、囲み前後、フレーム差分とカードの実測を収録。`checksums/` にv01・v02の全映像フレームと全AACパケットのSHA-256一覧がある。

[制作結果・168pxサムネ・差分範囲](../wom18_制作結果_v02_20261204.md)。

## RESTで字幕入り英語版を取得する

リポジトリにアクセスできるアカウントで、次のコマンドを実行する。

```sh
gh api repos/yasukawa1980/youtube/releases/468611796 --jq '.assets[] | [.id,.name] | @tsv'
gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/830144251 > EP018_HornedHelmets_en_v02_subtitled_review_1080p30.mp4
shasum -a 256 EP018_HornedHelmets_en_v02_subtitled_review_1080p30.mp4
```
