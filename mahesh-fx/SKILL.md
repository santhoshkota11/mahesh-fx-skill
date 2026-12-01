---
name: mahesh-fx
description: Brand skill for MAHESH FX, the SMC (Smart Money Concepts) trading channel in Kannada. Turns Mahesh's long TradingView lecture recordings (Kannada/Kanglish voice, gold XAUUSD charts, often WhatsApp-compressed) into premium 9:16 Instagram reels in the house "glass-glow" style, by driving chitram-film with this brand's pipeline, look, concepts, captions and posting rules. Use it whenever the user mentions Mahesh, MAHESH FX, SMC in Kannada, an SMC/trading lecture or screen recording to cut into reels ("edit this video", "one minute topic", "2 reels from this", "another video"), or asks for Mahesh captions, hashtags, YouTube descriptions or a posting plan. Always use together with chitram-film (chitram-film = the engine and craft; mahesh-fx = the brand, pipeline and taste).
---

# MAHESH FX — brand skill (works with chitram-film)

MAHESH FX is a Kannada Smart Money Concepts channel (Instagram + YouTube "MAHESH FX", @MAHESH-FX6). Mahesh
records long TradingView lectures (8–15 min, Kannada + English words, gold XAUUSD charts, cursor drawing).
The job: find the strongest **one-topic** stories in a lecture and cut each into a ~45–60 s 9:16 reel where
**~80 % is concept animation** in the house style and **~20 % is his real chart**, with his voice clear on top.

**How the two skills split the work:** chitram-film is the engine (runtime, kit, `check.mjs`, `render.mjs`,
`sf.py finish`, SHORTFORM rules). This skill is the brand: the pipeline scripts, the look (`kit/`), the
concept library, the music, captions, posting and every lesson learned. Never edit chitram-film's files.

Read before building: `references/STYLE.md` (the look), `references/CONCEPTS.md` (scene ideas that were
accepted), `references/FIXES.md` (Sarvam mishearings + gotchas). For captions/posting: `references/CAPTIONS.md`.
Working project folder = `$PROJECT` (on Santhosh's PC `D:\hi\mahesh content`; films in `films/<name>`, work files in `work/r<N>`).

## Where this skill runs
- **Claude Code (desktop app / CLI)** with the chitram-film skill installed: the full pipeline below, from transcription to
  the rendered MP4.
- **claude.ai web / mobile app** (skill uploaded as a zip): there is no chitram-film engine, no Chromium renderer and only
  restricted internet, so do not try to render or call Sarvam there. Do the thinking work instead: read the transcript the
  user pastes or uploads (or the lecture topic and notes), pick the one-topic reels, write each reel's cut plan (his exact
  lines in order, with timestamps), a scene-by-scene plan in the house style (STYLE.md + CONCEPTS.md, every beat on one of his
  words, which 2 chart moments to show), and the Instagram caption + 5 hashtags, YouTube description and posting plan
  (CAPTIONS.md). End by telling the user to run the build in Claude Code on the PC.

---

## The pipeline (do it in this order — every reel so far used exactly this)

`MFX` = this skill's folder (`~/.claude/skills/mahesh-fx`) · `SK` = the chitram-film folder (`$CHITRAM`, default `~/.claude/skills/chitram-film`) · run Python
**without** `-I` (the user-site packages numpy/scipy/requests live there) and with `PYTHONIOENCODING=utf-8`.

**0. Ask once for the Sarvam key** if not given this session (`SARVAM_API_KEY`). Never write it to a file.

**1. Ingest** — new work dir `work/r<N>`:
```bash
FF=$(python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
"$FF" -i "<video>" -vn -ac 1 -ar 16000 work/rN/audio16k.wav ; "$FF" -i "<video>" -vn -ac 2 -ar 48000 -c:a pcm_s16le work/rN/audio48.wav
"$FF" -i "<video>" -vf "fps=1/15,scale=427:-1,drawtext=…,tile=6x5" work/rN/sheets/ov_%02d.jpg   # READ every sheet
python $MFX/scripts/sarvam_tx.py work/rN/audio16k.wav work/rN/sarvam translit kn-IN   # 20–30 s chunks, whole lecture
```
Read the whole transcript. Pick topics (1 reel = 1 idea; hook → problem/trap → explanation → his chart proof →
payoff → CTA). Tell the user the topics in one line each, then build (they like speed — don't wait for approval
unless they asked to choose).

**2. Phrase timing** for the chosen regions (Sarvam only gives chunk timestamps):
```bash
python $MFX/scripts/phrases.py work/rN/audio16k.wav work/rN/phrases.json 96-208 494-524   # regions in seconds
python $MFX/scripts/fix_errs.py work/rN/audio16k.wav work/rN/phrases.json                 # retry rate-limited ones
python $MFX/scripts/sarvam_spot.py work/rN/audio16k.wav 444.6-452.5                        # re-check unclear lines
```

**3. The cut** — write `work/rN/keep_<x>.json` = `[[phrase#, "corrected Kanglish text", pause]]` where pause is
`s` sentence · `c` comma · `m` mid · `q` dramatic beat · `e` end; optional `[#, text, kind, start, end]` override to
trim inside a phrase (find the silence with the energy npy). Then:
```bash
cd work/rN && python $MFX/scripts/build_edl.py . phrases.json keep_x.json x_      # → x_master.wav, x_words.js
```
Target 45–58 s of speech (+3–4 s end hold). A **hook lift** (best line from later in the lecture as the cold open)
is allowed when the meaning stays true — say so in the delivery note. Only his spoken words, never invented.

**4. Film setup:** `bash $MFX/scripts/new_film.sh "$PROJECT" smc-<topic> work/rN x_ <duration>`
(chitram init + kit + looped BGM bed + voice-first mix at −14 LUFS + words). Print word times
(`x_master_words.json`) and place every beat on a spoken word.

**5. His chart moments** (2 per reel, 4–10 s each, on the lines where he points at the chart):
```bash
SRC="<video path>" python $MFX/scripts/screen_seq.py work/rN/x_master_words.json films/<n> work/rN/nocursor.json A:7.4-13.45 B:18.45-23.95
python $MFX/scripts/darken_screen.py films/<n>/assets/scrA films/<n>/assets/scrB     # TradingView → dark terminal
```
`nocursor.json` = `{"x":[[0,null,null]]}` for a manual camera. For 1080p OBS recordings you can instead track the
crosshair: `cursor_track.py <video> cursor.json 12.5-31` and use `H.screenCam`. For 854×480 WhatsApp files use a
**manual camera** (`cam(img,t0,t1,[cx,cy,z],[cx,cy,z])` in 1920×1080 source coords, z 1.3–1.6) — find the drawing
on a frame grid first; keep cy ≥ ~500 so the browser tab bar never shows; dodge open dropdown menus.
Do NOT darken pages that are already dark (YouTube channel page).

**6. Build** `films/<n>/index.html` from `template/film.html`, copying patterns from `template/example-*.html`.
Use only `series.js` helpers (`H.captions/dip/grade/pill/slam/drawPath/screenCam`, `person()`, `sparkHTML()`).
Structure: hook animation (moves on frame 1) → scenes joined by `H.dip` → his chart → … → end card.

**7. QA** (chitram-film): `node $SK/bin/check.mjs films/<n> --fast` (0 errors; one-word-caption "readable"
warnings are by design) → `render.mjs films/<n> --at …` → READ the contact sheet → fix: empty frames > ~1 s,
labels sitting on lines, browser chrome in screens, text in the top 12 % / bottom 20 %.

**8. Render** (this PC crashes Chromium on long/zoom-heavy films — always render in parts):
`bash $MFX/scripts/render_parts.sh "$PROJECT/films/<n>" <n> <duration>` (15 s parts, 1 worker,
auto-retry, joins with `-c copy`, muxes `assets/mix.wav`, `sf.py finish` → BT.709). Check every `out/p*.log`
has `Done:`, probe duration + `ebur128` (−14 LUFS), READ `out/strip.jpg`. To fix one moment, re-render only
that part (`render.mjs --from a --to b --no-audio --out out/pK.mp4`) and re-join.
Needs `NODE_PATH` = a node_modules with playwright-core 1.56.1 (on Santhosh's PC `D:\tools\node-render\node_modules`, also the script fallback).

**9. Deliver:** send the MP4, then a scene-by-scene summary in his words, honest notes (hook lift, Sarvam fixes,
low-res source), and the Instagram caption + 5 hashtags from `references/CAPTIONS.md`.

---

## Non-negotiables for this brand
- His voice is sacred: cut only in pauses, never retime or pitch it; captions = exactly what he said (Kanglish).
- One-word captions, top-centre (the reference style) — no boxes, no emoji, no colour words in captions.
- Grade = meaning: green = right/profit/buying · red = trap/loss/selling · pink = liquidity/order block/POI.
- Concept first: show the idea physically (see CONCEPTS.md); labels only with words he actually says.
- Truth & SEBI: no invented numbers/results; captions end with "Educational purpose only. Not financial advice.";
  never name or promote an offshore broker. Flag performance claims ("400 pips") to the user.
- No SFX (client rule). Music = `music/do_i_clench_my_fists` bed under the voice, never louder than −11.8 dB rel.
- End card: MAHESH FX (wide-spaced) + "SMC in Kannada" (+ YouTube/Instagram pills on promo reels).
