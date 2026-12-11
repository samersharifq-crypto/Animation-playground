# بصيرة × «أمة الدوبامين» — Shorts series (handoff)

Vertical 1080×1920 Shorts for the **بصيرة** channel (slogan «بصيرة.. نرى ما وراء الحكاية»), built from
chapter 3 of «أمة الدوبامين» (Dopamine Nation, Dr. Anna Lembke). This folder holds everything needed to
continue in a new conversation: the engine, every source image, the cut-outs, the voice, and the plan.

Book pages 73–99 (chapter 3, p.81 only its top in the p.80 photo), read and checked: `BOOK_NOTES.md` (facts for Shorts 5–6, corrections to the project doc).

Project doc (script, scenes, all image prompts, sources):
https://claude.ai/artifact/85KB9xycN9cc3natz8RpPr

## Where we are

**Short 4 v3 (12-10, CURRENT): `short4/short4_v3.mp4`, mix `short4/mix_s4_v3.flac` = v2 without the dog in the outro; the eye (the dot under the ب) flashes like a notification every 0.6 s with a soft ping (user).** v2: voice + effects + mix → `short4/short4_v2.mp4` (78.6 s). `work/s4full.py` PLAN is now
timed on the voice (LEAD 1.5 s for the «ding», GAP 1.3 s of silence inserted before «بصيرة» for the outro dot; each shot's end is an
anchor so its animation ends on the cut). `work/sfx_s4.py sfx.wav mix_raw.wav` = effects per scene (+ voice, effects ducked 6 dB),
then `ffmpeg -af loudnorm=I=-16:TP=-1.5:LRA=11`. Render: 4 × `python3 s4full.py a b frames` (1887 frames, ~20 min), encode crf 26 at 24 fps.
Waiting for the user's notes on v2.

**Short 4 voice is IN (12-10):** recording `work/voice4/raw.m4a` → clean (`clear` preset, below) → `work/voice4/clean.wav` →
`work/takes_s4.py` scores every take (asr/s4_takes.json) → `work/voice_s4.py` (chosen takes + reasons in its docstring) → `work/voice4/voice_timed.wav`
(75.3 s, every word checked: `asr/s4_final.json` = word times). Listen copy: `short4/voice_s4_clean.m4a`. Waiting for the user's OK on the voice, then re-time s4full.py.

**START HERE (new conversation, after 2026-12-09, branch `claude/animation-playground-continue-38ot8b`):**
Short 4: every image is in and cut (`work/cut_s4.py`, sheets `short4/cuts_batch1.jpg`, `cuts_batch4.jpg`, plates `work/bg/s4_*`), and the silent
full cut v1 is done (`work/s4full.py` → `short4/short4_v1.mp4`, 72 s, user: «ممتاز»). **Waiting for the user's voice recording** (fully vocalised
script in `short4/PLAN.md`). Then: clean + best takes (`voice_s2.py` way) → word times → re-time `PLAN` in s4full.py with starts/anchors on words
(copy the `_word_times`/`old_u` code from s2full.py) → `sfx_s4.py` from `sfx_s2.py` (sound table in PLAN.md) → mix → render (4 processes).

Earlier handoff (branch `claude/animation-playground-continue-ib98pw`):
Short 2 is **DONE** (`short2/short2_v7.mp4`, 93 s, the user's 2nd recording, effects, no music; title + description in `short2/PUBLISH.md`).
**Next: Short 4 «دماغك يفرح قبل الجائزة»** — plan, script (plain + fully vocalised), 40-shot list, ~60 Gemini prompts and the sound
plan are in `short4/PLAN.md`. Batch 1 (P4, H2, D1, M1, C2) received and cut (`work/cut_s4.py`, sheet `short4/cuts_batch1.jpg`); batch 2 = backgrounds B01–B09 in `work/bg/s4_*`; all 17 backgrounds in `work/bg/s4_*` and all sheets cut (`short4/cuts_batch1.jpg`, `cuts_batch4.jpg`) — **every Short 4 image is in**. Silent full cut v1: `work/s4full.py` → `short4/short4_v1.mp4` (72 s, 40 shots, placeholder timing in `PLAN`, dopamine curves drawn in code). Next: the user's voice → re-time PLAN on word times (as s2full.py), then
then: cut (copy `work/cut_s2.py` → `cut_s4.py`), build `work/s4full.py` from `s2full.py` (same PLAN/anchor timing, orange accent,
the dopamine curve drawn in code), silent cut → effects (`sfx_s4.py` from `sfx_s2.py`) → voice → timing → mix.

Lessons from Short 2 (do these again):
- Voice: `work/voice_s2.py` = pick the best take per repeated line (transcribe each phrase alone with faster-whisper medium; Whisper
  hears breaths as «اشتركوا في القناة»), splice, breaths only when ≥250 ms of no voice before them, adaptive gate that follows every
  sentence ending to the local room noise (never a fixed −36 dB gate: it clipped «انتظرتْ»، «اختفى»، «الحكاية»), then its built-in
  check that no spoken frame was removed, then re-transcribe and compare every word. Tell the user which take was chosen and why.
- Effects: no constant noise beds under quiet parts (the user heard the room tone under the stare as hiss); loudnorm the effects
  track to −25 LUFS, voice −16, effects ducked 6 dB under words, final mix −16 LUFS.
- Render: 4 processes × frame ranges in the background (~10 min for 90 s), encode crf 26.

| # | Short | Merges | Accent | Status |
|---|---|---|---|---|
| 1 | الدوبامين: رغبة لا لذة («مفتاح الرغبة») | old 1 rat + old 9 race | yellow | **DONE** → `short1/short1_v14.mp4` (voice, effects, final mix); title + description in `short1/PUBLISH.md` |
| 2 | الأرجوحة التي في رأسك | old 2 seesaw + old 8 afterimage | green / pink | **DONE** → `short2/short2_v7.mp4` (voice, effects, mix); title + description in `short2/PUBLISH.md` |
| 3 | قرأتها أربع مرات | — | pink | **DONE** → `short3/basira_short3_final.mp4` |
| 4 | دماغك يفرح قبل الجائزة | old 4 bell + old 5 gambler | orange | **v3** → `short4/short4_v3.mp4` (voice, effects, mix); waiting for notes |
| 5 | الألم يصنعه المعنى… ونحن صبّار يغرق | old 6 soldier/worker + old 7 cactus | red | **plan** → `short5/PLAN.md` (script, 43 shots, image prompts, sounds); waiting for images + voice |
| 6 | الثمن… والخبر الجيد | old 11 + old 10 rat after a year | blue → gold | not started (series finale) |

Every Short teases the next one in its last line.

## Short 2 (done 12-09; history below)

Plan: `short2/PLAN.md` (script, 42-shot list, all prompts). Look: «reference 2» section of `STYLE.md` (user's reference clips:
full living scenes, colour muted grade, three layers with a blurred foreground, sparkles, Amiri italic captions).
Batch 1 received and cut by `work/cut_s2.py` (rembg isnet per grid cell; furniture keyed off the white sheet; felt cleaned of white specks):
2A 236f3cde → `cut/S2A.png` · P1 c0de0ee5 → `S2P1_0..5` (laugh, sofa, candy, reach, floor, armchair+book) ·
P2 b13bd122 → `S2P2_0..5` (candy up, hand on head, optometrist chair, face in hand, reach up (shelf removed), wave) ·
H 2f7876e7 → `S2H_0..5` (profile, bliss, blank, sad, craving, surprised) ·
G2 85c55287 → `S2G2_0..5` (jump, squashed, behind box, out of hole, eyes over edge, stack of five).
The candy in P1_2 / P2_0 is not green: recoloured in code (`sami_candy()` in s2demo.py).
Batch 2 (`python3 cut_s2.py batch2`): plates → `bg/s2_park.jpg` 196455a1, `s2_parknight` 45b89e8a, `s2_stage` 0912aa3e,
`s2_stagecold` 63b30c5f, `s2_hole` e8cfa338 (bottom 4 % cropped for the ✦) · candy c1c72179 → `S2C1_0..2` (whole, open, wrapper) ·
foreground sheet 8276e0c7 → `S2F_0..7` (passer-by, students' heads, clapping hands, branch, jars, balloons, birds, books) ·
Short 3's seesaw without its sticker border → `S2plank`, `S2base` (the plank photo is tilted 8.5°: `plank_level()` levels it).
Batch 3 (`python3 cut_s2.py batch3`): plates `bg/s2_paper` 0789b1f6, `s2_optician` 95b32f74, `s2_woodwall` fc001b9b, `s2_haze` a039bec9,
`s2_street` e81f7298, `s2_lecture` 8063dbe3, `s2_workbench` f0c8e469, `s2_sweetshop` 900a1045, `s2_bedroom` 458bb59e (the user re-sent batch 2 with it).
Batch 4 (`python3 cut_s2.py batch4 [bg eye p5 g3 c2 c3 c4]`, contact sheet `short2/cuts_batch4.jpg`): plates `bg/s2_door` 758effc4,
`s2_party` b2aaada2, `s2_tvroom` f2e0e2dd, `s2_counter` a45c91ce, `s2_office` 269c5be3, `s2_sunrise` 01b486bb, `s2_station` 01418bfc,
`s2_library` 6fe66f13, `s2_reading` ed21b2ed · eye d1184177 → `S2eye_0` open, `S2eye_1` closed (opaque photo panels) ·
researcher 7c0e1b4c → `S2P5_0..2` (typing at desk, pointing with a stick, thinking) ·
G3 aeebf949 → `S2G3_0..5` (pushing a box, laughing + pointing, green-foil cape, sitting (ledge removed), suitcase, waving;
two edge eyes put back as measured ellipses) · props 52f0e642 → `S2C2_0..5` (TV, spirit level, typed paper, sand pile, suitcases,
brain chart on easel) · frames 2aca0320 → `S2C3_0..1` (canvas transparent: paint circles behind) ·
friends 23fe31fe → `S2C4` (three people only, Gemini's doorway left out: the door plate has its own).
All images for Short 2 are in.
Full cut v1 (`work/s2full.py` → `short2/short2_v1.mp4`, 83 s, silent, placeholder timing): every shot is a function with its
length in `SHOTS`; the stare (shots 1–2) is drawn with no grain/weave/vignette so the colours stay exact and nothing moves;
cuts are a 3-frame defocus, never a flash. The door shot is the friends seen from Sami's side (she waves back at him);
the optician shot is framed left so the clinic's own chair stays out. Next: the user's voice → re-time `SHOTS` from word times, SFX.
Demo v1 (`work/s2demo.py` → `short2/demo_v1.mp4`, 10.4 s, silent): seesaw drops into the dusk park → candy on the pleasure end →
a creature climbs out of the sand → two land on the pain end → night: the pile slams it down, the candy flies off →
warm stage, Sami lifts the green candy, blurred clapping hands → cold stage, face in hand, the hands sink.

## NEW LOOK (from Short 1 on): read `STYLE.md`

The collage/sticker look is replaced by the cinematic poster look (`work/cine.py`, demo `work/s1cine.py` →
`short1/cine_demo_v1.mp4`). Cut-outs without sticker borders: `cut/*_c.png`. Extra fonts in `font/` (Cairo VF, Noto Kufi VF, Amiri).

## The user (read this first)

- Talk in casual Gulf/Saudi Arabic. Narration is simple فصحى; give it **fully vocalised** (تشكيل) when asked.
- The user generates images in **Gemini** (was ChatGPT). Give complete standalone English prompts; tell them to
  attach the reference image for every pose; Gemini adds a ✦ watermark bottom-right (crop it on backgrounds).
- **Fictional people only** — no real/famous people, no logos or brands.
- **Never an image on top of an image.** Swap a face by cutting the body at the neck and placing the new head
  (`A_body` + `head{i}_fit`); replace an object instead of pasting a second one on it; nothing covers a face/body.
- **Saturated scenes**: many pieces, three layers, a new pose/expression per beat, every key word triggers something.
- Channel is for adults, goal = awareness: **keep every scientific fact** (e.g. the full dopamine table, sex 100%).
- Audio: clean lightly but properly, **remove breath sounds without eating letters**, **no music**, sound effects
  balanced with the voice (≈ −10…−16 dB RMS under the voice per scene) and **varied per scene**, each with a reason.
- Ending: Short 3 = books fall onto the ب, then the eye, then the wordmark (`outro()` in `work/full2.py`). Short 1 (user, 12-07):
  the mouse sits on the ب instead of books, then jumps at the camera with its mouth open (`outro()` in `work/s1cine.py`).

## Look

Collage motion graphic: vintage B&W photo cut-outs with a white sticker border + colour props, one accent colour per
Short, marker doodles (circles, arrows, stars), torn-paper wipes (right→left, cream edge), cream torn-strip labels with
words popping in one by one and the key word on an accent ransom patch. 12 fps stop-motion "boil", encoded at 24 fps.
Font: Reem Kufi Bold (`font/`). Logo: `src/bddf2fd8-image.png` (mark) and `src/73222697-image.png` (wordmark banner),
cut to `work/cut/logo_mark.png` and `work/cut/logo_word.png`.

## Layout

```
src/     every image the user sent (by upload id) — see the id map in work/cutter.py (SRC) and below
font/    ReemKufi-Bold.ttf
work/    engine + cut-outs; run everything from here
  anim.py        primitives: load/pieces/sized/paste (boil+shadow), pop, ease, doodles, strip/label, wipe, backgrounds, scene1
  cutter.py      cut(name,thr,...) / cut2(name,d,...) -> cut/<name>.png (white sticker border regenerated)
  heads.py       doctor head-swap assets: cut/A_body.png, cut/head{i}_fit.png, cut/heads.json
  full.py        Short 3 scene functions (count, empty, seesaw, room, burn, brain, stairs, ending)
  full2.py       Short 3 voice-timed edit: hook, warp() time-mapping, labels list L, outro with logo, frame()
  asr.py         word timings with faster-whisper -> asr/words2.json
  voice3.py      cleaned voice -> breath removal + pause shortening -> voice/voice_timed.wav + timing.json
  basira_sound.py  clean(raw, out, preset) — preset "clear" is defined in the pipeline below
  sfx_v4.py      sound design (synthesised foley) + voice mix -> mix_v6_raw.wav
  breath2.py     older gating version (do NOT use: it ate soft letters)
short3/  final video, final mix (flac), cleaned voice (flac)
short1/  PLAN.md — script, scenes and all image prompts for the next Short
```

## Pipeline (Short 3, reproducible)

```bash
cd work
pip install scipy faster-whisper            # PIL+raqm, numpy, ffmpeg are already there
python3 -c "import basira_sound as S
S.PRESETS['clear']=('pan=mono|c0=0.5*c0+0.5*c1,highpass=f=90:p=2,afftdn=nf=-50:nr=14:tn=1,'
 'equalizer=f=200:t=q:w=1.2:g=-2,equalizer=f=3200:t=q:w=1.5:g=1.5,'
 'acompressor=threshold=-22dB:ratio=2:attack=12:release=180:makeup=1.5,deesser=i=0.25')
S.clean('voice/raw2.m4a','voice/clean3.wav','clear')"
python3 asr.py voice/clean3.wav asr/words2.json       # check the word list matches the script (index map in voice3.py)
python3 voice3.py                                       # -> voice/voice_timed.wav, timing.json
for a in 0 1 2 3; do python3 full2.py $((a*175)) $((a*175+175)) frames & done; wait
python3 sfx_v4.py
ffmpeg -y -i mix_v6_raw.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 mix.wav
ffmpeg -y -framerate 12 -i frames/%05d.png -i mix.wav -r 24 -c:v libx264 -profile:v main -level 4.0 \
  -preset veryfast -crf 26 -pix_fmt yuv420p -c:a aac -b:a 160k -ac 2 -ar 44100 -shortest -movflags +faststart out.mp4
```

Breath removal that works (`voice3.py`): breath = unvoiced (autocorrelation < 0.45), broadband (centroid 0.7–6 kHz),
≥ 0.2 s after a quiet moment or ≥ 0.4 s anywhere; keep 40 ms after and 60 ms before voiced speech; 25 ms fades; never
gate by level. Pauses are shortened from the **middle** of quiet stretches only (targets per word in `RULE`).

Timing: scenes and labels use word times `T[i]` (index = word in the script, `timing.json`). `warp(t, keys)` maps
video time to a scene's own choreography time so a fixed animation lands on spoken words.

## Source image id map (src/<id>-image.jpg)

Doctor A 5d6a0d04 · A2 06069c0e · A3 b2b615cb · heads sheet e56df5b6 · A5 sitting 1c7416dd · A6 sleeping 7b27f5ec ·
eyes c9421f1b · eyes4 590451ba · birds 213febd2 · book 3e966ea7 · ferris 48495b9c · seesaw 776ef297 · gremlins 3ff898b1 ·
fireworks 9a10d569 · carnival b28badfe · moth 55ebb47c · dust 68c223c9 · camping 67217e55 · hole 17e91e65 · smoke 12a6e077 ·
candy 135e8846 · bg pink 845f9ee1 · bg navy e662263d · room 735ad93c · anatomy 5e108ead · island 25fb9490 · calendar 32760336 ·
books 63e0e9d0 · chair 283ecbe1 · sun/moon 7c291153 · burn 076c60f6 · lamps 853e519c · doors fddc16e4 · cell c5d7459d ·
brain 226e90ad · spheres 666a2c48 · stairs 8c22cf25 · stars 14f25359 · grey objects cc7a228e · scraps fa54a6cd ·
confetti 0c39626b · tags 3c4cc507. Reusable in every Short: gremlins (the little creatures), seesaw, fireworks, carnival, books, stars.

## Next conversation: finish Short 1 in the cinematic look

Status (2026-12-07): the user APPROVED the cinematic look («هذا الي ابيه من زمان»). Read `STYLE.md` first.
- Done: 1A scientist (`e0647305`), 1A4 mouse (`d205b7cd`), 1C1 high striker (`c149298e`); clean cut-outs
  `cut/S1A_c.png`, `cut/S1A4_c.png`, `cut/S1C1_c.png` (sticker borders removed). Old collage test: `short1/style_test_v1.mp4`.
- Demo cut (silent, placeholder timing): `work/s1cine.py` → `short1/cine_demo_v1.mp4`
  (hook dive-into-letter → patent sheet type-on + selection → scientist poster → occluder → word/picture swaps with
  swinging key → rack focus → truck past 5 strikers 55→1000% → «له ثمن»).
- Demo v9 (`short1/cine_demo_v9.mp4`, 44.4 s): richer rhythm, still one hero per frame (user: «نخلي الشورت مشبع»).
- Demo v10 (`short1/cine_demo_v10.mp4`, 44.4 s): one background idea per scene — hook keeps the only yellow circle; food sunburst, cage lab tiles, «فتوقّفت» frozen clock dial, key giant keyhole, line-up running track with chequered start line, outro yellow band (user: «مابي تشابه في الخلفيات»).
- Demo v11 (`short1/cine_demo_v11.mp4`, 44.4 s): the user's own generated background plates in `work/bg/*.jpg` (slate, rays, tiles, grid, clock, mauve, lamps, keyhole, track, carnival, neural, cream; field.jpg not used yet), loaded with `photo()`/`pan()` in s1cine.py.
- Demo v12 (`short1/cine_demo_v12.mp4`): v11 picture + synthesized sound effects, a different sound family per scene, no music (`work/sfx_s1.py`, -18 LUFS). When the voice arrives: re-time T_* in s1cine.py, re-run sfx_s1.py, mix the voice on top at -16 LUFS with the effects ducked under it.
- Demo v13 (`short1/cine_demo_v13.mp4`, silent-voice demo; superseded by v14 with the voice): the hook now uses `bg/field.jpg` — the yellow sun rises out of the mist behind the treeline (`field_land()` mask), dark text at the top, the starving mouse on the dirt path; light wind added to the hook sound. Effects track: `short1/sfx_s1_v13.wav`.
  New images: brain e3ee3296 → `cut/S1brain.png` (replaces brain_c), crowd f28f8493 → `S1crowd`, cage f05beaf1 → `S1cage`,
  pocket watch 38a85cfd → `S1watch`. New beats: cage («في تجربةٍ شهيرة»), watch → curled mouse → walking scientist →
  curious face («فتوقّفت… خطوةً واحدة»), wide shot of the scientist bending with the spoon, amazed scientist after the run,
  pointing scientist («انظر»), crowd + shouting scientist after 1000%, worried scientist on «لكنْ…», then the new brain.
  `C.word_img` sets ٪ in Noto Kufi (Reem Kufi has no ٪ glyph). CURRENT.
- Demo v8 (`short1/cine_demo_v8.mp4`) = v7 + in «لكن في الدماغ… كل ارتفاع… له ثمن» the brain (Short 3's, border cut off →
  `cut/brain_c.png`) fades in on «الدماغ» and flashes red like a heartbeat, each flash stronger, the biggest on «ثمن»
  (`brain_pulse()` in `s1cine.py`; red is allowed here at the user's request).
- Demo v7 (`short1/cine_demo_v7.mp4`) = v5 + all text in Reem Kufi (`font/ReemKufi-VF.ttf`, 400–700) + the new roaring
  mouse (`cut/S1mroar.png`, upload d27a2598) replacing the small open-mouth head at the end of the outro.
- Demo v5 (`short1/cine_demo_v5.mp4`, 41 s): a different muted background colour per scene (see STYLE.md), and a NEW
  ending asked by the user: no books — the mouse drops onto the ب, the eye and wordmark appear, the mouse jumps off the
  letter, grows, turns to camera (`S1mhead_3` → `S1mhead_2`, mouth open) and lunges into the lens; the shot ends inside
  its mouth (`outro()` in `s1cine.py`). `cut_s1b.py solid` makes rembg's semi-transparent fur/eyes opaque.
- Demo v4 (`short1/cine_demo_v4.mp4`, 41 s, silent, placeholder timing): the full script with the 2nd Gemini batch.
  Cut by `work/cut_s1b.py` (rembg isnet matte + sheet split) → `cut/S1sci_0..3` (walk+clipboard, bend+spoon, point up,
  arms crossed), `S1shead_0..5` (amazed, laughing, curious, worried, calm, shouting), `S1mouse_0..5` (slumped, sniffing,
  eating, running, jumping, sleeping), `S1mhead_0..3` (tired, blissful, surprised, excited), `S1key`, `S1food`,
  `S1spoon`, `S1bell` (broken), `S1race_0..4` (chocolate, heart, cigarette, vial, pills). Upload ids: sci 284156d7,
  mhead 4e53e825, mouse add036c6, shead 9c6c8c01, hands 966d4199 (unused: framed photos with backgrounds), key a3be9881,
  food fdbfd7fc, race 0bc16d75, bell 6579c6cf, spoon 4d5a112c.
  Scenes: hook → food («أمام فمه») → patent sheet → scientist + curious head → spoon (head swap tired→blissful) →
  word/picture (key, slumped, eating, swinging key, key in the back + run) → key poster («يدفعك») → line-up on the
  patent sheet → strikers with each substance on the platform, bell taken out and the broken bell flies → «ثمن» → outro.
- Demo v3 (`short1/cine_demo_v3.mp4`): every dark background turned grey (user: «ما ابيها سودا»).
- Demo v2 (`short1/cine_demo_v2.mp4`, 27.7 s): adds the end dive into the yellow «ثمن» and the cinematic logo outro
  (`outro()` in `s1cine.py`, 24 fps: yellow sun on a light poster, borderless B&W books fall onto the ب, eye, wordmark).
- Received (v4): 10 images (prompts given with the new endings in STYLE.md: scientist poses + heads, mouse poses +
  heads, hands, key, food pile, spoon, racers, broken bell) and the voice recording. Offer the fully vocalised script.
- Open question to the user: redo Short 3 in the new look so the series matches?

Steps: cut each new image (borderless, see `cut1.py` / the `debord` logic used for S1A_c), swap placeholders in
`s1cine.py`, then the voice (clean → breaths → `voice3`-style timing → re-time scenes on word times → sfx → mix, no music),
then re-time the outro to «بصيرة..» in the voice. Render: 4 processes × frame ranges, encode with
`-vf hqdn3d=0:0:3:3 -crf 25 -preset slow` (grain makes crf 20 files ~185 MB).

### Short 1 with the voice (v14, CURRENT: `short1/short1_v14.mp4`, 56.3 s)

```bash
cd work
python3 -c "import basira_sound as S; S.PRESETS['clear']=...; S.clean('voice1/raw.m4a','voice1/clean.wav','clear')"   # same 'clear' chain as Short 3
python3 asr.py voice1/clean.wav asr/s1_words.json "<script>"   # faster-whisper small, rough word times
python3 align_s1.py       # whisper words -> script words, snapped to real onsets + hand fixes (FIX) -> voice1/words.json
python3 voice_s1.py       # breath removal + hard silence between phrases (keeps 60 ms before / 150 ms after speech) -> voice1/voice_nobreath.wav
python3 align_s1.py       # (re-run once if voice_s1 changed nothing on words)
python3 time_s1.py        # long pauses shortened from the middle (RULE), +1.0 s after «ألف بالمئة» for the cheer (INSERT) -> voice1/voice_timed.wav, timing.json
for i in 0 1 2 3; do python3 s1cine.py $((i*338)) $((i*338+338)) frames & done; wait
python3 sfx_s1.py sfx.wav mix.wav   # effects (warped onto the voice) + voice, effects ducked ~7 dB under words
ffmpeg ... -af loudnorm=I=-16:TP=-1.5:LRA=11 ...
```

`s1cine.py` keeps the old placeholder choreography and maps video time to it with `old_t()` (piecewise-linear anchors `_A`:
choreographed moment ↔ spoken word index). The carnival runs 1:1 with the voice instead (`ARR`/`HIT4` from word times; the bell breaks on «ألف»).
`sfx_s1.py` sends every cue through `new_t()`. Balance per scene: effects 10–17 dB under the voice. Deliverables: `short1/short1_v14.mp4`,
`short1/mix_s1_v14.flac`, `short1/voice_s1_clean.flac` (+ .m4a).
