# Quiet Origins 第17話 確認版v02 取得案内

**非公開Draft Release ID `462854514`**。英日字幕入りの確認動画は、ファイル名に `subtitled_review` が付いた2本。通常版は英日1080pと英4Kの3本。GitHubにログインして[確認版を開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-39d9fd5b7c3a3e5174d3)。

C11-Aの猫と子猫を語りに合わせて朱枠で示した。5本ともv01との全フレーム比較で、このショット以外の差分は0。音声とSRTはv01とバイト一致。[差分フレーム番号・音量・字幕との間隔](../wom17_制作結果_v02_20261130.md)

SSD原本は `/Volumes/ESD-02/新チャンネル/EP017_SacredCats/確認版_v02_20261130/deliverables/`。QA ZIPには確認画像20枚、フレーム別SHA-256のCSV、編集点・音声・字幕の検品記録を収録。音声・SRTのZIPとサムネ・投稿情報のZIPはv01と同一バイト列のため、ZIP内のSRT名には `v01` が付く。SSDの単体SRTは `v02` 名でも取得できる。

## REST取得と照合

Release IDを指定して取得した添付一覧のasset IDから8点を再ダウンロードし、SSD原本とバイト数・SHA-256が全件一致した。匿名アクセスはReleaseと各添付でHTTP 404。

| ファイル | REST asset ID | バイト数 | SHA-256 |
|---|---:|---:|---|
| EP017_QA_records_v02.zip | 810827738 | 49103019 | `4ac66f9a33920b783f4b8f2ede2c88244b6cb0c9391b352936f48dd36823e5cc` |
| EP017_SacredCats_en_v02_1080p30.mp4 | 810814448 | 115504138 | `532d8841c6a4df871f1992cf2b655b521e69697ad4c7ffc07e0f3a3d2844da8a` |
| EP017_SacredCats_en_v02_2160p30.mp4 | 810819646 | 307513848 | `e8705878705c39afe01b8b70ba73b375a2f0ba0bf470dd6d701302fe2fc53c01` |
| EP017_SacredCats_en_v02_subtitled_review_1080p30.mp4 | 810815821 | 77643724 | `c2495ad10e2eb512b7b75a9007ca4f0b7fb322957e67d925f111791938dab9a8` |
| EP017_SacredCats_ja_v02_1080p30.mp4 | 810816837 | 118871759 | `e1fe9afa68bcb9b685924580731827139f8d60a8fef5b2e498cb257c785f6861` |
| EP017_SacredCats_ja_v02_subtitled_review_1080p30.mp4 | 810818455 | 79582203 | `e25ae89c6cb48f787352475912e23ac69a4a45d9a6c2f861c74250c1b2175d4d` |
| EP017_audio_and_subtitles_v02.zip | 810824419 | 201189201 | `3be0b51ef06d3bd21c0a75096a51b53157e8464d3790a0c25dc302eb5e24ecfe` |
| EP017_thumbnails_and_metadata_v02.zip | 810827620 | 291393 | `e8d799b001d1943061a1762260f29cc60ab446d2d713100e75210c755369a10a` |

権限のあるGitHub CLIで英語字幕入り版を取得する例。

```sh
gh api repos/yasukawa1980/youtube/releases/462854514 --jq '.assets[] | [.id, .name, .size] | @tsv'
gh api -H 'Accept: application/octet-stream' repos/yasukawa1980/youtube/releases/assets/810815821 > EP017_SacredCats_en_v02_subtitled_review_1080p30.mp4
shasum -a 256 EP017_SacredCats_en_v02_subtitled_review_1080p30.mp4
```
