# Quiet Origins 第22話 確認版v02 取得案内

SSDの保存先は `/Volumes/ESD-02/新チャンネル/EP022_Zodiac/確認版_v02_20261219/deliverables/`。

[制作結果](../wom22_制作結果_v02_20261219.md) · [非公開Draft Releaseを開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-35800dc2f531b4bd3f73)

Draft ID 488797640。添付はDraftを閲覧できるGitHubアカウントで取得できる。

| 配布ファイル | バイト | SHA-256 | RESTアセットID |
| --- | ---: | --- | ---: |
| `EP022_Zodiac_en_v02_1080p30.mp4` | 116,072,436 | `c9c8c5ef2e0b8c4f1d09858e8997e9c485c971c64d3b3c1bb4d45679bba20e0a` | 904513603 |
| `EP022_Zodiac_ja_v02_1080p30.mp4` | 118,014,204 | `cc517704188cbe3bd21229507fd105180c0ddf3eef570e9e9870375cc79c1131` | 904514397 |
| `EP022_Zodiac_en_v02_2160p30.mp4` | 229,626,188 | `928ce615916dc74c2b11d4468aa71e29c9db6640e29fea2ea9e29092ea094af6` | 904515277 |
| `EP022_Zodiac_en_v02_subtitled_review_1080p30.mp4` | 107,378,449 | `44a11476152db9a4430a724c85895d2ad1a48ee6c14b8a360cbd882e7bb9c7cc` | 904516963 |
| `EP022_Zodiac_ja_v02_subtitled_review_1080p30.mp4` | 109,722,030 | `a8219fe4bed4751d955e25e2f65aa5c0016d2c545a2f6c128ff183ce0422755a` | 904517722 |
| `EP022_audio_and_subtitles_v02.zip` | 201,240,859 | `eadc3ffe9a8963b2c805acbdfbb74876695febf32733d7bbf1c7f86373c137ef` | 904518772 |
| `EP022_thumbnails_and_metadata_v02.zip` | 412,939 | `8542205e523768c0a2e478a9c8c8745dd2ed58b2c09d3a9df5b402fe2ded8163` | 904520144 |
| `EP022_QA_records_v02.zip` | 2,479,924 | `15a194a5c113ccb7f343e8faf51ea83ffb7f2179adcc38d9bc43c4b4cd958dfa` | 904520255 |

CLIで取得する場合は表のアセットIDとファイル名を使用する。

```sh
gh api -H "Accept: application/octet-stream" repos/yasukawa1980/youtube/releases/assets/ASSET_ID > FILE_NAME
```

英語投稿用の概要欄は [EP022_upload_info_en.md](EP022_upload_info_en.md) に収録。英語音声用の日本語外部字幕は `ja_on_en`、日本語音声用は `ja_v02` のSRTを使用。
