# IRO27「年内に、終わらせる。」コピー用プロンプト（2026-12-08 / Claude）

**★IRO Sounds（Whispers of Japan ではない）。** 設計は `iro/iro27_テーマ設計.md`。Suno は `iro/iro27_Sunoプロンプト.json`。

## 開始画像（Codex・内蔵の画像生成）

### 第1段：基準の部屋 S1 を2案（各1回）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/26_夜が明けるまで集中する/開始画像/iro26_S1_案1.png`（人物・犬・絵柄の第一参照。構図と部屋は真似しない）
保存先：`/Users/ryo/Desktop/BGM/IRO/Study/27_年内に終わらせる/開始画像/iro27_S1_案1.png`・`iro27_S1_案2.png`
検品：16未満の画素が5%以下、250以上が0.5%以下。犬は全身が見え、目を開けて伏せている。人物は目を**開けて**手元を見ている（こちらを見ない）。窓は四隅まで画面の中。タイマーを置く静かな面がある。湯気・降っている雪・文字・数字・時計がない。

#### 共通（両案の先頭に付ける）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO27, a three-hour Pomodoro study video set on one quiet late night in the last weeks of December, when the woman finishes the year's remaining work while snow slowly begins to fall outside. This first picture is the BASE scene: later pictures will be edits of it, so the room, the window, the desk and the furniture must be clear, simple to keep consistent, and fully inside the frame. Input image 1 is the FIRST character and rendering reference, NOT a composition or a room to copy. Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple; a thick soft oatmeal-cream knitted cardigan worn open over a muted teal shirt so the teal collar and cuffs stay clearly visible, navy trousers. NO hoodie, NO bun or tied hair. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy.
Time: about 9 p.m. on a cold December night. Outside the window the night sky is calm dark slate blue with a few small warm lights of distant windows; it is NOT snowing yet and there is no snow anywhere yet. A small desk lamp is ON, giving a soft warm pool of light on the desk, the woman's hands and face; the rest of the room is in calm cool slate-blue shadow, every shape still readable, no crushed blacks. On the desk: on the LEFT side a tall untidy stack of papers and two thick ring binders waiting to be done, in front of her an open notebook with faint unreadable pencil lines and a short checklist of blank boxes (no readable words), a pencil, a pencil case, and a plain white ceramic mug (no steam). On the wall near the desk hangs a small simple wall calendar showing only its last page: a plain grid of small squares, most of them marked with small pencil X marks, with NO numbers, NO month name and NO letters at all. The woman is working, holding a pencil over the notebook, looking down at the page with her eyes clearly OPEN (visible irises, not closed, not sleepy); readable face in soft three-quarter view, not looking at the viewer. The dog lies close to her, within arm's reach, head resting on its forepaws with eyes open and calm, full body and full tail inside the frame; the dog's whole silhouette no wider than about 28% of the picture width.
Palette: calm slate blue (#5E6B7D) night, warm lamp amber, oatmeal cream and warm wood; teal is only the character's clothing. No other people. No clock, no lettering, no numbers, no sign text, no book titles, no screens, no laptop, no phone. No Christmas decorations, no New Year decorations.
Leave one calm, plain wall surface (a real painted wall, not empty space) at the position given in the composition, where a large timer will be placed later; nothing on it.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, simplified painterly planes with selective fine gouache texture, sophisticated adult faces, appealing readable shapes, lived-in spatial depth with coherent perspective. Keep faces gentle and mature, no large sparkling anime eyes, no glossy 3D or photography. Keep shadows detailed (no crushed blacks) and bright areas soft (no blown highlights). No lettering, logos, text, borders, watermarks or collage. Full bleed 16:9, high quality. This is a new scene of the SAME woman and SAME adult dog.
```

#### 案1：屋根裏部屋の天窓の下の机

```text
Composition A — a cozy attic room under a sloping wooden-beamed roof, plain off-white plaster walls and a light wooden floor. The roof slopes down from the upper right to the left. In the sloping ceiling on the upper RIGHT there is one clear skylight window with a simple wooden frame (glass around x=58% to 86%, y=4% to 26%) showing the dark slate night sky. On the far gable wall in the CENTER there is a small upright window with a simple frame and clear glass (glass around x=42% to 58%, y=18% to 52%) looking out over dark rooftops with a few distant lights. A simple light-oak desk stands under that window. The camera stands inside the room near the left, at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the desk in the RIGHT part of the picture (around x=60% to 80%), turned toward the left in a three-quarter view, writing in the notebook; her face clearly visible and her eyes clearly open. The tall stack of papers and binders stands on the left end of the desk. The small calendar hangs on the wall to the right of the gable window. The dog lies on a soft round rug on the floor in the lower left-middle (around x=26% to 52%), close enough that she could touch its head. The upper LEFT is a plain off-white plaster wall under the low part of the sloping roof (around x=2% to 30%, y=3% to 30%) for the timer, nothing on it.
```

#### 案2：夜の台所のテーブル

```text
Composition B — a small, tidy kitchen-dining room at night. A simple wooden dining table in the middle; behind it on the LEFT, a kitchen counter with a sink and, above the sink, a window with a plain frame and clear glass (glass around x=6% to 36%, y=14% to 50%) showing dark rooftops and the night sky. A kettle and a few jars stand neatly on the counter. The camera stands at the opposite side of the table at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits at the table in the RIGHT part of the picture (around x=54% to 76%), turned toward the left in a three-quarter view, writing in the notebook; her face clearly visible and her eyes clearly open. The tall stack of papers and binders stands at the left end of the table. The small calendar hangs on the wall beside the window. The dog lies curled on the floor at the left of the table, lower middle (around x=28% to 52%), close to her feet. A pendant lamp is NOT used; instead the small desk lamp stands on the table. The upper RIGHT is a plain painted wall with no cupboards (around x=70% to 98%, y=3% to 30%) for the timer, nothing on it.
```

### 第2段：編集3枚と別アングル2枚（第1段で選んだ案を基準に）

基準：第1段で選んだ `iro27_S1_案N.png`（以下 S1）
保存先：同じフォルダに `iro27_S2.png`〜`iro27_S6.png`
★**どの絵にも湯気と、空中を降っている雪を描かない**（計算で重ねる）。積もった雪は描いてよい。窓の外に鳥・車・飛行機を描かない。
検品：S2・S4・S6 は S1 と部屋の位置のずれが2画素以内（Claude が測る）。

#### 編集の共通（S2・S4・S6 の先頭に付ける）

```text
Edit input image 1 (the base late-night study room scene). This is an EDIT, not a new picture: keep the camera, framing, perspective, the room, the walls, the sloping roof, the window frames and their glass areas, the desk (or table) and its position, the chair, the lamp, the rug, the calendar, the counter and every piece of furniture at exactly the same pixel positions and the same sizes. Keep the plain timer wall surface empty. Keep the same woman (wavy dark brown bob, amber barrette, oatmeal-cream cardigan open over the teal shirt, navy trousers) and the same large adult golden retriever, the same painting style, the same rendering and the same level of detail. Change ONLY what is listed below. Do not add or remove any furniture or objects other than what is listed. Do not paint any steam, any falling snowflakes in the air, birds or vehicles. No lettering, numbers, logos or text.
```

#### S2：21時半

```text
Changes: It is about half an hour later, still a clear night with no snow. The stack of papers on the left of the desk is a little lower, and a small neat pile of finished papers lies face down at her right hand. The woman is writing steadily, eyes open and looking down at the page. The dog is now ASLEEP in the same place: eyes closed, chin resting on its forepaws, body relaxed. Everything else unchanged.
```

#### S4：雪が積もり始める（22時半）

```text
Changes: It is later in the night and it has started snowing outside: the rooftops seen through the window now have a thin soft white layer of snow, and a little snow has gathered along the bottom edge of the window frame outside (and on the skylight glass if there is one). Do NOT paint falling snowflakes in the air. The night sky has a soft pale grey-blue glow from the snow clouds. The paper stack on the left is now about half its first height and the finished pile on the right is taller. The woman has paused for a short break: she is peeling a small mandarin orange over a napkin, holding it in both hands, and looking out of the window at the snowy rooftops with her eyes open, calm and quietly pleased. Two or three peeled mandarin segments lie on the napkin. The dog is asleep (eyes closed, chin on forepaws). Everything else unchanged.
```

#### S6：片づいた机（23時半〜24時）

```text
Changes: It is near midnight. Outside, the rooftops are now covered with a soft thick layer of snow that glows gently in the dark, and snow has piled along the window frame (and on the skylight glass if there is one). Do NOT paint falling snowflakes in the air. The tall stack of papers is GONE: the two ring binders now stand closed and upright at the back of the desk, and a neat finished pile of papers lies squared at the corner. The notebook is open at the short checklist and the woman is putting a small tick in the last box with the pencil, her eyes open, shoulders relaxed, a small satisfied smile. The white mug is beside the notebook, with a few mandarin peels on a small plate. The desk lamp is still ON. The dog is asleep in the same place. Everything else unchanged.
```

#### S3：別アングル・部屋の入口から引き（新しい絵）

参照画像1：S1、参照画像2：S4（部屋・窓・色・雪の量を合わせる）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO27, matching the painting style, the woman, the dog, the room, the window and the desk objects of input images 1 and 2 exactly (they are the same room). A calm wide view of the whole room at about 10 p.m., seen from its doorway: the frame of the half-open wooden door runs down the left and right edges of the picture, and through it we see the warm pool of the desk lamp, the woman sitting at the desk with her back to us (wavy dark brown bob, amber barrette, oatmeal-cream cardigan; her face is NOT visible), the stack of papers, and the large golden retriever asleep on the rug. Through the window the rooftops have only the very first faint dusting of white snow. Do NOT paint falling snowflakes in the air. The near part of the room around the doorway is in soft cool slate-blue shadow with every shape readable. Leave a calm plain area of wall in one upper corner for a timer. No steam, no birds, no lettering, no numbers, no readable text, no logos, no screens. Full bleed 16:9, high quality.
```

#### S5：別アングル・天窓を見上げる（新しい絵）

参照画像1：S4（天窓・色・雪の量を合わせる）。★案2（台所）を選んだ場合は「skylight」を「the window above the sink」に替え、見上げる角度を浅くする。

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO27, matching the painting style, the room and the colours of input image 1 exactly. A quiet view looking up from the desk at about 11 p.m. at the skylight in the sloping wooden-beamed roof: the skylight glass fills the middle of the picture, with soft white snow gathered thickly along its lower frame and a thin layer of snow resting on the glass, through which the night sky glows a soft pale grey-blue. The warm amber light of the desk lamp from below catches the edge of the wooden frame and the beams, against the cool slate-blue of the night. No people and no dog in the picture. Do NOT paint falling snowflakes in the air (they will be added later); only the snow resting on the glass and frame. Keep a calm plain area of the sloping plaster ceiling in one upper corner for a timer. No lettering, no numbers, no logos. Shadows detailed, highlights soft. Full bleed 16:9, high quality.
```
