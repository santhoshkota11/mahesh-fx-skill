# Sarvam mishearings (Kannada SMC) → correct caption

| Sarvam wrote | He said |
|---|---|
| chalk, shock, chaku, self shock | CHoCH (change of character) |
| idea, ideam, ITM, idea manodu | IDM |
| water block, work block, external water block, HTML block, extreme mode block, R block, motar block | (extreme) order block |
| PO, PY, EPO, Petrol | POI (sometimes "fractal" for "Petrol nature") |
| DOS, Selby OS, Cell BOS, Selfie OS | BOS / sell BOS |
| toilet, thyroid, tar rate | target |
| Match funds, H funds | Hedge funds |
| T bit | TP hit |
| ID channel | YT channel |
| fractal ledger, tractal, Petrol nature | fractal lecture / fractal nature |
| trucker mapping, takkar mapping | structure mapping |
| W button, W Patel | W pattern |
| chat patterns, Live Chat Patterns | chart patterns |
| Low type RAM | low time frame |
| calendar, tenders, channels (for candles) | candle(s) |
| 1000 rupees / people | 1000 pips |
| liquid gram | liquidity grab |
| mouse (dodda dodda mouse) | moves |

Rules: caption the word he actually said; when unsure, run `sarvam_spot.py` on a wider window (translit +
Kannada script). Mention every manual fix in the delivery note.

# Gotchas learned on this PC
- Python: run without `-I`; set `PYTHONIOENCODING=utf-8` (Kannada/Telugu print crashes otherwise).
- Sarvam: ≤ 30 s per call; parallel calls hit "Rate limit exceeded" → `fix_errs.py` (sequential, saves each).
  Connection resets happen — the script resumes.
- Chromium crashes mid-render (RAM, zoom/blur heavy scenes) → always `render_parts.sh`; and check every part
  log for `Done:` (render.mjs exits 0 even on failure — a stale raw.mp4 once got "finished").
- `build_edl.py`: phrases appended out of order need the room guard (already in) — otherwise zero-length segments.
- `series.css` url() is relative to `assets/` (`url(noise.png)`).
- Captions: words < 0.17 s apart are grouped ("Aa retest") and every caption ends 35 ms before the next starts —
  otherwise a stuck/ghost caption appears.
- GSAP in SVG: rotate needles/arms with `svgOrigin`.
- `.t` elements start hidden; anything with class `t` needs an explicit reveal.
- WhatsApp copies are 854×480: tell the user and ask for the original OBS file for sharp chart moments.
