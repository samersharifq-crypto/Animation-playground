# شورت ٦ بالـ3D: «الثمن… والخبر الجيّد» (خطة التوليد على vidIQ، النسخة ٢: حبكة وكوميديا وتعابير)

النسخة الـ3D من الشورت، بنفس أسلوب الملصق القديم، وبحركة حقيقية من نموذج **MiniMax H3** على vidIQ.
التجربة الأولى (`short6_3d_test_scene1.mp4`) هي مرجع الشكل: نفس الألوان ونفس الإحساس.

## الحبكة

النص المسجَّل لا يتغيّر. الحبكة والكوميديا في الصورة فقط:

- **الفأر الهارب هو الخيط الذي يربط القصة كلها.** يهرب من المختبر في أول الشورت، والعالِمان يطاردانه طوال الفيلم ولا يلحقان به.
- **في جزء الثمن** يصل الفأر إلى شقة سامي، ويصير مرآته: يقلّده في كل شيء. يقضم أظافره معه، ويسهر معه، ويحاول يسحب الجوال من يده.
- **في جزء الخبر الجيّد** يصير الفأر رفيقه: يركب على كتفه في المشي، ويقابل الشروق معه، ويقوده في الطريق الجديد.
- **العالِمان** يظهران في الخلفية كل مرة متأخرين خطوة: يختبئان خلف شجرة، ويطلعان من باب السطح لاهثَين، ويحاولان تسلّق الصخرة فينزلقان.
- **الخاتمة:** يقتحمان العشاء أخيرًا، فيُدعَيان للجلوس، ويضحك الجميع والفأر يأكل حبة بازلاء على الطاولة. ثم الفأر يفتح كتاب «الفصل القادم» بيديه الصغيرتين.

**نكتة متكررة:** نظارة العالِم تنحرف في كل مطاردة، فيعدّلها كل مرة بنفس الحركة.

## طريقة العمل

- كل لقطة مقطع مستقل (4 إلى 15 ثانية)، بدقة 768p، عمودي 9:16، **بدون صوت ولا كلام** من النموذج.
- كل برومبت = **الأسلوب** + **الشخصيات الموجودة في اللقطة** + **وصف اللقطة**. التعابير مكتوبة صراحة في كل لقطة.
- مع كل مقطع نرفق الصور المرجعية المكتوبة في عمود «المراجع» (روابط raw من المستودع).
- النص العربي والعناوين والمؤثرات والتسجيل والتوقيت على الكلمات: **في الكود** كما في نسخة r4. النموذج لا يكتب أي نص.
- جزء الثمن (اللقطات ١١ إلى ١٦) نصبغه بالأزرق في الكود، وجزء الخبر الجيّد بالذهبي، وشريط الورق الممزّق بينهما في الكود.
- الحقن دائمًا لطيف: طرف الإبرة يلمس الفرو فقط، ووهج ذهبي، بلا أي أذى.

## الأسلوب (يبدأ به كل برومبت)

```
Soft 3D animated film in a vintage mid-century storybook style, warm muted cream, sage green and brick red palette, gentle soft light, like a stop-motion clay and felt miniature world. Expressive cartoon faces with big clear emotions and playful comic timing. Vertical 9:16. No text, no letters, no logos anywhere in the frame.
```

## الشخصيات (يُضاف وصف من يظهر في اللقطة)

| الرمز | الوصف في البرومبت | الصورة المرجعية |
|---|---|---|
| **W** العالِمة | `a young woman scientist with dark hair in a bun, white lab coat and sage green skirt` | `src3/inj.jpg`, `src3/run.jpg` |
| **D** العالِم | `an older grey-haired scientist with round glasses, white lab coat and dark red trousers` | `src3/inj.jpg`, `src3/run.jpg` |
| **M** الفأر | `a small grey lab mouse with pink ears and very expressive big eyes` | `src3/mouse.jpg` |
| **OM** الفأر العجوز | `the same mouse grown old, paler grey fur and white whiskers` | `src3/mouse.jpg`, `src/M6_oldmouse_fix.jpg` |
| **S** سامي | `a young man with short dark hair, a brown tweed blazer over a cream knit sweater, dark brown trousers and brown shoes` | R1 (`src4/R1_sami.jpg`) |
| **G** الكائنات السود | `small round fuzzy black felt creatures with big white button eyes and thin black arms and legs` | R2 (`src4/R2_gremlins.jpg`) |
| **F** الأصدقاء | `three friends of the young man: a woman with wavy brown hair in a sage green jacket, a man in a rust brown jacket, and a woman with her hair in a bun in a camel coat` | R4 (`src4/R4_friends.jpg`) |

**الخطوة ٠ (تمّت واعتُمدت، الصور في `src4/`؛ R3 = `src4/R3_seesaw.jpg`):** كانت هذه الشخصيات بلا صور بأسلوب الملصق، فولّدناها:
نولّد لها ٤ صور مرجعية بأسلوب الملصق، وتعتمدها أنت، ثم نستعملها في كل لقطاتها:
- **R1 سامي:** ورقة وجوه ووقفات لسامي بأسلوب الملصق، فيها تعابير: قلق، غضب، تعب، ابتسامة (من `src/P8_hard_days.jpg` + `src3/run.jpg` للأسلوب).
- **R2 الكائنات:** ورقة الكائنات السود بأسلوب الملصق، بوجوه ماكرة ومشاغبة (من `src/G6_gremlins.jpg`).
- **R3 الأرجوحة:** أرجوحة خشبية قديمة في حديقة، فارغة.
- **R4 الأصدقاء:** سامي وأصدقاؤه حول المائدة بأسلوب الملصق (من `src/P10_dinner.jpg`).

## اللقطات (٢٣ مقطعًا)

### الجزء الأول: قصة الفأر

| # | الكلام | المدة | المراجع | البرومبت (بعد الأسلوب والشخصيات) |
|---|---|---|---|---|
| **1** | فأرٌ يركضُ بجنون… بعدَ حقنةٍ **واحدة** | 8 ث | W D M + `src3/lab.jpg` | `The two scientists stand in front of a brick and glass research building. The camera glides in close to the mouse resting calmly in the woman's cupped hands, she smiles at it kindly. The old scientist brings a syringe close with exaggerated caution, tongue poking out in concentration; its tip only lightly touches the fur on the mouse's back, nothing goes in, and a warm golden glow spreads softly through the mouse. The mouse's eyes pop wide like saucers, its whiskers shoot straight out, and in one big clear leap it bounces off the old scientist's head, knocking his glasses crooked, and lands on the pavement. Both scientists gasp, mouths wide open.` |
| **2** | (يكمل الركض) | 8 ث | W D M + `src3/facade_pharmacy.jpg`, `src3/facade_library.jpg` | `Low camera close to the ground tracking sideways at full speed: the small grey mouse sprints in the foreground, big and sharp in frame, with a wild happy grin. Behind it the two scientists run after it with outstretched arms; the woman hops over a bench, the old scientist loses one shoe and keeps hopping on one foot while straightening his crooked glasses. A row of vintage shop fronts and a library slide past behind them. Fast, playful, slapstick.` |
| **3** | والغريب؟ | 6 ث | W D M + `src3/facade_park.jpg` | `At the iron gate of a small park, the mouse skids to a sudden stop and sits up on its hind legs, perfectly still and calm. The two scientists cannot brake in time, bump into each other and tumble in a heap behind it. The woman sits up, pulls out a small notebook, reads it, turns it upside down, and frowns, deeply puzzled. The camera pushes in on the mouse's innocent face; it blinks slowly.` |
| **4** | أنّه لم يأخذ شيئًا منذُ **سنة** | 6 ث | W D M + `src3/facade_park.jpg` | `Locked-off shot of the same park gate. Time-lapse through the four seasons: pink spring blossoms, full summer green, falling orange autumn leaves, then soft winter snow. The two scientists stay frozen in the same puzzled pose the whole time; leaves pile on their shoulders, then snow piles up on their heads, while the little mouse sits calmly by the gate and looks up at the falling snow.` |
| **5** | قبلَ سنة، أعطَوه الكوكايين كلَّ يومٍ لمدّةِ **أسبوع**… | 8 ث | D M + `src3/lab.jpg` | `Flashback inside a sunny vintage laboratory. A paper wall calendar with blank pages flips quickly, one page torn off for each day, seven times. Each time the old scientist gently touches the mouse's back with a syringe tip and a small golden glow appears; nothing goes in, no harm. With every day the mouse looks more excited and smug, rubbing its little paws together.` |
| **6** | …فكان يركضُ كلَّ يومٍ **أكثر** | 6 ث | D M + `src3/lab.jpg` | `Close shot of the mouse in a metal running wheel inside a clear lab cage. The wheel spins faster and faster in quick jumps of time while a vintage stopwatch beside it ticks faster. At the end the wheel spins so fast it pops off its stand and rolls away across the lab bench with the mouse still running inside it, and the old scientist chases it with a butterfly net.` |
| **7** | ثمّ توقّفوا… فتوقّف | 6 ث | D M + `src3/lab.jpg` | `Evening in the laboratory. The old scientist tiptoes comically to the wall switch by the door and turns off the light, looking back once. The room fills with cold blue moonlight. In the dark cage the mouse's eyes stay wide open for a moment, then it lets out a small sigh, curls up in the wood shavings and falls asleep.` |
| **8** | والسنةُ **عمرٌ كامل** في حياةِ الفأر | 6 ث | OM | `Through the lab window the seasons pass in time-lapse. On the windowsill the mouse slowly grows old: its fur turns paler, its whiskers white. It ends sitting in a tiny rocking chair with tiny round reading glasses and a little knitted blanket on its lap, rocking slowly and yawning, tired and gentle.` |
| **9** | …ومع ذلك **عاد** كأنّه في آخرِ يومٍ من التجربة | 6 ث | D OM | `The old scientist, holding a cup of coffee, touches the old mouse's back very gently with a syringe tip and a warm golden glow spreads through it. The old mouse's sleepy eyes snap wide open, it throws off its glasses and blanket and bursts into a wild sprint around the lab, as fast as when it was young. The scientist's jaw drops and his coffee spills.` |
| **10** | لأنّ الدماغَ **يحفظ** ذكرى المكافأة… وقد تبقى معه **العمرَ كلَّه** | 8 ث | M + `src/B04_s6_archive.jpg` | `A dim endless archive room with tall rows of old wooden card catalogue drawers lit by a single warm lamp, dust floating in the air. The camera glides sideways along the drawers. One drawer slides open by itself and the small grey mouse pops out of it, proudly holding up an old photograph of itself running, glowing gold, while dust falls softly around it. It hugs the photo tightly and refuses to let go.` |

### الجزء الثاني: الثمن (أزرق في الكود)

| # | الكلام | المدة | المراجع | البرومبت |
|---|---|---|---|---|
| **11** | وهذا هو **الثمن** | 5 ث | R2 | `One small fuzzy black felt creature waddles into frame against a plain cream background with a smug grin and holds up a small blank blue price tag towards the camera. Then it pulls the tag and it unrolls longer and longer like an endless receipt, all the way to the floor. It shrugs innocently.` |
| **12** | حين نتوقّف… | 6 ث | S M + R1 | `A small apartment at night lit by cold blue light from a window. The young man sits at a small table and slowly pushes a plain black smartphone away across the table with one hand, a tense, determined face. On the table, the small grey mouse watches him, then copies him, pushing a tiny cheese crumb away with the same determined face.` |
| **13** | …يبقى الميزانُ **مائلًا إلى الألم** | 6 ث | G + R2 R3 | `A night park in cold blue moonlight. An old wooden seesaw is tilted heavily to one side; a pile of small fuzzy black felt creatures sits crowded on the low end, pressing it down with mischievous grins. One of them eats popcorn, another keeps jumping up and down to push it even lower. The high end is empty. The camera circles slowly around it.` |
| **14** | **قلقٌ**… وتهيُّجٌ… | 5 ث | S M + R1 | `Two quick cuts in cold blue light. First: the young man nervously biting his fingernails, worried eyes darting, and the mouse beside him nibbling its tiny claws with the same worried face. Second: he angrily bangs a ceramic mug down on a side table, a few drops jump out, and the mouse leaps into the air in fright, fur standing on end.` |
| **15** | وأرقٌ… وضيقٌ لا يزول | 5 ث | S M + R1 | `Two quick cuts in cold blue light. First: the young man lying in bed wide awake staring at the ceiling, an old round alarm clock showing three o'clock, and the mouse lying on the pillow next to him, also wide awake, staring at the ceiling the same way. Second: he sits on the floor with his back against a wall, head in his hands, and the mouse gently pats his foot with its tiny paw.` |
| **16** | فنعودُ إلى ما أدمنّاه… لا لنستمتع… بل لنوقفَ **الألم** | 8 ث | S M G + R1 R2 R3 | `The young man reaches for the smartphone with a pained, unhappy face, not smiling. The mouse grabs the other end of the phone and pulls back in a tiny tug-of-war, then loses and slides across the table. Cut to the night park: one small weight drops onto the empty high end of the seesaw; it lifts the seesaw only up to level for a moment, the black creatures look worried, then the heavy side sinks back down and they cheer.` |

### الجزء الثالث: الخبر الجيّد (ذهبي في الكود)

| # | الكلام | المدة | المراجع | البرومبت |
|---|---|---|---|---|
| **17** | لكنّ الخبرَ **الجيّد**… إذا صبرْنا وقتًا كافيًا | 8 ث | G + R2 R3 | `The same park seesaw as night turns into dawn. The black felt creatures leave it one by one, bored: one yawns and stretches, one climbs down a tiny wooden ladder, one tiptoes away, one waves goodbye carrying a tiny suitcase. The last one tries to sneak back on, and the others pull it away by its legs. Warm golden light starts to rise.` |
| **18** | …يتكيّفُ الدماغ… ويعودُ الميزانُ **مستويًا** | 6 ث | M + R3 | `The wooden seesaw slowly settles perfectly level as the golden sun rises behind it. The small grey mouse climbs up and sits exactly in the middle of it, balancing proudly with its arms out, then gives a satisfied nod. A few birds cross the sky.` |
| **19** | فنفرحُ من جديدٍ بأبسطِ الأشياء: مشيٍ… | 6 ث | S M W D + R1 + `src/B06_s6_parkdawn.jpg` | `The young man walks relaxed and smiling along a park path at sunrise, golden light through the trees, dew on the tall grass. The mouse rides happily on his shoulder, enjoying the breeze. In the background the two scientists peek out from behind a tree trunk, spying, one head above the other, and quickly hide again.` |
| **20** | …وشروقِ **شمس** | 5 ث | S M W D + R1 + `src/B07_s6_rooftop_a.jpg` | `On a rooftop at sunrise over a calm city, the young man stands with his eyes closed and his face tilted up to the warm sun, a calm small smile; the mouse on his shoulder does exactly the same, eyes closed, tiny smile. Behind them the rooftop door bursts open and the two scientists stumble out, completely out of breath.` |
| **21** | …ووجبةٍ مع **الأصدقاء** | 7 ث | S F M W D + R4 | `A warm home dining room in the evening under one hanging lamp. The young man and his three friends share a simple meal around a small wooden table, laughing. The door bursts open and the two scientists rush in with a butterfly net, then freeze, embarrassed. The young man laughs and waves them in to sit; they join the table and everyone laughs together, while the mouse sits on the table happily eating a single green pea.` |
| **22** | وما لا يُمحى… نبني حولَه **طريقًا جديدًا** | 8 ث | S M W D + R1 + `src/B09_s6_trail.jpg` | `A forest trail in golden morning light. A large mossy boulder blocks the old path. The two scientists try to climb straight over the boulder and slide back down comically. The young man smiles, takes a fresh narrow new path that curves around the boulder, and walks on calmly, the mouse proudly leading the way in front of him; the scientists look at each other and follow.` |
| **23** | فكيف يُعيدُ الناسُ ميزانَهم؟ هذا ما نراه في الفصلِ **القادم** | 7 ث | M W + `src/B10_s6_desk.jpg` | `An old wooden desk under a soft desk lamp. A closed hardcover book with a plain cloth cover lies in the middle. The small grey mouse pushes the heavy cover open with all its strength, then turns a page, and warm golden light spills out over its delighted face. The woman scientist leans in from the side, curious, and smiles.` |
| — | بصيرة.. نرى ما وراء الحكاية | — | — | **في الكود:** الختام والشعار كما في الشورتات السابقة. |

## التكلفة على vidIQ (MiniMax H3 بدقة 768p = 6 كريدت لكل ثانية)

| البند | الحساب | الكريدت |
|---|---|---|
| ٢٣ مقطعًا | 155 ثانية × 6 | ≈ 930 |
| إعادات (حوالي نصف المقاطع مرة واحدة) | | ≈ 465 |
| ٤ صور مرجعية (الخطوة ٠) | السعر يظهر قبل التوليد | قليل |
| **المجموع التقريبي** | | **≈ 1400 من 2000** في Boost |

المقاطع أطول من حاجة الشورت (حوالي 60 ثانية)، ونقصّ من كل مقطع أفضل جزء على الكلمة في الكود.
اللقطات الكوميدية فيها حركات كثيرة، فقد تحتاج إعادة أكثر من غيرها. لهذا نترك هامش 600 كريدت.

## الترتيب

1. **الخطوة ٠:** الصور المرجعية الأربع، وتعتمدها.
2. **الجزء الأول (١ إلى ١٠):** قصة الفأر، ونعرضها عليك مركّبة.
3. **الجزء الثاني (١١ إلى ١٦):** الثمن بالأزرق.
4. **الجزء الثالث (١٧ إلى ٢٣):** الخبر الجيّد بالذهبي.
5. التركيب النهائي في الكود مع التسجيل الصوتي والعناوين والمؤثرات والختام.

قبل كل مقطع يظهر سعره، ولا يبدأ شيء إلا بموافقتك.
