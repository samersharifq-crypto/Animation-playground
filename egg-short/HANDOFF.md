أنا صاحب قناة «بصيرة» (شعارها: «بصيرة.. نرى ما وراء الحكاية»). نشتغل على شورت اسمه «القشرة»، ونبي نكمل من حيث وقفنا.

## ⬅️ ابدأ من هنا (آخر تحديث: المشهد 9، الجولة 1 وصلت)
- **خلص:** المشاهد 1 إلى 8، كل واحد في `renders/sceneN.mp4`، ومع بعض في `renders/so_far.mp4` (47 ث).
- **الجاي:** `Z1` بحجمها الأصلي (اللي وصلت 286×512 بس)، بعدين `Z2` على `Z2_in.png` اللي تنبني منها، بعدين `Z3`. `renders/scene9.mp4` فيه Z1 والطير S1/S2، وZ2 وZ3 مغبّشة مكانها.
- **تعديلات مؤجلة (صاحب القناة قال «بعدين»):**
  - المشهد 6: E01 أسفل جسمها اليمين ناقص شوي، وE03 فيها خيط أخضر على اليسار، وR10 القلب في عين وحدة بس.
  - المشهد 5: رقع الأرض في النص (مكان الليلكية والزيتونية)، وخطوط الاهتزاز عند رجول البطلة.
- **الفرع:** `claude/handoff-focused-goldberg-p4wqnk` (مبني على `claude/focused-goldberg-epvsfq`). اشتغل عليه، أو على فرع جديد مبني عليه.
- **الإطارات النهائية مرفوعة** في `frames/scene1` إلى `frames/scene8` بـ`git add -f`، لأن `.gitignore` يتجاهل `frames/*/NN.png`. وأي إطارات جديدة بعد لازم ترفعها بـ`-f`.
- **إعادة البناء** (لو تغيّر شي): `pip install opencv-python-headless`، بعدين أوامر كل مشهد تحت.
  - المشهد 4: `rm -rf build/out/scene4_eggmasks && python3 build/crops.py paste scene4 all && python3 build/scene4_extra.py`.
  - المشهد 5: `python3 build/leave.py scene5` (حوالي دقيقة ونص)، بعدين `assemble.py` و`scene_sound.py`.
  - المشهد 6: `python3 build/scene6.py`، بعدين `assemble.py` و`scene_sound.py`.
  - المشهد 7: `python3 build/scene7.py`، بعدين `assemble.py` و`scene_sound.py`.
  - المشهد 8: `python3 build/scene8.py`، بعدين `assemble.py` و`scene_sound.py`.
  - المشهد 9: `python3 build/scene9.py`، بعدين `assemble.py` و`scene_sound.py`.

### المشهد 9 «الكاميرا ترجع وتكشف كومة القشر» (0:47–0:54، 7 ث = 84 إطار): جاهز لـGemini
**الفكرة:** الكاميرا ترجع لورا 3 خطوات من الحافة الفاضية (آخر إطار في المشهد 8)، وكل خطوة تكشف أكثر: تحت قمة الجرف وحولها كومة قشر بيض مكسّر باهت ما لها نهاية. الطير يدخل من فوق، يحوم فوق الكومة حزين، وبعدين يرتفع ويطلع من الكادر، ويبقى المنظر الواسع فاضي ثانية (قبل الشعار).

**الطريقة (`build/scene9.py`، جديد):**
- **الصورة الأم:** `frames/scene9/00.png` = `frames/scene8/09.png`.
- **كل خطوة لورا = لوحة (canvas):** آخر منظر مصغّر لـ0.62 ومحطوط فوق يسار (`step` في `plan.json`)، عشان ينفتح الفراغ على اليمين والأرض تحت. حوله حافة يعبّيها Gemini. فيه نسختين: `Z1_in.png` (الحافة مغبّشة وأغمق، من نفس الصورة) و`Z1_in_white.png` (الحافة بيضا).
- لما ترجع صورة Gemini (`Z1`): تنطبق على اللوحة بـSIFT من النص الواضح بس، والنص يرجع بكسلاتنا بالضبط، وألوان الحافة تتوحّد معه وتصير أبهت شوي (`fade`). الناتج `L1.png`، ومنه تنبني تلقائي لوحة الخطوة الجاية `Z2_in.png`. يعني **3 جولات**، جولة لكل خطوة.
- **حركة الكاميرا:** زوم ناعم بين المستويات (مثل رافعة تصوير)، وكل رسمة تنعرض إطارين مثل باقي الفيلم: 1–4 الخطوة الأولى، 11–14 الثانية، 20–24 الثالثة. `z` لكل حركة في `moves` (0 = المشهد 8، 3 = أوسع منظر).
- **الطير:** ينقص من `S1` (يطير ومنزّل راسه) و`S2` (جناحاته فوق)، ويتبادلون (S2 كل ثالث رسمة = رفرفة). لين توصل يحط B06. مكانه بيضاوي فوق الكومة، أصغر لما يكون ورا، ويلتفت (`flip`) على حسب اتجاهه. كله في `moves` (`cx` و`by` و`h` ببكسلات الإطار 1438×2576، و`flip` و`angle`)، فعدّل لما نشوف وين رسم Gemini الكومة.
- **`assemble.py`:** صار فيه `"lock": false` (لا يثبّت الكاميرا لأنها تتحرك قصد) و`colour_strength: 0`.
- **الصوت** (جديد في `scene_sound.py`): الريح تكبر مع كل خطوة (`wind` بالحركة)، صيحة حزينة نازلة «پي-يو» مع صداها من الكومة (`chirp_sad`: 7، 17، 27)، ورفرفة خفيفة على رسمات S2 (`flap_fade` 0.97 عشان ما تختفي). التوهج من تحت يطفى. بدون موسيقى.

**الجولة 1 وصلت (Z1 وS1 وS2):**
- **Z1 حلوة:** القمة فوق، وتحتها جدار الجرف، وكومة قشر باهت ملوّن تعبّي تحت. بس Gemini **غيّر الكادر**: حط منظرنا أكبر (0.684 من العرض، مو 0.62) ومكان ثاني، ورسم حافة العشب أعلى من حدود عشبنا. فصار السكربت **يقيس** مكان منظرنا في صورة Gemini (`find_prev`: SIFT بدقة صورة Gemini نفسها) بدل ما يفترضه. وتقدر تفرضه باليد: `levels` في `plan.json` (`{"1": {"s": 0.684, "o": [x, y]}}` بالبكسل).
- **الزوم الناعم ما نفع:** عشبنا يوصل لتحت الكادر، وعشب Gemini ينتهي فوق بجدار، فطلع عشبنا مربع ملصوق فوق القشر حتى مع حافة ناعمة. فصارت **كل خطوة لورا قطع (cut)** لصورة Gemini كاملة (`step.mode: "cut"`)، وداخل كل لقطة الكاميرا ترجع شوي بهدوء (`push` من 1 لـ0، `drift` 0.06). طريقة الزوم باقية (`mode: "zoom"`، مع `soft` و`soft_bottom`) لو جات صور تنطبق أحسن.
- اللقطات: 0 = آخر إطار في المشهد 8 (4 إطارات)، 1–10 = Z1، 11–19 = Z2، 20–35 = Z3.
- **S1 وS2 نجحت:** الطير من الجنب، منزّل راسه، والجناح فوق. قصّه شغال بدون `boxes`.

**البرومبتات** (سطر واحد؛ احفظ كل نتيجة في `crops/scene9/` بالاسم، أي امتداد):

| الاسم | على | البرومبت |
|---|---|---|
| `Z1` | `Z1_in.png` (محادثة جديدة) | `The camera pulls back: below the clifftop the drop opens onto a heap of broken clay eggshells in faded colours.` |
| `Z2` | `Z2_in.png` (محادثة جديدة، تنبني بعد Z1) | `The camera pulls back further: the heap of faded broken eggshells is huge, piled high against the foot of the cliff.` |
| `Z3` | `Z3_in.png` (محادثة جديدة، تنبني بعد Z2) | `The camera pulls far back: the small clifftop rises out of an endless sea of faded broken eggshells, far more than seven.` |
| `S1` | `S_in.jpg` (= B06، محادثة جديدة) | `The orange bird glides to the left, seen from the side, its wings spread and its head bowed, looking down sadly.` |
| `S2` | نفس محادثة S1 | `It beats its wings up over its back, its head still bowed.` |

- لو Gemini خلّى الحافة مغبّشة (حسبها عمق ميدان)، جرّب النسخة البيضا `Z1_in_white.png` بنفس البرومبت، وقدّامه `Fill the white border: `.
- لو رسم Gemini التوهج الوردي أو شي يطلع من تحت: الإغراء ما يبان أبداً، فنعيدها.
- S1 وS2 تقدر تسويها في الجولة الأولى مع Z1.
- لو الطير انقص غلط: ارسم له `boxes` في `plan.json` (بكسلات صورة عرضها 1499، مثل المشهد 8).

**بعد ما توصل الصور (كل جولة):**
```
python3 build/scene9.py
python3 build/assemble.py scenes/scene9.json && python3 build/scene_sound.py scenes/scene9.json
```
- يطبع كم نقطة انطبقت كل خطوة (أقل من 25 = شيّك عليها).
- بعد الجولة الثالثة: عدّل مسار الطير على مكان الكومة، وتنضم المشاهد 1–9 في `renders/so_far.mp4` (54 ث)، وترفع `frames/scene9/*.png` بـ`git add -f`.
- **بعده:** المشهد 10، الشعار «بصيرة.. نرى ما وراء الحكاية» (3 ث، تصميم مو من Gemini).

### المشهد 8 «الطير يطير لفوق» (0:42–0:47، 5 ث = 60 إطار): خلص، `renders/scene8.mp4`
**الجولة 1 وصلت (7 صور):** B01 بس بنفس الكادر تقريباً. من B02 لين B06 رسم Gemini الحافة من جديد (أقرب، وتحتها نار)، فـ**كل الحركات قص ولصق** (`build/scene8.py`، جديد):
- **الحافة الفاضية:** `B_gone.jpg` نجحت (349 نقطة SIFT، والقشر بقى مكانه)، فـ`plate.png` = 00 بدون الطير. مكان الطير في 00: لونه البرتقالي مع أطراف الجناحات (`bird_hole`).
- **قص الطير:** GrabCut من لونه البرتقالي، بس داخل مربع حوله (`boxes` في `plan.json`، بكسلات صورة عرضها 1499)، لأن توهج النار تحت برتقالي بعد وكان ياخذه. العيون ترجع بتعبية الفراغات، والغبار الطاير ينشال. لونه يتوحّد على لونه في 00 (`leave.match`).
- **`path`:** 1 يطلع من القشرة، 2 على الحافة يطل تحت (عيونه ما صارت قلوب)، 3 يطالع فوق، 4 يفتح جناحاته، 5 يرتفع، 6–8 صورة B06 نفسها أعلى وأصغر كل مرة (مثل دمية مرفوعة بسلك)، 9 الحافة فاضية بالقشر بس.
- **الصوت:** خطوات، رمشة على 3، زقزقة على 3 و6، و**رفرفة** (`flap`، جديد في `scene_sound.py`) من 4 لين 8 تخف وهو يبعد. التوهج من تحت يرتفع وهو يطل (2) وينزل. بدون موسيقى.

**البرومبتات (للمرجع):**
- **الصورة الأم:** `frames/scene8/00.png` = `frames/scene7/09.png`.
- **لقطة وحدة B** (`crops/scene8/B_in.png`): الطير وقشره، والحافة يمين، وفوقه فراغ للطيران. محادثة وحدة بالترتيب.
- **الفكرة:** يمشي للحافة ويطل تحت مثل الباقيات، بس **عيونه ما تصير قلوب**: يرفع راسه للسما ويطير.
- لما توصل الصور: سكربت مثل `scene7.py` (لصق كامل لو انطبقت، وإلا قص ولصق على `B_gone`)، و`scenes/scene8.json`، والصوت (رفرفة).

| الاسم | البرومبت |
|---|---|
| `B01` | `The orange bird steps out of its broken shell and walks toward the cliff edge on the right.` |
| `B02` | `It stands at the very edge of the cliff and looks down into the glowing drop.` |
| `B03` | `Its eyes stay round and black; it lifts its head and looks up at the sky.` |
| `B04` | `It spreads its wings wide at the edge, ready to fly.` |
| `B05` | `It flaps its wings and lifts off the edge, its feet off the grass.` |
| `B06` | `It flies up high above the cliff edge, small against the sky.` |
| `B_gone` (محادثة جديدة على `B_in.png`) | `The orange bird is gone; only the broken blue-green shell pieces lie on the grass.` |

### المشهد 7 «التشقق ويطلع الطير» (0:36–0:42، 6 ث = 72 إطار): خلص، `renders/scene7.mp4`
**الجولة 1 وصلت (9 صور)، وكلها انطبقت على `K_in.png` وانلصقت كاملة:**
- طابقناها بالمحتوى: K01 شق واحد، K02 شقوق كثيرة منورة، K03 أكثر، K04 فتحة فوق وشعاع، K05 المنقار البرتقالي، K06 الغطا يرتفع وراس الطير مسكّر عيونه، K07 الطير واقف وجناحاته مفتوحة وعيونه مفتوحة وحوله القشر، K09 ينفض ريشه ويطالع يمين.
- `K07_eyes_on_grass.jpg`: نفس K07 بس عيون البطلة الصلصال طايحة على العشب. ما استخدمناها (تقدر تجربها بدل K07 لو تبي).
- **K07/K08:** أول صورة للطير واقف جات عيونه مفتوحة، فصارت `K08.jpg`. و`K07.jpg` (نفسه بعيون مسكّرة) جات من محادثة جديدة عليها بالبرومبت `The orange bird keeps its wings spread but its eyes are closed, resting.` فيها خطوط حركة خفيفة عند أطراف الجناحات، والطير أصغر شوي من 8 (قفزة صغيرة مقبولة).
- في 7–9 القشر منتشر أوسع من البيضة، فلها بيضاوي أكبر (`oval` بكسور اللقطة، في `plan.json`).
- نور Gemini قوي، فخففنا `light` في `scenes/scene7.json` لنصّه تقريباً. وشلنا صوت الرمشة.
- منقار الطير مفتوح شوي: مقبول لأنه منقار، مو فم.

**التجهيز (للمرجع):**
**الجاهز:**
- **الصورة الأم:** `frames/scene7/00.png` = `frames/scene6/16.png` (قاعدة على الحافة ومسكّرة عيونها، والموسيقى منقطعة).
- **لقطة وحدة K** (`crops/scene7/K_in.png`، رسمها في `sheet.jpg`): البطلة قريبة، تاخذ نص ارتفاع الصورة. محادثة Gemini وحدة، والحركات بالترتيب.
- **`build/scene7.py` (جديد):** لكل حركة طريقتين، يختار تلقائي (`mode: auto`):
  - **لصق كامل:** لو صورة Gemini انطبقت على `K_in.png` (`crops.lock`)، تنلصق كلها داخل بيضاوي ناعم حولها (`target` لـK، و`oval_pad` و`feather`)، فالنور اللي على العشب يجي معها. الألوان تتوحّد من الحلقة اللي برا البيضاوي بس، عشان النور الدافي ما يروح.
  - **قص ولصق:** لو Gemini غيّر الكادر: GrabCut داخل مربع حول البيضة/الطير وقطع القشر (`box` للحركة في `plan.json`، بكسلات الصورة الأصلية؛ أكيد منها: الأزرق المخضر والبرتقالي والنور الأبيض الدافي، وأكيد مو منها: الأخضر)، وتنحط على الحافة الفاضية (`crops/scene7/plate.png` = `crops/scene6/plate.png`) عند `cx` و`by` (أسفل منتصفها: 1020، 1640). الحجم من نسبة الصورة لـK (`scale` يعدّل).
  - تقدر تفرض طريقة: `"mode": "paste"` أو `"lay"`.
  - **أي صورة ما وصلت تنحط مكانها آخر صورة وصلت** (أو 00). الحين كل الحركات = 00، و`renders/scene7.mp4` معاينة توقيت ونور وصوت بس.
- **النور الدافي** (جديد في `assemble.py`، `light` في `scenes/scene7.json`): توهج ذهبي ثاني حولها (`x` و`y` و`r` و`keys` بالحركة و`pulse`)، يكبر مع التشقق ويوصل أعلاه في 6 ويخف لما يوقف الطير. فالنور موجود حتى لو نور Gemini ضعيف. لو نور Gemini قوي، خفّف `keys`.
- **`scenes/scene7.json`:** 72 إطار بالضبط. التوهج الوردي من تحت باقي خفيف (0.15)، وبدون موسيقى.
- **الصوت** (جديد في `scene_sound.py`): `crack` طقطقة قشر (1، 2، 3، 4، 6، 7)، `rattle` القشرة ترجف على العشب (3)، `hum` طنين دافي واطي يكبر مع النور، `chirp` زقزقة صغيرة للطير (8، 9). نبضها يكمل هادي وخفيف (`heart_gain`) و**يوقف** لما ينكسر القشر (`heart_stop: 4`).

**البرومبتات** (سطر واحد، كلها في محادثة وحدة على `K_in.png` بالترتيب، احفظ كل نتيجة في `crops/scene7/` بالاسم، أي امتداد):

| الاسم | البرومبت |
|---|---|
| `K01` | `A thin crack of warm golden light appears across the top of the blue-green egg's shell.` |
| `K02` | `The crack spreads down the shell in zigzag lines, warm light glowing through them.` |
| `K03` | `The egg trembles on the grass; more cracks branch out and the light inside grows brighter.` |
| `K04` | `A small piece of shell at the top breaks off and a beam of warm light shines out of the hole.` |
| `K05` | `A small orange clay beak pokes out through the hole in the shell.` |
| `K06` | `The top of the shell lifts off; the head of a small orange clay bird pushes up out of the egg, its eyes closed.` |
| `K07` | `The orange bird stands up and spreads its small clay wings; the shell falls apart in pieces around it.` |
| `K08` | `The little orange clay bird stands among the broken blue-green shell pieces and opens its round white clay eyes with black pupils.` |
| `K09` | `It shakes its feathers and turns its head toward the cliff edge on the right.` |

- لو Gemini غيّر الكادر كثير أو تغيّر شكل الطير، افتح محادثة جديدة من آخر إطار زين: `python3 build/crops.py cut scene7 K NN K_NN_in.png`.
- شكل الطير في K08 يصير مرجع المشاهد 8 و9، فلو ما عجب صاحب القناة نعيده قبل نكمل.
- لو طلع للبيضة فم (قبل ما تنكسر): `demouth()` في `scene4_extra.py`.

**بعد ما توصل الصور:**
```
python3 build/scene7.py
python3 build/assemble.py scenes/scene7.json && python3 build/scene_sound.py scenes/scene7.json
```
- كل حركة تطبع «pasted whole» أو «cut and laid». لو قص ولصق: ارسم `box` لها (يحتاج يشمل الطير وقطع القشر)، وعدّل `cx` و`by` و`scale` لو ما ركبت.
- بعدها تنضم المشاهد 1–7 في `renders/so_far.mp4` (42 ث)، وترفع `frames/scene7/*.png` بـ`git add -f`.

### المشهد 6 «البطلة لحالها» (0:28–0:36، 8 ث = 96 إطار): خلص، `renders/scene6.mp4`
**الجاهز:**
- **الصورة الأم:** `frames/scene6/00.png` = `frames/scene5/12.png`.
- **`build/scene6.py` (جديد):** كل الحركات قص ولصق (أدوات `leave.py`): البطلة تنقص من صورة Gemini وتنحط على الصورة الفاضية (`crops/scene6/plate.png` = الصورة الأم بدون البطلة).
  - **المشي بثلاث صور بس** (التفاتة، خطوة، خطوة)، تتكرر على طول الطريق للحافة مثل دورة مشي الدمى: E02 وE03 يتبادلون في 2 إلى 6.
  - الإعدادات في `crops/scene6/plan.json`: `hero` (لونها، والصورة الفاضية) و`path` (لكل حركة: الصورة `src`، ومكان أسفل منتصفها `cx` و`by`، وطولها `h`). الجلوس أقصر (`h` 230).
  - **أي صورة ما وصلت تنحط مكانها آخر صورة وصلت**، فالمشهد كله ينبني ويتوقّت من الحين. الحين كله بقصة البطلة من الصورة الأم (تنزلق للحافة): `renders/scene6.mp4` معاينة توقيت وصوت بس.
  - **قصة البطلة من الصورة الأم** (للحركة 07): جانبها اليمين المظلل نفس لون الأرض وGrabCut ياكله، فشكلها مرسوم: بيضاوي للجسم واثنين للرجول (`hero.shape`)، والعيون البيضا تنلقى بلونها.
  - **مكانها الفاضي:** لين توصل `E_gone.jpg`، يتعبّى من الأرض اللي على يمينه بـ260 بكسل (`fill_dx`، Poisson). لما توصل تنطبق بـSIFT تلقائي.
- **اللقطات** (`sheet.jpg`):
  - **E** (`E_in.png`): البطلة مكانها.
  - **R** (`R_in.png`): الحافة، والبطلة محطوطة عليها (انقصت من الإطار 07: `python3 build/scene6.py prep`).
- **`scenes/scene6.json`:** 96 إطار بالضبط. المشي 2–6 بخطوات، الوقوف على الحافة 7، تطل 8، الرجل فوق الفراغ 9 (8 إطارات)، **نص القلب يرمش**: 10 قلب، 11 بدون، 12 قلب (3+3+2 إطار)، ترجع رجلها 13، ترجع لورا 14، تقعد 15، تسكّر عيونها 16 (27 إطار، 2.25 ث سكون).
  - التوهج والموسيقى يرتفعون لين القلب (10–12)، بعدين ينزلون، و**الموسيقى تنقطع فجأة** على 16 (`music_cut`، جديد في `scene_sound.py`). يبقى الريح ونبضها.
  - النبض يبدأ سريع (0.44 ث، مكمل من المشهد 5)، يسرع شوي عند الحافة، ومن 13 يهدى ويخف (`heart_calm`، جديد: `period` أبطأ نبضة، `by` كم يبطئ كل نبضة، `gain` أخف صوت).

**البرومبتات** (سطر واحد، احفظ كل نتيجة في `crops/scene6/` بالاسم اللي في الجدول، أي امتداد):

| الاسم | لقطة | البرومبت |
|---|---|---|
| `E01` | E | `The blue-green egg turns toward the cliff edge on the right and lifts one foot to walk.` |
| `E02` | E | `It takes a step to the right, the other foot lifted behind it.` |
| `E03` | E | `It takes the next step, the first foot lifted now.` |
| `E_gone` | E (محادثة جديدة على `E_in.png`) | `The blue-green egg is gone; the grass where it stood is empty.` |
| `R08` | R | `The blue-green egg leans over the edge and looks down into the glowing drop.` |
| `R09` | R | `It stretches one foot out over the empty drop, the other foot still on the grass.` |
| `R10` | R | `A small half-formed red clay heart flickers in each of its black pupils.` |
| `R13` | R | `Its pupils are round and black again; it pulls its foot back onto the grass.` |
| `R14` | R | `It steps back from the edge, away from the drop.` |
| `R15` | R | `It sits down firmly on the grass, its legs tucked under it.` |
| `R16` | R | `It closes its eyes, calm. It has no mouth.` |

- R11 ما يحتاج صورة: هو R09 مرة ثانية (بدون قلب). وR12 = R10.
- لو Gemini غيّر الكادر ما يضر، لأن كل شي قص ولصق. بس لو تغيّر شكل البطلة كثير (لونها، نقطها)، افتح محادثة جديدة من آخر إطار زين: `python3 build/crops.py cut scene6 R 13 R_13_in.png`.
- لو طلع فم أو خطوط اهتزاز: `demouth()` و`unshake()` في `scene4_extra.py`.

**الجولة 1 وصلت (11 صورة):** كلها مبنية في `frames/scene6/01`–`16`، و`renders/scene6.mp4` فيه المشهد كامل.
- `E_gone.jpg` نجحت (186 نقطة SIFT): مكان البطلة صار أرض نظيفة.
- **Gemini رفع نفس الرجل في E01 وE02 وE03**، فالمشي صار يتبادل: رجل مرفوعة (E01–E03) ثم الرجلين على الأرض (قصة البطلة من الصورة الأم): 1 E01، 2 أم، 3 E02، 4 أم، 5 E03، 6 أم، 7 أم على الحافة.
- **القص الجديد `box_cut`:** لونها الرمادي الأزرق قريب من العشب المظلل، فلون البذرة وحده ما كفى. صار فيه مربع حولها في كل صورة (`hero.boxes` في `plan.json`، بكسلات الصورة الأصلية)، وGrabCut داخله: العشب الأخضر والصخر الدافي أكيد مو هي، الأجزاء الزرقا الواضحة أكيد هي. بعدين القشرة تتعبّى لشكلها المحدّب، والعيون البيضا ترجع كاملة، وأي أخضر على الطرف ينشال. أي صورة جديدة تحتاج مربعها.
- **الحجم بالمساحة، مو بالطول** (`size: area`، الافتراضي): الميلان أو رجل مخفية كانت تكبّرها. `scale` في `path` يعدّل لو لزم.
- **القعدة (الجولة 2):** أول R15 رجعت واقفة (`R15_standing.jpg`). البرومبت اللي نجح: `It sits down on the grass: its round body sinks low and rests on the ground, its two feet poking out in front of it.`
  - **R16 من Gemini ما نفعت** (`R16_mouth.jpg`): رسم فم يبتسم، وبدّل العيون البيضا بجفون صلصال. فـ`R16.jpg` = R15 ومحطوط عليها العيون المسكّرة من `R16_standing.jpg` (تحويل affine من مربع العيون لمربع العيون، ودائرتين ناعمة). يعني لو تغيّرت R15 لازم يعاد هذا اللصق (الكود في رسالة الـcommit `R16 eyes`، والإحداثيات: من `[785,1098]–[1092,1262]` لـ`[730,1092]–[1050,1248]`، ودوائر عند `(805,1170)` و`(975,1170)` نص قطرها 82).
- **باقي عيوب صغيرة:** في E01 أسفل جسمها اليمين ناقص شوي، وE03 فيها خيط أخضر صغير على اليسار. وR10: القلب في العين اليسار بس باين (الثانية مايلة).

**بعد ما توصل الصور:**
```
python3 build/scene6.py
python3 build/assemble.py scenes/scene6.json && python3 build/scene_sound.py scenes/scene6.json
```
- شوف كل إطار: لو انقصت البطلة غلط (جانبها المظلل راح، أو جات معها أرض)، عدّل لهذي الحركة في `path`: `hue` و`sat` و`vmin` و`open` و`box`. ولو `cx` و`by` و`h` ما ركبت على الحافة، عدّلها.
- بعدها تنضم المشاهد 1–6 في `renders/so_far.mp4` (36 ث)، وترفع `frames/scene6/*.png` بـ`git add -f`.

**ناقص من المشهد 5 (للحين):**
- مكان الليلكية: صورة Gemini رسمت تلة عشب مكان الصخر. ومكان الزيتونية معبّى من الأرض اللي جنبه (`fill_dx`). الأرض في النص باينة فيها رقع، وفي المشهد 6 تبقى 8 ث، فلو جات صور فاضية أحسن، بدّلها (`L_gone.jpg` و`O_gone.jpg`)، وأعد بناء المشهد 5 ثم 6.
- خطوط الاهتزاز الصغيرة اللي من المشهد 4 ما زالت عند رجول البطلة.

### المشهد 5 «ثلاث بيضات يروحون ورا بعض بسرعة»: خلص، `renders/scene5.mp4` (0:24–0:28، 4 ث = 48 إطار)
**الجاهز:**
- **الصورة الأم:** `frames/scene5/00.png` = `frames/scene4/12.png`.
- **`build/leave.py` (جديد):** دوال «بيضة تروح من الحافة» صارت عامة (`hull_at` و`empty_plate` و`cut_egg` و`lay` و`match`). والمشهد 4 صار يستخدمها (`scene4_extra.py`)، وتطلع نفس إطاراته 09–12 بالضبط تقريباً.
  - يبني المشهد كله بأمر واحد بترتيب الحركات: `python3 build/leave.py scene5`. يلصق خطوة كل بيضة بـ`crops.py`، ويقص صور الحافة ويحطها، ويحط الصورة الفاضية. الإعدادات في `leave` في `crops/scene5/plan.json`.
  - أي صورة ما وصلت يتخطاها. وما يكمل لبيضة إلا لما توصل صورتها الفاضية (`*_gone.jpg`).
- **`crops/scene5/plan.json`:** ثلاث لقطات بالترتيب: **L** الليلكية (الحركات 1–4)، **O** الزيتونية (5–8)، **C** الكريمية (9–12). رسمها في `sheet.jpg`.
  - O وC `fresh`: تنقص من الإطار اللي تروح فيه البيضة اللي قبلها، عشان تكون الحافة فاضية في اللقطة: `crops.py cut scene5 O 04`، و`crops.py cut scene5 C 08`. يعني المشهد **3 جولات**، جولة لكل بيضة.
  - O تبدأ لصقها عند طرف الكريمية اليمين (`paste_target`)، لأن لونهم واحد تقريباً.
- **`scenes/scene5.json`:** 48 إطار بالضبط. كل بيضة: خطوة، قلوب، نطّة، فاضية (`holds` من 3 إلى 5)، وآخر إطار (البطلة لحالها) 7 إطارات. التوهج والموسيقى يرتفعون مع كل قلوب، وأعلى مع كل بيضة. ضحكة قصيرة قبل نطّة الزيتونية (6) والكريمية (10). خطوات وصوت رفع الرجل في 1 و5 و9 وصوت النطّة في 3 و7 و11.
- **نبض البطلة أسرع:** `heart_period` في `scene_sound.py` (`[أول نبضة, أسرع نبضة, كم يسرع كل نبضة]`)، والمشهد 5: `[0.66, 0.42, 0.025]`. (كانت فيه تجربة صوت على الصورة الأم ثابتة، وانشالت بعد ما خلص المشهد.)
- `crops.py cut` صار يقبل اسم ملف خامس: `cut scene5 O 05 O_05_in.png`، و`egg_only` صار له `vmin` (أقل سطوع لجسم البيضة؛ الليلكية 95 عشان الفراغ الوردي أغمق منها).

**الجولة 1 (الليلكية): وصلت، والحركات 01–04 مبنية.** `renders/scene5.mp4` جزئي (1.5 ث).
- Gemini غيّر الكادر في الصور الأربع، حتى في الخطوة 01 (رسم الحافة من جديد، وما انطبقت). عشان كذا صارت 01 و02 و03 كلها **قص ولصق** (`lay`)، وولا وحدة منها لصق عادي. و`last: 0` معناه إن الصورة الفاضية تعبّي مكان الليلكية في الصورة الأم.
- **تصليحات في `leave.py`:**
  - `cut_egg`: `bgd` ما يمسح شي داخل حدود البيضة. العيون والقلوب صارت أكيد من البيضة، والبيضة مع عيونها تنعبّى كشكل واحد محدّب (convex hull)، لأن نص العين السفلي مظلل وكان GrabCut يشيله.
  - `match`: يقيس لون الجسم بس، بدون العيون والرجول.
  - `hull_at`: لما البيضة تنلقى بلونها، القناع يمتد لتحت عشان ياخذ الرجول (`legs`، 90 بكسل).
- **ناقص:** `L_gone.jpg` رجعت 9:16 بكادر غير (37 نقطة SIFT بس)، ورسم Gemini تلة عشب مكان الصخر ورا الليلكية. مقبولة مؤقتاً، بس هذي الصورة تبقى للمشهد 6. فيه برومبت ثاني تحت، ولو نجح تستبدل `L_gone.jpg` بنتيجته وتعيد البناء.
  - تبديلها ما يأثر على الزيتونية: من صور Gemini للزيتونية ناخذ البيضة بس، ومكانها.
- **ملاحظة:** فيه خطوط اهتزاز كرتونية صغيرة عند رجول الكريمية والزيتونية، جاية من المشهد 4 وموجودة في الصورة الأم. `unshake` صلّح الإطار 03 بس.
- `O_in.png` انقصت من الإطار 04.

**الجولة 2 (الزيتونية): وصلت، والحركات 05–08 مبنية.** `renders/scene5.mp4` جزئي (2.6 ث).
- **ما جات صورة خطوة.** وصلت أربع صور، وطابقناها بالمحتوى: `O_src05.jpg` على الحافة بالقلوب، و`O_src06.jpg` تنط لفوق، و`O_src07.jpg` تغطس، و`O_gone.jpg`. فصار ترتيب الزيتونية: 05 قلوب على الحافة، 06 نطّة، 07 غطسة، 08 فاضية. وتطول 04 لـ4 إطارات بدل الخطوة.
  - كل الحركات قص ولصق (`last: 4`). `at` مربع حول البيضة في 04، لأن لون الأرض قريب من لونها، وبدونه طلع القناع ضخم.
- **`O_gone.jpg` ما نفعت:** Gemini حط الكريمية مكان الزيتونية، فطلعت بيضتين كريمية. الحين مكان الزيتونية يتعبّى من الأرض اللي على يمينه بـ230 بكسل، مدموجة بـPoisson (`fill_dx` في `leave`). شكلها مقبول، بس لو جات صورة فاضية أحسن، تشيل `fill_dx`.
- **`cut_egg`:** العيون تنحسب بس في أعلى 75% من الجسم، عشان ما ينقص معها شي من الأرض.
- `C_in.png` انقصت من الإطار 08.
- برومبتات الجولة 2 كانت نفس جدول الجولة 3 تحت، بس باسم الزيتونية.
- **إعادة الصورة الفاضية حق الليلكية** (للحين ما وصلت؛ محادثة جديدة على `L_in.png`) → `L_gone.jpg`: `The lilac egg is gone. Behind the empty spot is the brown rock of the cliff wall, and the grass in front of it is flat.`

**الجولة 3 (الكريمية): وصلت، والحركات 09–12 مبنية.** الصور الأربع بالترتيب: خطوة، قلوب، نطّة، فاضية (`C_gone.jpg` نجحت: 104 نقطة SIFT، والبطلة بقت مكانها).
- كل الحركات قص ولصق (`last: 8`، و`at` حول الكريمية في 08).
- **لون الكريمية نفس لون الأرض الفاتحة:**
  - `eyes: false`: لأن عيونها بلون جسمها.
  - `open: 31`: يفصلها عن الأرض اللي لازقة فيها، والقص يبقى داخل حدودها مع الرجول تحتها.
  - في 11 بس: `vmin: 130`. صار لكل حركة في `lay` حدود لون خاصة فيها (`hue` و`sat` و`vmin` و`open` و`grow`).
  - و`box` في كل صورة، وإلا يدوّر GrabCut في الصورة كلها ويبطّئ.
- البرومبتات كانت نفس برومبتات الجولة 1، بس باسم الكريمية. وبرومبت الصورة الفاضية: `The creamy white egg is gone; the grass where it stood is empty. The blue-green egg stays at the left edge.`

**بعد الجولة 3:**
```
rm -rf build/out/scene5_eggmasks && python3 build/leave.py scene5
python3 build/assemble.py scenes/scene5.json && python3 build/scene_sound.py scenes/scene5.json
```
بعدها تنضم المشاهد 1–5 في `renders/so_far.mp4` (28 ث)، وترفع `frames/scene5/*.png` بـ`git add -f`.
- لو Gemini رسم فم أو خطوط اهتزاز: `demouth()` و`unshake()` في `scene4_extra.py`.
- لو ما زبطت صورة قلوب أو نطّة لبيضة: نشيل الحركة ونطوّل اللي قبلها في `holds` (المجموع لازم يبقى 48).

### دروس المشهد 4
- **Gemini يرسم فم** حتى لو كتبنا `no mouth`. الحل `demouth()` (يمسح خط الفم). و`It has no mouth.` كجملة كاملة في آخر البرومبت اشتغلت أحسن في I2.
- **Gemini يرسم خطوط اهتزاز كرتونية** مع الضحك. الحل `unshake()`.
- **منطقة اللصق:** خلّها أوسع من البيضة اللي تتحرك (`paste_target`)، وإلا ينقص طرفها (صار مع الليلكية). وخلّها أضيق من مكان بيضة ثانية تحركت، وإلا يرجع شكل البيضة القديم (صار مع البيج في لقطة J).
- **`exclude`** يحمي جزء صغير، مثل عين، بشكل بيضاوي.
- **صاحب القناة يرسل الصور بالترتيب اللي يبيه**، فطابق كل صورة مع البرومبت حقها بالمحتوى، مو بالاسم.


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
- الملفات في مستودع `samersharifq-crypto/Animation-playground`، فرع `claude/handoff-focused-goldberg-p4wqnk` (**أحدث نسخة**، فيها المشاهد 1 إلى 8 وتجهيز المشهد 9؛ قبله `claude/focused-goldberg-epvsfq` ثم `claude/inspiring-cerf-iv9ts9` ثم `claude/zealous-brown-y203gd` ثم `claude/egg-short-handoff-17ksxd` ثم `claude/egg-short-handoff-h1yys7` ثم `claude/egg-short-handoff-mln9td` ثم `claude/zen-bell-sf2uea`)، مجلد `egg-short/`. وأصوات البيض في مجلد `egg-voice-tests/`.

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

## سجل المشاهد اللي خلصت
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

**المشهد 3 خلص، وصاحب القناة اعتمده («ممتاز»):** `renders/scene3.mp4` (5 ث). والمشاهد الثلاثة مع بعض في `renders/so_far.mp4` (18 ث).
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

**إعادة بناء المشهد 3:**
```
pip install opencv-python-headless
rm -rf build/out/scene3_eggmasks
python3 build/crops.py paste scene3 all     # 01-04
python3 build/scene3_extra.py               # 05-07 + crops/scene3/plate.png
python3 build/assemble.py scenes/scene3.json && python3 build/scene_sound.py scenes/scene3.json
```
بعدها تنضم المشاهد 1 و2 و3 بـ`ffmpeg -f concat -c copy` في `renders/so_far.mp4` (18 ث).

## المشهد 4 «الثالثة تضحك» (0:18–0:24، 6 ث): خلص، `renders/scene4.mp4`، والمشاهد 1–4 في `renders/so_far.mp4` (24 ث)
- **الثالثة = البيج** (الأقرب للحافة)، والليلكية وراها.
- **الصورة الأم:** `frames/scene4/00.png` = `frames/scene3/07.png` (تنبني من جديد بأوامر المشهد 3، لأن `frames/*/NN.png` ما تنرفع للمستودع).
- **اللقطات** في `crops/scene4/plan.json` (رسمها في `sheet.jpg`):
  - **I** (`I_in.png`): البيج والليلكية يضحكون. **بدون** `egg_only` عشان ضحكة الليلكية تنلصق بعد.
  - **J** (`J_in.png`): الكريمية والزيتونية يضحكون.
  - **K** (`K_in.png`): البطلة تنكمش.
  - **I2:** البيج تمشي للحافة وتنط، بـ`egg_only [8, 20]` و`sat: 60` (لون البيج hue ~13، sat ~100). علامتها `fresh: true`: ما تنقص من الصورة الأم، تنقص من آخر إطار بعد ما تنلصق 01–06:
    `python3 build/crops.py cut scene4 I2 06` → `crops/scene4/I2_in.png`، ويتفتح لها محادثة Gemini جديدة.
- **جديد في الأدوات:**
  - `crops.py cut <scene> <chain> <frame>` يقص لقطة وحدة من أي إطار (بدل ما نسوي `H04_in.png` باليد).
  - `sat` في إعدادات اللقطة: أقل تشبّع للون جسم البيضة في `egg_only` (الافتراضي 70).
  - `scene_sound.py`: `laugh` (ضحكة من `egg-voice-tests/` على حركة معيّنة، متقطعة «ها-ها» بـ`rate`) و`echo` (صدى من تحت: `delay` و`taps` و`decay` و`lp` و`pan` على يمين الكادر). تجربة الصوت على الصورة الأم ثابتة: `renders/scene4_sound_preview.mp4`.
- **التوقيت** في `scenes/scene4.json`: 72 إطار بالضبط. الضحك في 1–4 و6، وقلب البطلة شغال من 0، والموسيقى ترتفع عند القلوب (10).

**وصل لحد الحين (01–05):** `renders/scene4.mp4` جزئي (3.5 ث).
- **J:** 01 و03 من Gemini. في 03 رسم Gemini خطوط اهتزاز كرتونية، و`build/scene4_extra.py` يشيلها (`unshake`).
  - `paste_target` لـJ ينتهي عند 0.455، لأن صورة J فيها طرف البيج القديم، ولو وصل اللصق له يرجع يبان.
- **I:** 02 و04 بس. صورة Gemini الأولى (`I_src_mouth.jpg`) طلع للبيج فيها فم كبير فما استخدمناها، فما فيه حركة 06.
  - الليلكية طلع لها فم في 02 و04، و`demouth` في `scene4_extra.py` يشيله. صناديقه في `extra.demouth` في `plan.json`، وتنطبق بعد على 03 و05 لأنهم مبنيين فوق 02 و04.
  - `exclude` يحمي عين الزيتونية اليمين بس.
- **K:** 05 البطلة تنكمش، وصوت الضحك مستمر عليها.
- `I2_in.png` انقصت من الإطار 05.
- **I2:** 07 و08 من Gemini ولصقها بـ`egg_only`. في 08 رجعت الليلكية واقفة ورا البيج، وأصغر شوي.
- **09 إلى 12:** Gemini بعّد الكاميرا فيها، فالصور محفوظة `I2_src09.jpg` إلى `I2_src12.jpg`. والحل في `moves_09_12()` في `scene4_extra.py`:
  - **الصورة الفاضية:** `I2_empty.jpg` من Gemini (برومبت `The beige spotted egg is gone. Only the lilac egg stands there on the grass.` على `I2_08_in.png`، وهي قصة I2 من الإطار 08). تنطبق بـSIFT وتعبّي بس مكان البيج في 08 (`beige08_seed`).
  - **09 و10 و11:** البيج مقصوصة بـGrabCut من صور Gemini، ومحطوطة على الصورة الفاضية بنفس مكان التيراكوتا على الحافة في المشهد 3. الإعدادات في `extra.m09` و`m10` و`m11`.
  - **12** = الصورة الفاضية.
- **إعادة البناء:** `rm -rf build/out/scene4_eggmasks && python3 build/crops.py paste scene4 all && python3 build/scene4_extra.py`، بعدها `assemble.py` و`scene_sound.py`.
- **الخطوة الجاية:** المشهد 5 (ثلاث بيضات يروحون ورا بعض بسرعة، 4 ث). الصورة الأم = `frames/scene4/12.png`.

**البرومبتات** (سطر واحد، كل لقطة في محادثة جديدة، احفظ كل نتيجة `crops/scene4/NN.png`):

| # | لقطة | البرومبت |
|---|---|---|
| 01 | J | `The two eggs lean back and laugh, their eyes squeezed into happy curves.` |
| 03 | J | `They rock forward, still laughing, their bodies shaking.` |
| 02 | I | `The spotted beige egg leans back laughing at someone on the left, its eyes squeezed into curves; the lilac egg laughs too.` |
| 04 | I | `Both eggs bend forward, shaking with laughter.` |
| 06 | I | `The beige egg leans back again, laughing harder, one foot lifted off the grass.` |
| 05 | K | `The blue-green egg shrinks down a little and looks at the ground, ashamed.` |
| 07 | I2 | `The beige egg turns toward the cliff edge on the right and lifts one foot to walk.` |
| 08 | I2 | `It walks to the right, closer to the cliff edge.` |
| 09 | I2 | `It stands at the very edge of the cliff, both feet at the rim.` |
| 10 | I2 | `It leans over the edge and its pupils turn into small red clay hearts.` |
| 11 | I2 | `It leaps off the edge, in the air above the dark drop.` |
| 12 | I2 | `The beige egg is gone. The cliff edge is empty.` |

- لو Gemini غيّر الكادر في I2 بعد 4–5 حركات: محادثة جديدة من `cut scene4 I2 NN`. ولو ما زبطت 11 أو 12، نستخدم حلول المشهد 3 (`scene3_extra.py`: قص البيضة، والحافة الفاضية من الإطارات).
- **بعد ما توصل الصور:**
```
python3 build/crops.py paste scene4 all
python3 build/crops.py cut scene4 I2 06     # بعد 01-06 بس
python3 build/assemble.py scenes/scene4.json && python3 build/scene_sound.py scenes/scene4.json
```
بعدها تنضم المشاهد 1–4 في `renders/so_far.mp4` (24 ث).

## دروس المشهد 3 (أدوات جديدة)
- **لما Gemini يغيّر الكادر**، ثلاث حلول:
  1. **محادثة جديدة** من قصة آخر إطار ناجح بنفس حدود اللقطة. صورتها غالباً تنطبق (`crops.lock`)، حتى لو رسم الحافة غير، فناخذ منها البيضة بس.
  2. **قص البيضة** بـGrabCut من الصورة اللي تغيّر كادرها، وحطها مكان البيضة في كادرنا (`cutout` و`lay` في `scene3_extra.py`).
  3. **حافة فاضية** تنبني من الإطارات اللي البيضة كانت فيها بأماكن مختلفة (`plate()`).
- الصور اللي يرسلها صاحب القناة أحياناً تكون مصغّرة، مثل 382×512. اطلب الحجم الأصلي لو تفرق.

**المشهد 3 (الأصل) «الثانية»: برومبتاته كانت كذا**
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
