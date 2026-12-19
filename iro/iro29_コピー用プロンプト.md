# IRO29「新しいノートの、1ページ目。」コピー用プロンプト（2026-12-20 / Claude）

**★IRO Sounds（Whispers of Japan ではない）。** 設計は `iro/iro29_テーマ設計.md`。Suno は `iro/iro29_Sunoプロンプト.json`。

## 第1段：基準の部屋 S1 を2案（各1回）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/28_冬休みここで取り戻す/開始画像/iro28_S1_案2.png`（人物・犬・絵柄の参照。部屋・構図・色・ベストは真似しない）
保存先：`/Users/ryo/Desktop/BGM/IRO/Study/29_新しいノートの1ページ目/開始画像/iro29_S1_案1.png`・`iro29_S1_案2.png`
検品：16未満3%以下・250以上1%以下。犬は全身が見え、目を開けて伏せている。人物は目を開けて手元を見ている。**ノートは見開きとも白紙**。タイマーを置く無地の壁がある。湯気・光の粒・文字・数字・時計・カレンダーがない。

### 共通（両案の先頭に付ける）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO29, a three-hour Pomodoro study video set on one fresh, clear early morning, when the woman opens a brand-new notebook and begins something new. This first picture is the BASE scene: later pictures will be edits of it, so the room, the window, the table and the furniture must be clear, simple to keep consistent, and fully inside the frame. Input image 1 is the FIRST character and rendering reference, NOT a composition, a room or a colour scheme to copy. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple; a soft off-white ribbed knit sweater worn over a muted teal shirt so the teal collar and cuffs stay clearly visible, navy trousers. NO vest, NO cardigan, NO hoodie, NO bun or tied hair. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy.
Time: about 8 a.m. on a clear, cool morning. Soft, clean, white-gold morning light comes in through the window at a low slant and lies gently on the table and the floor; the room is fresh, airy and tidy, every shape readable, no crushed blacks and no blown-out whites. On the table: in front of her ONE brand-new open notebook whose two pages are completely BLANK cream-white paper, a new pencil, an eraser, a small stack of three closed plain-covered books on the LEFT side, and a plain white ceramic mug (no steam). The rest of the table is clear. The woman holds the pencil just above the first blank page, about to write the first line, looking down at the page with her eyes clearly OPEN (visible irises, not closed, not sleepy) and a small, quiet, hopeful expression; readable face in soft three-quarter view, not looking at the viewer. The dog lies on the floor close to her, within arm's reach, head resting on its forepaws with eyes open and calm, full body and full tail inside the frame; the dog's whole silhouette no wider than about 28% of the picture width.
Palette: warm paper white (#F3EEE3), pale morning gold, soft grey-green shadows and light natural wood; teal is only the character's clothing. No other people. No clock, no calendar, no lettering, no numbers, no sign text, no book titles, no screens, no laptop, no phone. No New Year decorations, no Christmas decorations, no snow, no cherry blossom.
Do NOT paint steam or floating dust specks in the air (they will be added later); soft light shafts are fine.
Leave one calm, plain wall surface (a real painted wall, not empty space) at the position given in the composition, where a large timer will be placed later; nothing on it.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, simplified painterly planes with selective fine gouache texture, sophisticated adult faces, appealing readable shapes, lived-in spatial depth with coherent perspective. Keep faces gentle and mature, no large sparkling anime eyes, no glossy 3D or photography. Keep shadows detailed (no crushed blacks) and bright areas soft (no blown highlights). No lettering, logos, text, borders, watermarks or collage. Full bleed 16:9, high quality. This is a new scene of the SAME woman and SAME adult dog.
```

### 案1：朝の食卓

```text
Composition A — a small, bright dining corner next to an open kitchen. In the LEFT part of the back wall there is a wide window above a low wooden bench (glass around x=6% to 40%, y=12% to 56%) showing a pale clear morning sky and the soft green tops of garden shrubs. A round light-wood dining table stands in the centre-right. The camera stands inside the room at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the table in the RIGHT part of the picture (around x=56% to 76%), turned toward the left in a three-quarter view; her face and eyes clearly visible. Far behind her on the right, a small tidy kitchen shelf with a kettle and a few plain cups. The dog lies on a flat woven rug on the floor in the lower left-middle (around x=22% to 48%), in the soft window light. The upper RIGHT is a plain warm-white plaster wall (around x=70% to 98%, y=3% to 28%) for the timer, nothing on it.
```

### 案2：窓の下の長い机

```text
Composition B — a calm study nook with a long wall-mounted wooden counter desk running under a wide, low window. The window has a simple frame and clear glass (glass around x=36% to 94%, y=10% to 46%) and shows a pale clear morning sky over distant soft rooftops and trees. The camera stands inside the room, at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the counter desk in the RIGHT part of the picture (around x=56% to 76%), turned toward the left in a three-quarter view; her face and eyes clearly visible. On the left wall below the timer area stands a low open bookshelf with a short row of plain books and one small potted plant. The dog lies on a thick cream rug on the floor in the lower left-middle (around x=22% to 48%), in the soft window light. The upper LEFT is a plain warm-white plaster wall (around x=2% to 31%, y=3% to 30%) for the timer, nothing on it.
```

## 第2段：編集3枚と別アングル2枚（Claude が選んだ S1 を基準に）

保存先：同じフォルダの `iro29_S2.png`〜`iro29_S6.png`。S2・S4・S6 は S1 との部屋のずれ2画素以内。

### 編集の共通（S2・S4・S6 の先頭に付ける）

```text
Edit input image 1 (the base early-morning new-notebook scene). This is an EDIT, not a new picture: keep the camera, framing, perspective, the room, the walls, the window frames and their glass areas, the table or desk and its position, the chair, the rug, the plant, the shelf and every piece of furniture at exactly the same pixel positions and the same sizes. Keep the plain timer wall surface empty. Keep the same woman (wavy dark brown bob, amber barrette, off-white ribbed knit sweater over the teal shirt, navy trousers) and the same large adult golden retriever, the same painting style, the same rendering and the same level of detail. Change ONLY what is listed below. Do not add or remove any furniture or objects other than what is listed. Do not paint any steam, any floating dust specks in the air, any snow, birds or vehicles. No lettering, numbers, logos or readable text.
```

### S2：8時半

```text
Changes: It is about half an hour later. The LEFT page of the notebook now has a few lines of faint, unreadable pencil writing near the top; the right page is still blank. One of the closed books now lies open beside the notebook. The woman is writing steadily, eyes open and looking down at the page. The dog is now ASLEEP in the same place: eyes closed, chin resting on its forepaws, body relaxed. Everything else unchanged.
```

### S4：ひと休み（9時半）

```text
Changes: It is about half past nine; the morning light is a little brighter and steeper. The left page of the notebook is now filled with faint, unreadable pencil writing. The woman has paused for a short break: the pencil lies on the notebook, she holds the white mug in both hands near her chest (no steam) and looks out of the window with her eyes open, calm and quietly pleased, shoulders relaxed. The dog is asleep (eyes closed, chin on forepaws). Everything else unchanged.
```

### S6：1ページ目が埋まる（11時前）

```text
Changes: It is close to eleven; clear, full, soft late-morning light. Both pages of the notebook are now filled with faint, unreadable pencil writing and one small simple pencil sketch. The three books are closed and neatly stacked again. The woman has put the pencil down and, with her eyes open, looks down at the finished first pages with a small satisfied smile, one hand resting flat on the page, the other reaching down to rest gently on the dog's head if the dog is within reach (otherwise resting on the table). The dog is awake with calm open eyes, still lying in the same place. Everything else unchanged.
```

### S3：別アングル・ノートの並ぶ棚（参照 S1＋S2）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO29, matching the painting style, the room, the colours and the objects of input images 1 and 2 exactly (they are the same room). A calm, close still life at about 9 a.m.: a simple wooden shelf in the same room holding a short row of old, well-used notebooks with plain coloured spines and slightly curled pages, and, at the end of the row, one clearly empty gap just wide enough for one more notebook. Beside the gap stand a small glass jar with a few pencils and the small potted plant or a small sprig of green in a plain cup. Soft low morning light falls across the spines from one side. No people and no dog in the picture. Do NOT paint steam or floating dust specks. Leave a calm plain wall area in the upper LEFT corner for a timer. No lettering, no numbers, no readable text on the spines, no logos, no screens, no calendar, no clock. Shadows detailed, highlights soft (no blown-out whites). Full bleed 16:9, high quality.
```

### S5：別アングル・廊下から見た部屋（参照 S4）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO29, matching the painting style, the room, the light and the colours of input image 1 exactly (it is the same home). A quiet view at about 10 a.m. from the hallway of the same home, looking through an open wooden doorway into the sunlit room: the plain door frame borders the picture, and beyond it we see the sunlit floor, part of the window, the table or desk with the open notebook on it, and the empty wooden chair pushed back a little. The large adult golden retriever is lying asleep on the floor in the light just inside the doorway, full body visible, eyes closed. No people in the picture. Do NOT paint steam or floating dust specks. Keep a calm plain area of the hallway wall in the upper LEFT corner for a timer. No lettering, no numbers, no logos, no screens, no calendar, no clock. Shadows detailed, highlights soft (no blown-out whites). Full bleed 16:9, high quality.
```

