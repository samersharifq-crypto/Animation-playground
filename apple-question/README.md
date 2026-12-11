# apple-question/ — «التفاحة التي صارت سؤالًا»

A 58-second vertical (9:16) Short for بصيرة: Newton's apple → gravity → Newton admits he doesn't know its cause → Einstein turns the answer into a question → curved space-time → today that answer is a question again.

**Status: all six parts assembled (silent previews, timed on the script; 59.9 s together).** v2 (`partN/preview_v2.mp4`): titles 72% of their v1 size (`TITLE_SCALE` in `tools/title3d.py`, set it to 1.0 for v1), and the ending is now the full logo, then the mark whose red dot under the ب turns into the apple and falls out of frame. Part 6 (`part6/part_6.py`, 0:48-end, 9.5 s) uses images AU-AZ plus AO, AQ, Q's sun, AS's tag, I's apple and the channel logo files (`src/basira_logo_mark.png`, `src/basira_logo_full.png`, copied from the sisyphus folder on another branch); run `python3 part6/part6_prep.py` once, then `python3 part6/part_6.py 0 114` and `python3 part6/part_6.py encode out.mp4`. Preview in `part6/preview_v1.mp4`. Part 5 (`part5/part_5.py`, 8.4 s) uses AO-AT. Part 4 (`part4/part_4.py`, 0:24-0:40, 16.4 s) uses images AD-AN plus I's apple; run `python3 part4/part4_prep.py` once for its cut-outs, then `python3 part4/part_4.py 0 197` and `python3 part4/part_4.py encode out.mp4`. Preview in `part4/preview_v1.mp4` (silent, timed on the script). Part 2 (`part2/part_2.py`, 0:08-0:16, 8.6 s) and part 3 (`part3/part_3.py`, 0:16-0:24, 8.4 s) use images K-AC; run `python3 part23_prep.py` once for their cut-outs (shared helpers in `tools/p23.py`), then e.g. `python3 part2/part_2.py 0 104` and `python3 part2/part_2.py encode out.mp4`. Previews in `part2/preview_v1.mp4`, `part3/preview_v1.mp4`.

Part 1 status: All part-1 images (A–J) are in `src/` and cut out; `part1/part_1.py` builds part 1 (0:00–0:08.6) at 1080×1920, preview in `part1/preview_v1.mp4` (silent, timed on the script until the narration is recorded). Next: part 2 images (K–U).

## Files
| Path | What |
|---|---|
| `reference/script.pdf` | The full script: narration t1–t6 (with tashkeel), scenes, timings, sources |
| `reference/style-reference.mp4` | The style reference (painted caricature, big 3D titles, red cards, fast cuts) |
| `reference/style-reference-frames.png` | Contact sheet of that reference |
| `PROMPTS_MIX.md` | **Approved style** + Gemini prompts for part 1 (A–J), with the shot timing |
| `PROMPTS.md` | Earlier 45-prompt shot list (full painted scenes): use it for shot ideas for parts 2–6, rewrite them in the mix style |
| `src/` | Images from Gemini, named by their letter/number (`A.jpg`, …) |
| `proj/cut/` | Cut-outs made from `src/` |
| `font/ReemKufi.ttf` | Reem Kufi (variable; use the Bold instance) |
| `tools/basira_engine.py` | Torn-paper stop-motion engine (cut-outs, paste with boil, tears, labels, encode) |
| `tools/title3d.py` | Big silver 3D distressed Kufi titles, gold highlight words; red textured card background |
| `part1/part_1.py` | Part 1 build: `python3 part1/part_1.py prep` once (splits the items sheet I), then `python3 part1/part_1.py 0 104` renders `proj/frames_p1/` |
| `tools/preview_A.py` | Test: cut out A and place it on a temporary torn-paper meadow |
| `title_test.png`, `preview_A.png` | Approved look tests |

## Decisions so far
- **Mix style:** painted caricature characters (like the reference) cut out with a cream paper edge, on painted backgrounds made of torn paper layers: cream parchment for Newton's world (1666), brown graph paper for Einstein's (1907). The apple tears through the parchment into the graph paper as the bridge between the two worlds.
- Red interstitial cards: black-and-white vintage hands holding one coloured object.
- Titles: silver 3D Kufi; highlighted words in **gold**, not red, so they read on the red cards.
- About one image per spoken phrase; each shot 1–2 s with camera moves; 12 fps stop-motion boil; 1080×1920.
- The narrator is the author (records t1–t6 from the PDF).

## Next steps
1. Generate B–J (`PROMPTS_MIX.md`), drop them in `src/`.
2. Build `part_1.py` for 1080×1920 (set `E.W, E.H = 1080, 1920`, recompute `E.VIG`/`E.TEX`; see the basira-paper-animation notes on vertical Shorts), check a contact sheet, render.
3. Write mix-style prompts for parts 2–6.
4. Record t1–t6 → time the cuts and titles to the words → sound (paper, falls, page flips) → logo.

Run tools from the `apple-question/` folder, e.g. `python3 tools/preview_A.py out.png` (needs numpy, scipy, Pillow with raqm, ffmpeg).

Narrated cut (Dec 11): `sync/preview_synced_v1.mp4`, 72 s, all six parts re-timed to Samer's recordings (`voice/rec1..6.m4a`).
Rebuild: `python3 sync/voice.py && python3 sync/render_sync.py 0 864 && python3 sync/mix.py && python3 sync/render_sync.py encode out.mp4 proj/voice/mix_full.wav`
(`proj/voice/v1..6.wav` are the light-cleaned recordings from `basira_sound.clean(..., "light")`).
