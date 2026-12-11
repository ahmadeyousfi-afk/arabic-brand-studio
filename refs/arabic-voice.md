# Arabic voice-over: generate, verify, fix

An AI agent cannot hear. So we turn audio back into text (Whisper) and compare, add objective voice metrics, and use a multimodal model for tone. **The owner's ear is the final verdict.**

## Tools (`scripts/`)
- `score.py file.wav "text"` — Whisper transcript vs intended text (normalized: diacritics, alef/ya/ta-marbuta variants removed). Target ≥ 0.95.
- `ear.py a.wav b.wav` — `flat` (spectral flatness): good neural TTS ≈ 0.02–0.03; robotic ≈ 0.24. Also pitch range and jitter.
- `listen_gemini.py file.wav "lines"` — per-line pronunciation and naturalness (needs `GEMINI_API_KEY` env var). Whisper judges clarity; the multimodal model judges tone.
- `vqa.py "text" out.mp3` — tries spelling variants and voices, keeps the best Whisper match. Drafts only.

## Engines, best first
1. A modern neural TTS with a calm Arabic voice; send **one request for all lines** (lines separated by silence) so the voice stays consistent. Each model has its own free quota — try models in order, one attempt each, never retry loops on 429.
2. A voice-cloning model fed 3–10 s of the chosen voice for unlimited extra lines.
3. Draft-only: edge-tts class voices (robotic).
Chatterbox-class models give clean spectra but weak Arabic. Piper is poor; Kokoro has no Arabic.

## Bad pronunciation: fix it, don't delete the word
In order: (1) fully diacritize the sentence (2) phonetic respelling (يخبّي → يْخَبِّي, اللي → اللِّي) (3) split the word with a comma (4) try another voice. Change wording only if all fail.
- Tanween is often mispronounced (سراً → "سرنا"): rewrite without it.
- Remaining model errors: final-vowel case endings, and "عطرك" can sound like "اترك".

## Splitting a combined request
- By silence: `silencedetect -40dB`.
- By Whisper alignment when the model read style instructions aloud; pass Whisper a numpy array.
- Then compress internal pauses to ≤ 0.16 s, `atempo` up to 1.2 for stories, and adjust scene length to the audio.

## Rules
- Prefer Gulf-neutral warm tone; one voice per piece.
- Never put brand/product names in the voice track unless asked.
- Report scores honestly; do not claim "sounds natural" — say what was measured.
