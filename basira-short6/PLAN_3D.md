# شورت ٦ بالـ3D: «الثمن… والخبر الجيّد» (خطة التوليد على vidIQ)

النسخة الـ3D من الشورت، بنفس أسلوب الملصق القديم، وبحركة حقيقية من نموذج **MiniMax H3** على vidIQ.
التجربة الأولى (`short6_3d_test_scene1.mp4`) هي مرجع الشكل: نفس الألوان ونفس الإحساس.

**طريقة العمل:**
- كل لقطة مقطع مستقل (4 إلى 15 ثانية)، بدقة 768p، عمودي 9:16، **بدون صوت ولا كلام** من النموذج.
- كل برومبت = **الأسلوب** + **الشخصيات الموجودة في اللقطة** + **وصف اللقطة**.
- مع كل مقطع نرفق الصور المرجعية المكتوبة في عمود «المراجع» (روابط raw من المستودع).
- النص العربي والعناوين والمؤثرات والتسجيل والتوقيت على الكلمات: **في الكود** كما في نسخة r4. النموذج لا يكتب أي نص.
- جزء الثمن (اللقطات ٧ إلى ١١) نصبغه بالأزرق في الكود، وجزء الخبر الجيّد بالذهبي، وشريط الورق الممزّق بينهما في الكود.
- الحقن دائمًا لطيف: طرف الإبرة يلمس الفرو فقط، ووهج ذهبي، بلا أي أذى.

## الأسلوب (يبدأ به كل برومبت)

```
Soft 3D animated film in a vintage mid-century storybook style, warm muted cream, sage green and brick red palette, gentle soft light, like a stop-motion clay and felt miniature world. Vertical 9:16. No text, no letters, no logos anywhere in the frame.
```

## الشخصيات (يُضاف وصف من يظهر في اللقطة)

| الرمز | الوصف في البرومبت | الصورة المرجعية |
|---|---|---|
| **W** العالِمة | `a young woman scientist with dark hair in a bun, white lab coat and sage green skirt` | `src3/inj.jpg`, `src3/run.jpg` |
| **D** العالِم | `an older grey-haired scientist with glasses, white lab coat and dark red trousers` | `src3/inj.jpg`, `src3/run.jpg` |
| **M** الفأر | `a small grey lab mouse with pink ears` | `src3/mouse.jpg` |
| **OM** الفأر العجوز | `the same mouse grown old, paler grey fur and white whiskers` | `src3/mouse.jpg`, `src/M6_oldmouse_fix.jpg` |
| **S** سامي | `a young man with short dark hair, a light shirt and dark trousers` (نثبّت الوصف بعد ورقة المرجع) | `src/P8_hard_days.jpg`, `src/P9_good_days.jpg` |
| **G** الكائنات السود | `small round fuzzy black felt creatures with big white button eyes and thin black arms and legs` | `src/G6_gremlins.jpg` |
| **F** الأصدقاء | `three friends of the young man` | `src/P10_dinner.jpg` |

**خطوة قبل التوليد (الخطوة ٠):** سامي والكائنات والأرجوحة ليس لها صور بأسلوب الملصق بعد (صورهم الحالية واقعية من النسخة الأولى).
نولّد لها ٤ صور مرجعية بأسلوب الملصق أولًا، وتعتمدها أنت، ثم نستعملها في كل لقطاتها:
- **R1 سامي:** ورقة وقفات لسامي بأسلوب الملصق (من `src/P8_hard_days.jpg` + `src3/run.jpg` للأسلوب).
- **R2 الكائنات:** ورقة الكائنات السود بأسلوب الملصق (من `src/G6_gremlins.jpg`).
- **R3 الأرجوحة:** أرجوحة خشبية قديمة في حديقة ليلية، فارغة.
- **R4 الأصدقاء:** سامي وأصدقاؤه حول المائدة بأسلوب الملصق (من `src/P10_dinner.jpg`).

## اللقطات (٢٢ مقطعًا)

| # | الكلام | المدة | المراجع | البرومبت (بعد الأسلوب والشخصيات) |
|---|---|---|---|---|
| **1** | فأرٌ يركضُ بجنون… بعدَ حقنةٍ **واحدة** | 7 ث | W D M + `src3/lab.jpg` | `The two scientists stand in front of a brick and glass research building. The camera glides in close to the mouse resting calmly in the woman's cupped hands. The old scientist brings a syringe close; its tip only lightly touches the fur on the mouse's back, nothing goes in, and a warm golden glow spreads softly through the mouse. The syringe moves away. The mouse's eyes snap wide open, it crouches, and in one big clear leap it jumps out of her hands towards the camera and lands on the pavement.` |
| **2** | (يكمل الركض) | 8 ث | W D M + `src3/facade_pharmacy.jpg`, `src3/facade_library.jpg` | `Low camera close to the ground tracking sideways at full speed: the small grey mouse sprints in the foreground, big and sharp in frame, its legs a blur. Behind it, slightly out of focus, the two scientists run after it with outstretched arms. A row of vintage shop fronts and a library slide past behind them. Fast, playful, energetic.` |
| **3** | والغريب؟ | 6 ث | W D M + `src3/facade_park.jpg` | `At the iron gate of a small park, the mouse skids to a sudden stop and sits up on its hind legs, perfectly still. The two scientists arrive behind it, out of breath, hands on knees. The woman pulls out a small notebook, reads it and frowns, puzzled. The camera pushes in slowly on the mouse's surprised face.` |
| **4** | أنّه لم يأخذ شيئًا منذُ **سنة** | 6 ث | M + `src3/facade_park.jpg` | `Locked-off shot of the same park gate. Time-lapse: the trees around it change through the four seasons, pink spring blossoms, full summer green, falling orange autumn leaves, then soft winter snow, while the little mouse sits calmly by the gate and looks up as the snow begins to fall.` |
| **5** | قبلَ سنة، أعطَوه الكوكايين كلَّ يومٍ لمدّةِ **أسبوع**… | 8 ث | D M + `src3/lab.jpg` | `Inside a sunny vintage laboratory. A paper wall calendar with blank pages flips quickly, one page torn off for each day, seven times. Each time, the old scientist gently touches the mouse's back with the syringe tip and a small golden glow appears. Nothing goes in, no harm.` |
| **6** | …فكان يركضُ كلَّ يومٍ **أكثر** | 6 ث | M + `src3/lab.jpg` | `Close shot of the mouse in a metal running wheel inside a clear lab cage. The wheel spins faster and faster in quick jumps of time, a vintage stopwatch beside the cage ticking faster, the mouse running more and more wildly.` |
| **7** | ثمّ توقّفوا… فتوقّف | 6 ث | D M + `src3/lab.jpg` | `Evening in the laboratory. The old scientist reaches the wall switch by the door and turns off the light, looking back once. The room fills with cold blue moonlight from the window. The camera drifts down to the mouse, curling up quietly in the wood shavings of its cage and falling asleep.` |
| **8** | والسنةُ **عمرٌ كامل** في حياةِ الفأر | 6 ث | OM | `Through the lab window the seasons pass in time-lapse. On the windowsill the mouse slowly grows old: its fur turns paler, its whiskers white, its movements slow and tired. It ends sitting still and calm, looking out of the window.` |
| **9** | …ومع ذلك **عاد** كأنّه في آخرِ يومٍ من التجربة | 6 ث | D OM | `The old scientist touches the old mouse's back very gently with a syringe tip, a warm golden glow spreads through it. Its tired eyes snap wide open and the old mouse bursts into a wild sprint around the lab floor, as fast as when it was young. The scientist steps back, amazed.` |
| **10** | لأنّ الدماغَ **يحفظ** ذكرى المكافأة… وقد تبقى معه **العمرَ كلَّه** | 8 ث | `src/B04_s6_archive.jpg` (للمكان) | `A dim endless archive room with tall rows of old wooden card catalogue drawers lit by a single warm lamp, dust floating in the air. The camera glides sideways along the drawers, then one drawer slides open by itself and a small old photograph of a running grey mouse rises out of it, glowing gold, while dust falls softly around it.` |
| **11** | وهذا هو **الثمن** | 4 ث | R2 | `One small fuzzy black felt creature steps into frame against a plain cream background and holds up a small blank blue price tag towards the camera, a little smug. Slow push in.` |
| **12** | حين نتوقّف… | 6 ث | R1 | `A small apartment at night lit by cold blue light from a window. The young man sits at a small table and slowly pushes a plain black smartphone away across the table with one hand, a determined face.` |
| **13** | …يبقى الميزانُ **مائلًا إلى الألم** | 6 ث | R2 R3 | `A night park in cold blue moonlight. An old wooden seesaw is tilted heavily to one side; a pile of small fuzzy black felt creatures sits crowded on the low end, pressing it down. The high end is empty. The camera circles slowly around it.` |
| **14** | **قلقٌ**… وتهيُّجٌ… | 4 ث | R1 | `Two quick cuts in cold blue light. First: the young man nervously biting his fingernails, worried eyes. Second: he angrily bangs a ceramic mug down on a side table and a few drops jump out.` |
| **15** | وأرقٌ… وضيقٌ لا يزول | 4 ث | R1 | `Two quick cuts in cold blue light. First: the young man lying in bed wide awake staring at the ceiling, an old round alarm clock beside him showing three o'clock. Second: he sits on the floor with his back against a wall, head in his hands, a blue haze in the room.` |
| **16** | فنعودُ إلى ما أدمنّاه… لا لنستمتع… بل لنوقفَ **الألم** | 8 ث | R1 R2 R3 | `The young man reaches for the smartphone with a pained, unhappy face, not smiling. Cut to the night park: one small weight drops onto the empty high end of the seesaw; it lifts the seesaw only up to level for a moment, then the heavy side sinks back down again.` |
| **17** | لكنّ الخبرَ **الجيّد**… إذا صبرْنا وقتًا كافيًا | 8 ث | R2 R3 | `The same park seesaw as night turns into dawn. The black felt creatures leave it one by one: one yawns and stretches, one climbs down a tiny wooden ladder, one tiptoes away quietly, one waves goodbye carrying a tiny suitcase. Warm golden light starts to rise.` |
| **18** | …يتكيّفُ الدماغ… ويعودُ الميزانُ **مستويًا** | 6 ث | R3 | `The empty wooden seesaw slowly settles perfectly level as the golden sun rises behind it, long warm light across the grass, a few birds in the sky.` |
| **19** | فنفرحُ من جديدٍ بأبسطِ الأشياء: مشيٍ… | 6 ث | R1 + `src/B06_s6_parkdawn.jpg` | `The young man walks relaxed and smiling along a park path at sunrise, golden light through the trees, dew on the tall grass in the foreground. The camera walks beside him.` |
| **20** | …وشروقِ **شمس** | 5 ث | R1 + `src/B07_s6_rooftop_a.jpg` | `On a rooftop at sunrise over a calm city, the young man stands with his eyes closed and his face tilted up to the warm sun, a calm small smile. Slow push in.` |
| **21** | …ووجبةٍ مع **الأصدقاء** | 6 ث | R4 | `A warm home dining room in the evening under one hanging lamp. The young man and his three friends sit around a small wooden table sharing a simple meal, laughing together, steam rising from a cup of tea.` |
| **22** | وما لا يُمحى… نبني حولَه **طريقًا جديدًا** | 8 ث | R1 + `src/B09_s6_trail.jpg` | `A forest trail in golden morning light. A large mossy boulder blocks the old path; the camera stops at it. Then the young man walks into frame and takes a fresh narrow new path that curves around the boulder, and keeps walking away from the camera.` |
| **23** | فكيف يُعيدُ الناسُ ميزانَهم؟ هذا ما نراه في الفصلِ **القادم** | 7 ث | `src/B10_s6_desk.jpg` | `An old wooden desk under a soft desk lamp. A closed hardcover book with a plain cloth cover lies in the middle. A hand opens it and turns a page, and warm golden light spills out of the pages into the room.` |
| — | بصيرة.. نرى ما وراء الحكاية | — | — | **في الكود:** الختام والشعار كما في الشورتات السابقة. |

ملاحظة: اللقطة ١ و٢ هي المشهد الأول الذي جرّبناه، مقسومًا إلى مقطعين ليظهر القفز بوضوح والفأر كبير في المطاردة.

## التكلفة على vidIQ (MiniMax H3 بدقة 768p = 6 كريدت لكل ثانية)

| البند | الحساب | الكريدت |
|---|---|---|
| ٢٣ مقطعًا | 149 ثانية × 6 | ≈ 894 |
| إعادات (حوالي نصف المقاطع مرة واحدة) | | ≈ 450 |
| ٤ صور مرجعية (الخطوة ٠) | السعر يظهر قبل التوليد | قليل |
| **المجموع التقريبي** | | **≈ 1350 من 2000** في Boost |

المقاطع أطول من حاجة الشورت (حوالي 60 ثانية)، ونقصّ من كل مقطع أفضل جزء على الكلمة في الكود.

## الترتيب

1. **الخطوة ٠:** الصور المرجعية الأربع، وتعتمدها.
2. **الجزء الأول (١ إلى ١٠):** قصة الفأر، ونعرضها عليك مركّبة.
3. **الجزء الثاني (١١ إلى ١٦):** الثمن بالأزرق.
4. **الجزء الثالث (١٧ إلى ٢٣):** الخبر الجيّد بالذهبي.
5. التركيب النهائي في الكود مع التسجيل الصوتي والعناوين والمؤثرات والختام.

قبل كل مقطع يظهر سعره، ولا يبدأ شيء إلا بموافقتك.
