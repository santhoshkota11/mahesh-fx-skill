# MAHESH FX look (from the R3 "glass-glow" reference the user picked)

Everything is in `kit/series.css` + `kit/series.js` — copy them into each film's `assets/`.

## Canvas & grade
- 1080×1920, 30 fps. Void `#050507`; graphite plate (`#plate`, radial #1d1d22 → #060608) at .35–.8 opacity.
- One soft key light from the top: `#glowW` (white), `#glowG` (green #2BD94A), `#glowR` (red #FF2443),
  `#glowP` (pink #FF4D8D). Only one or two glows on at a time; they cross-fade with `H.grade(sel, v, t, d)`.
  The colour of the light tells the meaning: profit/right/buying = green, trap/loss/selling = red,
  liquidity / order block / POI = pink, neutral explaining = white.
- Finish: `#vig` vignette + `#noise` 6 % noise tile (stops banding) + `#dip` for scene dips.

## Type
- Captions: Plus Jakarta Sans 600 52 px, white, top-centre at y 232, ONE word (very short words grouped),
  in exact sync, no box. `buildCaptions(SKIP)` / `H.captions`.
- Slams: Anton (`.big`) 100–330 px, used for the 1–3 key terms per reel (STOP LOSSES, LIQUIDITY GRAB,
  VALID IDM, BOTTOM INDA, 1000 PIPS). Colour = meaning. Below the hero, y ≈ 1290–1440 (inside the safe zone).
- Pills (`.pill`, `.pill.sm`): glass capsules with a glowing dot, for labels he speaks (Support, POI, Entry,
  Sell, BOS, Instagram, Follow, 1 Hour…).

## Objects
- Glass cards (`.card` with `.grid`), radius 40, 1.5 px rim. Charts are drawn inside with `H.drawPath`
  (white line, green for the profitable leg, red-pink for the loss/sell leg) and a 4-point **sparkle** riding
  the line tip.
- Glass characters (`person(face)`): dark sphere head with bright rim + dome shoulders; faces with
  eyes / sad brows / `mOk` · `mSad` · `mJoy` mouths; optional waving `arm`. Tiny black stick trader standing
  on a light P&L bar (reel 1). Never draw people from new primitives — reuse these.
- Order blocks / POI = pink glowing slab (`.slab`); levels = dashed lines (`.lv`); target zones = dashed red boxes.
- His screen = rounded glass card 980×1040 at (50,340), TradingView frames dark-inverted (`darken_screen.py`),
  `scrshade` vignette, camera push 1.3 → 1.6 on the drawing; Anton label under the card.

## Motion & cutting
- First frame moves; hook in the first 1–2 s. Scenes join with `H.dip(t,.12–.17)` (dip to black) or a
  push-through (zoom into an element). One showpiece transition per reel at most.
- Reveals: blur-in pills (`H.pill`), Anton `H.slam` (expo.out rise), line draws synced to words.
- A new event every 1.5–3 s; no frame with nothing new for > ~1 s (fill with ghost elements that light up on
  their words — this fixed every empty-frame note).
- End card holds ≥ 3 s: endGlow from the right, MAHESH FX letter-spaced .3em, "SMC in Kannada".

## Audio
- Voice: HPF 75 Hz, slight presence EQ, 3:1 comp, de-ess → −16 LUFS; bed at −27 LUFS side-chain ducked;
  2-pass loudnorm to −14 LUFS / −1 dBTP (`mix.py`). No SFX.
- Bed: `do_i_clench_my_fists` (69.3 BPM, A minor) looped on its bar-0 downbeat (`music_bed.py`).
