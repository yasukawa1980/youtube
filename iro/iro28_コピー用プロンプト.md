# IRO28「冬休み、ここで取り戻す。」コピー用プロンプト（2026-12-16 / Claude）

**★IRO Sounds（Whispers of Japan ではない）。** 設計は `iro/iro28_テーマ設計.md`。Suno は `iro/iro28_Sunoプロンプト.json`。

## 開始画像（Codex・内蔵の画像生成）

### 第1段：基準の部屋 S1 を2案（各1回）

参照画像1：`/Users/ryo/Desktop/BGM/IRO/Study/27_年内に終わらせる/開始画像/iro27_S1_案1.png`（人物・犬・絵柄の第一参照。構図・部屋・夜の色は真似しない）
保存先：`/Users/ryo/Desktop/BGM/IRO/Study/28_冬休みここで取り戻す/開始画像/iro28_S1_案1.png`・`iro28_S1_案2.png`
検品：16未満の画素が3%以下、**250以上が1%以下**。犬は全身が見え、目を開けて伏せている。人物は目を**開けて**手元を見ている（こちらを見ない）。窓は四隅まで画面の中。タイマーを置く静かな面がある。湯気・空中に浮かぶ光の粒・雪・文字・数字・時計がない。

#### 共通（両案の先頭に付ける）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO28, a three-hour Pomodoro study video set on one bright, sunny late-morning during the winter holidays, when the woman catches up on her studies at home. This first picture is the BASE scene: later pictures will be edits of it, so the room, the window, the desk and the furniture must be clear, simple to keep consistent, and fully inside the frame. Input image 1 is the FIRST character and rendering reference, NOT a composition, a room or a colour scheme to copy (it is a night scene; this one is a bright day). Preserve the recognizable same adult woman around 30: slightly angular face, natural brown eyes, expressive eyebrows, chin-length wavy dark brown bob and small rectangular amber barrette at her left temple; a soft light-grey knitted sweater vest worn over a muted teal shirt so the teal collar and sleeves stay clearly visible, navy trousers. NO cardigan, NO hoodie, NO bun or tied hair. Preserve the same LARGE adult golden retriever: broad light muzzle, heavy soft ears, honey coat, substantial paws, NOT a puppy.
Time: about 10 a.m. on a clear, cold winter day. Outside the window there is a clear pale-blue winter sky, bare trees and a small garden with a little white frost left in the shade; there is NO snow anywhere. Low winter sunlight streams in at a slant through the window, drawing soft, clearly visible warm shafts of light and long, gentle patches of sunlight on the floor and the desk; the room is bright, warm and airy, every shape readable, no crushed blacks and no blown-out whites. On the desk: on the LEFT side a tall stack of textbooks and workbooks waiting to be done, in front of her an open workbook and a notebook with faint unreadable pencil lines and a short checklist of blank boxes (no readable words), a pencil, an eraser, a pencil case, and a plain white ceramic mug (no steam). On the wall near the desk hangs a small simple wall calendar: a plain grid of small squares, a few of them marked with small pencil circles, with NO numbers, NO month name and NO letters at all. The woman is studying, holding a pencil over the notebook, looking down at the page with her eyes clearly OPEN (visible irises, not closed, not sleepy); readable face in soft three-quarter view, not looking at the viewer. The dog lies in a warm patch of sunlight on the floor close to her, within arm's reach, head resting on its forepaws with eyes open and calm, full body and full tail inside the frame; the dog's whole silhouette no wider than about 28% of the picture width.
Palette: warm apricot sunlight (#EDB27E), clear pale winter-sky blue, cream walls and warm light wood; teal is only the character's clothing. No other people. No clock, no lettering, no numbers, no sign text, no book titles, no screens, no laptop, no phone. No Christmas decorations, no New Year decorations, no snow.
Do NOT paint steam or floating dust specks in the air (they will be added later); the light shafts themselves are fine.
Leave one calm, plain wall surface (a real painted wall, not empty space) at the position given in the composition, where a large timer will be placed later; nothing on it.
Match the reference's warm hand-drawn animated-feature illustration: expressive restrained contours, simplified painterly planes with selective fine gouache texture, sophisticated adult faces, appealing readable shapes, lived-in spatial depth with coherent perspective. Keep faces gentle and mature, no large sparkling anime eyes, no glossy 3D or photography. Keep shadows detailed (no crushed blacks) and bright areas soft (no blown highlights). No lettering, logos, text, borders, watermarks or collage. Full bleed 16:9, high quality. This is a new scene of the SAME woman and SAME adult dog.
```

#### 案1：日の差すリビングの掃き出し窓のそばの机

```text
Composition A — a calm, bright living room with cream plaster walls and a light oak floor. On the LEFT half of the back wall there is a large sliding glass door to a small garden, with a simple light frame and clear glass (glass around x=8% to 44%, y=10% to 74%), through which the low winter sun streams in at a slant toward the lower right. A simple light-oak desk stands against the back wall just to the right of the glass door, its left end close to the window. The camera stands inside the room at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the desk in the RIGHT part of the picture (around x=58% to 78%), turned toward the left in a three-quarter view, writing in the notebook; her face clearly visible and her eyes clearly open. The tall stack of textbooks stands on the left end of the desk. The small calendar hangs on the wall above the right end of the desk. The dog lies on the floor in the lower left-middle (around x=26% to 52%) inside a long warm patch of sunlight cast by the glass door, close enough that she could touch its head. A small potted green plant stands on the floor by the glass door. The upper RIGHT is a plain cream plaster wall (around x=72% to 98%, y=3% to 28%) for the timer, nothing on it.
```

#### 案2：実家の自分の部屋の学習机

```text
Composition B — her old bedroom at her parents' house, visited for the winter holidays: a small, cozy room with pale wallpaper-free cream walls and a light wooden floor. In the CENTER of the back wall there is a shallow bay window with a wide wooden window sill and a simple frame with clear glass (glass around x=34% to 64%, y=12% to 52%), showing the clear pale-blue winter sky, bare tree branches and the roofs of quiet neighbouring houses. An old, well-kept wooden study desk with a small built-in bookshelf on top stands in front of the bay window. A small potted plant sits on the window sill. The camera stands inside the room near the left, at seated eye level, at a gentle diagonal, medium-wide, completely still. The woman sits on a wooden chair at the desk in the RIGHT part of the picture (around x=58% to 78%), turned toward the left in a three-quarter view, writing in the notebook; her face clearly visible and her eyes clearly open. Low winter sunlight comes through the bay window at a slant toward the lower left, laying a warm patch of light on the floor. The tall stack of textbooks stands on the left end of the desk. The small calendar hangs on the wall to the right of the bay window. The dog lies on a soft round rug in that patch of sunlight on the floor in the lower left-middle (around x=24% to 50%), close enough that she could touch its head. The upper LEFT is a plain cream plaster wall (around x=2% to 30%, y=3% to 30%) for the timer, nothing on it.
```

### 第2段：編集3枚と別アングル2枚（第1段で選んだ案を基準に）

基準：第1段で選んだ `iro28_S1_案N.png`（以下 S1）
保存先：同じフォルダに `iro28_S2.png`〜`iro28_S6.png`
★**どの絵にも湯気と、空中に浮かぶ光の粒（ほこり）と、雪を描かない**（計算で重ねる）。窓の外に鳥・車・飛行機を描かない。
検品：S2・S4・S6 は S1 と部屋の位置のずれが2画素以内（Claude が測る）。16未満3%以下・250以上1%以下。

#### 編集の共通（S2・S4・S6 の先頭に付ける）

```text
Edit input image 1 (the base sunny winter-holiday study room scene). This is an EDIT, not a new picture: keep the camera, framing, perspective, the room, the walls, the window frames and their glass areas, the desk and its position, the chair, the rug, the plant, the calendar and every piece of furniture at exactly the same pixel positions and the same sizes. Keep the plain timer wall surface empty. Keep the same woman (wavy dark brown bob, amber barrette, light-grey knitted sweater vest over the teal shirt, navy trousers) and the same large adult golden retriever, the same painting style, the same rendering and the same level of detail. Change ONLY what is listed below. Do not add or remove any furniture or objects other than what is listed. Do not paint any steam, any floating dust specks in the air, any snow, birds or vehicles. No lettering, numbers, logos or text.
```

#### S2：10時半

```text
Changes: It is about half an hour later, the same clear sunny winter morning. The stack of textbooks on the left of the desk is a little lower, and two finished workbooks lie closed and squared at her right hand. The woman is writing steadily, eyes open and looking down at the page. The dog is now ASLEEP in the same patch of sunlight: eyes closed, chin resting on its forepaws, body relaxed. Everything else unchanged.
```

#### S4：ココアの休憩（11時半）

```text
Changes: It is late morning; the sun is a little higher, so the slanting light shafts are slightly steeper and the patch of sunlight on the floor is a little shorter. The stack of textbooks on the left is now about half its first height and the finished pile on her right is taller. The woman has paused for a short break: she holds the white mug in both hands near her chest (it now holds cocoa; no steam) and looks out of the window at the clear blue sky with her eyes open, calm and quietly pleased, shoulders relaxed. The dog is asleep (eyes closed, chin on forepaws). Everything else unchanged.
```

#### S6：片づいた机（12時半〜13時）

```text
Changes: It is just after noon; the sun is at its highest for a winter day, so the light shafts are steeper and the patch of sunlight on the floor is shorter and closer to the window. The tall stack of textbooks is GONE: the books now stand closed and upright in a neat row at the back of the desk (or on the desk's shelf), and the finished workbooks lie squared at the corner. The notebook is open at the short checklist and the woman has just put a small tick in the last box; she is stretching both arms up over her head with a small satisfied smile, eyes open. The white mug is beside the notebook, and a small plate with two rice balls wrapped in plain paper waits at the edge of the desk for lunch. The dog is asleep in the same place. Everything else unchanged.
```

#### S3：別アングル・窓辺の静物（新しい絵）

参照画像1：S1、参照画像2：S2（部屋・窓・机の上の物・色を合わせる）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO28, matching the painting style, the room, the window and the desk objects of input images 1 and 2 exactly (they are the same room). A calm close still life at about 11 a.m. on the sunlit end of the desk by the window: the white mug, the open notebook with faint unreadable pencil lines and a checklist of small boxes (no readable words), the pencil, the eraser, a few stacked workbooks, and the small potted green plant, all bathed in warm low winter sunlight; the shadow of the window frame falls across the desk in soft clean lines, and through the glass we see a little of the clear pale-blue winter sky and bare branches. No people and no dog in the picture. Do NOT paint steam or floating dust specks in the air (they will be added later); soft light shafts are fine. Leave a calm plain area (wall or sky-free window frame area) in one upper corner for a timer. No snow, no birds, no lettering, no numbers, no readable text, no logos, no screens. Shadows detailed, highlights soft (no blown-out whites). Full bleed 16:9, high quality.
```

#### S5：別アングル・窓から見た冬晴れ（新しい絵）

参照画像1：S4（窓・色・光を合わせる）

```text
Use case: illustration-story. Create one polished 16:9 landscape illustration for IRO Sounds IRO28, matching the painting style, the window and the colours of input image 1 exactly. A quiet view at noon from inside the same room looking straight out through the window: the wooden window frame borders the picture, and through the clear glass we see a high, clear pale-blue winter sky with a few thin soft clouds, the bare branches of a garden tree with a little white frost still in the shade, and beyond it the calm roofs of neighbouring houses and, far away, a soft blue line of hills. Warm sunlight catches the inner edge of the window frame and the window sill, where the small potted plant and the white mug stand. No people and no dog in the picture. No snow, no birds, no vehicles, no planes. Do NOT paint floating dust specks or steam. Keep a calm plain area of sky or wall in one upper corner for a timer. No lettering, no numbers, no logos. Shadows detailed, highlights soft (no blown-out whites). Full bleed 16:9, high quality.
```
