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
