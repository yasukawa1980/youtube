# IRO30「カーテンを開けたら、いい天気。」コピー用プロンプト（2026-12-27 / Claude）

**★IRO Sounds（Whispers of Japan ではない）。** 設計は `iro/iro30_テーマ設計.md`。

## 画像（Codex で生成・1場面ずつ）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目/開始画像/iro29_S1_案2.png`（人物・犬・画風だけ）
保存先：`/Users/ryo/Desktop/BGM/IRO/Morning/30_カーテンを開けたらいい天気/開始画像/`（`iro30_S1_案1.png`・`iro30_S1_案2.png`・`iro30_S2.png`〜`iro30_S4.png`）
順番：S1を2案 → Claude が選ぶ → 採用S1を参照に加えて S2〜S4。
検品：青空が大きく見える／16未満3%以下・250以上1%以下／手指と犬の足の形／文字・時計・季節の飾り・湯気がない／サムネ用にS1かS3の片側へ文字を置ける。

### S1：7時・カーテンを開ける（基準・2案つくる）

参照：参照画像1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO30, a one-hour bright morning music video. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, sunny morning with a wide, vivid but natural BLUE SKY and a few small white clouds. The blue sky must be large and immediately noticeable. Fresh aqua (#8ECFDF), clean white, soft lemon sunlight, light natural wood and fresh green leaves. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
No season markers: no snow, no cherry blossom, no autumn leaves, no New Year or Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no lettering, numbers, signs or logos.
Do NOT paint steam or floating dust specks (they will be added later); soft light shafts are fine.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 7 a.m. in a small, bright bedroom. The woman has just drawn open light white linen curtains in front of a wide, tall window; both hands still hold the curtains apart. She wears simple pale aqua pyjamas with long sleeves. She stands left of centre (around x=30% to 48%), seen from a soft three-quarter back view, her face turned toward the window so her profile, open eyes and small happy smile are visible. The window fills the centre and RIGHT of the picture (around x=42% to 96%) with wide blue sky over distant low rooftops and green treetops. The dog stands beside her, looking up at the window with a relaxed tail. A neatly folded white duvet and one small green plant in the room.
```

### S2：7時20分・朝ごはん

参照：参照画像1＋採用したS1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO30, a one-hour bright morning music video. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, sunny morning with a wide, vivid but natural BLUE SKY and a few small white clouds. The blue sky must be large and immediately noticeable. Fresh aqua (#8ECFDF), clean white, soft lemon sunlight, light natural wood and fresh green leaves. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
No season markers: no snow, no cherry blossom, no autumn leaves, no New Year or Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no lettering, numbers, signs or logos.
Do NOT paint steam or floating dust specks (they will be added later); soft light shafts are fine.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 7:20 a.m. in the kitchen of the same home as input image 2. The woman, now dressed in a white shirt, pale aqua cardigan and navy trousers, stands at a light-wood counter on the RIGHT (around x=56% to 78%), pouring coffee from a glass pot into a plain white mug, eyes open and looking at the mug, gentle smile. On the counter: a plate of toast, a small bowl of fruit. Behind her a wide window with a large area of blue sky and green leaves (around x=20% to 70%, y=8% to 52%). The dog lies asleep on a pale rug in the lower left, eyes closed, chin on its forepaws.
```

### S3：7時40分・ベランダの水やり

参照：参照画像1＋採用したS1・S2

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO30, a one-hour bright morning music video. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, sunny morning with a wide, vivid but natural BLUE SKY and a few small white clouds. The blue sky must be large and immediately noticeable. Fresh aqua (#8ECFDF), clean white, soft lemon sunlight, light natural wood and fresh green leaves. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
No season markers: no snow, no cherry blossom, no autumn leaves, no New Year or Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no lettering, numbers, signs or logos.
Do NOT paint steam or floating dust specks (they will be added later); soft light shafts are fine.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 7:40 a.m. on the small wooden balcony of the same home. The widest sky of the series: blue sky with small white clouds fills the upper 60% of the picture, above distant low rooftops and green trees. The woman, in the same white shirt, pale aqua cardigan and navy trousers, waters several green potted plants with a small white watering can, on the LEFT (around x=22% to 42%), three-quarter view, eyes open and looking at the leaves. A solid, safe railing runs behind the plants. The dog lies relaxed on the sunny boards on the right, eyes closed.
```

### S4：8時前・玄関

参照：参照画像1＋採用したS1・S2

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO30, a one-hour bright morning music video. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, sunny morning with a wide, vivid but natural BLUE SKY and a few small white clouds. The blue sky must be large and immediately noticeable. Fresh aqua (#8ECFDF), clean white, soft lemon sunlight, light natural wood and fresh green leaves. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
No season markers: no snow, no cherry blossom, no autumn leaves, no New Year or Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no lettering, numbers, signs or logos.
Do NOT paint steam or floating dust specks (they will be added later); soft light shafts are fine.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: just before 8 a.m. in the entrance hall of the same home. The front door stands wide open in the centre-right, showing a large bright view of blue sky, green shrubs and a quiet front path. The woman, in the same white shirt, pale aqua cardigan and navy trousers with a simple canvas tote bag on her shoulder, sits on the low entrance step on the LEFT, tying a white sneaker, face turned toward the open door in three-quarter view, eyes open, a small bright smile. The dog sits beside her, calmly looking at her, no leash. A small green plant and a pair of plain umbrellas in a stand.
```

## Suno（v6・Instrumental・歌詞欄は空・240秒・各3回＝6曲）

### A：跳ねるアップライトピアノ（G major・108）

Style：

```text
Feel-good pop instrumental led by a warm upright piano in the foreground, playing bouncy, cheerful chords and a simple, sunny melody. G major, 108 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### B：弦のピチカート（C major・104）

Style：

```text
Playful, sparkling pop instrumental led by plucked pizzicato strings in the foreground, playing a light, catchy, skipping melody with rounded, warm tone. C major, 104 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### C：柔らかいフレンチホルンの合奏（F major・112）

Style：

```text
Sunny, open-hearted pop instrumental led by a small, soft french horn ensemble in the foreground, playing smooth, friendly, singing melodies, never a fanfare, never heroic, never film music. F major, 112 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### D：グロッケンシュピール（D major・110）

Style：

```text
Bright, twinkling pop instrumental led by a clear glockenspiel in the foreground, playing a simple, cheerful melody in a comfortable middle register, never shrill, never a lullaby. D major, 110 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### E：軽快な弦の合奏（A major・106）

Style：

```text
Uplifting pop instrumental led by a light string ensemble in the foreground, playing flowing, joyful melodies and bouncing rhythmic chords, modern and airy. A major, 106 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### F：テナーサックス（B-flat major・114）

Style：

```text
Friendly, sunny pop instrumental led by a warm, round tenor saxophone in the foreground, playing a simple, smiling, singable melody with a clean tone, no jazz solo, no growl, no late-night mood. B-flat major, 114 BPM. A clean, light, modern pop rhythm with soft kick, crisp snare and gentle tambourine, a round, moving bass and warm supporting chords. Bright, fresh, happy and easygoing, like opening the curtains and finding a clear blue sky. The same cheerful groove all the way through, no breakdowns, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For getting ready in the morning. Pure instrumental. No vocals, no humming, no whistling, no shouts.
```

### 除外欄（6種共通）

```text
vocals, singing, humming, whistling, chanting, choir, spoken words, rap, vocal chops, shouts, rain, wind, birds, alarm clock, clock ticking, city ambience, field recordings, dog sounds, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, epic, cinematic, distortion, marimba, flute, kalimba, synth lead, solo violin, harp, celesta, bassoon, mandolin, hammered dulcimer, harmonium, clarinet, trombone, hammond organ, harmonica, viola, pedal steel, rhodes, electric piano, trumpet, jazz guitar, electric guitar lead, harpsichord, oboe, steel drums, ukulele, ocarina, accordion, banjo, music box
```
