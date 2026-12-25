# تسليم المشروع — شورتات «أمة الدوبامين» (الفصل الرابع) لقناة بصيرة

اقرأ هذا الملف أولًا في أي محادثة جديدة. فيه كل التعليمات والقرارات حتى 2026-12-23.

> **الحالة (2026-12-23):** الشورتات ١–٤ خلصت وتسلّمت (فيديو بصوت المستخدم + مؤثرات + بيانات النشر SHORTn_PUBLISH.md). **باقي ٣ شورتات (٥، ٦، ٧).** التالي: الشورت ٥، يجاوب سؤال نهاية الشورت ٤ «الأسبوعان الأوّلان هما الأصعب… فكيف تعبرهما؟». النص والمشاهد في ملف المشروع (Claude Doc) أدناه.
> **البداية في محادثة جديدة:** `./dopamine-ch4/setup_workdir.sh <مجلد في scratchpad>` يبني مجلد العمل كله (السكربتات، القصاصات t3_/t4_، الخلفيات، sfxlib، الأصوات المنقّاة، إطارات الشعار fr8 وبطاقة الراعي fr9b). كل الريندر يشتغل من هذا المجلد، ثم انسخ السكربت اللي تعدّله منه للمستودع.

## 1. المشروع

- **القناة:** بصيرة. الشعار «بصيرة.. نرى ما وراء الحكاية». اكتب للمستخدم بالعربي، بلهجة خليجية وبإيجاز. نص التعليق نفسه بالفصحى البسيطة.
- **الكتاب:** «أمة الدوبامين» لآنا ليمبكي، الفصل الرابع «صيام الدوبامين»، صفحات 101–123. نحوّله إلى 7 شورتات متصلة مثل حلقات مسلسل.
- **ملف المشروع (Claude Doc):** https://claude.ai/artifact/7f6VrwvDMZXz8yPR3i77LG
  - معرّف المشروع: `35e87bb5-9ec2-435a-a317-af7b236151f5`.
  - التبويب الوحيد فيه جسمه `967b80dc-1ffd`.
  - فيه:
    - النص الكامل لكل شورت.
    - جداول المشاهد.
    - قوائم الصور.
    - برومبتات الصور.
    - المصادر.
    - حالة الإنتاج.
  - الملف طويل جدًا (حوالي 160 ألف حرف)، فلا تقرأه كاملًا. اقرأ المخطط (outline)، ثم ابحث داخله بـ`search`.
- **الفرع:** آخر العمل (الشورت ٣ و٤ كاملين) في `claude/cool-darwin-r0zkoh`، وهو يحتوي كل ما في `claude/magical-pascal-b5oeh6`. ابدأ منه، وليس من `main`.

## 2. قواعد ثابتة طلبها صاحب القناة (طبّقها دائمًا بدون ما يعيدها)

انظر أيضًا `SHORTS_STYLE.md`.

1. **غني بالألوان.**
   - كل مكان جديد يأخذ لونين جديدين، متناسقين مع ما قبله.
   - البرتقالي المحروق لون مساند يتكرر.
   - لون ملابس دليلا هو الخيط الثابت.
2. **غني بالصور.**
   - ثلاث طبقات في كل مشهد: خلفية، وعناصر في الوسط، وعناصر قريبة من الكاميرا تتحرك أسرع.
   - لا يظهر شخص وحيد على خلفية فاضية.
3. **غني بالحياة.** كل شيء يتحرك: السماء، الدخان، الستائر، والناس في الخلفية. وكل كلمة مهمة يصير معها حدث على الشاشة.
4. **شخصيات جميلة.** صورة كاملة (جسم ووجه معًا) لكل تعبير ووضعية، وتتبدّل بأسلوب الستوب موشن.
   - **لا تركّب رأسًا على جسم.** رفض المستخدم ذلك صراحة: «الراس مائل».
5. **مثل المسلسل.**
   - نفس العالم، ونفس النهاية بشعار بصيرة الحقيقي (`assets/logo/`).
   - كل شورت ينتهي بسؤال تجيب عنه الحلقة التالية.
   - كل شورت له شخصياته حسب الكتاب.
   - **دليلا تبقى بطلة الشورتات التي هي فيها في الكتاب، وتبقى بنفس الكنزة الخردلية** حتى يفهم المشاهد أن الشورتات متصلة. نغيّر ملابسها لاحقًا فقط عندما يقرر المستخدم ذلك.
6. **تشويق وإثارة وكوميديا.**
   - خطّاف في أول ثانيتين.
   - توتر أو مفاجأة في الوسط.
   - لقطة كوميدية واحدة على الأقل، مثل ضحكة دليلا وأصبع الأب في شورت 1.

### طريقة الإنتاج

- **رصيد vidIQ يُصرف فقط على الصور التي تحتاج تحريكًا**، مثل تعابير الوجه ووضعيات الشخصيات التي تتبدّل.
  - كل صورة تكلف 12 رصيدًا.
  - اذكر العدد والتكلفة للمستخدم، وانتظر موافقته قبل أي صرف.
  - أي صورة يمكن إعادة استخدامها لا تُصنع من جديد. مثال: ظهور دليلا في شورت 2 يُصنع من صور شورت 1.
- **الخلفيات والعناصر الثابتة والأغراض** يصنعها المستخدم بنفسه في Gemini. أعطه البرومبتات فقط.
- **الأصوات** من مكتبة vidIQ. البحث مجاني (`vidiq_sound_effect_search` مع `includeAudioUrls`).
- **تسجيل الصوت** يأتي بعد اكتمال الشورت بصريًا. بعده نضبط توقيت الحركات والعناوين على الصوت.
- **قيد محتوى:** لا يظهر جهاز التدخين ولا اسم المادة على الشاشة.
  - الدخان يُرسم شريطًا ورقيًا.
  - الكلمة المكتوبة على الشاشة «الدخان».
- **الأسلوب:**
  - ستوب موشن بكولاج ورق ممزق، مع قصاصات واقعية ملوّنة.
  - المقاس 1080×1920، بسرعة 12 إطارًا في الثانية.
  - كل قطعة تهتز قليلًا بين الإطارات (boil).
  - الانتقال بين المشاهد بتمزيق ورقي.
  - العناوين شريط أسود، والكلمات فيه تظهر كلمة كلمة. الخط Reem Kufi (`assets/cut/ReemKufi.ttf`).
- **التسليم:**
  - mp4 بإعدادات: libx264 main، crf 28، yuv420p، AAC stereo 44.1kHz، faststart.
  - يُرسل كمرفق (`display=attach`)، وكل نسخة باسم جديد (`_v2`، `_v3`، …).
- **الطريقة:** كل مشهد يُصمم وحده، ثم تُركّب المشاهد معًا. اعرض صورة جماعية لإطارات المشهد (contact sheet) وانظر إليها بنفسك قبل الرندر الكامل.

## 3. vidIQ

- **صورة المرجع لدليلا (جسم كامل):** `imageId 1c4da704-0e1c-4fb3-a03e-c49881297eba`. تُمرَّر في `referenceImages` لكل صورة جديدة لها.
- **طريقة العمل:**
  1. `vidiq_image_generate`.
  2. `vidiq_job_poll`.
  3. تنزيل الصورة بـcurl من `https://ai-thumbnails.s3.amazonaws.com/editor/e9c848ae-f954-44a8-9d49-c19ae9ff786c/<id>.jpeg`.
  4. القص بـ`cutfg()` في `prep3.py`، وهي تملأ الأبيض المتصل بالحواف.
- **الرصيد:** كان حوالي 308 بعد شورت 1. تحقق منه بـ`vidiq_balance`.

## 4. حالة شورت 1 «أدخّن لأنني قلقة» — معتمد بصريًا («ممتاز الشورت»)

- **آخر نسخة:** `short1_full_draft_v2.mp4` (35.25 ثانية).
- **المشاهد بالترتيب:**
  1. الشارع.
  2. فوق كتف الطبيبة.
  3. غرفة النوم من الصباح إلى الليل.
  4. لقطة قريبة «يهدّئني».
  5. غرفة الطعام مع الوالدين.
  6. الدفتر و«؟».
  7. الشعار الحقيقي.
  - التفاصيل في `README.md`.
- **إعادة البناء:**
  ```bash
  ./build.sh /path/to/workdir
  ```
  ينسخ الأصول بجانب السكربتات، ويرندر كل المشاهد، ويبني الصوت، ثم يركّب المسودة.
- **المشهد 6** (تعابير العيادة، `anim.py`) مستبعد حاليًا. نقرر مكانه بعد تسجيل الصوت.
- **الحالة:** النسخة الصوتية `short1_voice_v2.mp4` (51.3 ث، مع بطاقة الراعي) أُرسلت للمستخدم. بيانات النشر (العنوان والوصف) في `SHORT1_PUBLISH.md`.
- **الباقي:** ملاحظات المستخدم على v2 (مثلًا: أول 4 ثوانٍ في مشهد الدفتر هادئة، اقترحتُ قلمًا يطق أو ظل الطبيبة)، وصورة مصغّرة إن طلبها.

### تحديث: الصوت مركّب (short1_voice_v1.mp4، 48.3 ثانية)
- التسجيل الأصلي في `assets/voice/raw/` (1–12 = سطر لكل ملف)، والمنظّف `assets/voice/voice_clean.wav` (تقطيع بين الجمل، إزالة الأنفاس، طبقة أخفض نصف تون مع الحفاظ على الصوت، دفء، -16 LUFS). سكربت التنظيف `assets/voice/clean.py`.
- الصوت يبدأ عند 0.43 ث. المشاهد أعيد توقيتها على الكلمات: 1 الشارع 0–4.33، 2 العيادة 4.33–15.17، 3 الغرفة –19.33، 4 «يهدّئني» –25.25، 5 الوالدان –30.92، 7 الدفتر –44.0، 8 الشعار –48.33. المشهد 6 غير مستخدم.
- بطاقة الراعي (`scene9.py`، 3 ث بعد الشعار): «هذه الحلقة برعاية» + شعار CHARTEX (`assets/sponsor/`) + «شوف أبعد من الأرقام». آخر نسخة `short1_voice_v2.mp4` (51.3 ث).
- المؤثرات في `mixvoice.py` (تنخفض تحت الصوت)، و`build.sh` يبني النسخة الصوتية.

### طريقة الصوت (للشورتات الجاية)
- المستخدم يسجّل كل سطر في ملف m4a منفصل مرقّم بترتيب النص (النص المشكول يُعطى له أولًا، مثل `SHORT1_SCRIPT.md`).
- التنظيف بـ`assets/voice/clean.py` (+`breath.py`): قص كل ما بين الجمل، حذف الأنفاس خارج الكلام فقط (لا تقص داخل الكلمة: ش/ه في آخر الكلمة تشبه النفس)، ثم سلسلة «رخيم»: rubberband pitch=0.944 formant=preserved، bass +3.5dB@160، -2dB@3.6k، deesser، ضغط خفيف، -16 LUFS.
- التحقق والتوقيت: `pip install faster-whisper` ونموذج small (عربي) لتفريغ الكلام والتأكد من الترتيب، والحدود الدقيقة من silencedetect.
- الرعاية: بطاقة الراعي خاصة بهذه الحلقة بطلب المستخدم؛ اسأل قبل إضافتها لحلقات أخرى.

## 5. شورت 2 «غنيّ بالإحساس… فقير بالسبب» — التالي

جدول المشاهد كامل في ملف المشروع. المدة حوالي 48 ثانية.

- **الربط:** شورت 1 ينتهي بـ«ولماذا لا ترى ذلك؟… في الحلقة القادمة»، وشورت 2 يبدأ بـ«لماذا لا نرى الضررَ… ونحنُ في وسطه؟».
- **دليلا** تظهر أول 3 ثوانٍ فقط، بالكنزة الخردلية، على الكرسي، والدفتر يقلب صفحة. نستخدم صور شورت 1 بدون رصيد.
- **الشخصيات:**
  - عالم الأعصاب بعدسة مكبّرة.
  - رجل الدونات، شابًا ثم في منتصف العمر.
  - النمل الأحمر.
  - شباب بدروع ورقية.
- **اقتراحات عرضتها على المستخدم:**
  - كوميديا: الزر يطير من البنطلون، والنمل يتسلل بورقة «السبب».
  - تشويق: الفاتورة تحت القناع، والنمل يوقف ويطالع الكاميرا.
  - ألوان: العالم الوردي والفستقي فوق، والرمادي مع النمل الأحمر تحت الأرض، والأزرق الباهت لمنتصف العمر.
- **التقسيم المقترح:**
  - **من vidIQ:**
    - رجل الدونات: شاب يأكل مبسوطًا، وشاب يحاول يسكّر البنطلون، ومنتصف العمر متعب على الكنبة.
    - العالِم: ينحني بالعدسة، ويمد العدسة للمشاهد.
    - النمل: يمشي، ويوقف ويطالع الكاميرا.
  - **من Gemini:**
    - الخلفيات: العالم الوردي، ورق المربعات، تحت الأرض، الصالة الباهتة.
    - الأغراض: الدونات، الروزنامة، شريط القياس، القناع والفاتورة، الساعة الرملية، الدروع والسهام.
- **صور vidIQ جاهزة (2026-12-19، 84 رصيد، الباقي 224):** بنفس أسلوب شورت 1 (صور ملوّنة واقعية بحافة ورق ممزق، **مو** الأبيض والأسود المكتوب في برومبتات ملف المشروع). في `assets/src/sh2_*.jpeg`: `man_eat`، `man_button`، `man_old`، `sci_bend`، `sci_offer`، `ant_walk`، `ant_look`. لوحة المعاينة `short2_characters_v1.jpg`.
  - الرجل: قميص نعناعي + بنطلون بيج (كبير السن: قميص أزرق باهت). العالِم: كارديغان برتقالي محروق.
  - برومبتات Gemini لازم تكون بنفس الأسلوب الملوّن الواقعي.
- **الخطوة التالية:**
  1. ~~صور vidIQ~~ ✅
  2. ~~برومبتات Gemini~~ ✅ (بالأسلوب الملوّن؛ المستخدم سوّاها كلها: `assets/src/sh2/bg_*` و`g_*`).
  3. ✅ القص: `prep_sh2.py` → `assets/cut/sh2/` (57 قطعة). كل المشاهد في `sh2.py` (`python3 sh2.py <1-9> <من> <إلى>` → `s2frN/`)، والتركيب بتمزيق ورقي + الشعار (`scene8.py`) في `sh2_join.py`.
  - أول مسودة بصرية: `short2_full_draft_v1.mp4` (50.3 ث، بدون صوت). المشاهد: 1 دليلا + دفتر DOPAMINE (يضيء O ثم P) · 2 العالِم والعدسة والنمل · 3 العالم الوردي والدونات · 4 الروزنامة وشريط القياس والزر يطير · 5 تحت الأرض والنمل يشيل «السبب» · 6 القناع يرتفع عن الفاتورة + الساعة الرملية · 7 الشباب بالدروع والسهام ترتد · 8 منتصف العمر على الكنبة · 9 العالِم يمد العدسة والنملة توقف · الشعار.
  - إعادة البناء: نفس طريقة `build.sh` (انسخ assets/src وcut وcut/sh2 وlogo والسكربتات لمجلد عمل)، ثم ارندر المشاهد و`scene8.py 0 52`، ثم `sh2_join.py` وffmpeg.
  - المستخدم اعتمد v1 بصريًا («ممتاز جدا»). النص المشكول: `SHORT2_SCRIPT.md` (13 سطر؛ أضفنا «في الحلقة القادمة» لآخر سطر ١٢ مثل شورت ١). التسجيل وصل مقطعًا واحدًا (`assets/voice/short2/raw_take.m4a`، 121 ث). التنظيف `assets/voice/short2/clean2.py`: اختيار الإعادة لكل سطر (الأوقات في LINES، آخر إعادة سليمة)، كتم الأنفاس والضجيج بين الكلام وتقصير الوقفات (≤0.55 ث)، ثم سلسلة «رخيم». الناتج `voice2_clean.wav` (58.8 ث، v2 بعد إصلاح حذف الحروف: عتبة ثابتة للتسجيل كله، hysteresis وما يُكتم شي داخل الكلمة، وpadding للـclosing حتى ما تنقص أول حرف. تحقق: تفريغ كل سطر = تفريغ الأصل). v3 (`short2_voice_clean_v3.m4a`، 58.6 ث): داخل كل وقفة بين الكلمات (أقل من -44 dB لـ0.3 ث أو أكثر) يُكتم مع ترك 0.1 ث عند الحواف، وما قبل أول كلمة في السطر ينكتم؛ هذا شال صوت بلع الريق قبل «دونات» (سطر 5) والضجة قبل «خذ» (سطر 4). KEEP يحمي «في الحلقة القادمة» ونهاية «الحكاية» الخافتة وأوقات الأسطر `lines.json`. ملاحظة: «في الحلقة القادمة» مقولة بصوت خافت جدًا؛ عتبة الكلام floor+11 حتى لا تنقص. faster-whisper: مرّر العينات numpy (فك الصوت في av فيه خلل). التالي: موافقة المستخدم على الصوت، ثم ضبط التوقيت على الصوت والمؤثرات.
  2. إعطاء المستخدم برومبتات Gemini.
  3. بناء المشاهد واحدًا واحدًا.

## 6. ملفات المستودع (`dopamine-ch4/`)

| الملف | ما فيه |
|---|---|
| `HANDOFF.md` | هذا الملف |
| `SHORTS_STYLE.md` | القواعد الست + طريقة الإنتاج |
| `README.md` | تفاصيل تقنية لكل مشهد في شورت 1 |
| `build.sh` | إعادة بناء شورت 1 كاملًا |
| `anim.py` | أدوات مشتركة: `tear`، `pop`، `label`، `jit`، `plain`، `font`، `safe`… ومشهد العيادة |
| `scene1.py` … `scene8.py` | كل مشهد: `python3 sceneN.py <من> <إلى>` → `frN/` |
| `mixv.py` | أصوات كل مشهد → `sfx*.wav` (من `sfxlib/`) |
| `prep3.py`، `prep45.py`، `cut.py`، `norm2.py`، `norm3.py` | قص الصور وتجهيزها |
| `assets/src/` | الصور الأصلية (vidIQ + Gemini) |
| `assets/cut/` | القصاصات الجاهزة + الخط |
| `assets/logo/` | شعار بصيرة (البانر والرمز) |
| `assets/sfx/` | مكتبة الأصوات المنزّلة من vidIQ |

### شورت ٢: النسخة الصوتية (short2_voice_v1.mp4، 61.5 ث)
- المستخدم اعتمد صوت v3 وطلب دمجه. `sh2.py` الحين مضبوط على الصوت: `B` بدايات المشاهد (فريمات على خط الصوت)، `WARP` يربط وقت المشهد الحقيقي بوقت التصميم، و`VL` العناوين بأوقات الكلمات المطلقة (من whisper على voice2_clean.wav). `DURS` بقيت للتصميم الصامت.
- الترتيب: المشاهد 1–9 ثم الشعار (fr8، 52) ثم بطاقة الراعي (fr9b، 36): «هذه القناة برعاية» + CHARTEX + «شوف أبعد من الأرقام». المستخدم طلبها لهذي الحلقة (كتب «سوف»، فهمناها «شوف» مثل شورت ١). `scene9.py` يقبل `SPONSOR_OUT=fr9b SPONSOR_T1='هذه القناة برعاية'`.
- الصوت: `sh2_mix.py` → `mix2_voice.wav` (مؤثرات على الأوقات المطلقة + الصوت مع ducking). مؤثرات جديدة في `assets/sfx/` من مكتبة vidIQ (مجانية): قضمة، رنّة معدن، snap، boing، قلب صفحة، لمعة.
- البناء: انسخ الأصول لمجلد عمل، `python3 sh2.py <n> 0 <NF[n]>` لكل مشهد، fr8 من scene8.py، fr9b من scene9.py، ثم `sh2_join.py` و`sh2_mix.py` وffmpeg (نفس إعدادات build.sh).
- v2 (`short2_voice_v2.mp4`): المؤثرات أخفض (0.2 بدل 0.34، وducking 0.7). نهاية «في الحلقة القادمة» كانت مقصوصة (نافذة السطر 12 تنتهي 115.15 قبل ذيل الكلمة): صارت 115.55 مع fade 0.15 ث لنهاية كل سطر، والوقفة قبل سطر 13 صارت 0.5.

## شورت ٣ «سؤال العشر سنوات» (بدأ 2026-12-21)
- الخطة في ملف المشروع (قسم «شورت ٣»، الجدول `.18084`). اللون: أزرق سماوي.
- **صور vidIQ (60 رصيد، الباقي ~164)** في `assets/src/sh3/`: `sh3_laugh` (تكتم ضحكة، جالسة)، `sh3_refuse` (يدها مرفوعة ترفض)، `sh3_age24` (جاكيت جينز وبنطلون زيتي)، `sh3_age30` (بدلة كحلية وشنطة)، `sh3_hands` (الصغيرة والثلاثينية من الخلف يدًا بيد). المستخدم طلب: **دليلا الكبيرة بملابس وألوان تناسب عمرها، والملامح نفسها**.
- نعيد من شورت ١: الكرسي والجلسات (sit*)، الطبيبة doc1، يد الطبيبة تكتب (hand*)، الساعة s3_clock، الضحكة s5_laugh.
- برومبتات Gemini (8، بالأسلوب الملوّن) أُعطيت للمستخدم: الروزنامة، أوراق متطايرة، شبكة شهر، ساعات جيب + قلم، علامات X وسهم وعلامة استفهام، خلفية زرقاء، طريق الأفق، غبار. ننتظر صوره.
- المستخدم اقترح: نكتب العمر فوق راس دليلا الكبيرة (ورقة صغيرة «٢٤» و«٣٠» بخط Reem Kufi) — نسويها.
- **صور Gemini وصلت** (`assets/src/sh3/`: g_cal، g_pages، g_month، g_watch، g_marks، bg_blue، bg_road، g_dust). القص `prep_sh3.py` → `assets/cut/sh3/` (pages0-9، watch0 مفتوحة/1 مقفلة/2 قلم، marks0-4 X و5 دائرة و6 سهم و7 علامة استفهام، dust0-3 نقاط/4-7 نجوم/8-11 عقارب/12-15 قصاصات برتقالية). في مجلد العمل تُنسخ باسم `t3_*`.
- `sh3.py` (8 مشاهد، DURS 5,5,4,4,7,6,8,6) يستورد أدوات `sh2.py` و`scene2.py` (العيادة والكرسي). المشاهد 2–5 بكاميرا CAM2 أوسع حتى يبان رقم الروزنامة والكبيرة. الكبيرة عليها ورقة العمر «٣٠ سنة»/«٢٤ سنة». شبكة الشهر: أعمدة GX وصفوف GY بإحداثيات month.png.
- المسودة `short3_full_draft_v1.mp4` (52.3 ث صامتة، مع الشعار وبطاقة الراعي) + النص المشكول `SHORT3_SCRIPT.md`.
- المستخدم اعتمد مسودة شورت ٣ («ممتاز جدا»). التالي: تسجيله للنص (مقطع واحد)، ثم التنظيف مثل clean2.py، وضبط التوقيت والمؤثرات مثل شورت ٢.
- **تسجيل شورت ٣** وصل (`assets/voice/short3/raw_take.m4a`، 72.8 ث). التنظيف `assets/voice/short3/clean3.py` (نفس طريقة clean2؛ يكتب voice2_clean.wav في مجلد الإخراج، نسخناه باسم `voice3_clean.wav`). الإعادات: سطر ٩ مرتين (اخترنا الثانية الكاملة 38.8)، سطر ١٢ أول مرة «شهر من واحد» غلط (اخترنا 59.5). كُتم نفَس قبل «أظنّكِ». الناتج 55.75 ث، `lines.json`، `short3_voice_clean_v1.m4a`. تحقق whisper: كل الكلمات موجودة.
- **شورت ٣ الصوتي** `short3_voice_v1.mp4` (59.25 ث): `sh3.py` مضبوط على الصوت (B/NF/WARP/VL مثل شورت ٢)، `sh3_mix.py` → `mix3_voice.wav` (المؤثرات 0.2 تحت الصوت)، ثم الشعار وبطاقة الراعي fr9b. ملاحظة: رندر كل المشاهد ياخذ أكثر من 10 دقايق، شغّله في الخلفية بمهلة طويلة.

## Short 4 — «لماذا شهر بالضبط؟» (in progress)
- vidIQ characters (48 credits) in assets/src/sh4: sh4_finger (Delilah, sweater, one finger, seated on chair), sh4_men_sad (10 men, pale-blue striped pajamas, seated, 2 rows of 5), sh4_men_happy (same 10 standing and smiling, same order), sh4_doctor (doctor's hand on a patient's shoulder, both seated).
- Gemini uploads saved in assets/src/sh4 (bg_ward, bg_orange, g_beds, g_clouds, g_suns, g_bottles, g_cal, g_brain, g_seesaw, g_tunnel, g_dust).
- prep_sh4.py -> assets/cut/sh4 (sad0-9/happy0-9 same men same order; bed0-2; cloud0-9 (rain drops are drawn from dust8-11); sun0-3; bot0-5 + pill0/1; saw0 plank + saw1-8 creatures; dust0-15; cal (grid CX/RY in sh4.py), brain, tunnel). Copied to the work dir as t4_*.
- sh4.py: 9 scenes, DURS {5,7,7,8,4,5,6,5,5}, WARP identity and labels in local time until the voice is recorded. sh4_join.py adds the logo (fr8) with the fixed warning strip. render4.sh renders all + encodes short4_full_draft_v1.mp4. No sponsor card yet (ask).
- Ending must keep the fixed warning line «الكحول والمهدّئات: لا تتوقف فجأة بلا طبيب».
- User feedback on draft v1 → changes: ward men now sit on the background's own beds (WARDMEN, wz()); scene 2 is one patient per shot with a push-in and a whip pan (SHOTS); doctor re-cut (cutwhite) so the white coat stays; see-saw uses the felt creatures from the earlier short (creatures_screen.png → fuzz0-3: cheering, ladder, walking, tag), not the Gemini cats.
- Pending: the doctor scene should be in a doctor's office: waiting for a Gemini office background (bg_office). render4c.sh <scenes> re-renders scenes.
- Script: SHORT4_SCRIPT.md (11 lines). Voice: assets/voice/short4/raw_take.m4a (86 s) → clean4.py (same method as clean3; line 4 «بقوا في المستشفى» said 3×, third take used) → voice4_clean.wav / short4_voice_clean_v1.m4a (67.9 s), line times in lines.json. Sponsor card added (sh4_join.py), draft v4 delivered. Next: user approves the voice, then WARP/VL timing to the voice (fix label «الشرابُ» → «الشرابَ»), effects and mix like sh3_mix.py.
- Second recording raw_take2.m4a (79.6 s, no repeats) → clean4.py → short4_voice_clean_v2.m4a (70.2 s), lines.json updated. This is the voice to time the video to.
- Timed to the voice (B, WARP, VL absolute; label fixes «الشرابَ», «الأسبوعين الأوّلين», added «الأسبوعين الأوّلين» in 6 and «في الحلقة القادمة» in 9). sh4_mix.py (new vidIQ sounds: bottles, pills, thunder, rain, creak, chime, clink, wind, room tone) → short4_voice_v1.mp4 (73.3 s).

### Short 4 — done (2026-12-23)
- Delivered: short4_voice_v1.mp4 (73.3 s: voice, vidIQ effects a step under the voice, logo + warning line, CHARTEX card). Title/description: SHORT4_PUBLISH.md. Script: SHORT4_SCRIPT.md.
- Rebuild: setup_workdir.sh <dir>; cd <dir>; ./render4c.sh 1 2 3 4 5 6 7 8 9; python3 sh4_join.py; encode video; python3 sh4_mix.py; mux with mix4_voice.wav (see the commands in the history: libx264 main crf 28 yuv420p, AAC 192k stereo 44.1k, faststart).
- Seen by the user and changed on request: each patient alone in his own room (assets/src/sh4/bg_room_*), doctor in his office (bg_office), the felt creatures from the earlier short on the see-saw (fuzz0-3).

## Short 5 — «أسوأ… قبل أن يتحسّن» (started 2026-12-23)
- Plan, scene table and the 9 Gemini prompts: SHORT5_PLAN.md (navy + slate in the tunnel → gold + cream in the sky).
- vidIQ characters (36 credits, ~4 left) in assets/src/sh5: sh5_walk (hugging herself, walking, anxious), sh5_sky (cross-legged, looking up, calm smile), sh5_push (standing, pushing away with one hand). Cut with prep_sh5.py (cutwhite, keeps the torn paper border) → assets/cut/sh5. Preview: short5_characters_v1.jpg.
- Reused (no credits): sit2 (open palms), s4_tense, s4_calm, doc1, sh4 saw0 + fuzz0-3, tunnel, pill0/1, clouds, DOPAMINE notebook, logo.
- Gemini images arrived (all but g_swap; the see-saw swaps a bottle, donuts and a pill from earlier shorts instead): assets/src/sh5 bg_tunnel, bg_galaxy, bg_gold, g_thoughts, g_strip, g_stars, g_counter, g_dust. prep_sh5.py → assets/cut/sh5 (th0-11 thought scraps, star0-15, dust0-14, strip, counter). setup_workdir.sh copies them as t5_*.
- sh5.py: 9 scenes, DURS {5,7,8,4,6,6,5,3,4} (silent draft, labels in local time). 1 navy clinic, a capsule drops into her palm, grows legs and runs, red X; M lights · 2 see-saw on the galaxy, creatures stay piled, the pleasure pan's object keeps being swapped · 3 tunnel walk, cloud grows and flips to «انسحاب», tense close-up · 4 gold light + day counter to ١٤ · 5 thought scraps orbit her, close-up eyes closed · 6 tunnel opens to the sky, scraps become stars on the Milky Way · 7 «أنا فاشل» strip covers the sky, she pushes it away · 8 navy → gold «اليقظة» · 9 notebook DOPAM lit, I-N-E blinking.
- render5.sh <scenes>, then sh5_join.py (logo + warning line, no sponsor card yet: ask) and ffmpeg → short5_full_draft_v1.mp4.

- Voice (Short 5): assets/voice/short5/raw_take.m4a → clean5.py (Short 4 method: breaths gated, warm chain) → voice5_clean.wav (59.3 s), lines.json. sh5.py B/WARP/VL timed to it (word times from whisper); labels auto-shrink to fit (fit()). sh5_mix.py: effects a step under the voice (gain 0.2, duck 0.7) → mix5_voice.wav. Versions: short5_voice_v1.mp4; v2 adds the sponsor card (fr9b, user asked).

## Short 6 «لقد غادرني القلق» (started 2026-12-24)
- Plan: SHORT6_PLAN.md (8 scenes, mint green, ~48 s; Delilah keeps the mustard sweater; the notebook circle reads «المَهرب ↔ القلق», no substance name).
- vidIQ (36 credits, user approved, ~8 left): assets/src/sh6 sh6_sick (curled holding her stomach; rotate to lie on sh4 bed), sh6_window (side profile, wistful, hand on chest), sh6_school (at a school desk, smiling). prep_sh6.py → assets/cut/sh6 (setup_workdir copies them as t6_*). Preview short6_characters_v1.jpg.
- Next: the user makes the 10 Gemini images (list in SHORT6_PLAN.md) → assets/src/sh6, split in prep_sh6.py, then sh6.py scene by scene (contact sheet first).
- Gemini images arrived (all 10) → prep_sh6.py → assets/cut/sh6 (fl0-13 flowers, cb0-4 cloud pieces, cur0 open / cur1 closed curtains, pig0 piggy + pig1-5 coins, arr0 straight / arr1-2 loop halves / arr3 small, pol0-2 polaroids, fog ring (alpha from whiteness, hole filled), dust0-13).
- sh6.py: 8 scenes, DURS {3,5,6,7,7,8,6,4} (silent draft, labels in local time). 1 calendar fills, last square red X, morning light · 2 morning clinic, curtains slide open, she walks in and sits in the armchair, sparkles · 3 laughing; the cloud breaks into flowers, one piece sneaks back and is blown away (comedy); «قلقي» struck; I lights · 4 grey flashback, day 2, curled on the bed, «مدمنة» · 5 three polaroids (school, piggy bank with coins, family) · 6 notebook loop «المَهرب ↔ القلق» breaks, one thick arrow; year pads fly past · 7 fog bubble, she steps out, everything sharpens · 8 at the window, wistful; N blinks. render6.sh, sh6_join.py (logo + sponsor). Draft: short6_full_draft_v1.mp4. Script: SHORT6_SCRIPT.md (added «في الحلقة القادمة» to line 11).

## Short 7 «أريد أن أعود… لكن ليس كما كنت» (started 2026-12-25)
- Plan: SHORT7_PLAN.md (10 scenes, purple, ~55 s). No vidIQ images (all characters reused; balance ~8). Waiting for the user's 9 Gemini images → assets/src/sh7, then prep_sh7.py and sh7.py (setup_workdir copies sh7 as t7_*).
- Gemini images in (9) → prep_sh7.py → assets/cut/sh7 (sc0 scale + sc2-7 weights, rat0 cage / rat1 rat sitting / rat2 rat drinking, bot0-7 bottles, sd0 stamp / sd1 paper / sd2 door / sd3 padlock, fp0 food / fp1 phone, sg0-1 signs / sg2 heart / sg3 stroke, dust0-15).
- sh7.py: 10 scenes, DURS {5,7,4,6,6,6,8,4,5,4}: 1 signs «أستمرّ/أعود» drop in, the doctor's back in front · 2 sit1 smiling, then the window + a beating heart · 3 the old hunched self (t5_walk) as a ghost, struck out, «ليس» · 4 row of patients (t4_sad busts), the «أقلّ» sticker shrinks (comedy) · 5 lab, the stamp slams «امتناع كامل», «عقد» pads fly · 6 the scale + weights, N lights · 7 cage, rat, bottles multiply, E lights · 8 door shuts + padlock, the scale goes aside · 9 food, then the giant phone shakes the scale · 10 all 8 letters + «جهاد النفس». render7.sh, sh7_join.py. Draft: short7_full_draft_v1.mp4 (62 s with logo + sponsor). Script: SHORT7_SCRIPT.md.
