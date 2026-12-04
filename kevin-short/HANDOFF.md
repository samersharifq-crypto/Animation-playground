# شورت كيفن — «أفعل ما أريد، وقتما أريد» (قناة بصيرة)

Handoff notes for continuing this project in a new conversation.

## Source and plan
- Story: *Dopamine Nation*, chapter 2, pages 58–61 (Kevin, whose parents never said «لا»).
- Format: claymation Short, 55–60 s, 1080x1920.
- **Full plan:** the Claude Doc at https://claude.ai/artifact/5e8VFeSzN1YLFfkqSLB6Hh (slug `2593b02f-a218-4e5f-abb0-4804817a655c`). It holds the scenario, all image prompts (scenes 0–5), the recording script (k0…) and the sound table.

## Agreed style decisions
- Clay / plasticine stop-motion. The user rejected the torn-paper collage for this Short.
- **Red is reserved for the «لا» sign.** No other red objects. Failure ✗ marks are charcoal.
- Rendered at 12 fps, encoded at 24 fps, phone-safe: libx264 main, CRF 30, yuv420p, AAC stereo 44.1 kHz, `+faststart`. Send the MP4 as an attachment.
- Captions: cream clay strip near the top (y≈330). Words appear one by one in Reem Kufi Bold. Highlighted words are red.
- On the red disc, «لا» is drawn at Reem Kufi weight 400, because the bold lam-alef reads like "!".
- Speak casual Gulf Arabic with the user.

## Status
- **Scene 0 (the hook):** all images are approved.
  - A test render without voice is in `kevin_scene0_v1.mp4`, built by `scene0.py` and `sfx0.py`.
  - The user said **don't edit this video now**. Keep the images and assets for the full Short.
- **B1 and B2 were replaced by versions with no bed.** K2 already has his own bed, so the old rooms gave two beds.
  - The old rooms are in `images/old/`.
  - The new B2 (night) still shows a small bed or nightstand edge at the far left; crop or cover it, e.g. with the FG1 curtain.
  - K2 (Kevin in his bed) goes on the empty rug.
  - `scene0.py` still has positions for the OLD B2 and must be re-placed for the new one.
- **Next steps:**
  1. The user records k0, or the full narration.
  2. Sync timings to the voice; the timings in `scene0.py` are estimates.
  3. Generate images for scenes 1–5 (prompts in the doc), then review, cut out and animate.
  4. Assemble the full Short.

## Scene 1 (clinic) images
- Also approved: FG2, FG4, D3, K15, P7, P8, P9 (clipboard), S6. Scene 1 images are complete.
- Approved: D1 (new, three-quarter view facing right: **mirror it** so she faces the family; the scarf has no red), PC (family on orange sofa), K12 (Kevin alone on a small sofa, for close-ups).
- **B3 is an empty clinic wall** (shelf, plant, rug, lamp) on purpose: PC brings its own sofa and D1 its own armchair, so a furnished clinic would double them (the same problem as the bed).
- `rejected/B3-v1` had a teal armchair (a double of D1's) and a broken blurred band at the bottom. The old side-view D1 is in `old/`.

## Files
| Path | What |
|---|---|
| `images/` | Approved images. Characters: K1, K2, K8–K10, M1–M4, F1, F2, PC2, D1. Backgrounds and props: B1, B2, B6, P1, P2, P14, P24, FG1 |
| `images/rejected/`, `images/old/` | Earlier or rejected versions, plus M4-v1..v3 in images/ |
| `cutout.py` | Off-white backdrop → transparent PNG in `cut/`: `python3 cutout.py K1 K2`. Tuning per image: PC2 `tol=75,bmin=212` (then cropped to width 966), F2 `tol=40,bmin=150`, others default |
| `cut/` | Cut-outs: K1, K2, K8, K9, K10, F2, PC2, P14, M2. P24 does not cut cleanly (white on white), so pencil ticks are drawn in code |
| `scene0.py` | Scene 0 renderer: `python3 scene0.py 0 45 & python3 scene0.py 45 90` writes frames/; `python3 scene0.py sheet 0.3,1.9,... out.png` makes a contact sheet |
| `sfx0.py` | Synthesised placeholder foley that writes `sfx0.wav` |
| `font/ReemKufi.ttf` | Variable font (wght 400–700), from google/fonts `ofl/reemkufi` |

Encode:
```
ffmpeg -framerate 12 -i frames/s0_%04d.png -i sfx0.wav -vf "fps=24,format=yuv420p" -c:v libx264 -profile:v main -crf 30 -c:a aac -ac 2 -ar 44100 -shortest -movflags +faststart out.mp4
```

Dependencies: `pip install scipy pillow numpy`. Pillow needs raqm for Arabic shaping; check with `features.check('raqm')`.

## Scene 2 (house of hiding places) images
- Approved: B4 (kitchen, no dresser), M5, F3 (feet cut at the bottom, so hide them behind the table), S9, B10, P19, P18, F4 (dresser matches F2).
- FG6 needs an edit (it has the word COOKIES on the jar). v1 is in rejected/.
- Batch 2 approved: P16, K7 (glass Kevin under the dome on the pink set; this replaces B9+K7+P23), K14, S5 (shards on black), M6 (facing right), F5 (facing left).
- K14 is pixel-aligned with K7; only the crack differs (mean diff 3.7). Animate the crack growing by revealing the K14−K7 difference mask along the crack, then heal in reverse. The crack runs across the dome in front of Kevin's chest.
- Scene 2 only still needs FG6 without the COOKIES text.

## Scene 3 ("yes" menu) images
- Approved: M8 (from Gemini; it worked in the end), PC3 (aged parents at the door with the sign), M7, P28, S2, S3, S4, S10, P5, P6 (one small red pepper piece: recolor it in code), P3, K16, P4, P12, S12.
- F6: Gemini refused, so use `F6-code.jpg` (hair greyed in code from F1).
- B7 v1 has red soda cans and red pizza toppings, so it needs an edit (in rejected/).
- Not needed: P26 (animate the B1 clock hands in code), P20 (the console is already on the B1 shelf).
- Batch 2 approved: K11 (falling), P21 (empty bed matching K2), K3 (playing, blue screen light on face), P12-alt (pillow heap on a white disc, spare).
- FG3: Gemini again drew Kevin and the bed, so `FG3.jpg` is a crop of the bottom 28% of that output (clean blurred pink blanket strip). Use it as a foreground band.
- Batch 3 approved: K13 (standing, palm-up gesture, phone in the other hand, confident smirk), P10 (chunky mustard/teal clay TV with a hills-and-clouds landscape; the pink hill is pink, not red).
- B7 approved as a code fix: `python3 b7fix.py images/rejected/B7-v1-redcans.jpg images/B7.jpg` recolors the red cans and pizza toppings to orange (the coral planet poster is masked out). Gemini failed twice: v2 drew a new near-empty room with a bed, v3 kept the layout but added more red (both in rejected/).
- B8 (grey room) is made in code by desaturating B7, so it stays pixel-aligned for the color drain and snap-back.
- Still pending: FG6 fix from scene 2. Fallback if Gemini fails: use FG6 v1 heavily blurred as a foreground layer (the text then reads as a faint band).

## Where the image work stopped (for the next chat)
- Workflow: the user generates images in Gemini and sends them. Review each one, save the approved ones to `images/`, commit and push. Give prompts **one scene at a time** in copyable code blocks, Gulf Arabic replies.
- Prompts live in the doc; extract the text and search for `CODE · ` (e.g. `K13 · `). Add "No red anywhere" to prompts; red is only for the «لا» sign.
- Waiting on these from the user (prompts already given):
  - FG6 edit: `Edit this image: remove the word COOKIES from the jar completely, leaving a smooth plain teal speckled clay surface. Keep everything else exactly the same.` (v1 in rejected/)
- Then: scene 4 «ليس جيّدًا» (0:39–0:48) prompts from the doc, adapted with the lessons below, then scene 5.
- Prompt lessons:
  - Backgrounds must not contain furniture that a character image already brings (beds, sofas, armchairs).
  - White or clear objects on a white background can't be cut out: use a colored object, a black background, or a full-scene image.
  - Gemini refuses "same person older" edits; grey the hair in code instead.
  - Make variants as edits of an approved image.

## Scene 4 («ليس جيّدًا») images
- Approved: K4 (ashamed, looking down to the side; only a faint natural blush, add S9 on top in code), K6 (buried in a teal/orange/pink/cardboard pile, head only), P15 (pastel pink half-deflated balloon on a teal string).
- K6 and P15 replaced with full-resolution versions (2576x1405); the 512px first versions are in old/. K6 v2 is a new generation: bigger head, hoodie collar visible, boxes/teal controllers/orange and pink packets, no white.
- D2 v1 rejected (in rejected/): she is still writing, the scarf is pink with coral/red dots and the glasses are rectangular, so it does not match D1 (beige scarf with teal dots, round grey glasses). Needs a retry with D1 attached.
- K18: to be made as an edit of K4 (same framing, cold blue phone glow from below). v1 rejected (in rejected/): full body on a grey backdrop, the face painted blue instead of lit, 512px.
- K18 approved (made from K1, not K4): close-up, cold blue light, natural skin tinted blue, screen reflections in the eyes, blank face. The phone's top edge shows at the bottom of the frame; crop it or keep it.
- D2 approved (v3): round grey glasses, beige scarf with teal dots only, looks at camera, pen still in hand. Only 512x279 for now: replace with the full-resolution file. v2 (berry-red scarf) is in rejected/.
- B8 is made in code from B7; the menu collapse and happiness bar are code too.

## Scene 5 (آخر «لا») images
- Approved: K5 (head in hands on a wooden plank bed with the pink blanket; the bed is not the same as P21/K2, fine because only K5's bed shows in scene 5), S1 (12 red signs, spread apart), P11 (pink alarm clock, mustard bells, cream face, teal hands), K17 (hand from the pink blanket slapping that same clock), FG5 (pink window frame + teal curtains; the white panes and border cut out to transparent), B11 (window at night, pink frame, wilted plant, two orange cans), B5 (building grid of warm windows, a few blue, purple sky, moon), S8 (12 window rooms, figures lit blue by phones).
- B11: the cans had the word "Soda" embossed; it was smoothed in code (median filter on the can bodies). Original in rejected/.
- P13 approved (dresser drawer bursting with red signs). It only came at 512x279, so images/P13.jpg is a 4x Lanczos upscale (original in old/).
- Code: windows switching off one by one on B5, tiny game menus over S8 windows, the sign dropping in front of the lens (from P1), the logo.

## All images are done (the user said to stop generating and fix the rest in code)
- FG6: COOKIES removed in code by cloning jar texture from 160 px lower over the text, re-lit with a top/bottom blurred gradient. v1 stays in rejected/.
- D2 and P13: 512px originals upscaled 4x (Lanczos + light unsharp). Originals in old/. They read fine at the sizes they appear; use them as is.
- Next: the user records the full narration, then sync timings, cut out all approved images (cutout.py), animate scenes 1–5, fix scene 0 for the new B2, and assemble the Short with sound.

## Full Short built (timings estimated, voice not recorded yet)
- `short.py` renders the whole 61 s Short (732 frames @12 fps). Scene 0 comes from `scene0.py`; scenes 1–5 are the BEATS table.
  - Render: `python3 short.py A B` → `frames/k_%04d.png` (run 4 ranges in parallel).
  - Contact sheet: `python3 short.py sheet 8,9.5,... out.png`.
- `sfx.py` → `sfx.wav`: placeholder foley for the full length (calls sfx0.py for scene 0).
- Encode:
  ```
  ffmpeg -framerate 12 -i frames/k_%04d.png -i sfx.wav -vf "fps=24,format=yuv420p" -c:v libx264 -profile:v main -crf 30 -c:a aac -ac 2 -ar 44100 -shortest -movflags +faststart kevin_short.mp4
  ```
- `cut/` holds the cut-outs of every image. S5 and FG5 have custom alpha; see the summary in git history.
- «لا» on the sign uses the Reem Kufi lam-alef ligature, same as scene 0.
- **Next:** once the narration k0–k5 is recorded, set S1..S5/END and the CAPS word times from the voice timings, then add the voice to the mix.
