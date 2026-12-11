# Arabic Brand Studio — a skill for Claude Code

A field-tested playbook for running a small Arabic-speaking brand with an AI agent: luxury product reels, Arabic voice-over QA, code-rendered motion graphics, AI product photography, RTL web/store design, cost control, delivery gates, and bookkeeping rules that stop double-counting.

It is not a framework. It is the distilled rules, scripts and checklists from many real iterations with a demanding owner — every rule exists because something went wrong once.

## Install
Copy this folder to `~/.claude/skills/arabic-brand-studio/` (Windows: `%USERPROFILE%\.claude\skills\`). Claude loads `SKILL.md` and reads only the reference a task needs.

## What's inside
| Path | Purpose |
|---|---|
| `SKILL.md` | Router + core principles |
| `refs/luxury-reels.md` | No-shake, no-text, warm low-key product reels; mix and loudness recipe |
| `refs/arabic-voice.md` | Generate and *verify* Arabic voice-over without ears (Whisper round-trip + metrics) |
| `refs/ai-images.md` | Product imagery workflow and free-quota workarounds |
| `refs/motion-graphics.md` | Deterministic `seek(t)` motion pipeline, checks, remedies |
| `refs/rtl-ui-design.md` | RTL design system rules for sites, stores, dashboards |
| `refs/persona-audit.md` | Read-only walk-through audit, persona by persona |
| `refs/authenticity-first.md` | Method for culturally authentic design |
| `refs/bookkeeping-principles.md` | Source-of-truth rules for receipts, chats and statements |
| `refs/agent-economy.md` | Model tiering and when *not* to spawn agents |
| `refs/web-portal-builder.md` | Flask+Postgres portal: roles by capability link, migrations, backups, deploy checklist, fast data entry |
| `refs/store-building.md` | Online store setup, multilingual catalogue pitfalls, free-plan SEO, legal pages, launch checklist |
| `refs/accounting-web-app.md` | Screens, financial rules and reconciliation pipeline for an events/advances/inventory business |
| `refs/self-improve.md`, `refs/lessons-template.md` | Propose→try→compose, lessons log, delivery gates |
| `refs/safety-gates.md` | What always needs explicit approval |
| `refs/blender-by-code.md`, `refs/explainer-video-pipeline.md` | Layer-by-layer Blender scenes and the full code-built explainer pipeline (+ runnable example) |
| `refs/arabic-motion-rtl.md`, `refs/sound-for-video.md` | Arabic text in motion; sound design and mixing |
| `refs/agent-org.md`, `refs/task-routing.md` | Agent team design; plan/build/verify routing |
| `refs/einvoice-ksa.md` | Saudi e-invoice QR and receipt-scanning lessons |
| `scripts/` | `build_reel.py`, `qa_reel.py`, `score.py`, `ear.py`, `listen_gemini.py`, `watch_gemini.py`, `vqa.py`, `contact_sheet.py` |

## Requirements
`ffmpeg`/`ffprobe`; Python 3.10+; for voice checks `faster-whisper`, `librosa`, `numpy`; optional `edge-tts`, Pillow. Model calls read `GEMINI_API_KEY` from the environment — keys are never stored in the repo.

## Philosophy
1. Measure, don't claim — an agent can't hear or taste.
2. Never trust AI-generated Arabic text inside media.
3. One source of truth per number.
4. Cheapest sufficient model; small jobs run directly.
5. Ask before anything outward-facing.

## بالعربي
دليل عملي مجرَّب لصاحب مشروع أو صانع محتوى عربي يعمل مع وكيل ذكاء اصطناعي: ريلات منتجات فاخرة، فحص الصوت العربي بلا أذن (Whisper)، موشن جرافيك بالكود، صور منتجات، تصميم واجهات من اليمين لليسار، ضبط الكلفة، بوابات تسليم، وقواعد محاسبة تمنع العدّ المزدوج. كل قاعدة هنا وُلدت من خطأ حقيقي.

## License
MIT.
