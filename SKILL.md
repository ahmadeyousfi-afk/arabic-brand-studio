---
name: arabic-brand-studio
description: Field-tested playbook for a small Arabic-speaking brand's content and operations with an AI agent — luxury product reels (AI video, Arabic voice-over QA, music, mixing, loudness), motion graphics from code, AI product photography, RTL web/store design, agent cost control, quality gates, and source-of-truth bookkeeping rules. Use for any Arabic/Gulf small-business task involving video, voice, images, UI, or reconciling numbers. دليل عملي لصانع محتوى أو صاحب مشروع عربي صغير.
---

# Arabic Brand Studio

A router plus hard-won rules. Read this file, then **only the one reference the task needs** (saves tokens).

| Task | Read |
|---|---|
| Luxury product reel (perfume, incense, sweets, jewelry) | `refs/luxury-reels.md`, then `refs/arabic-voice.md` |
| Arabic voice-over: generate, check pronunciation, fix | `refs/arabic-voice.md` |
| Product photos / AI image generation | `refs/ai-images.md` |
| Motion graphics, kinetic type, logo animation (code-rendered) | `refs/motion-graphics.md` |
| Any web page, store, dashboard in Arabic (RTL) | `refs/rtl-ui-design.md` |
| Full walk-through audit of a site or store, persona by persona | `refs/persona-audit.md` |
| Culturally authentic design (heritage motifs, objects) | `refs/authenticity-first.md` |
| Money, receipts, bank statements, reconciling numbers | `refs/bookkeeping-principles.md` |
| Cost control: which model for which job, when NOT to spawn agents | `refs/agent-economy.md` |
| Big or repeated task, delivery gates, lessons log | `refs/self-improve.md` |
| Actions with outside effects (publish, send, pay, delete) | `refs/safety-gates.md` |
| Build a 3D/Blender scene by code, "layer by layer" videos | `refs/blender-by-code.md` |
| Full explainer video: voice → timeline → 3D → text layer → mix | `refs/explainer-video-pipeline.md` (+ `examples/code-built-explainer/`) |
| Arabic text in motion graphics (RTL, shaping, pacing) | `refs/arabic-motion-rtl.md` |
| Sound design, music bed, ducking, loudness | `refs/sound-for-video.md` |
| Agent team design: roles, quality gate, council, escalation | `refs/agent-org.md` |
| Large coding/project tasks: plan, cheap builders, checks | `refs/task-routing.md` |
| Saudi e-invoice QR, receipt scanning, invoice rules | `refs/einvoice-ksa.md` |
| Build an internal web portal (Flask+Postgres, roles by link, backups, deploy) | `refs/web-portal-builder.md` (+ `examples/accounting-portal-starter/`) |
| Build/run an online store (Zid-style): catalogue, SEO, legal pages, launch | `refs/store-building.md` |
| Accounting web app: events, cash advances, inventory, reconciliation pipeline | `refs/accounting-web-app.md` |

## Scripts (`scripts/`)
Run Python with `PYTHONUTF8=1` (Arabic output). Needs `ffmpeg`; some need `faster-whisper`, `librosa`, `edge-tts`.

| Script | Does |
|---|---|
| `build_reel.py <project_dir> [--draft]` | Builds a no-text, no-shake product reel from `reel.json` (scenes + voice + music, ducking, −14 LUFS). |
| `qa_reel.py reel.mp4` | Pre-delivery checks: size, codecs, duration, loudness, true peak. |
| `score.py file.wav "expected text"` | Whisper round-trip: how closely the spoken audio matches the intended Arabic text. |
| `ear.py a.wav b.wav` | Objective voice metrics (spectral flatness, pitch range) to catch robotic voices. |
| `listen_gemini.py file.wav "lines"` | Asks a multimodal model to judge tone and pronunciation line by line. Needs `GEMINI_API_KEY` in the environment. |
| `vqa.py "text" out.mp3` | Draft TTS variants ranked by Whisper match (drafts only; robotic). |
| `contact_sheet.py frames_dir out.png [cols]` | Contact sheet of stills for visual review. |
| `word_times.py voice.wav words.json` | Whisper word timestamps to sync visuals to spoken keywords. |
| `voice_envelope.py voice.wav env.json` | Per-frame voice loudness to drive a mouth, pulse or glow. |
| `watch_gemini.py reel.mp4 [ref.mp4]` | Multimodal critic: timestamped notes + score, or `--vs A B`. |
| `beatgrid.py song.wav` | BPM, beats, downbeats, energy per bar. |
| `popcheck.py video.mp4` | Finds single-frame pops/jumps. |
| `render.py page.html --stills t1,t2` | Renders a `seek(t)` HTML composition to stills/video with a local Edge. |
| `blender_bottle.py` · `lux25d.py` | Studio perfume-bottle render in Blender · 2.5D push-in from a photo. |
| `zatca_qr.py "<base64>"` | Decode a Saudi e-invoice QR. |

## Core principles (apply everywhere)
1. **Measure, don't claim.** You cannot hear or see taste. Report what was measured (LUFS, Whisper score, frame sheet) and say plainly what was not checked. The owner decides beauty and sound.
2. **Never trust AI-generated Arabic text** inside images or video (letters get mangled). Hide it and place real text as a layer in code.
3. **Source of truth first.** For any number, name the source, filter and date before saying it. One approved figure, corrections announced openly.
4. **Cheapest sufficient tool.** Small questions are answered directly; agents are for big tasks (see `refs/agent-economy.md`).
5. **Ask once when ambiguous**, with at most two options. Don't ask what you can find yourself.
6. **Back up before changing data; get explicit approval before anything outward-facing.**
7. **After every correction from the owner, log a one-line lesson** (situation → mistake → rule) and fix the rule that caused it, not just the output.
