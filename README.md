# mahesh-fx — Claude skill for MAHESH FX reels

Brand skill for **MAHESH FX** (Smart Money Concepts in Kannada). It turns Mahesh's TradingView lecture recordings into
45–60 s 9:16 Instagram reels in the house "glass-glow" style, and writes captions, hashtags and posting plans.

## Install
**Claude Code (full pipeline, renders MP4s)** — copy the `mahesh-fx` folder to `~/.claude/skills/mahesh-fx`.
Also needs: the `chitram-film` skill (render engine), Python 3 with numpy, scipy, requests, imageio-ffmpeg, Node with
playwright-core 1.56.1 (`NODE_PATH`), and a Sarvam API key in `SARVAM_API_KEY` (never commit it).

**claude.ai (web / app)** — upload `mahesh-fx.zip` in Settings → Capabilities → Skills. On the web the skill plans reels
(topics, cut plans, scene plans) and writes captions and posting plans; rendering stays in Claude Code on the PC.

## Contents
- `SKILL.md` — the pipeline and brand rules
- `references/` — look (STYLE), accepted scene concepts, Sarvam mishearing fixes, captions and posting rules
- `kit/`, `template/` — the house look (CSS/JS) and film templates
- `scripts/` — Sarvam transcription, phrase timing, cut builder, chart-screen extraction, mix, parts render
- `music/` — the background bed (licence not recorded: keep this repo private)
