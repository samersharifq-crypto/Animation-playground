# المقطع ١ بأسلوب المزج (المعتمد)

> هذا هو الأسلوب المعتمد. الأوامر في `PROMPTS.md` كُتبت قبل قرار المزج، فاستعملها كأفكار للقطات فقط، وأعد كتابة المقاطع ٢–٦ بهذه القواعد.

## قواعد الأسلوب
- **الشخصيات والعناصر:** كاريكاتير مرسوم (رأس كبير، عيون واسعة، تعبير مبالغ فيه) على **خلفية بيضاء نقية**، ثم تُقصّ بالكود بحافة ورقية كريمية وظل (`basira_engine.cutout`). للوضعيات الجديدة أرفق صورة المرجع.
- **الخلفيات:** لوحات مرسومة بمقاس ٩:١٦، مركّبة من طبقات ورق ممزق. عالم نيوتن على **ورق رقّ كريمي**، وعالم أينشتاين على **ورق مربعات بني**.
- **البطاقات الحمراء:** أيادٍ بالأبيض والأسود مقصوصة من صور قديمة على ورق أحمر، ومعها شيء واحد ملوّن.
- **العناوين:** كوفي ثلاثي الأبعاد فضي مخدوش، والكلمات المبرزة بالذهبي (`tools/title3d.py`).
- **الحركة:** قطع سريع كل ١–٢ ثانية، وستوب موشن بـ ١٢ إطارًا في الثانية، والطبقات تتحرك بسرعات مختلفة.
- لا نص داخل الصور المولّدة.

## الحالة
| الصورة | الحالة |
|---|---|
| A | ✅ `src/A.jpg`، مقصوصة في `proj/cut/newton_sit.png` |
| B–J | ✅ في `src/`، مقصوصة في `proj/cut/` (newton_shock, newton_run, newton_kneel, plague_doctor، والعناصر من I) |

---

**A · مرجع نيوتن الشاب (قصاصة)** ✅
```
Hand-painted caricature illustration, cinematic digital painting style, young Isaac Newton in 1666 with an oversized head, long wavy brown hair, huge expressive eyes and a calm dreamy expression, small body in a white shirt and dark brown 17th-century coat, sitting on the ground leaning back with an open book on his knee, side three-quarter view, full body including feet, isolated on a plain pure white background, no ground, no shadow, no border, no text, high resolution.
```

**B · خلفية حديقة التفاح على ورق رقّ**
```
Vertical 9:16, a collage of layered torn paper pieces: a painted English countryside orchard in summer 1666, a large old apple tree full of red apples, an old stone farmhouse and rolling green hills, each layer printed on aged cream parchment paper with rough torn white edges and soft shadows between the layers, the sky a separate torn piece of pale blue paper with painted clouds, visible paper grain and fibres, warm golden light, cinematic painterly style, empty grass under the tree, no people, no text, no watermark.
```

**C · وجه نيوتن المصدوم** (أرفق A)
```
Same character as the reference: head and shoulders of the caricature young Newton, huge eyes staring straight up in shock, eyebrows high, mouth wide open, hair messy, hand-painted cinematic digital painting style, isolated on a plain pure white background, no shadow, no border, no text, high resolution.
```

**D · نيوتن هارب يحمل كتبه** (أرفق A)
```
Same character as the reference: the caricature young Newton walking fast, carrying a leather bag full of books, looking back over his shoulder nervously, coat flapping, full body including feet, hand-painted cinematic digital painting style, isolated on a plain pure white background, no shadow, no border, no text, high resolution.
```

**E · نيوتن يتأمل التفاحة** (أرفق A)
```
Same character as the reference: the caricature young Newton kneeling on one knee and leaning forward, staring down with huge curious eyes, finger on his chin, full body including feet, hand-painted cinematic digital painting style, isolated on a plain pure white background, no shadow, no border, no text, high resolution.
```

**F · خلفية لندن والطاعون**
```
Vertical 9:16, a collage of layered torn paper pieces: a dark narrow London street in 1665 during the plague, crooked timber houses with closed doors marked with red crosses, fog and smoke, a single warm lantern, each layer printed on dark aged parchment and grey paper with rough torn edges and shadows between the layers, visible paper grain, moody desaturated colours, cinematic painterly style, empty cobblestone street in the middle, no people, no text, no watermark.
```

**G · طبيب الطاعون (قصاصة)**
```
Hand-painted illustration, cinematic digital painting style, a sinister 17th-century plague doctor in a long black coat, wide-brimmed hat and white beaked mask, holding a cane, standing still, full body including feet, isolated on a plain pure white background, no shadow, no border, no text, high resolution.
```

**H · خلفية الحديقة عند الغروب**
```
Vertical 9:16, a collage of layered torn paper pieces: the same English orchard with a big apple tree at dusk, the farmhouse windows glowing warm, the sky a separate torn piece of deep blue paper with painted stars and a large empty space at the top for a moon, each layer printed on aged parchment with rough torn edges and soft shadows, visible paper grain, magical calm mood, cinematic painterly style, no moon, no people, no text, no watermark.
```

**I · ورقة العناصر**
```
Hand-painted illustration, cinematic digital painting style, a sheet of separate items spread far apart on a plain pure white background: 3 shiny bright red apples with a green leaf, 1 red apple still hanging on a short leafy branch, 6 loose green apple leaves, a large glowing full moon, 5 small golden stars, no shadow, no border, no text, high resolution.
```

**J · البطاقة الحمراء: يد تمسك تفاحة**
```
Vertical 9:16, a deep crimson red textured paper background with torn paper layers, a black-and-white vintage photograph cut-out of a man's hand in a 17th-century lace cuff entering from the left with a rough white torn paper edge around it, holding one bright red apple (the only colour besides the red), dramatic soft light, cinematic collage, no text.
```

## تركيب المقطع ١ (0:00–0:08)
| الوقت | اللقطة | النص |
|---|---|---|
| 0:00 | C على B، والتفاحة من I تسقط نحو وجهه (الخطّاف) | |
| 0:01 | B مع عنوان «١٦٦٦» | صيفُ ١٦٦٦ |
| 0:02 | D يمشي في F، وطبيب الطاعون G يظهر من الضباب | شابٌّ هاربٌ من الطاعون |
| 0:04 | A تحت الشجرة في B، والورق يتحرك أمامه | يجلسُ تحتَ شجرةِ تفاح |
| 0:05 | التفاحة تنقطع وتسقط بقفزات ستوب موشن | تسقطُ تفاحة |
| 0:06 | E ينظر إليها | فيسأل |
| 0:07 | H والقمر من I يطلع فوق الشجرة | لماذا تسقطُ إلى الأسفل |
| 0:07.5 | J مع عنوان «لماذا إلى الأسفل… دائمًا؟» | دائمًا؟ |
