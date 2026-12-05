أنا صاحب قناة «بصيرة» (شعارها: «بصيرة.. نرى ما وراء الحكاية»). نشتغل على شورت اسمه «القشرة»، ونبي نكمل من حيث وقفنا.

## الفكرة
- شورت صامت، دقيقة واحدة بالكثير، عمودي 9:16، بأسلوب الصلصال (claymation): إحساس إن أحد يحرك المجسمات بيده صورة صورة.
- الموضوع: مقاومة الشهوات، والناس اللي تنخدع بمظاهر الدنيا.
- 7 بيضات على حافة جرف، ألوانها وأشكالها مختلفة، لكن ما لأحد منها صفة أو قصة خاصة.
- كل بيضة تسوي نفس الشي: تمشي للحافة على رجول صلصال صغيرة، تطل تحت، تصير بؤبؤ عيونها قلوب حمراء تنبض، تنط، وما ترجع.
- الإغراء ما يظهر أبداً: بس توهج وموسيقى مكتومة طالعة من تحت.
- البيضة الثانية تلتفت على البطلة مستغربة. الثالثة تضحك عليها باستهزاء، والباقيات يضحكون معها، والضحك يرجع صداه من تحت. بعدها تروح ثلاث بيضات ورا بعض بسرعة.
- البطلة (بيضة بيضاوية لونها أزرق مخضر فاتح، فيها نقط بنية) تراقب متوترة وخايفة ما تقدر تقاوم. قلبها يدق أسرع وترجع لورا.
- تبقى لحالها، تروح للحافة وتمد رجلها فوق الفراغ، ويرمش في عيونها نص قلب. ترجع، وتقعد بثبات، وتسكّر عيونها، وتنقطع الموسيقى.
- تتشقق بنور دافي ويطلع منها طير برتقالي. يمشي للحافة مثل الباقيات، لكنه يطير لفوق.
- الكاميرا ترجع لورا على 3 خطوات وتكشف كومة ضخمة ما لها نهاية من قشر البيض المكسر، أكثر بكثير من 7، بألوان باهتة. الطير يحوم حزين، ويرتفع، وبعدها الشعار بس.

## الصوت
- بدون راوي وبدون موسيقى خلفية، إلا الموسيقى المكتومة من تحت، وتختفي لما يفقس الطير.
- البيض يتكلم ويضحك بكلام مو مفهوم، مسوّى من صوتي بعد ما رفعنا طبقته (الملفات egg_a وegg_b وegg_c وchorus).
- البطلة ما لها صوت، بس نبض قلبها.

## طريقة الإنتاج المعتمدة
- أنا أولّد كل إطار صورة كاملة في Gemini. كل صورة تعديل على اللي قبلها: البيضة تتحرك بضع مليمترات، كأن يد حركتها.
- Claude يستلم الصور ويسوي التالي:
  - يرتبها على 12 إطار في الثانية، كل صورة تنعرض إطارين.
  - يثبّت الكاميرا ويوحّد الألوان.
  - يصلح الصور الغلط أو يشيلها.
  - يضيف التوهج والرجفة الخفيفة والصوت.
  - يطلّع الفيديو بمقاس 1080×1920.
- البرومبتات: مشهد واحد في كل مرة، مو كل المشاهد مرة وحدة.

## تجارب ما نفعت، لا نكررها
- **فيديو Gemini/Veo من صورة:** حرّك البيضة الغلط، وطلع لها فم، ورجعت البيضة بعد ما طاحت، وفيه قطع، ومقاسه 16:9.
- **قطع ملصوقة يحركها الكمبيوتر** (عيون ورجول مرسومة فوق صورة البيضة): الحركة طلعت رقمية، والظل والإضاءة ثابتين.

## الجاهز
- صورة الديكور: قمة صلصال خضراء، والحافة على اليمين، وتحتها فراغ مظلم، وسماء مرسومة، وغيوم قطن معلقة بسلك، وتوهج وردي.
- صورة البيضة السماوية لحالها.
- صورة البطلة لحالها.
- الملفات في مستودع `samersharifq-crypto/Animation-playground`، فرع `claude/zen-bell-sf2uea` (أحدث نسخة؛ بدأ من `claude/exciting-feynman-ncu9ky`)، مجلد `egg-short/`. وأصوات البيض في مجلد `egg-voice-tests/`.

## خطة المشاهد (معتمدة)
10 مشاهد، حوالي 170 صورة، حوالي 57 ثانية. كل مشهد له ملف إعدادات في `scenes/` ومجلد صور في `frames/sceneN/`، ويتسلّم برومبتاته لما يخلص اللي قبله.

| # | المشهد | الوقت | المدة | الصور تقريباً |
|---|---|---|---|---|
| 1 | الحافة | 0:00–0:06 | 6 ث | 17 (برومبتاتها جاهزة) |
| 2 | الأولى: السماوية تمشي وتطل وتصير عيونها قلوب وتنط، والبطلة تنتفض وترجع لورا | 0:06–0:13 | 7 ث | 25 |
| 3 | الثانية تلتفت على البطلة مستغربة، ثم تروح | 0:13–0:18 | 5 ث | 18 |
| 4 | الثالثة تضحك على البطلة، والباقيات يضحكن معها، والصدى من تحت، ثم تروح | 0:18–0:24 | 6 ث | 20 |
| 5 | ثلاث بيضات تروح ورا بعض بسرعة | 0:24–0:28 | 4 ث | 16 |
| 6 | البطلة لحالها: تمد رجلها فوق الفراغ، نص قلب يرمش، ترجع، تقعد، تسكّر عيونها، تنقطع الموسيقى | 0:28–0:36 | 8 ث | 24 |
| 7 | التشقق بنور دافي، ويطلع الطير البرتقالي | 0:36–0:42 | 6 ث | 20 |
| 8 | الطير يمشي للحافة مثل الباقيات، ويطير لفوق | 0:42–0:47 | 5 ث | 16 |
| 9 | الكاميرا ترجع 3 خطوات وتكشف كومة القشر الباهت، والطير يحوم حزين ويرتفع | 0:47–0:54 | 7 ث | 14 |
| 10 | الشعار «بصيرة.. نرى ما وراء الحكاية» | 0:54–0:57 | 3 ث | 1 (تصميم، مو من Gemini) |

- لو احتجنا نخفف: مشهد 5 يقصر، ومشهد 9 أغلبه حركة كاميرا.
- السكون يُطوَّل بتكرار نفس الصورة في `holds`، مو بصور جديدة.

## المشهد 1: الحافة (0:00–0:06)

**الصورة الأم:** افتح محادثة جديدة في Gemini، وارفع صورة الديكور وصورتي البيضتين، واكتب:

```
Vertical 9:16 photo of a real claymation stop-motion miniature set. Use the attached clifftop set exactly as the background, and the two attached eggs exactly as they look. Seven plasticine eggs stand on short beige clay legs with round feet on the green clay grass, in a loose group near the cliff edge on the right, all facing the camera. Each egg has two round white clay eyes with black clay pupils pressed onto its front, no mouth, no other face parts.
From left to right: the pale blue-green speckled egg (attached) standing a little apart on the far left; an almost round creamy white egg; a long pointed olive brown egg with dark scribble marks; a short wide sandy beige egg with chocolate blotches; a tall narrow pale lilac egg with fine freckles; a small plump terracotta egg with red-brown spots; the bright sky blue elongated egg (attached) closest to the cliff edge.
All eggs about the same size, real soft contact shadows on the clay grass, a faint warm pink and golden glow rising from below the cliff edge. Visible fingerprints and tool marks, macro lens, shallow depth of field, locked-off camera, no text.
```

**الصورة الأم الحالية:** `frames/scene1/00.jpg` (اعتمدناها، لا تتولد من جديد).

## ⬅️ وين وقفنا (ابدأ من هنا)
**المشهد 1 خلص:** `renders/scene1.mp4` (6 ث، 1080×1920، مع الصوت).
- الحركات اللي فيه: `00، 02، 03، 07، 09، 10، 13، 15، 16`.
- Gemini ما قدر يسوي 04 و05 (الهمس) و06 (الكريمية والزيتونية يطالعون يمين)، فانشالت ونرضى بالمشهد كذا. عشان يبقى 6 ث طوّلنا 03 لـ6 إطارات و07 لـ8.
- صورة اللقطة C رجعت من Gemini بكادر مختلف (`crops/scene1/C_src.jpg`)، فاللصق العادي ما زبط. انقصت كل بيضة منها لحالها ولصقناها فوق الصورة الأم (`transplants` في `plan.json`، ودالة `transplant` في `crops.py`):
  - **03:** عيون التيراكوتا بس.
  - **07:** البيج كاملة، وعيون الليلكية، وعيون التيراكوتا.
- البطلة: 09 و15 و16 من Gemini. حدود اللقطة E ضيّقناها مع حافة ناعمة (`feather`) عشان ما تتلطخ البيضة الكريمية.
- الصور اللي رجعت بدون تغيير انحفظت `06_old.png` (D) و`09_old.png` (E)، وما تُستخدم.

**المشهد 2 خلص:** `renders/scene2.mp4` (7 ث). والمشهدين مع بعض في `renders/so_far.mp4` (13 ث).
- الحركات: `00` (آخر إطار من المشهد 1) ثم من 01 إلى 11.
- **السماوية (F):** 01 إلى 07 من Gemini ولصقها عادي.
  - **09 (الطيحة):** Gemini غيّر الكادر فيها (`F_src09.jpg`). شلنا البيضة الطايرة من 07 وحطينا البيضة الطايحة تحت الحافة.
  - **10 (الحافة فاضية):** نفس الشي، شلنا البيضة من 07 بدون ما نحط شي مكانها.
  - كلها في `transplants` في `crops/scene2/plan.json`. `clear` أشكال بيضاوية تنعبّى من صورة الديكور الفاضية (`plate`: `assets/C2_clifftop.jpg`)، وتتلوّن على لون الفراغ اللي حولها. `keep` تحمي البيضة البرتقالية، والعشب الأخضر محمي تلقائياً، و`match: false` معناه البيضة ما تتلوّن على لون الصورة الأم.
- **البطلة (G):** 08 تنتفض، و11 ترجع لورا. ما جات 12، فـ11 تطول لآخر المشهد.
  - `paste_target` يوسّع منطقة اللصق عشان ما يبان خط، و`exclude` يحمي البيضة الكريمية.
- الصور اللي رجعت بدون تغيير ما استخدمناها.


**آخر تحديث (تثبيت الحافة):** Gemini كان يرسم حافة الجرف من جديد في كل صورة، فكانت تتغير بين المشهد 1 والمشهد 2. الحين ناخذ من Gemini البيضة بس (`egg_only`)، وتحت السطر `ground_y` الأرض صورة وحدة ثابتة (`crops/scene2/ground.png`). التفاصيل تحت في «Fixed rim». صاحب القناة شاف النتيجة وعجبته.
- الإطارات النهائية للمشهدين محفوظة في `frames/scene1/*.png` و`frames/scene2/*.png`، وتنبني من جديد بـ`python3 build/crops.py paste sceneN all`.
- إعادة البناء: أولاً `pip install opencv-python-headless`، بعدين `python3 build/assemble.py scenes/sceneN.json`، بعدين `python3 build/scene_sound.py scenes/sceneN.json`، وآخر شي تدمج المشاهد بـ`ffmpeg -f concat` في `renders/so_far.mp4`.
- **H_in.png الجديدة** (انقصّت بعد تثبيت الحافة) هي اللي تنرفق مع برومبتات المشهد 3. الخطوة الجاية: ننتظر صاحب القناة يرسل نتايج Gemini من 01 إلى 07، بعدين نسميها `crops/scene3/01.jpg` إلى `07.jpg`، ونشغّل `paste scene3 all` ثم `assemble` ثم `sound`. ونفكر نستخدم `egg_only` و`ground_y` هنا بعد، عشان الحافة ما تتغير.

**المشهد 3 خلص (نسخة أولى):** `renders/scene3.mp4` (5 ث). والمشاهد الثلاثة مع بعض في `renders/so_far.mp4` (18 ث).
- **01 إلى 04** من Gemini، ولصقناها بطريقة `egg_only` (`[0, 12]`، لون التيراكوتا). البيضة ما التفتت يسار فعلياً، بس فيها حركة ميلان واستغراب.
- **05 و07:** Gemini غيّر الكادر فيها (`H_src05.jpg` و`H_src07.jpg`). الصورة `H_src_alt.jpg` (البيضة واقفة تطالع الكاميرا) ما استخدمناها.
- **06 (القفزة):** ما جات من Gemini.
- الحل في `build/scene3_extra.py` وإعداداته في `extra` في `crops/scene3/plan.json`، ويشتغل بعد `crops.py paste scene3 all`:
  - **الحافة الفاضية** (`crops/scene3/plate.png`): تنبني من الإطارات 00 إلى 04، كل بكسل من إطار ما كانت البيضة فيه. اللي ما بان في أي إطار يتعبّى كالتالي: الفراغ فوق الحافة صف صف من جانبيه، والعشب بـPoisson من نسيج على بعد `fill_dx` يمين.
  - **05:** البيضة أم القلوب مقصوصة من `H_src05.jpg` بـGrabCut، وراسها مرسوم بشكل بيضاوي لأنه كان لازق في البيضة البيج. وانحطت مكان بيضة 04 بنفس الحجم.
  - **06:** من صورة Gemini الثانية `H_src06.jpg`، اللي انسوت من `H04_in.png` في محادثة جديدة. تنطبق على كادرنا، بس Gemini صغّر فيها الحافة، فأخذنا البيضة بس ونقلناها بـ`dx` و`dy` عشان تكون فوق الفراغ. القناع هو الإطار الخارجي (convex hull) للبيضة مع عيونها. والطريقة القديمة (القصة المايلة) لسا موجودة في `m06._old`.
  - `H_src07b.jpg` (الحافة الفاضية في محادثة جديدة): الحافة فيها صغيرة، ما استخدمناها.
  - **07:** الحافة الفاضية.
- **ملاحظات:**
  - مكان البيضة في الحافة الفاضية فيه نعومة بسيطة لو تقرّبت.
  - لو جانا من Gemini حافة فاضية نظيفة بنفس الكادر، أو صورة قفزة حقيقية، نبدّلها.

**المشهد 3 (الأصل) «الثانية» (برومبتاته عند صاحب القناة الحين)**
- الصورة الأم `frames/scene3/00.png` هي آخر إطار من المشهد 2.
- اللقطة `crops/scene3/H_in.png` (التيراكوتا عند الحافة). التوقيت في `scenes/scene3.json` (5 ث).

| # | البرومبت |
|---|---|
| 01 | `The orange spotted egg turns around and looks to the left with puzzled eyes.` |
| 02 | `It tilts its body to one side, still looking left, confused.` |
| 03 | `It turns back toward the cliff edge and lifts one foot to walk.` |
| 04 | `It steps onto the very edge of the cliff, both feet at the rim.` |
| 05 | `It leans over the edge and its pupils turn into small red clay hearts.` |
| 06 | `It leaps off the edge, in the air above the dark drop.` |
| 07 | `The orange egg is gone. The cliff edge is empty.` |

## أداة التركيب (جاهزة)
- ارفع صور المشهد في `egg-short/frames/scene1/` بأسماء `00.png` (الأم) ثم `01.png` … `16.png`. المحاولات المكررة: `05b.png`.
- `python3 build/assemble.py scenes/scene1.json`: يثبّت الكاميرا (يطابق كل صورة على الصورة الأم ويتجاهل البيض المتحرك)، يوحّد الألوان على منطقة السماء، يعرض كل صورة إطارين على 12 إطار/ث، ويضيف التوهج النابض والرجفة والوميض والحبيبات، ويطلع 1080×1920.
- `python3 build/scene_sound.py scenes/scene1.json`: ريح، موسيقى مكتومة من تحت (ترتفع مع نبض التوهج في الحركة 8)، همس بيض في الحركتين 4 و5، خطوات صلصال في 11 و13، نبض قلب البطلة من الحركة 9. الناتج `renders/scene1.mp4`.
- مدة كل صورة، والصور المستبعدة، وأماكن الأصوات كلها في `scenes/scene1.json`. المشهد مضبوط على 6 ثوانٍ بالضبط (72 إطار): الصورة الأم ثانية ونص، والسكون في 14 و16 أطول.

## طريقة القص واللصق (المعتمدة للمشهد 1)
البيض صغير في الكادر الكامل، فـGemini يرجّع نفس الصورة مهما كان البرومبت. الحل: لقطة قريبة لكل بيضة (أو بيضتين)، وكل لقطة لها محادثة Gemini وحدة تنطبق فيها حركاتها بالترتيب.
- الصورة الأم: `frames/scene1/00.jpg`. اللقطات: `crops/scene1/A_in.png` … `E_in.png`، وحدودها في `crops/scene1/plan.json` (ورسمها في `sheet.jpg`).
- A البيضة السماوية: 02، 10، 11، 12، 13 | B التيراكوتا: 03 | C الليلكية + البيج: 04، 05، 07 | D الكريمية + الزيتونية: 06 | E البطلة: 09، 15، 16.
- الحركات 01 و08 و14 ما تتولد: نبض التوهج والسكون يتسوى في التركيب.
- نتيجة كل حركة تنحفظ `crops/scene1/NN.png`، وبعدها `python3 build/crops.py paste scene1 all` يركّبها فوق بعض بالترتيب في `frames/scene1/`. اللصق يصير بس داخل حدود البيضة المستهدفة وبس في المنطقة اللي تغيّرت، وباقي الكادر يبقى بكسلات الصورة الأم.
- بعدها `assemble.py` ثم `scene_sound.py` كالعادة.

## قاعدة برومبتات Gemini (من التجربة)
- لا نكتب «exactly» ولا «identical» ولا «unchanged» ولا «Keep everything else»: كل ما زادت كلمات التثبيت رجّع Gemini نفس الصورة.
- نكتب سطر واحد قصير يوصف اللحظة الجاية، كأنها الصورة اللي بعدها في الفيلم. التثبيت مو شغلة Gemini: أداة اللصق تثبّت باقي الكادر.

### Fixed rim (scene 2, chain F)
Gemini redraws the cliff rim on every image, so pasting its whole crop made the edge change from frame to frame.
- `egg_only: [hue_lo, hue_hi]` takes only the egg's pixels from Gemini (body hue, legs, eyes, hearts). Where the egg used to be (the master plus the saved masks in `build/out/<scene>_eggmasks/`), the previous frame shows through.
- `ground_y` + `ground_plate`: below that row the frame is one fixed ground picture, `crops/scene2/ground.png`. It was built from scene1/10.png: the lifted foot is taken from scene1/00.jpg, and the standing foot is painted over with grass copied from 105 px to the right. The feet are drawn on top of it: bright pixels that differ from the ground and hang below the egg's body.
- After changing the plan: `rm -rf build/out/scene2_eggmasks && python3 build/crops.py paste scene2 all`.
