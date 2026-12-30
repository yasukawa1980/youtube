# DOYO11「お正月｜あとひと晩」歌唱版本編　初空案 v01

2026年12月31日（日本時間）、本人承認済みの初空案を[歌唱版本編](https://youtu.be/-vSFi-gS3aM)に設定。Whispers of Japan のYouTube StudioでJPGのファイル名とプレビューを照合して保存した。チャンネルの動画一覧を読み込み直し、該当する本編の120×68表示で朱色の題字、凧、娘の笑顔と「公開予約 2026/12/31」を確認した。[予約時のサムネ](../サムネ確認用/童謡単曲/doyo11_サムネ.jpg)は旧版として保持。ショートや公開日時には変更なし。

![新案](../サムネ確認用/童謡単曲/doyo11_歌唱版_初空案_v01_サムネ.jpg)

元日の初空を見上げる娘を右に置き、凧の赤いしっぽと朱色の題字で視線をつなげた。左下の副題は濃紺。横240pxでも題字と副題の判読を目視確認した。

## 保存と生成条件

- Macは `/Users/ryo/Desktop/BGM/1_Whispers of Japan/童謡単曲/09_お正月/映画版_v05_歌唱版_v01_めろう_日英字幕_20261230/`、SSDは先頭の `/Users/ryo/Desktop` を `/Volumes/ESD-02` に置換。両方に `doyo11_歌唱版_初空案_v01_サムネ.png`（1672×941）と同名のJPG（1280×720、352,022バイト）を新規保存し、各複製を元ファイルとバイト単位で照合した。
- 参照画像は上記フォルダから見て `../映画版_v01_20261228/元絵/20.png`（娘と衣装・場所）、`../映画版_v03_20261229/元絵/06logo.png`（凧の意匠）。Codex内蔵の画像生成で題字と絵を一体生成。sipsでJPEG品質94、720×1280（高さ×幅）に変換。
- 本編、音声、字幕、公開予約は変更なし。[本編の編集引き継ぎ](DOYO11_歌唱版_v01_制作結果.md)を継続使用。

## 生成プロンプト

```text
Use case: ads-marketing. Create one finished edge-to-edge widescreen 16:9 Japanese YouTube thumbnail for a lyrical live-action family short film, a completely new key visual. Reference image 1 is the exact character, wardrobe, location and photographic look. Reference image 2 is ONLY for the shape, pattern and red ribbon of the traditional rectangular kite.
A radiant first morning of the New Year in the snowy Japanese countryside. On the RIGHT 45%, a very large intimate photoreal cinematic close-up of the same Japanese girl from image 1, same bob and bangs, mustard quilted hanten and red floral collar, shoulders and full face, turned to the LEFT looking up to the left with sparkling eyes and a delighted natural open smile as the wind catches her hair. Golden rim light on individual windblown hairs, soft rosy cheeks. In the sky above the gap between her eyes and title, near x=55%, y=17%, a single airborne small but distinct tilted rectangular cream washi kite, with the exact graphic of a golden disk above three progressively shorter navy horizontal lines from reference 2, one scarlet ribbon tail floating in an elegant windswept S curve towards the upper left above the lettering. Keep the kite entirely inside frame. Open luminous warm ivory sky on left blending to clear winter blue overhead on right, hazy blue mountains and a few soft-focus thatched snowy village rooftops low along the bottom edge. Natural luminous 35mm film texture, warm and nostalgic, an authentic Japanese film poster. No split screen.
Design outstanding traditional Japanese display lettering directly in the bright empty sky on the LEFT. Write exactly 「お正月」 without quotes in one HUGE horizontal line in rich deep vermilion red bold, elegant hand-brushed Japanese calligraphy with beautiful thick strokes, filling most of the left half from x=4% to 53%, centered about y=48%. Beautifully legible and impactful at mobile size. Below it, second line exactly 「あとひと晩」 without quotes in smaller but clear, generously spaced dark indigo semibold Japanese Mincho, centered under the title. There must be exactly these two lines of Japanese writing. Keep sky clean and light behind both lines, clear of hair, mountains and kite. No extra text, no English, no typography boxes, borders, stamps, watermarks, no additional people, no hands. The face, red title and red kite tail form one striking simple composition.
```
