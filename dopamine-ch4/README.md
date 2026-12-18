# Short 1 «أدخّن لأنني قلقة» — working files

- `assets/src/` the original images from Gemini; `assets/cut/` cut-out pieces ready to use
  (copy everything in `assets/cut/` next to the scripts before running).
- `anim.py a b` renders the clinic scene frames a..b into `fr/` (78 frames, 6.5 s, 12 fps).
- `scene1.py a b` renders the street scene into `fr1/` (52 frames, 4.3 s). It reads `fr/0006.png` for the hole transition.
- `mixv.py` builds sfx1.wav (street) and sfx.wav (clinic) from the vidIQ sound library files in `assets/sfx/` (snd.py, snd1.py are the older synthesized versions).
- Join: fr1 0..51 then fr 6..77; audio = sfx1.wav + sfx.wav from 0.5 s.
- Approved: `short1_scene1_test_v9.mp4`. Next: voice recording, then scene 2 (prompts in the project doc).

## Standing rule: colours per scene
Every new location gets its own colours, but they must stay in harmony with the rest of the Short.
The thread tying them together: Delilah's mustard sweater stays in every scene; each place adds two
main colours of its own; burnt orange comes back as a supporting colour. The per-scene palette table
is in the project doc (style section).

## Scene 2 (over the doctor's shoulder)
- `scene2.py a b` renders into `fr2/` (72 frames, 6.0 s). Seated bodies normalised by `norm3.py` (seatc1-3).
- Street -> scene 2 join: render scene1 with `NEXT_FRAME=fr2/0000.png` so the torn hole opens onto scene 2;
  frames fr1 0..51 then fr2 0..71; audio sfx1.wav + sfx2.wav. Test: `short1_scene1_2_test_v1.mp4`.


### Scene 2 update (v2)
- Head fit: the head is scaled ×1.08, sits 40 px lower and straight (no tilt); the sweater (from the collar down) is drawn over the head so the neck tucks into the collar.
- Background: a big window behind Delilah (sky + rotating sun + clouds), cream torn frame with a cross mullion, sill, burnt-orange curtains, and a paper plant on the bookshelf. All built in `backdrop()` in scene2.py.

### Scene 2 update (v3): full seated images
- The girl is now one full picture per expression (head and body together, no head swap), made with vidIQ from Delilah's reference: `assets/src/sit_src1-5.jpg`, cut to `assets/cut/sit1-5.png`.
- 1 tense calm, 2 explaining calm, 3 explaining worried, 4 counting, 5 tense worried. Swapped at 0 / 0.9 / 1.6 / 3.9 / 4.8 s (`SITSCHED`).
- All five share the same framing, so they swap in place without alignment.

### Scene 3: bedroom, morning to night (5.2 s) — `scene3.py`
- Line: «تدخّن من لحظة استيقاظها… حتى تنام». Palette: peach pink morning → navy/purple night, warm yellow lamp.
- vidIQ images: `s3_bg` (bedroom), `s3_wake`, `s3_desk`, `s3_lie` (full-body poses), `s3_clock`, `s3_smoke` (6 paper wisps), `s3_moon` (moon and stars). `prep3.py` cuts them; the clock's hands are painted out and redrawn each frame.
- 0 s wakes and stretches on the bed (yawn) → 1.7 s at the desk → 3.3 s lying awake. Sun crosses the window, then moon and stars; room grades to night and the lamp glows. Clock hands race. An unbroken paper smoke ribbon rises from her side the whole time (no smoking device shown).
- Labels «من لحظة استيقاظها» (0.55–1.65) and «حتى تنام» (3.55–). Opens and closes with a paper tear from/to black.
- Sound `sfx3.wav` in `mixv.py`: dawn birds → night insects, yawn, sped-up ticking, whooshes on pose changes, lamp click.
- Join of scenes 1–3: fr1 0–51 + fr2 0–71 + fr3 0–61, audio sfx1+sfx2+sfx3 → `short1_scenes1_3_test_v1.mp4` (15.5 s).

### Scenes 4, 5, 7, 8 and the full draft
Backgrounds come from Gemini (made by the user); everything that moves comes from vidIQ.
- **Scene 4** `scene4.py` (5.2 s), «ماذا يعطيكِ؟… يهدّئني». Olive/beige background `s4_bg.jpg`. Close-up `s4_tense` ↔ `s4_calm` (same framing, the calm one is an edit of the tense one). Doctor's hand writes (hand1/2 from scene 2), a smoke wisp rises, she closes her eyes at 2.2 s and the rain cloud fades, then the cloud and the tense face come back at 4.0 s.
- **Scene 5** `scene5.py` (5.6 s), «وما ضررُه؟… لا شيء… والديّ دائمًا خلفي». Dining room `s5_bg.jpg`; the table, sideboard and curtain are a foreground layer cut from the background. Delilah laughs and shrugs; the mother slides out from the left (2.9 s) and the father from behind the curtain (3.15 s); both switch to wagging fingers (3.9 / 4.1 s).
- **Scene 7** `scene7.py` (6.0 s), «سببُ ما تهربُ منه؟». Black paper with a notebook page: «الدخان» and «القلق» stickers, red pen arrows close a circle, smoke turns into a rain cloud over «القلق», a big yellow «؟» bounces onto the circle, and Delilah looks at the camera.
- **Scene 8** `scene8.py` (2.6 s): logo «بصيرة» with the yellow dot, «نرى ما وراء الحكاية», «أمة الدوبامين — آنا ليمبكي».
- Sounds in `mixv.py` → sfx4/5/7/8.wav.
- **Full draft** `short1_full_draft_v1.mp4` (34.8 s): scenes 1, 2, 3, 4, 5, 7, 8 (frames fr1..fr8), audio trimmed to each scene's frames. Scene 6 (clinic expressions, `anim.py`) is left out until the voice decides where it goes.

### Scene 8 — channel logo ending (v2)
Uses the real بصيرة logo (`assets/logo/`): cream paper, the ب bar slides in from the right, the orange eye pops under it, looks left/right and blinks, then the wordmark block («بصيرة» + slogan + categories) and the book credit pop in. 3.0 s (36 frames).
