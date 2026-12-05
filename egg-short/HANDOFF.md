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
- الملفات في مستودع `samersharifq-crypto/Animation-playground`، فرع `claude/exciting-feynman-ncu9ky`، مجلد `egg-short/`. وأصوات البيض في مجلد `egg-voice-tests/`.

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

**الحركات (النسخة 2):** النسخة الأولى كانت ترجّع نفس الصورة، لأن «everything else exactly unchanged» كانت أقوى من الحركة، والحركات كانت أصغر من أن تنشاف. القاعدة الحين: الحركة أول، وتكون واضحة وكبيرة، وتوصف الحالة النهائية. والتثبيت يجي بعدها. التوهج ما نولّده في Gemini، يضاف في التركيب، فالحركتان 1 و14 انشالت.

قالب كل حركة (في نفس المحادثة، على آخر صورة صحيحة):

```
Edit this image. Make this ONE clearly visible change: <الحركة>.
Keep the same set, camera angle, framing, lighting, and the same seven eggs in the same places with the same colors and shapes.
```

| # | الحركة (تنحط مكان `<الحركة>`) |
|---|---|
| 01 | لا تولَّد (توهج، يضاف في التركيب) |
| 02 | the sky blue egg on the right now looks to the right at the cliff edge: move its black pupils all the way to the right side of its white eyes |
| 03 | the small terracotta egg now also looks to the right at the cliff edge: move its black pupils all the way to the right side of its white eyes |
| 04 | the pale lilac egg and the sandy beige egg tilt their whole bodies about 10 degrees toward each other, like two friends whispering |
| 05 | the pale lilac egg and the sandy beige egg tilt even more toward each other until their tops almost touch, and their pupils look at each other |
| 06 | the creamy white egg and the olive brown egg now look to the right at the cliff edge: move their pupils all the way to the right side of their eyes |
| 07 | the pale lilac egg and the sandy beige egg stand straight up again and look to the right at the cliff edge |
| 08 | the six eggs on the right all lean their bodies forward toward the cliff edge, as if pulled by it, their pupils fixed on the edge |
| 09 | the pale blue-green speckled egg on the far left looks to the right at the other eggs with worried eyes: its pupils move to the right and its body leans back a little |
| 10 | the sky blue egg lifts its right leg off the grass, its foot clearly in the air, its body leaning toward the edge |
| 11 | the sky blue egg puts its right foot down on the grass closer to the cliff edge, about a quarter of its own width further right |
| 12 | the sky blue egg lifts its left leg off the grass, its foot clearly in the air |
| 13 | the sky blue egg puts its left foot down next to the right one, so the whole egg now stands closer to the cliff edge |
| 14 | لا تولَّد (سكون، الصورة 13 تطوّل) |
| 15 | the pale blue-green speckled egg closes its eyes: its white eyes become thin curved dark clay lines |
| 16 | the pale blue-green speckled egg opens its eyes again, looking to the right at the sky blue egg |

**قواعد التوليد:**
- إذا رجعت نفس الصورة: اكتب في نفس المحادثة `The change is not visible. Do it again, more clearly:` ثم سطر الحركة.
- إذا تحركت بيضة ما المفروض تتحرك، أو تغيّر شكلها، أعد نفس الحركة.
- كل 5 أو 6 صور، أو إذا خربت المحادثة: افتح محادثة جديدة، ارفع آخر صورة صحيحة، وكمّل منها.
- سمِّ الصور برقم الحركة (`00.png`، `02.png` …)، والمحاولات المكررة `05b.png`. ارفعها كلها حتى الغلط منها.

## الخطوة الجاية
أنا أولّد صور المشهد 1 وأرفعها، وأنت تركّبها فيديو. بعدها تعطيني برومبتات المشهد 2 «الأولى» بنفس الطريقة: البيضة السماوية تمشي للحافة، وتطل، وتصير عيونها قلوب، وتنط، والبطلة تنتفض وترجع لورا.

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
