# IRO34「あけまして、いい天気。」コピー用プロンプト（2026-12-28 / Claude）

設計は `iro/iro34_テーマ設計.md`。このファイルは `iro/iro33_34_プロンプトを作る.py` で作る。

## 画像（Codex で生成・1場面ずつ）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目/開始画像/iro29_S1_案2.png`（人物・犬・画風だけ）
保存先：`/Users/ryo/Desktop/BGM/IRO/Morning/34_あけましていい天気/開始画像/`（`iro34_S1_案1.png`・`iro34_S1_案2.png`・`iro34_S2.png`〜`iro34_S4.png`）
順番：S1を2案 → Claude が選ぶ → 採用S1を参照に加えて S2〜S4。
検品：青空と朱色が目立つ／箸と椀の持ち方／鳥居に額・文字なし／着物・富士山・干支なし／16未満3%以下・250以上1%以下／手指・犬の足／文字と時計がない／サムネ用に片側へ文字を置ける。

### S1：7時・初日の出のあと（基準・2案）

参照：参照画像1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO34, a one-hour bright pop video for the first morning of the New Year in Japan. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, fresh NEW YEAR'S morning, vivid but natural blue sky, clean gold-white sunlight. Vermilion (#D9432F) as the single strong accent, with white, light natural wood and pine green. Bright, airy and joyful, never sepia, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house and its quiet hillside neighbourhood. She wears everyday winter clothes, not a kimono: a plain ivory turtleneck sweater, a long vermilion wool cardigan and dark grey trousers. No snow, no cherry blossom, no autumn leaves, no Christmas decorations, no Mount Fuji, no zodiac animals, no flags. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: just after the first sunrise of the year, about 7 a.m., on the wooden balcony of the house. The woman, a plain white scarf added, stands on the LEFT (around x=20% to 38%), three-quarter view, both hands on the rail, eyes open, breathing in with a fresh smile. The dog stands beside her looking out. In the centre and RIGHT (around x=42% to 96%), a low, small sun has just cleared the distant gentle hills; the sky above is already a large clear blue with a band of soft gold only near the horizon, over quiet tiled rooftops.
```

### S2：9時・お雑煮の朝ごはん

参照：参照画像1＋採用したS1

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO34, a one-hour bright pop video for the first morning of the New Year in Japan. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, fresh NEW YEAR'S morning, vivid but natural blue sky, clean gold-white sunlight. Vermilion (#D9432F) as the single strong accent, with white, light natural wood and pine green. Bright, airy and joyful, never sepia, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house and its quiet hillside neighbourhood. She wears everyday winter clothes, not a kimono: a plain ivory turtleneck sweater, a long vermilion wool cardigan and dark grey trousers. No snow, no cherry blossom, no autumn leaves, no Christmas decorations, no Mount Fuji, no zodiac animals, no flags. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 9 a.m. in the bright living room of the same house. The woman, same clothes without the scarf, sits on the RIGHT (around x=58% to 78%) at a low wooden table, holding a plain vermilion lacquer soup bowl in one hand and chopsticks correctly in the other, smiling. On the table a plain two-tier black lacquer box and one small round white rice cake stack with a mandarin on top, no paper decorations. The dog lies on the rug, chin on its forepaws. Wide sliding doors on the LEFT and centre show a very large blue sky and a green pine in the garden.
```

### S3：10時半・初詣の石段

参照：参照画像1＋採用したS1・S2

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO34, a one-hour bright pop video for the first morning of the New Year in Japan. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, fresh NEW YEAR'S morning, vivid but natural blue sky, clean gold-white sunlight. Vermilion (#D9432F) as the single strong accent, with white, light natural wood and pine green. Bright, airy and joyful, never sepia, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house and its quiet hillside neighbourhood. She wears everyday winter clothes, not a kimono: a plain ivory turtleneck sweater, a long vermilion wool cardigan and dark grey trousers. No snow, no cherry blossom, no autumn leaves, no Christmas decorations, no Mount Fuji, no zodiac animals, no flags. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 10:30 a.m. on wide old stone steps leading up to a small, quiet neighbourhood shrine with a simple plain vermilion gate at the top RIGHT (around x=60% to 88%), no signboard, no writing, no rope papers. The woman, same clothes with the white scarf, climbs the steps on the LEFT (around x=22% to 40%), looking up at the sky, eyes open, happy. The dog walks beside her on a simple loose leash held in one hand. Evergreen trees at the sides and a very large blue sky filling the upper half.
```

### S4：13時・日だまりの縁側

参照：参照画像1＋採用したS1・S2・S3

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO34, a one-hour bright pop video for the first morning of the New Year in Japan. Input image 1 is the character and rendering reference ONLY: do NOT copy its room, composition, colours or clothes. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy; full body inside the frame.
Light and palette: a clear, fresh NEW YEAR'S morning, vivid but natural blue sky, clean gold-white sunlight. Vermilion (#D9432F) as the single strong accent, with white, light natural wood and pine green. Bright, airy and joyful, never sepia, no crushed blacks and no blown-out whites.
The place: an ordinary, comfortable older Japanese house and its quiet hillside neighbourhood. She wears everyday winter clothes, not a kimono: a plain ivory turtleneck sweater, a long vermilion wool cardigan and dark grey trousers. No snow, no cherry blossom, no autumn leaves, no Christmas decorations, no Mount Fuji, no zodiac animals, no flags. No other people. No clock, no calendar, no screens, no phone, no vehicles, no lettering, numbers or logos anywhere. Do NOT paint steam or floating dust specks; soft light shafts are fine. Hands have five natural fingers; every tool and vessel has a simple, correct shape.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, painterly planes with fine gouache texture, lived-in detail, real depth and coherent perspective, mature gentle faces. No large sparkling anime eyes, no glossy 3D, no photography. No text, borders, watermarks or collage. Full bleed 16:9, high quality.
Scene: about 1 p.m., bright daylight, on the sunny wooden veranda of the same house. The woman, same clothes without the scarf, sits on the LEFT (around x=18% to 38%) on a flat cushion, peeling a mandarin, relaxed smile, eyes lowered to her hands. A plain tea cup and a small basket of mandarins beside her. The dog sleeps stretched out in the sunshine next to her, eyes closed. The centre and RIGHT (around x=42% to 96%) open onto a small garden with one green pine and a very large blue sky.
```

## Suno（v6・Instrumental・歌詞欄は空・240秒・各3回＝6曲）

### A：箏（ポップの旋律）（G major・108）

Style
```text
Koto bright morning pop instrumental. A clear, bright Japanese koto in a modern pop style plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. G major, 108 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, electric piano, oboe, shamisen, electric guitar, trumpet
```

### B：ローズ（電気ピアノ）（C major・104）

Style
```text
Rhodes electric piano bright morning pop instrumental. A warm, bell-like Rhodes electric piano plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. C major, 104 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, oboe, shamisen, electric guitar, trumpet
```

### C：オーボエ（F major・106）

Style
```text
Oboe bright morning pop instrumental. A soft, smiling oboe, never nasal, plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. F major, 106 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, electric piano, shamisen, electric guitar, trumpet
```

### D：三味線（軽やか）（D major・112）

Style
```text
Shamisen bright morning pop instrumental. A light, playful Japanese shamisen in a modern pop style, softly plucked, plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. D major, 112 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, electric piano, oboe, electric guitar, trumpet
```

### E：ジャズギター（丸い音）（B-flat major・106）

Style
```text
Clean jazz guitar bright morning pop instrumental. A round, warm, clean hollow-body jazz guitar plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. B-flat major, 106 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, electric piano, oboe, shamisen, trumpet
```

### F：弱音トランペット（E-flat major・110）

Style
```text
Muted trumpet bright morning pop instrumental. A gentle, sunny muted trumpet plays every melody up front, loud and clear: simple, sunny, hopeful and easy to remember. E-flat major, 110 BPM. This lead carries every melody; piano and guitar never take the lead. Behind it, a light, clean pop band: soft drums with a gentle backbeat, round electric bass, quiet acoustic guitar strumming, sparse piano chords and a few small, quiet koto plucks as decoration. An original melody, not a traditional New Year tune and not a folk song. Bright, crisp, airy top end. Fresh, happy and warm, like the first morning of the year under a clear blue sky. The same cheerful groove all the way through, no breakdowns, no long solos, no dramatic build. It continues in this same way for many minutes. About four minutes, natural gentle ending. For New Year's morning at home. Pure instrumental. No vocals, no humming, no scat, no whistling.
```
Exclude
```text
vocals, singing, humming, scat, human whistling, chanting, choir, spoken words, rap, vocal chops, shouts, crowd, handclaps, cleaning sounds, rain, wind, birds, waves, clock ticking, temple bell, fireworks, field recordings, sleigh bells, christmas, lo-fi, vinyl crackle, dark, sad, melancholy, epic, cinematic, distortion, celtic, bossa nova, shakuhachi, shinobue, taiko, gagaku, enka, haru no umi, saxophone, flute, whistle, recorder, trombone, french horn, euphonium, clarinet, bassoon, organ, harmonica, accordion, melodica, fiddle, violin, viola, cello, string ensemble, pedal steel, harpsichord, steel drums, ukulele, ocarina, banjo, mandolin, harp, celesta, music box, marimba, kalimba, glockenspiel, vibraphone, synth lead, electric piano, oboe, shamisen, electric guitar
```
