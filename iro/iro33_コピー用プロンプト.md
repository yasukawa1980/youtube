# IRO33「一年ぶん、きれいにする。」コピー用プロンプト（2026-12-28 / Claude）

設計は `iro/iro33_テーマ設計.md`。このファイルは `iro/iro33_34_プロンプトを作る.py` で作る。

## 画像（Codex で生成・1場面ずつ）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目/開始画像/iro29_S1_案2.png`（人物・犬・画風だけ）
保存先：`/Users/ryo/Desktop/BGM/IRO/Morning/33_一年ぶんきれいにする/開始画像/`（`iro33_S1_案1.png`・`iro33_S1_案2.png`・`iro33_S2.png`〜`iro33_S4.png`）
順番：S1を2案 → Claude が選ぶ → 採用S1を参照に加えて S2〜S4。
検品：青空とレモン色のエプロンが目立つ／ほうき・ぞうきん・はたきの形／しめ飾りは S4 だけ・紙や文字なし／16未満3%以下・250以上1%以下／手指・犬の足／文字と時計がない／サムネ用に片側へ文字を置ける。

### S1：8時・本棚のほこり（基準・2案）

参照：参照画像1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO33, a one-hour brisk swing video for the big year-end house cleaning. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, crisp WINTER morning with a wide, vivid but natural BLUE SKY and a few small white clouds, large and immediately noticeable. Lemon yellow (#F2C230) as the single strong accent (her apron), white walls, light natural wood, bare winter branches outside. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house with wooden floors and large sliding glass doors. She wears a plain cream sweater with sleeves rolled up, blue jeans, a plain lemon-yellow apron and a plain white headscarf tied over her hair, bob and amber barrette still visible.
No snow, no cherry blossom, no autumn leaves, no Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 8 a.m. in the living room, start of the big cleaning. The woman stands on the LEFT (around x=20% to 40%), three-quarter view, happily brushing the top of a tall wooden bookshelf with a simple long-handled feather duster, books stacked neatly on the floor. On the RIGHT and centre (around x=45% to 95%) the big sliding doors stand wide open to a small garden and a very large blue winter sky. The dog sits by the doors, watching her.
```

### S2：9時半・廊下のぞうきんがけ

参照：参照画像1＋採用したS1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO33, a one-hour brisk swing video for the big year-end house cleaning. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, crisp WINTER morning with a wide, vivid but natural BLUE SKY and a few small white clouds, large and immediately noticeable. Lemon yellow (#F2C230) as the single strong accent (her apron), white walls, light natural wood, bare winter branches outside. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house with wooden floors and large sliding glass doors. She wears a plain cream sweater with sleeves rolled up, blue jeans, a plain lemon-yellow apron and a plain white headscarf tied over her hair, bob and amber barrette still visible.
No snow, no cherry blossom, no autumn leaves, no Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 9:30 a.m. in the long wooden corridor beside the garden of the same house. The woman, same clothes, kneels on the RIGHT (around x=56% to 78%), both hands pressing a plain folded white cloth on the shining floorboards, looking up with a small laugh. A plain metal bucket beside her. The dog lies further back on the boards, chin on its forepaws, in the way. The whole LEFT side is a row of open glass doors with a very large blue sky and bare branches.
```

### S3：11時・台所をみがく

参照：参照画像1＋採用したS1・S2

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO33, a one-hour brisk swing video for the big year-end house cleaning. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, crisp WINTER morning with a wide, vivid but natural BLUE SKY and a few small white clouds, large and immediately noticeable. Lemon yellow (#F2C230) as the single strong accent (her apron), white walls, light natural wood, bare winter branches outside. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house with wooden floors and large sliding glass doors. She wears a plain cream sweater with sleeves rolled up, blue jeans, a plain lemon-yellow apron and a plain white headscarf tied over her hair, bob and amber barrette still visible.
No snow, no cherry blossom, no autumn leaves, no Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 11 a.m. in the kitchen of the same house. The woman, same clothes, stands on the LEFT (around x=16% to 38%) wiping a clean kettle with a plain cloth; polished pots stand in a neat row on the wooden counter. A wide window above the counter in the centre and right (around x=40% to 94%) shows a large blue winter sky. The dog sleeps on the floor mat, eyes closed.
```

### S4：14時・玄関に小さなしめ飾り

参照：参照画像1＋採用したS1・S2・S3

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO33, a one-hour brisk swing video for the big year-end house cleaning. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, crisp WINTER morning with a wide, vivid but natural BLUE SKY and a few small white clouds, large and immediately noticeable. Lemon yellow (#F2C230) as the single strong accent (her apron), white walls, light natural wood, bare winter branches outside. Bright, airy and cheerful, never sepia, never orange dusk, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house with wooden floors and large sliding glass doors. She wears a plain cream sweater with sleeves rolled up, blue jeans, a plain lemon-yellow apron and a plain white headscarf tied over her hair, bob and amber barrette still visible.
No snow, no cherry blossom, no autumn leaves, no Christmas decorations. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 2 p.m., still bright daylight, outside the front door of the same house, everything finished. The woman, same clothes with the headscarf now off and held in one hand, stands on the RIGHT (around x=60% to 78%) beside the clean wooden sliding front door, looking with satisfaction at one small, simple straw New Year wreath with a single green sprig and an orange fruit hanging on the door, with no paper strips and no writing. A plain broom leans by the wall. The dog sits beside her. The LEFT and centre (around x=4% to 55%) are the swept front path, a low hedge and a very large blue sky.
```

## Suno（v6・Instrumental・歌詞欄は空・240秒・各3回＝6曲）

### A：クラリネット（F major・128）

Style
```text
Clarinet swing instrumental. A smooth, nimble clarinet, never shrill, plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. F major, 128 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, trombone, organ, harmonica, euphonium, celesta
```

### B：トロンボーン（丸い音）（B-flat major・124）

Style
```text
Trombone swing instrumental. A round, friendly, smiling trombone plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. B-flat major, 124 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, clarinet, organ, harmonica, euphonium, celesta
```

### C：ハモンドオルガン（G major・132）

Style
```text
Hammond organ swing instrumental. A light, bubbly Hammond organ with a clean tone plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. G major, 132 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, clarinet, trombone, harmonica, euphonium, celesta
```

### D：クロマチックハーモニカ（C major・126）

Style
```text
Chromatic harmonica swing instrumental. A sweet, playful chromatic harmonica, never piercing, plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. C major, 126 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, clarinet, trombone, organ, euphonium, celesta
```

### E：ユーフォニアム（E-flat major・122）

Style
```text
Euphonium swing instrumental. A warm, bouncy, singing euphonium plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. E-flat major, 122 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, clarinet, trombone, organ, harmonica, celesta
```

### F：チェレスタ（D major・130）

Style
```text
Celesta swing instrumental. A sparkling, crisp, quick-footed celesta plays every melody up front, loud and clear: catchy, bouncing, good-humoured and easy to remember. D major, 130 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a small, tidy swing band: light walking upright bass, crisp brushed snare and hi-hat, quiet chugging rhythm guitar and sparse piano chords. An original melody, not a jazz standard. Bright, crisp, airy top end. Brisk, cheerful and neat, like opening every window on a clear winter morning and getting the whole house done. The same lively bounce all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For cleaning the house. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, saxophone, flute, whistle, recorder, trumpet, french horn, oboe, bassoon, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, electric piano, electric guitar, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, clarinet, trombone, organ, harmonica, euphonium
```
