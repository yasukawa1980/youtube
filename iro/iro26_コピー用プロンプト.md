# IRO26「夜が明けるまで、集中する。」コピー用プロンプト（2026-11-29 / Claude）

**★IRO Sounds（Whispers of Japan ではない）。** 設計は `iro/iro26_テーマ設計.md`。Suno は `iro/iro26_Sunoプロンプト.json`。

## 開始画像（Codex・内蔵の画像生成）

### 第1段：基準の部屋 S1 を2案（各1回）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/25_雪が積もるまで集中する/開始画像/iro25_S1_案1.png`（人物・犬・絵柄の第一参照。構図と部屋は真似しない）
保存先：`/Users/ryo/Desktop/BGM/IRO/Study/26_夜が明けるまで集中する/開始画像/iro26_S1_案1.png`・`iro26_S1_案2.png`
検品：16未満の画素が5%以下、250以上が0.5%以下。犬は全身が見え、目を開けて伏せている。人物は目を**開けて**手元を見ている（こちらを見ない）。窓は四隅まで画面の中。タイマーを置く静かな面がある。湯気・文字・時計がない。

#### 共通（両案の先頭に付ける）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO26, a three-hour Pomodoro study video in which the same small room is shown from the dark hours before dawn until the morning sun comes in. This first picture is the BASE scene: later pictures will be edits of it, so the room, the window, the desk and the furniture must be clear, simple to keep consistent, and fully inside the frame. Input image 1 is the FIRST character and rendering reference, NOT a composition or a room to copy. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple; a soft heather-grey hoodie (hood down) worn open over a muted teal shirt so the teal collar and cuffs stay clearly visible, navy trousers. NO bun or tied hair. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy.
Time: about 4 a.m. on a cold December morning, still fully night. Outside the window the sky is deep indigo, with scattered small warm lights of distant windows and street lamps, no sign of dawn yet. A small desk lamp is ON, giving a soft warm pool of light on the desk, the woman's hands and face; the rest of the room is in calm cool indigo shadow, every shape still readable, no crushed blacks. On the desk: an open notebook with faint unreadable pencil lines, an open workbook, a small ring of plain index cards, a pencil case, and a plain white ceramic mug (no steam). The woman is studying, holding a pencil over the notebook, looking down at the page with her eyes clearly OPEN (visible irises, not closed, not sleepy); readable face in soft three-quarter view, not looking at the viewer. The dog lies close to her, within arm's reach, head resting on its forepaws with eyes open and calm, full body and full tail inside the frame; the dog's whole silhouette no wider than about 28% of the picture width.
Palette: deep indigo night, soft mauve (#9C82A0) and warm lamp amber, cream and warm wood; teal is only the character's clothing. No other people. No clock, no calendar, no lettering, no sign text, no book titles, no screens, no phone.
Leave one calm, plain wall surface (a real painted wall, not empty space) at the position given in the composition, where a large timer will be placed later; nothing on it.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, simplified painterly planes with selective fine gouache texture, sophisticated adult faces, appealing readable shapes, lived-in spatial depth with coherent perspective. Keep faces gentle and mature, no large sparkling anime eyes, no glossy 3D or photography. Keep shadows detailed (no crushed blacks) and bright areas soft (no blown highlights). No lettering, logos, text, borders, watermarks or collage. Full bleed 16:9, high quality. This is a new scene of the SAME woman and SAME adult dog.
```

#### 案1：高い階の窓辺の机

```text
Composition A — a small Western-style room high up in an apartment building, plain off-white walls and a light wooden floor. A large waist-high window with a simple thin frame and clear glass fills the CENTER and RIGHT of the back wall (glass around x=38% to 92%, y=14% to 62%), looking out over a wide quiet town of low rooftops and, far away, the soft line of distant hills at the horizon (the horizon line around y=48%), so that the dawn sky will be clearly visible later. A simple light-oak desk stands along the window. The camera stands inside the room behind and to the left at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the desk in the LEFT part of the picture (around x=16% to 36%), turned toward the right in a three-quarter view toward the window, writing in the notebook; her face clearly visible and her eyes clearly open. The dog lies on a soft round rug on the floor at the right of her chair, in the lower middle (around x=36% to 62%), close enough that she could touch its head. The upper LEFT is a plain off-white wall for the timer (around x=2% to 30%, y=3% to 30%), nothing on it.
```

#### 案2：早朝の台所のテーブル

```text
Composition B — a small, tidy kitchen-dining room. A simple wooden dining table in the middle; behind it on the LEFT, a kitchen counter with a sink and, above the sink, an east-facing window with a plain frame and clear glass (glass around x=6% to 36%, y=14% to 50%) showing low rooftops and the sky. A kettle and a few jars stand neatly on the counter. The camera stands at the opposite side of the table at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits at the table in the RIGHT part of the picture (around x=54% to 76%), turned toward the left in a three-quarter view, writing in the notebook; her face clearly visible and her eyes clearly open. The dog lies curled on the floor at the left of the table, lower middle (around x=28% to 52%), close to her feet. A pendant lamp is NOT used; instead the small desk lamp stands on the table. The upper RIGHT is a plain painted wall with no cupboards (around x=70% to 98%, y=3% to 30%) for the timer, nothing on it.
```

### 第2段：編集3枚と別アングル2枚（第1段で選んだ案を基準に）

基準：第1段で選んだ `iro26_S1_案N.png`（以下 S1）
保存先：同じフォルダに `iro26_S2.png`〜`iro26_S6.png`
★**どの絵にも湯気を描かない。** 窓の外に鳥・車・飛行機を描かない。
検品：S2・S4・S6 は S1 と部屋の位置のずれが2画素以内（Claude が測る）。

#### 編集の共通（S2・S4・S6 の先頭に付ける）

```text
Edit input image 1 (the base study room scene). This is an EDIT, not a new picture: keep the camera, framing, perspective, the room, the walls, the window frame and its glass area, the desk (or table) and its position, the chair, the lamp, the rug, the counter and every piece of furniture at exactly the same pixel positions and the same sizes. Keep the plain timer wall surface empty. Keep the same woman (wavy dark brown bob, amber barrette, heather-grey hoodie open over the teal shirt, navy trousers) and the same large adult golden retriever, the same painting style, the same rendering and the same level of detail. Change ONLY what is listed below. Do not add or remove any furniture or objects other than what is listed. Do not paint any steam, birds or vehicles. No lettering, logos or text.
```

#### S2：まだ夜（4時半）

```text
Changes: It is about half an hour later, still night. The sky outside is the same deep indigo, with slightly fewer distant lights. The woman is now working through the open workbook with the pencil, eyes open and looking down at the page. The dog is now ASLEEP in the same place: eyes closed, chin resting on its forepaws, body relaxed. Everything else unchanged.
```

#### S4：朝焼け（5時半）

```text
Changes: It is now dawn. Outside the window the sky glows with a soft gradient of mauve, lilac and pale peach near the horizon, with a few thin quiet clouds lit pink from below; the distant town lights are mostly out and the rooftops are softly visible in cool blue. The desk lamp is still ON but its light is now gentler against the brighter window; the room is filled with soft cool lilac light, no crushed blacks. The woman holds the white mug in both hands and looks out of the window with her eyes open, calm and quietly pleased, taking a breath. The dog is asleep (eyes closed, chin on forepaws). Everything else unchanged.
```

#### S6：朝日が差し込む（6時半）

```text
Changes: It is now morning. The low winter sun has just risen above the distant horizon (a soft, not blinding, warm golden disc), the sky is clear pale morning blue near the top and warm gold near the horizon, and warm long beams of sunlight come in through the window across the desk, the floor and the sleeping dog, casting long soft window-frame shadows. The desk lamp is now OFF. The woman stretches one arm up lightly while still looking down at the workbook with her eyes open, fresh and focused. A small plate with a half-eaten slice of toast sits beside the mug. The dog is asleep in the warm patch of sunlight in the same place. Bright areas stay soft, no blown highlights. Everything else unchanged.
```

#### S3：別アングル・肩越し（新しい絵）

参照画像1：S1、参照画像2：S4（部屋・窓・色を合わせる）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO26, matching the painting style, the woman, the room, the window and the desk objects of input images 1 and 2 exactly (they are the same room). A calm view from just behind and above the woman's right shoulder at about 5 a.m.: we see the back of her wavy dark brown bob with the amber barrette, the heather-grey hoodie on her shoulders, her right hand writing in the notebook under the warm desk lamp, the open workbook and the white mug; her face is NOT visible. Beyond the desk, the window fills much of the picture: the town is still dark with a few small lights, and just above the distant horizon the sky has begun to pale into the faintest cool lilac line, the upper sky still deep indigo. Leave a calm plain area of wall in one upper corner for a timer. Warm lamp light against cool indigo, no crushed blacks. No steam, no birds, no lettering, no readable text, no logos, no screens. Full bleed 16:9, high quality.
```

#### S5：別アングル・机の真上から（新しい絵）

参照画像1：S4（机の物・色を合わせる）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO26, matching the painting style and the desk objects of input image 1 exactly. A flat-lay view looking straight down from above onto the light-oak desk at about 6 a.m.: the open notebook with faint unreadable pencil lines, the open workbook, the small ring of plain index cards, a pencil, the plain white mug (no steam) and a small plate with a slice of toast. The woman's two hands are in the picture — one holding the pencil over the notebook, one resting by the mug — with the teal shirt cuffs showing under the heather-grey hoodie sleeves; her face is not in the picture. Soft early morning light falls across the desk from one side in two gentle long diagonal beams through the window frame, warm mauve-gold on the lit parts and cool lilac in the shade. Keep a calm plain area of the desk in the upper right empty for a timer. No steam, no lettering, no readable text, no logos, no screens, no phone. Shadows detailed, highlights soft. Full bleed 16:9, high quality.
```
