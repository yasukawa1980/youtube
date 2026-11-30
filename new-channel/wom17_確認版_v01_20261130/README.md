# Quiet Origins 第17話 確認版v01 取得案内

非公開Draft Release ID `462834728`。8添付をRESTで再取得し、全件のバイト数とSHA-256がSSD原本と一致。

GitHubにログインして[確認版を開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-3cf08b58106f84157d3a)。

SSD原本は `/Volumes/ESD-02/新チャンネル/EP017_SacredCats/確認版_v01_20261130/deliverables`。

字幕入りの英日1080pは subtitled_review の2本。通常版は英語1080p／4Kと日本語1080p。音声とSRT、サムネと投稿情報、検品画像と測定記録は3つのZIPに分けて収録。

|ファイル名|REST asset ID|バイト数|SHA-256|
|---|---|---|---|
|EP017_QA_records_v01.zip|810724725|9667086|3edb9dda0b471ffc4a7c7b3b55e89490f04791d12ec0b67f8c7c3f62aa58f377|
|EP017_SacredCats_en_v01_1080p30.mp4|810725055|113906806|49907e329b24abbcdfd3a4df7d5dd04ab56040b0240aa4a7dd08b33f8283baff|
|EP017_SacredCats_en_v01_2160p30.mp4|810727054|304026484|2730b405a62aaaaa88e80ddc1ac24c6e8bb99e9f01d40868d2ef76472a87eb2c|
|EP017_SacredCats_en_v01_subtitled_review_1080p30.mp4|810731581|75665318|83425b2601f66e3bba41ab04544da3500a4578a8d43fa53f6ff7a1282bc42bbf|
|EP017_SacredCats_ja_v01_1080p30.mp4|810732676|117198241|b083ce63ec4605993ad770de3f3a786f7fcbcfe3a4f61f9f42b82b49c5ba365f|
|EP017_SacredCats_ja_v01_subtitled_review_1080p30.mp4|810734525|77639290|8194f10231f74e9ae33818215eb458688de9a65b6b5af5c49c102f445698225c|
|EP017_audio_and_subtitles_v01.zip|810735483|201189201|3be0b51ef06d3bd21c0a75096a51b53157e8464d3790a0c25dc302eb5e24ecfe|
|EP017_thumbnails_and_metadata_v01.zip|810738598|291393|e8d799b001d1943061a1762260f29cc60ab446d2d713100e75210c755369a10a|

## GitHub CLIで英語字幕入り版を取得

リポジトリにアクセスできるアカウントで実行。他の添付は上表のasset IDとファイル名に置き換える。

```sh
gh api repos/yasukawa1980/youtube/releases/462834728 --jq '.assets[] | [.id, .name, .size] | @tsv'
gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/810731581 > EP017_SacredCats_en_v01_subtitled_review_1080p30.mp4
shasum -a 256 EP017_SacredCats_en_v01_subtitled_review_1080p30.mp4
```
