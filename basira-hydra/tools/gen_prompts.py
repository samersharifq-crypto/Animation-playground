import sys
CUT = ("Layered paper cut-out: each piece built from several layers of colored cut paper stacked with real depth, visible paper texture "
 "and cut edges, soft shadows between layers, rich lively colors, isolated on plain white background, no text, no watermark, high resolution.")
CH = "With a clear expressive face. " + CUT
OB = CUT
TI = "soft shadows between layers, isolated on plain white background, no text, no watermark, high resolution."
LAYER = "Layered paper theatre diorama: the whole scene built from many layers of colored cut paper placed one behind another with real depth, like a deep illuminated shadow box. "
END = " Visible paper texture and cut edges, soft shadows cast between layers, glowing light from behind, rich lively colors, vertical 9:16 composition, no text, no watermark, high resolution."
ENDBG = " Visible paper texture and cut edges, soft shadows cast between layers, glowing light from behind, rich lively colors, vertical 9:16 composition, no people, no creatures, no text, no watermark, high resolution."
BG = CL = ""
REF = "Use the attached image as the reference. Keep the exact same character, face, colours and paper layers. "
POV = "Each piece is a first-person view: the forearms enter from the bottom edge as if they are the viewer's own arms. "
SP = "Spread apart with wide empty space, "
P=[]
def add(g,i,t,a,p): P.append((g,i,t,a,p))

g="أ. الشخصيات الأسطورية"
add(g,"H0","مرجع هرقل","","A strong ancient Greek hero with curly hair and a short curly beard, a golden-brown lion skin over his head and shoulders like a hood with the lion's ears and mane, a terracotta red short tunic, leather sandals, holding a short bronze sword, side profile facing right. A sheet of 3 separate full body views including feet in one row, same scale: standing, walking, sword raised. "+CH)
add(g,"H3","وجوه هرقل","H0",REF+"A sheet of 6 separate head and shoulders portraits of the same hero in side profile facing right, with clear facial expressions: 1 calm, 2 teeth clenched, striking, 3 mouth open in shock, 4 head bowed, exhausted, 5 shouting with mouth wide open, 6 a tired relieved smile. "+SP+CH)
add(g,"I0","مرجع يولاوس","","A slim young ancient Greek man around 18, short wavy hair, no beard, a sky blue short tunic and sandals, holding a burning torch with a bright paper flame, side profile facing right. A sheet of 3 separate full body views including feet in one row, same scale: standing, running, crouching. "+CH)
add(g,"I1","يولاوس والنار","I0",REF+"A sheet of 5 separate poses of the same young man: 1 running fast with a torch held high, 2 crouching and pressing a torch down onto something low, 3 lighting a bundle of dry branches, 4 holding two torches, 5 standing and nodding. "+SP+"full body including feet, "+CH)

g="ب. الهيدرا (قطع منفصلة حتى تتكاثر الرؤوس)"
add(g,"Y0","مرجع الهيدرا","","A giant water serpent monster from Greek myth rising from a swamp: one thick coiled serpent body and nine long snake necks, each ending in a snake head with open jaws, the middle head bigger with glowing gold eyes. Side view, full creature, scales shown as small layered paper pieces, deep green and teal with an orange belly. "+CH)
add(g,"Y1","جسد بلا رؤوس","Y0",REF+"Only the coiled serpent body of the same monster with short empty neck stumps sticking up, no heads at all, so heads can be added separately. Side view. "+CH)
add(g,"Y2","ورقة الرؤوس","Y0",REF+"A sheet of 8 separate snake heads on long curved necks from the same monster, all different angles: 1 hissing to the right, 2 jaws wide open, 3 rising straight up, 4 curling down, 5 looking back, 6 striking forward, 7 tongue out, 8 mouth closed, watching. "+SP+CH)
add(g,"Y3","الرأس الخالد","Y0",REF+"Only the big middle head of the same monster on its neck, glowing gold eyes, calm and dangerous. "+CH)
add(g,"Y4","العنق ينشقّ رأسين","Y0",REF+"A sheet of 4 separate pieces: 1 a cut neck stump with a clean flat end, 2 the stump bulging and splitting, 3 the neck splitting into two new small heads bursting out, 4 two full new heads on one forked neck, hissing. "+SP+CH)
add(g,"Y5","الهيدرا العملاقة","Y0",REF+"The same monster now huge and towering, with about twenty heads on tangled necks filling the frame, seen from below, a tiny hero at the bottom. "+CH)

g="ج. الأماكن (خلفيات ٩:١٦، وكل قسم بلون ضوء مختلف)"
add(g,"B1","المستنقع فجرًا","","An ancient Greek swamp at dawn: tall reeds, twisted old trees, still water with a reflection line, a cave mouth in the middle of the frame (the zoom point), soft dawn light in pale amber and sage green, "+BG)
add(g,"B2","المستنقع يغضب","B1","Use the attached image as the base. The same swamp, same layers and layout, now the colours turn deep indigo and violet under a storm, bent reeds, churning water, "+BG)
add(g,"B3","المستنقع على ضوء النار","B1","Use the attached image as the base. The same swamp, same layers and layout, now at night lit hot red and orange by a fire on the bank, sparks as tiny paper dots, "+BG)
add(g,"B5","المختبر ١٩٨٧","","A small university psychology lab in 1987: a plain table and chair, a cassette tape recorder, a small desk bell, a wall clock, a window with blinds, in soft cream, mustard and sepia colours like an old photograph, "+BG)
add(g,"B6","غرفة الشاب ليلًا","","A modern Saudi bedroom at night: a bed, a side table, a window with far city towers of Riyadh, lit only by a cold electric blue glow, "+BG)
add(g,"B7","الغرفة بضوء دافئ","B6","Use the attached image as the base. The same bedroom, same layers and layout, now with a desk lamp switched on and the room turning warm gold and honey, "+BG)
add(g,"B8","شاشة البداية","","An empty deep indigo paper stage, a jagged tear of orange paper across the middle, layered dark paper curtains at the edges, lots of empty space, "+BG)

g="د. اللقطات القريبة"
add(g,"K0","المواجهة (خروج من عين البطل)","H0 وY0","Use the attached images as the references. Wide shot: the small hero standing on a muddy bank with his sword, facing the huge nine-headed monster rising from the swamp, amber and sage light. "+CL)
add(g,"K2","عين الهيدرا","Y3","Use the attached image as the reference. Extreme close-up of the snake head's eye: glowing gold layered paper, with a tiny hero reflected inside it, deep indigo light. "+CL)
add(g,"K5","الرؤوس تحاصره","H0 وY0","Use the attached images as the references. The hero seen small from behind, surrounded by a wall of many hissing snake heads, deep indigo and violet light. "+CL)
add(g,"K6","هرقل منهك","H0","Use the attached image as the reference. Close-up of the hero's head and shoulders in profile, head bowed, exhausted, the shadows of many snake heads falling across the screen behind him, indigo light. "+CL)
add(g,"K7","يولاوس يشعل","I0","Use the attached image as the reference. The young man lighting a big torch from a burning bundle of branches at night, bright orange paper flames, sparks as tiny paper dots, red-orange light. "+CL)
add(g,"K10","المشارك والجرس","","Close-up of a young man in 1987 clothes sitting at a lab table, head down, trying hard not to think, his hand ringing a small desk bell, a cassette recorder beside him, cream and sepia light. "+CL)
add(g,"K11","الدب في الرأس","","Close-up profile of a young man's head, and above it a thought bubble cut from cream paper with a big white paper polar bear filling it, cream and sepia light. "+CL)
add(g,"K12","الشاشة تضيء","M0","Use the attached image as the reference. The young man lying in bed holding a phone, the phone screen a rectangle of glowing blue paper lighting his face outline, cold blue light. "+CL)
add(g,"K14","النار الجديدة","M0","Use the attached image as the reference. The young man sitting at a desk, switching on a lamp and opening a book, the lamp glow cut from warm gold paper, the light turning from blue to gold. "+CL)

g="هـ. المختبر"
add(g,"W1","العالِم","","A fictional psychology professor in the 1980s, side profile: short hair, a moustache, glasses, a brown tweed jacket, holding a clipboard. A sheet of 4 separate full body poses including feet: 1 explaining with one raised finger, 2 writing on the clipboard, 3 looking at a stopwatch, 4 surprised, looking at notes. Not a real person, "+CH)
add(g,"W2","المشاركون","","A sheet of 6 separate fictional college students from 1987 sitting on plain chairs, full body including feet: 1 eyes shut, frowning, 2 ringing a small desk bell, 3 laughing in frustration, 4 holding the head with both hands, 5 calm, looking at a small toy car, 6 shrugging. Not real people, "+CH)

g="و. الشاب من زمننا"
add(g,"M0","مرجع الشاب","","A fictional young Saudi man around 25 at home, short hair, a short neat beard, wearing a plain white thobe, barefoot, side profile facing right. A sheet of 3 separate full body views including feet in one row, same scale: standing, walking, sitting. Not a real person, "+CH)
add(g,"M1","وضعيات الشاب","M0",REF+"A sheet of 6 separate poses of the same young man: 1 lying in bed scrolling a phone, 2 sitting up and pushing a phone away, 3 deleting something on a phone with a firm thumb, 4 sitting at a desk reading a book under a lamp, 5 tying running shoes on a step, 6 opening a door. Generic objects with no brands. "+SP+"full body including feet, "+CH)
add(g,"M2","وجوه الشاب","M0",REF+"A sheet of 4 separate head and shoulders portraits of the same young man in side profile, with clear facial expressions: 1 tempted, a small guilty smile, lit by a blue paper phone glow, 2 resisting, lips pressed, eyes closed, 3 frustrated, head tilted back, 4 calm, chin up, a small smile. "+SP+CH)

g="ح. بعين المشاهد (اليدان والكاميرا الذاتية)"
add(g,"V1","يدا البطل والسيف","H0","Use the attached image as the reference for the arms only. A sheet of 4 separate pieces, two strong forearms and hands of the same hero with wrist bands and a strip of lion skin at the wrist: 1 both hands gripping a short sword upright, 2 the sword swung far to the right, 3 the sword cutting down hard, 4 the hands lowered and tired, the sword tip down. "+POV+SP+CH)
add(g,"V2","يد البطل والشعلة","H0","Use the attached image as the reference for the arms only. A sheet of 3 separate pieces, the forearms and hands of the same hero: 1 one hand holding a burning torch forward, 2 the hand pressing the torch down low, 3 both hands raising the torch high. "+POV+SP+CH)
add(g,"V3","يدا الشاب والجوال","M0","Use the attached image as the reference for the sleeves and hands only. A sheet of 6 separate pieces, two hands of the same young man in the long sleeves of his thobe: 1 holding a phone, thumb scrolling, 2 the thumb hovering, hesitating, 3 turning the phone face down, 4 sliding the phone into a drawer, 5 opening a book, 6 holding a pair of running shoes. The phone held in the same grip as a sword handle, its screen a rectangle of glowing blue paper. Generic objects with no brands. "+POV+SP+CH)
add(g,"V4","الرؤوس تنقضّ على الكاميرا","Y0 وV1","Use the attached images as the references. First-person view from the hero's own eyes in the swamp: his own hands at the bottom of the frame hold the sword, and nine hissing snake heads of the monster lunge straight toward the camera, amber and sage light. "+CL)
add(g,"V5","محاصَر من فوق","Y0 وV1","Use the attached images as the references. First-person view looking up: dozens of snake heads on tangled necks loom over the camera from every side and look down at the viewer, the sword-holding hands small at the bottom of the frame, the light turning deep indigo and violet. "+CL)
add(g,"V6","الإطار الأول: القطع","Y0 وV1","Use the attached images as the references. First-person view: the hero's own hands at the bottom of the frame swing the sword through a snake neck right in front of the camera, and two new heads burst out of the cut at once, hissing at the viewer, a jagged orange paper flash at the cut, deep indigo light, very dramatic. "+CL)
add(g,"V7","الكيّ بعين البطل","Y0 وV2","Use the attached images as the references. First-person view at night: the hero's own hand at the bottom of the frame presses a burning torch onto a cut snake neck stump right in front of the camera, orange paper flames and sparks as tiny paper dots, nothing grows back, red-orange light, no blood. "+CL)
add(g,"V8","الجسر: سيف نصفه جوال","V1 وV3","Use the attached images as the references. A first-person view split down the middle by a jagged torn line: the same two hands at the bottom of the frame in the same grip; on the left half they hold a sword against a red-orange lit swamp, on the right half they are in thobe sleeves holding a phone with a glowing blue paper screen against a cold blue lit bedroom. "+CL)
add(g,"V9","الشاشة المطفأة","M0","Use the attached image as the reference. First-person view of a phone lying in the viewer's open hand, its black switched-off screen showing the faint reflected profile of the same young man, warm gold light. "+CL)

g="ز. الأشياء والمؤثرات والمقدّمة"
add(g,"P1","أدوات البطلين","","A sheet of 6 separate ancient Greek objects: 1 a short sword, 2 a lion skin cloak, 3 a wooden torch, 4 a bundle of dry branches, 5 a round shield with a cut-out pattern, 6 a clay oil jar. "+OB)
add(g,"P2","النار","","A sheet of separate fire pieces: 4 flames of different sizes, 2 bursts of sparks, 3 puffs of smoke, 1 glowing ember, "+TI.replace("coloured","orange, red and yellow"))
add(g,"P3","الماء","","A sheet of separate swamp water pieces: 4 splashes of different sizes, 3 rings of ripples, 5 water drops, "+TI.replace("coloured","pale blue and green"))
add(g,"P4","مقدّمة المستنقع","","A sheet of 8 separate foreground pieces for depth: 1 a tall cluster of reeds, 2 a drifting strip of mist, 3 a hanging willow branch, 4 big swamp leaves, 5 a twisted dead branch, 6 cattails, 7 a low cloud, 8 a mossy rock. "+OB)
add(g,"P5","الدببة البيضاء","","A sheet of 9 separate polar bears made of layered white paper, cute simple shapes, different sizes from tiny to big, walking, sitting, peeking, waving, rolling, isolated on plain light blue background, each piece separate with wide empty space, no text, no logo, high resolution.")
add(g,"P6","أشياء المختبر","","A sheet of 6 separate 1987 lab objects: 1 a small desk bell, 2 a cassette tape recorder, 3 a stopwatch, 4 a clipboard, 5 a pencil, 6 a small toy car whose body is cut from red paper. "+OB)
add(g,"P7","أشياء زمننا","","A sheet of 6 separate modern objects with no brands: 1 a smartphone with a screen of glowing blue paper, 2 a smartphone with many red paper notification bubbles popping out, 3 a desk lamp with a gold paper glow, 4 an open book, 5 a pair of running shoes, 6 a water bottle. "+OB)
add(g,"P8","الفقاعات","","A sheet of 5 separate blank comic bubbles cut from cream paper: 1 a small thought bubble with two trailing puffs, 2 a very large thought bubble with three trailing puffs, 3 a medium thought bubble, 4 a jagged spiky shout bubble, 5 a round speech bubble with a small tail. All empty inside, crisp cut edges, each piece separate with wide empty space, isolated on plain light blue background, no text, no logo, high resolution.")
add(g,"P10","شارات العدّاد","","A sheet of 8 separate round notification badges of different sizes with empty centres, plus 2 badges torn in half, "+TI.replace("coloured","bright red"))
add(g,"E1","بطاقة الختام","","Two hands side by side: the left hand holding a sword over a snake neck that splits into two heads, against cold blue paper light, the right hand holding a burning torch with an orange paper flame, against warm gold paper light, a jagged torn line between them. "+CL)

S={
"B1":("ENDBG","An ancient Greek swamp at dawn, empty. "+"LAYER"+"Foreground layer of dark green reeds and cattails, middle layers of twisted old trees in olive and sage paper and still water with a reflection line, back layers of misty hills, a cave mouth in the middle of the frame (the zoom point) and a pale amber paper sky. Leave the middle ground empty for the characters."),
"B2":("ENDBG","Use the attached image as the base. The same swamp with the same layers and layout, now under a storm. LAYERForeground layer of bent dark reeds, middle layers of churning water in deep indigo paper, back layers of storm clouds in violet and charcoal paper with a thin jagged lightning tear."),
"B3":("ENDBG","Use the attached image as the base. The same swamp with the same layers and layout, now at night by a fire. LAYERForeground layer of black reeds edged with orange light, middle layers of water reflecting red and orange paper flames on the bank, back layers of a dark navy sky with tiny paper sparks rising."),
"B5":("ENDBG","A small university psychology lab in 1987, empty. LAYERForeground layer of the edge of a desk with a cassette tape recorder and a small desk bell, middle layers of a plain table and chair, back layers of a wall clock and a window with blinds, all in cream, mustard and sepia paper like an old photograph."),
"B6":("ENDBG","A modern Saudi bedroom at night, empty. LAYERForeground layer of a bed edge and a side table in dark navy paper, middle layers of the room in charcoal blue, back layers of a window with far Riyadh towers and tiny lit windows, the only light a cold electric blue glow."),
"B7":("ENDBG","Use the attached image as the base. The same bedroom with the same layers, now with a desk lamp switched on. LAYERForeground layer of the desk with an open book and the lamp glowing in gold paper, middle layers of the room turning honey and orange, back layers of the window with the city at dusk."),
"B8":("ENDBG","An empty paper stage. LAYERForeground layer of dark indigo paper curtains at both edges, middle layer of a jagged tear of orange paper across the middle, back layers of deep indigo paper. Lots of empty space."),
"K0":("END","Use the attached images as the references. Wide shot of the hero facing the monster. LAYERForeground layer of reeds and the small hero with his bronze sword on a muddy bank, middle layers of the huge nine-headed serpent rising from the water in deep teal and emerald paper, back layers of a misty dawn sky in amber and sage paper."),
"K2":("END","Use the attached image as the reference. Extreme close-up of the serpent's eye. LAYERForeground layer of teal scale pieces around the eye, middle layer of the eye in glowing gold paper with a tiny hero reflected in it, back layers of deep indigo paper."),
"K5":("END","Use the attached images as the references. The hero seen small from behind, surrounded. LAYERForeground layer of the hero from behind with his sword, middle layers of a wall of hissing serpent heads in teal and emerald paper, back layers of a storm sky in indigo and violet paper."),
"K6":("END","Use the attached image as the reference. Close-up of the hero in profile, head bowed, exhausted, sweat drops. LAYERForeground layer of his head and shoulders, middle layers of the shadows of many serpent heads, back layers of an indigo paper sky."),
"K7":("END","Use the attached image as the reference. The young man lights a big torch from burning branches at night. LAYERForeground layer of dry branches with orange and yellow paper flames, middle layer of the young man raising the torch, back layers of a dark navy paper night with tiny paper sparks."),
"K10":("END","A young man in 1987 clothes at a lab table, head down, trying hard not to think, ringing a small desk bell. LAYERForeground layer of the desk bell and a cassette recorder, middle layer of the young man at the table, back layers of the lab wall and window in cream, mustard and sepia paper."),
"K11":("END","Close-up profile of a young man's head with a thought bubble. LAYERForeground layer of his head in profile, middle layer of a cream paper thought bubble with a big white paper polar bear inside, back layers of sepia paper."),
"K12":("END","Use the attached image as the reference. The young man lying in bed at night holding a phone. LAYERForeground layer of the blanket and his hands holding a phone with a glowing blue paper screen, middle layer of his tempted face lit blue, back layers of the dark navy room and window."),
"K14":("END","Use the attached image as the reference. The young man at a desk switching on a lamp and opening a book. LAYERForeground layer of the open book and the lamp glowing in gold paper, middle layer of the young man with a small determined smile, back layers of the room turning from blue to honey and orange."),
"V4":("END","Use the attached images as the references. The monster seen from the hero's point of view: two hands holding the short bronze sword at the bottom of the frame. LAYERForeground layer of dark green reeds and the hands with the sword, middle layers of nine serpent heads lunging toward the camera with open jaws in deep teal and emerald paper, back layers of swamp water in blue paper and a misty amber dawn sky."),
"V5":("END","Use the attached images as the references. Seen from the hero's point of view, looking up. LAYERForeground layer of the hands with the sword small at the bottom of the frame, middle layers of dozens of serpent heads on tangled necks looming over the camera from every side, back layers of a storm sky in deep indigo and violet paper."),
"V6":("END","Use the attached images as the references. The opening frame, seen from the hero's point of view. LAYERForeground layer of the two hands swinging the bronze sword through a serpent neck right in front of the camera, middle layer of two new heads bursting out of the cut with a jagged orange paper flash, back layers of the swamp in deep indigo paper. Very dramatic."),
"V7":("END","Use the attached images as the references. At night, seen from the hero's point of view. LAYERForeground layer of one hand pressing a burning torch onto a cut neck stump, orange and yellow paper flames and paper sparks, no blood, middle layer of the stump with nothing growing back, back layers of the swamp lit red and orange."),
"V8":("END","Use the attached images as the references. Seen from the viewer's point of view, split down the middle by a jagged torn paper line, the same two hands in the same grip at the bottom of the frame. LAYERLeft half: the hands holding a bronze sword in front of a swamp lit red and orange. Right half: the hands in white thobe sleeves holding a phone with a glowing blue paper screen in front of a dark navy bedroom."),
"V9":("END","Use the attached image as the reference. Seen from the viewer's point of view. LAYERForeground layer of an open hand holding a phone, its black switched-off screen faintly reflecting the young man's calm face, middle layer of a desk with a lamp, back layers of the room in warm gold and honey paper."),
"E1":("END","Two hands side by side, the end card. LAYERLeft half: a hand holding a sword over a serpent neck splitting into two heads, in cold blue paper. Right half: a hand holding a burning torch with an orange paper flame, in warm gold paper. A jagged torn paper line between them."),
}

_E={"END":END,"ENDBG":ENDBG}
P=[(g_,i,t,a,(S[i][1].replace("LAYER",LAYER)+_E[S[i][0]]) if i in S else p) for (g_,i,t,a,p) in P]

_X={"P2":"A sheet of separate fire pieces in orange, red and yellow paper: 4 flames of different sizes, 2 bursts of sparks, 3 puffs of grey smoke, 1 glowing ember. ",
"P3":"A sheet of separate swamp water pieces in pale blue and green paper: 4 splashes of different sizes, 3 rings of ripples, 5 water drops. ",
"P10":"A sheet of 8 separate round notification badges in bright red paper, different sizes with empty centres, plus 2 badges torn in half. "}
P=[(g_,i,t,a,(_X[i]+CUT) if i in _X else p) for (g_,i,t,a,p) in P]

P=[(g_,i,t,a,p.replace(CH,CUT) if i in ("V1","V2","V3","Y1") else p) for (g_,i,t,a,p) in P]

if __name__=="__main__":
    out=[];cur=None
    for gg,i,t,a,p in P:
        if gg!=cur: out.append(f"\n### {gg}\n"); cur=gg
        att=f" (أرفق {a})" if a else ""
        out.append(f"**{i} {t}{att}**\n```\n{p}\n```\n")
    open(sys.argv[1],"w").write("\n".join(out)); print(len(P), len("\n".join(out).encode()))
