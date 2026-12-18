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
