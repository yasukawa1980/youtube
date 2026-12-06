# Quiet Origins 第20話「東方の三博士は本当に三人の王だったのか」：テーマ設計と台本 v01（2026-12-06 Claude）

管理ID：`wom20`（神話シリーズ第20話。エピソードのフォルダは制作依頼のときに `episodes/EP020_ThreeKings/` を作る）。状態：**v01 本人了承（2026-12-06「推奨どおりでOK」：題は案A、章立てそのまま、公開12/18（金）18:00・予備12/22）。[素材探し依頼](wom20_素材探し依頼_20261206.md)をCodexへ渡した。** 12/6、Codexの[原典照合](research/wom20_原典訳文_20261206.md)と[素材候補](wom20_素材候補_20261206.md)（PD・CC0・原寸28点、ESD-02の原寸SHA-256はClaudeが全件再計算して一致）を反映して**v02**にした。下の「結論の見込み」「サムネ（v01）」「素材の割り当て（v01）」「台本v01」はv01の記録として残す。**正は「台本 v02」以降。** **v02 本人了承（2026-12-07「v02と案AでOK」：台本v02、サムネ案A M01-C）。台本JSON（`episodes/EP020_ThreeKings/records/content*.json`）と[制作依頼](wom20_制作依頼_20261207.md)を作成。** 下の史実はClaudeの知識による下書きで、「要照合」はCodexの原典照合で確かめる。音声・映像は未制作。

- 本人（12/5）「次作をお願いします」→ QO第20話を選択 → 題材3案（三博士・ヤドリギのキス・ユニコーン、[題材候補](wom20_題材候補_20261205.md)）から **東方の三博士** を選択（推奨どおり）。
- 公開は **12/18（金）18:00**（QOの本編は火・金18時）。間に合わなければ **12/22（火）18:00**。

## なぜこの題材か

- **時期に合う**：12/18公開、ショートは12/19〜24でクリスマス直前に出る。
- **型**：第15話 二説比較／16 変遷／17 点検／18 変遷／19 二説比較 → 第20話は**点検型**（よく知られた像を、項目ごとに原文と照らす）。
- **地域**：ギリシャ（16）→エジプト（17）→北欧（18）→日本（19）→ 第20話は中東〜地中海・中世ヨーロッパ。
- **答えを原文1か所で確かめられる**：『マタイによる福音書』2章1〜12節。短く、全文を画面に出せる。
- **素材が多い**：千年以上「三王礼拝」が描かれ、2人・3人・4人の絵、冠のない博士と冠をかぶった王を絵で並べられる。

## この回の型：点検型（よく知られた像を、項目ごとに確かめる）

| | 第17話（点検・エジプトの猫） | 第20話（点検・三博士） |
|---|---|---|
| 章の立て方 | 通説→項目ごとに確かめる→結び | **問い→マタイ2章に書いてあること→「三人」「王」「名前」がどこから来たか→点検表→結び** |
| 画面 | — | **点検表**（`THREE?`／`KINGS?`／`NAMES?`）を章ごとに一つずつ埋め、最後に並べる。各行に「書かれていない／いつ・どこから」 |
| サムネ | — | **三王礼拝の絵の、冠をかぶった王たち＋大きな字 `THREE KINGS?`**（下のサムネ案） |

## 狙い

- 題の案（本人が決める）：
  - **案A（推奨）**：*Were There Really Three Kings at the Nativity?*／東方の三博士は、本当に三人の王だったのか
  - 案B：*The Bible Never Says "Three Kings"*／聖書は「三人の王」とは書いていない
  - 推奨の理由：問いの形で、冒頭の1文に題の問いをそのまま言える（11/20からの台本の決まり）。「three kings」「nativity」は検索で打たれる言い方に近い。案Bは答えを先に言ってしまう。
- 結論の見込み（下書き。照合後にv02で直す）：
  1. **マタイ2章は「東から来た博士たち（magoi）」とだけ書く。** 人数も、王であることも、名前も書かれていない。贈り物は黄金・乳香・没薬の三つ。星に導かれ、ヘロデ王に会い、幼子のいる「家」に入り、別の道で帰った。
  2. **「三人」は贈り物の数からの推測。** 3世紀のオリゲネスに三人とする早い例がある（要照合：『創世記講話』14）。ローマのカタコンベの壁画には**二人や四人**の例もある（要照合：ペトルスとマルケリヌスのカタコンベ＝二人、ドミティラのカタコンベ＝四人）。シリアの伝承には十二人とするものもある（要照合）。
  3. **「王」は旧約の詩と結び付けた解釈。** 詩編72編10〜11節（王たちが贈り物を携えて来る）、イザヤ書60章3・6節（王たちが光に向かって来る、黄金と乳香）。テルトゥリアヌス（2〜3世紀）が「東方では博士はほとんど王のように扱われた」と書いた（要照合：『マルキオン反駁』3.13）。絵の中で博士が冠をかぶるのは中世から（要照合：いつごろからか）。
  4. **名前（カスパール・メルキオール・バルタザール）は6世紀以降。** ラヴェンナのサンタポリナーレ・ヌオーヴォのモザイク（6世紀）に名前が書かれている（要照合：銘が当初のものか、19世紀の修復か）。ラテン語の年代記『エクスケルプタ・ラティナ・バルバリ』に Bithisarea・Melichior・Gathaspa（要照合：成立年代と綴り）。
  5. **その後**：1164年に「三王の遺骨」がミラノからケルンへ移され、ケルン大聖堂の三王の聖遺物箱（12〜13世紀）ができる（要照合）。15世紀ごろから、三人を若者・壮年・老人や、三つの大陸の王として描くようになる（要照合）。
  6. **結び**：福音書が書いたのは、名もない旅人たち。人数と冠と名前は、何百年もかけて、絵と物語が与えた。
- 尺（v01）：**英語541語・日本語1,534字**（下の「尺」に数えた値）。第19話の実測（英710語で5分17秒）の速さなら**約4分**。本編は6分に合わせない（本人指定）。
- 冒頭の1文で題の問いを言う。

### 公開日の照合（2026-12-06、リポジトリの記録だけ。**Studioの画面では未照合**＝予約時に必ず確認する）

| 日 | QO本編 | QOショート | メモ |
|---|---|---|---|
| 12/15（火） | 第19話 18:00（予約済み） | — | |
| 12/16（水） | — | 第19話 B1 12:00 | |
| 12/17（木） | — | 第19話 B2 12:00 | |
| **12/18（金）** | **第20話 18:00（案）** | — | 本編1本 |
| 12/19（土） | — | 第19話 B3 12:00／第20話ショート1本目（案） | 本編なし＝3本まで |
| 12/20〜24 | — | 第20話のショート残り（案） | クリスマス前に出し切る |

- **制作の目安**：v01の了承 12/6、Codexの照合と素材 12/6〜7、台本v02 12/7〜8、台本JSONと制作依頼 12/8、確認版v01 12/10〜11、Claude確認と本人試聴 12/11〜12、**予約 12/17中**。遅れたら12/22へ回す。

## 注意して扱う点

- **信仰の当否は言わない。** 言うのは「どの本に何と書いてあるか」と「いつ・誰がそう描いたか」だけ。降誕の出来事そのものが史実かどうかには触れない。からかう言い方をしない（「聖書の間違い」「嘘」などの言葉を使わない）。
- **聖書の引用は、権利の切れた訳と原文で。** 英語は欽定訳（KJV、1611）またはドゥエ・リームズ訳。日本語は台本の地の文で言い換え、現代の日本語訳を引用しない（新共同訳などは権利あり）。原文はギリシャ語。
- **言い切るのは原文・記録で確かめたことだけ。** 特に：オリゲネスの「三人」の箇所、カタコンベの壁画の人数と年代、テルトゥリアヌスの言い方、ラヴェンナのモザイクの名前の銘（修復の有無）、『エクスケルプタ・ラティナ・バルバリ』の年代と綴り、冠の描き始め、ケルンへの移送の年。
- 「博士たちは馬小屋に来なかった」（マタイは「家」と書く）は**一文だけ**、言い切らずに触れる（ルカの羊飼いの場面と混ぜて描かれてきた、と言う程度）。ラクダも福音書には出ない（記録だけ。台本には入れない）。
- **現代の写真・映像を使わない**：現代の教会・祭り（公現祭のパレード、ケルン大聖堂の現代写真）、映画の場面は出さない。
- **AIで人物・場面を作らない。** AI映像は使わない。
- **第1〜19話・絵画01・02で使った作品は使わない。** 特に第12話（サンタ）・第15話（12月25日）の降誕・礼拝の絵。第15話の候補に NGA の *The Adoration of the Magi*（artworks/24、41581）がある＝使っていたら除く。
- **読み**：magi（MAY-jye）、Matthew、Herod、frankincense、myrrh、Origen、Tertullian、Ravenna、Sant'Apollinare Nuovo、Caspar／Gaspar、Melchior、Balthazar、Cologne、Epiphany。日本語は、博士（はかせ）、マギ、乳香（にゅうこう）、没薬（もつやく）、ヘロデ、オリゲネス、テルトゥリアヌス、ラヴェンナ、カスパール・メルキオール・バルタザール、ケルン、公現祭。

## 台本 v02 で変えたこと（2026-12-06 Claude・Codexの原典照合を反映）

| 段落 | v01 | v02 | 根拠（[原典照合](research/wom20_原典訳文_20261206.md)） |
|---|---|---|---|
| P03 | 変更なし | — | マタイ2:1–12。エラスムス1516年刊本 p.3–4（UB Basel、PDM）で「μάγοι ἀπὸ ἀνατολῶν」「εἰς τὴν οἰκίαν（家へ）」、三つの品、別の道を確認。降誕のときのマギの訪問を語るのはマタイだけ（照合1） |
| P04 | 「ギリシャの書き手がペルシアの祭司と星を読む人に使った語」 | **ヘロドトスには夢を解くマギが出てくる。この旅人たちについてマタイが語るのは、星を見たということ** | ヘロドトス1.107–108。ヘロドトスに星占いの仕事は出てこない（照合2） |
| P05 | 「たぶん贈り物から」「オリゲネスは三人と述べた」「画家たちは確信がなかった」 | 三つの品から三人の贈り手が**想像されたのかもしれない**。オリゲネスは**マギを『創世記』の三人の訪問者に重ねた**。ローマの壁画では**二人・三人・四人**。十二人は**13世紀のシリア語の書物**に | オリゲネス『創世記講話』14.3は人数を数える文ではなく類型の比較。ガルッチ図版で二人（ペトルスとマルケリヌス）・四人（ドミティラ）を目視。『蜂の書』39章（照合3） |
| P06 | 「イザヤでは王たちが黄金と乳香を携えて」「東方では博士はほとんど王のように扱われた」「帽子が冠に変わった」 | イザヤでは**王たちが光に向かい、シェバの人々が**黄金と乳香を携える。**テルトゥリアヌスはマギを詩編の贈り物をする王たちと結び付けた**。**10世紀には冠をかぶったマギの絵がある** | イザヤ60:3・6、『マルキオン反駁』III.13（fere を「ほとんど」と言い切らない）、『聖エセルウォルド祝祷書』963–984年（照合4） |
| P07 | 「福音書からおよそ500年後、ラテン語の年代記とラヴェンナのモザイクに」 | **何世紀ものちに**、ラテン語の年代記が三つの名を挙げる（綴りは今と違う）。**今のモザイクにも三つの名があるが、モザイクは何度も修復されている**。9世紀の書き手もモザイクを説明しながら三人の名を挙げた | 年代記の写本は8世紀後半、もとのギリシャ語年代記は5〜6世紀の推定。モザイクは561–568年、19世紀の修復あり。アグネルス§88（照合5）。「500年」は二つの資料を同じ年に扱うので使わない |
| P08 | 「遺骨がケルンへ運ばれた」「若者・壮年・老人、のちに三つの地域」 | **1164年**、三王のものとして**崇敬された遺骨**がミラノからケルンへ。黄金の聖遺物箱。年齢の違いを描くようになり、**中世の終わりにはヨーロッパ・アジア・アフリカの王**として描く画家も | ケルン大聖堂の解説、ベーダに帰された文書（老人・若者・色の濃いひげの人）、Getty（照合6）。「壮年」は原文にないので言わない |
| P09 | 「名前？　およそ500年後に加わった」 | 「名前？　何世紀ものちの伝承に」 | 照合5 |

台本の型・章立て・題（案A）・結びは変えていない。M08（名前の銘が読めるラヴェンナのモザイクの図版）はPD・CC0のものがなく「不可」→ P07は文字カード。

## サムネ（v02）

- **A（推奨）**：**M01-C コンラート・ライプ《三王礼拝》**（1440年代初め、Cleveland 1936.18・CC0）。冠をかぶった二人の王と、ひざまずく白ひげの王に寄せる。赤・金・黒がはっきりしていて、168pxでも冠が読める見込み。文字 `THREE KINGS?`
- **B**：**M01-A ボス《三王礼拝》**（ca. 1475、Met 13.26・CC0）の右端の王たち。文字 `THREE KINGS?`。Codexの推奨はこちら。画面の人物が小さいので、168pxではAが強いと見る。
- P01はM01-B（ジョヴァンニ・ディ・パオロ）で、サムネとは別の作品。確認版で168pxで比べる。

## 素材の割り当て（v02）

1本の中で同じ作品は1回だけ使う。M03-A/Bは同じ本の続きの2頁として一つに扱う。原寸28点のSHA-256は、12/6にClaudeが台帳と全件照合して一致（28/28）。

| 段落 | 主 | 補助・代替 |
|---|---|---|
| P01 | **M01-B** ジョヴァンニ・ディ・パオロ《三王礼拝》（1440–45、Cleveland・カラー）＋題の問いの文字 | M02-A |
| P02 | 点検表の予告 `THREE?`／`KINGS?`／`NAMES?`（素材なし） | — |
| P03 | **M03-A→M03-B** エラスムス1516年刊『新約聖書』マタイ2章（p.3「μάγοι」「ἀπὸ ἀνατολῶν」「οἰκίαν」、p.4「σμύρναν」と帰り道、に囲み） | 文字カード（KJV 1611の英文） |
| P04 | **M04-A** サセッタ《マギの旅》（1433–35、Met・カラー） | — |
| P05 | 点検表①THREE?＋**M05-A**（二人）→**M05-B**（四人）（ガルッチ1873年の図版）、文字カード `2? 3? 4? 12?` | — |
| P06 | 点検表②KINGS?＋**M06-A** イサキオスの石棺の三人（帽子・ガルッチ1879）→**M07-A** シエナの頭文字E（金の冠・1200–40、Cleveland・カラー）、文字カード `Psalm 72:10–11 · Isaiah 60:3, 6` | M07-B |
| P07 | 点検表③NAMES?＋**文字カード**（2行：`Latin chronicle (copy, late 8th c.): Bithisarea · Melichior · Gathaspa`／`Ravenna mosaic (561–568, restored): Balthassar · Melchior · Gaspar`） | — |
| P08 | **M09-A** ケルンの三王の聖遺物箱（1855年の図版）→**M10-A** トリュベール《三王礼拝》（1480–90、Getty・カラー、三つの地域の王） | M10-B |
| P09 | 点検表を並べる（素材なし） | — |
| P10 | **M11-A** ティツィアーノと工房《三王礼拝》（Cleveland・カラー・横長） | M11-D |
| P11 | **M12-B** 《三王礼拝》ブリュッセル頭文字の画家（1389–1400、Getty・カラー・星） | M12-C |
| P12 | 終わりのカード（credits） | — |

- M12-A（カロー詩篇、星を指す騎馬）は原寸が678×1023pxと小さいので、使うなら小さな枠で。
- 注・札の書き方は第19話と同じ（作品名・作者・年代・所蔵・権利）。M05・M06は「19世紀の図版（4〜5世紀の壁画・浮彫の模写）」と注に書く。M10-Aの「三つの地域」は館の解釈として扱う。

## 台本（英語・メイン）v02

章は5つ（P01〜P11）。P02のあとにオープニング（4秒）を入れる。v01から変えた段落は P04〜P09。

### C01 Three Kings?

**P01** Were there really three kings at the Nativity? Every Christmas, they arrive in paintings, carols, and nativity scenes: three kings with crowns, carrying gold, frankincense, and myrrh. They even have names. But the story they come from is short, and it says much less than we remember.

**P02** Let's read what the oldest account actually says, and then check three things: the number, the crowns, and the names.

（ここでオープニング）

### C02 What Matthew Wrote

**P03** The visitors appear in only one of the four Gospels, the Gospel of Matthew, in its second chapter. Wise men, or magi, come from the east to Jerusalem. They have seen a star. King Herod sends them on to Bethlehem. They find the child with his mother, in a house, and offer three gifts: gold, frankincense, and myrrh. Then they go home by another way.

**P04** That is all. Matthew calls them magi. Centuries earlier, the Greek historian Herodotus wrote of magi who interpreted dreams. Of these visitors, Matthew tells us only that they saw a star. He does not say how many there were. He does not call them kings. And he never gives their names.

### C03 Three, Kings, Names

**P05** So where did three come from? The three gifts may have suggested three givers. In the third century, the writer Origen compared the magi to three visitors in the Book of Genesis. But the oldest paintings do not agree. On the walls of the Roman catacombs, the magi appear as two, as three, and even as four. A Syriac book of the thirteenth century counts twelve.

**P06** And the crowns? Christian writers read the visit alongside older verses. In the Psalms, kings bring gifts. In Isaiah, kings come to the light, and people from Sheba bring gold and incense. In the early third century, Tertullian linked the magi with those gift-bearing kings. In the oldest pictures, the magi wear soft, pointed caps. By the tenth century, some pictures give them crowns.

**P07** The names came last. Centuries after the Gospel, a Latin chronicle gives three names, spelled differently from today's. A mosaic in Ravenna, in Italy, now shows the names Balthassar, Melchior, and Gaspar above them, but the mosaic has been restored many times. A ninth-century writer also named the three as he described it.

**P08** By the twelfth century, the three kings were famous across Europe. In eleven sixty-four, remains revered as theirs were carried from Milan to Cologne, where a golden shrine was made for them. Artists gave the three different ages, and by the end of the Middle Ages, some showed them as kings from Europe, Asia, and Africa.

### C04 The Checklist

**P09** Let's check. Three? The Gospel does not say. Kings? The Gospel does not say. Names? They come from traditions centuries later. Even the stable is not in this story. Matthew places them in a house. Over time, his visitors were painted into the same scene as Luke's shepherds.

### C05 So, Were There Three Kings?

**P10** So, were there really three kings at the Nativity? In the oldest account, there are only travellers from the east, with three gifts and no names. The number, the crowns, and the names were given to them slowly, by readers, painters, and storytellers, over hundreds of years.

**P11** Every story has an origin. Sometimes, the people in a story are given more than the story ever told.

**P12** This video is based on historical texts and public museum and library collections. The narration uses synthetic speech. Sources and terms of use are listed in the description. If you enjoyed this story, please like the video and subscribe for more quiet origins. Thank you for watching.

## 台本（日本語）v02

**P01** 東方の三博士は、本当に三人の王だったのでしょうか。毎年クリスマスになると、絵や歌や飾りの中に、彼らがやって来ます。冠をかぶり、黄金と乳香と没薬を携えた、三人の王。名前まであります。けれど、彼らが出てくる物語はとても短く、私たちが覚えているよりも、ずっと少ないことしか書いていません。

**P02** いちばん古い記録に何が書かれているのかを読み、それから三つのこと、人数と、冠と、名前を確かめていきましょう。

**P03** この訪問者たちが出てくるのは、四つの福音書のうち一つだけ、『マタイによる福音書』の第2章です。東の方から、博士たちがエルサレムにやって来ます。彼らは星を見たのです。ヘロデ王は彼らをベツレヘムへ送ります。博士たちは、家の中に、母とともにいる幼子を見つけ、黄金と乳香と没薬、三つの贈り物をささげます。そして、別の道を通って国へ帰っていきます。

**P04** 書かれているのは、それだけです。マタイは彼らを「マギ」と呼びます。それより何百年も前、ギリシャの歴史家ヘロドトスは、夢を解くマギのことを書いていました。この旅人たちについて、マタイが語るのは、星を見たということだけです。何人だったかは書いていません。王とも呼んでいません。名前も、一度も出てきません。

**P05** では、「三人」はどこから来たのでしょう。贈り物が三つあったことから、贈る人も三人と考えられたのかもしれません。3世紀、オリゲネスという書き手は、マギを『創世記』に出てくる三人の訪問者に重ねました。けれど、いちばん古い絵は、人数がそろっていません。ローマの地下墓地の壁では、博士は二人のことも、三人のことも、四人のこともあります。13世紀のシリア語の書物は、十二人と数えています。

**P06** では、冠は？　キリスト教の書き手たちは、この訪問を、もっと古い詩と重ねて読みました。詩編では、王たちが贈り物を携えて来ます。イザヤ書では、王たちが光に向かい、シェバの人々が黄金と乳香を携えて来ます。3世紀の初め、テルトゥリアヌスは、マギを、贈り物をする王たちと結び付けました。いちばん古い絵のマギは、柔らかなとんがり帽子をかぶっています。10世紀には、冠をかぶったマギの絵が現れます。

**P07** 名前は、いちばん最後に来ました。福音書から何世紀ものち、ラテン語の年代記が三つの名前を挙げています。綴りは、今とは違います。イタリアのラヴェンナのモザイクには、いま、バルタザール、メルキオール、カスパールの名前が書かれていますが、このモザイクは何度も修復されてきました。9世紀の書き手も、このモザイクを説明しながら、三人の名前を挙げています。

**P08** 12世紀には、三人の王はヨーロッパじゅうで知られていました。1164年、三人のものとして崇められた遺骨が、ミラノからケルンへ運ばれ、黄金の聖遺物箱が作られました。画家たちは三人の年齢を描き分けるようになり、中世の終わりには、ヨーロッパ、アジア、アフリカから来た王として描く画家も現れました。

**P09** 確かめてみましょう。三人？　福音書には書かれていません。王？　福音書には書かれていません。名前？　何世紀ものちの伝承から来ています。馬小屋さえ、この物語にはありません。マタイは、彼らが来た場所を「家」としています。時がたつにつれ、マタイの訪問者たちは、ルカの羊飼いたちと同じ場面に描かれるようになったのです。

**P10** では、降誕の場に、本当に三人の王はいたのでしょうか。いちばん古い記録にいるのは、東から来た旅人たちだけです。贈り物は三つ、名前はありません。人数も、冠も、名前も、読む人と、描く人と、語る人によって、何百年もかけて、少しずつ与えられたのです。

**P11** すべての物語には、はじまりがあります。ときには、物語の中の人々は、物語が語ったよりも多くのものを与えられます。

**P12** この動画は、歴史資料と、美術館・図書館の公開コレクションにもとづいています。ナレーションには合成音声を使っています。出典と利用条件は概要欄に記載しています。気に入っていただけたら、高評価とチャンネル登録をお願いします。ご覧いただき、ありがとうございました。

## 尺（v02）

- 英語 **583語**、日本語 **1,664字**（空白を除く・P01〜P12）。12/6にスクリプトで数えた値。第19話の実測（710語で317秒）の速さなら英語版は **約4分20秒**。オープニング4秒と間は別。本編は6分に合わせない（本人指定）。

## ショートの見出し案（v02・確認版のあとに決める）

- `THREE KINGS?`（P03〜P04・1516年刊本のマタイ2章）
- `2? 3? 4? 12?`（P05・二人と四人の壁画の図版）
- `THE NAMES CAME CENTURIES LATER`（P07・文字カード。「500年後」は使わない）

## 本人確認（v02）

1. 台本v02（直したのはP04〜P09の言い方。型・題・結びは同じ）。
2. サムネ：案A M01-C ライプの冠の王たち（推奨）／案B M01-A ボス。どちらも文字は `THREE KINGS?`。
3. 了承後、台本JSON（`episodes/EP020_ThreeKings/records/content*.json`）と制作依頼を作り、Codexへ（確認版12/10〜11、予約12/17中）。

## サムネ（v01・素材が決まってから確認版で比べる）

- **A（推奨）**：15〜16世紀の「三王礼拝」の絵から、**冠をかぶり贈り物を差し出す王たち**に寄せる（金色が多い絵）。文字 `THREE KINGS?`
- **B**：カタコンベ風・初期キリスト教の、**冠のない博士**の図（PD・CC0の版画・写本があれば）。文字 `NOT KINGS?`
- 168pxで比べる。Aは冠と金の色が168pxでも読める見込み。

## 素材の割り当て（v01・案）

1本の中で同じ作品・同じ頁は1回だけ使う。素材IDは[素材探し依頼](wom20_素材探し依頼_20261206.md)の M01〜M12。

| 段落 | 主（候補） | 補助・代替 |
|---|---|---|
| P01 | M01 三王礼拝の絵（カラー・冠と贈り物）＋題の問いの文字 | M02 |
| P02 | 点検表の予告（`THREE?`／`KINGS?`／`NAMES?`、素材なし） | — |
| P03 | M03 マタイ2章の頁（ギリシャ語の写本・刊本、またはKJV 1611の刊本。該当の節に囲み） | 文字カード（KJVの英文） |
| P04 | M04 星に導かれる博士の旅の絵（中世写本・版画） | M02 |
| P05 | 点検表①THREE?＋M05 二人または四人の博士の図（初期キリスト教・カタコンベ壁画の19世紀の模写・図版がPDなら） | 文字カード「2? 3? 4? 12?」 |
| P06 | 点検表②KINGS?＋M06 冠のない博士（フリギア帽）の図 → M07 冠をかぶった王の絵 | 文字カード「Psalm 72:10／Isaiah 60:3」 |
| P07 | 点検表③NAMES?＋M08 ラヴェンナのモザイクの三博士（PDの写真・図版があれば） | 文字カード「Gaspar · Melchior · Balthassar」 |
| P08 | M09 ケルンの三王の聖遺物箱（19世紀の図版・版画、PD） | M10 三つの年齢・三つの大陸の王の絵 |
| P09 | 点検表を並べる（素材なし） | — |
| P10 | M10 または M11 （15〜16世紀の三王礼拝、P01と別の作品） | — |
| P11 | M12 星・夜空の絵（博士の旅、カラー） | — |
| P12 | 終わりのカード（credits） | — |

## 台本（英語・メイン）v01

章は5つ（P01〜P11）。P02のあとにオープニング（4秒）を入れる。

### C01 Three Kings?

**P01** Were there really three kings at the Nativity? Every Christmas, they arrive in paintings, carols, and nativity scenes: three kings with crowns, carrying gold, frankincense, and myrrh. They even have names. But the story they come from is short, and it says much less than we remember.

**P02** Let's read what the oldest account actually says, and then check three things: the number, the crowns, and the names.

（ここでオープニング）

### C02 What Matthew Wrote

**P03** The visitors appear in only one of the four Gospels, the Gospel of Matthew, in its second chapter. Wise men, or magi, come from the east to Jerusalem. They have seen a star. King Herod sends them on to Bethlehem. They find the child with his mother, in a house, and offer three gifts: gold, frankincense, and myrrh. Then they go home by another way.

**P04** That is all. Matthew calls them magi, a word Greek writers used for Persian priests and for readers of the stars. He does not say how many there were. He does not call them kings. And he never gives their names.

### C03 Three, Kings, Names

**P05** So where did three come from? Most likely from the gifts. Three gifts suggested three givers, and by the third century, the writer Origen spoke of three. But early Christian painters were not so sure. In the catacombs of Rome, the magi appear as two, as three, and even as four. One later tradition in the East counted twelve.

**P06** And the crowns? Christian writers read the visit alongside older verses. In the Psalms, kings bring gifts. In Isaiah, kings come to the light, bringing gold and incense. Around the year two hundred, Tertullian wrote that in the East, the magi were treated almost as kings. Over the centuries, the soft caps of the early pictures turned into crowns.

**P07** The names came last. Caspar, Melchior, and Balthazar appear around five hundred years after the Gospel was written, in a Latin chronicle and on a mosaic in Ravenna, in Italy. Even then, the spellings did not agree.

**P08** By the twelfth century, the three kings were famous across Europe. Their relics were carried to Cologne, where a golden shrine was made for them. Painters began to show them as a young man, a man in his prime, and an old man, and later as kings from three parts of the world.

### C04 The Checklist

**P09** Let's check. Three? The Gospel does not say. Kings? The Gospel does not say. Names? Added about five centuries later. Even the stable is not in this story. Matthew places them in a house. Over time, his visitors were painted into the same scene as Luke's shepherds.

### C05 So, Were There Three Kings?

**P10** So, were there really three kings at the Nativity? In the oldest account, there are only travellers from the east, with three gifts and no names. The number, the crowns, and the names were given to them slowly, by readers, painters, and storytellers, over hundreds of years.

**P11** Every story has an origin. Sometimes, the people in a story are given more than the story ever told.

**P12** This video is based on historical texts and public museum and library collections. The narration uses synthetic speech. Sources and terms of use are listed in the description. If you enjoyed this story, please like the video and subscribe for more quiet origins. Thank you for watching.

## 台本（日本語）v01

**P01** 東方の三博士は、本当に三人の王だったのでしょうか。毎年クリスマスになると、絵や歌や飾りの中に、彼らがやって来ます。冠をかぶり、黄金と乳香と没薬を携えた、三人の王。名前まであります。けれど、彼らが出てくる物語はとても短く、私たちが覚えているよりも、ずっと少ないことしか書いていません。

**P02** いちばん古い記録に何が書かれているのかを読み、それから三つのこと、人数と、冠と、名前を確かめていきましょう。

**P03** この訪問者たちが出てくるのは、四つの福音書のうち一つだけ、『マタイによる福音書』の第2章です。東の方から、博士たちがエルサレムにやって来ます。彼らは星を見たのです。ヘロデ王は彼らをベツレヘムへ送ります。博士たちは、家の中に、母とともにいる幼子を見つけ、黄金と乳香と没薬、三つの贈り物をささげます。そして、別の道を通って国へ帰っていきます。

**P04** 書かれているのは、それだけです。マタイは彼らを「マギ」と呼びます。ギリシャの書き手たちが、ペルシアの祭司や、星を読む人を指して使った言葉です。何人だったかは書いていません。王とも呼んでいません。名前も、一度も出てきません。

**P05** では、「三人」はどこから来たのでしょう。いちばんありそうなのは、贈り物の数です。贈り物が三つなら、贈る人も三人だろう、と。3世紀には、オリゲネスという書き手が三人と述べています。けれど、初期のキリスト教の画家たちは、そう決めてはいませんでした。ローマの地下墓地の壁画では、博士は二人のことも、三人のことも、四人のこともあります。東方には、十二人と数える、のちの伝承もありました。

**P06** では、冠は？　キリスト教の書き手たちは、この訪問を、もっと古い詩と重ねて読みました。詩編では、王たちが贈り物を携えて来ます。イザヤ書では、王たちが光のもとへ、黄金と乳香を携えて来ます。紀元200年ごろ、テルトゥリアヌスは、東方では博士はほとんど王のように扱われていた、と書きました。何百年もかけて、初期の絵の柔らかな帽子は、冠に変わっていきました。

**P07** 名前は、いちばん最後に来ました。カスパール、メルキオール、バルタザール。この名前が現れるのは、福音書が書かれてからおよそ500年後、ラテン語の年代記と、イタリアのラヴェンナのモザイクの中です。そのころでも、綴りはそろっていませんでした。

**P08** 12世紀には、三人の王はヨーロッパじゅうで知られていました。その遺骨とされるものがケルンへ運ばれ、黄金の聖遺物箱が作られました。画家たちは、三人を、若者と、働き盛りの男と、老人として描くようになり、のちには、世界の三つの地域から来た王として描きました。

**P09** 確かめてみましょう。三人？　福音書には書かれていません。王？　福音書には書かれていません。名前？　およそ500年後に加わりました。馬小屋さえ、この物語にはありません。マタイは、彼らが来た場所を「家」としています。時がたつにつれ、マタイの訪問者たちは、ルカの羊飼いたちと同じ場面に描かれるようになったのです。

**P10** では、降誕の場に、本当に三人の王はいたのでしょうか。いちばん古い記録にいるのは、東から来た旅人たちだけです。贈り物は三つ、名前はありません。人数も、冠も、名前も、読む人と、描く人と、語る人によって、何百年もかけて、少しずつ与えられたのです。

**P11** すべての物語には、はじまりがあります。ときには、物語の中の人々は、物語が語ったよりも多くのものを与えられます。

**P12** この動画は、歴史資料と、美術館・図書館の公開コレクションにもとづいています。ナレーションには合成音声を使っています。出典と利用条件は概要欄に記載しています。気に入っていただけたら、高評価とチャンネル登録をお願いします。ご覧いただき、ありがとうございました。

## 尺（v01）

- 英語 **541語**（うちP01〜P11が494語）、日本語 **1,534字**（空白を除く）。12/6にスクリプトで数えた値（P01〜P12）。第19話の実測（710語で317秒）の速さなら英語版は **約4分**。照合で言い方が増えれば伸びる。オープニング4秒と間は別。照合で言い方が変われば数え直す。本編は6分に合わせない（本人指定）。

## ショートの見出し案（v01・確認版のあとに決める）

- `THREE KINGS?`（P03〜P04・マタイ2章の頁）
- `2? 3? 4? 12?`（P05・人数の違う絵）
- `THEIR NAMES CAME 500 YEARS LATER`（P07・ラヴェンナのモザイク。名前の初出が照合で確かめられた場合だけ）

## 本人確認（v01）

1. 題：案A *Were There Really Three Kings at the Nativity?*（推奨）／案B *The Bible Never Says "Three Kings"*。
2. 型と章立て（マタイ2章→人数・冠・名前→点検表）でよいか。
3. 公開 12/18（金）18:00、遅れたら12/22（火）でよいか。
4. 了承後、Claudeが素材探し・原典照合の依頼（[下書き](wom20_素材探し依頼_20261206.md)）を `bgm/連携/codex依頼.sh` でCodexへ渡す。
