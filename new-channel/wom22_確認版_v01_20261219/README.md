# Quiet Origins 第22話 確認版v01 取得案内

動画5本の書き出しと連続復号を完了。

[制作結果](../wom22_制作結果_v01_20261219.md)

**ESD-02**

`/Volumes/ESD-02/新チャンネル/EP022_Zodiac/確認版_v01_20261219/deliverables/`

Draft Release ID 488786605。匿名アクセス404。 RESTで再取得して照合済みの添付は8点。

[GitHubの非公開Draft Releaseを開く](https://github.com/yasukawa1980/youtube/releases/tag/untagged-824d573af679fb192c96)

| 配布ファイル | バイト | SHA-256 | RESTアセットID |
| --- | --- | --- | --- |
| EP022_Zodiac_en_v01_1080p30.mp4 | 113090786 | 27c5045d2b74a24b6c6fc16e37b3a66f36c561dd6731f295fdc881292d7b8b7b | 904456656 |
| EP022_Zodiac_en_v01_2160p30.mp4 | 225982736 | bfe052a8139a323ae158b52712506d3abdf391787ccc952566496a182783a909 | 904457487 |
| EP022_Zodiac_en_v01_subtitled_review_1080p30.mp4 | 104401759 | c67ea897a3cab0eab8775b9d3c75619f41af682b871a41d67d93fb3dca01ea03 | 904459102 |
| EP022_Zodiac_ja_v01_1080p30.mp4 | 115279156 | f677fdd3c51af05b2017c8260ad14b38cc109c4639992c85de3d590d90dc0ebe | 904459898 |
| EP022_Zodiac_ja_v01_subtitled_review_1080p30.mp4 | 107028896 | 557e3a2b932975be5501299a6781d539efc5f908d25c0bfddfafb685a122740f | 904460717 |
| EP022_audio_and_subtitles_v01.zip | 201240859 | b71c10184086fdf248fa05f5e3e6c55875b37c41c5afb807665802225d427802 | 904461472 |
| EP022_thumbnails_and_metadata_v01.zip | 412953 | dad3f4f773354b4201808efa2d9f3f2741c6c302f395c990137bbd47b0a1a5f9 | 904463120 |
| EP022_QA_records_v01.zip | 11078164 | 6dea1dfd74df4218f5f2630fd3befcd1bad0c2ff05da0676cbe9c739bda5f165 | 904463273 |

Draftの閲覧権限があるGitHubアカウントで取得可能。CLIの例では表のアセットIDとファイル名を使用。

```sh
gh api -H "Accept: application/octet-stream" repos/yasukawa1980/youtube/releases/assets/ASSET_ID > FILE_NAME
```

SRTの `ja_on_en` は英語版の時間割用。日本語音声版には `ja_v01` のSRTを使用。
