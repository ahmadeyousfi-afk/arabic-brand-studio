# Arabic in motion graphics: problems and fixes

| Problem | Cause | Fix |
|---|---|---|
| Letters disconnected or wrong forms | each letter in its own `<span>` breaks shaping | animate word by word; to reveal inside a word use `clip-path: inset()` moving from the right across the whole word |
| Line order reversed | LTR container | `dir="rtl"` and `unicode-bidi: isolate` on every line |
| Digits / English jump to the wrong place | bidi | wrap in `<bdi>` or `dir="ltr"` |
| Font changes mid-render | web font loaded late | local `@font-face` + `await document.fonts.ready` before the first `seek` |
| Diacritics/dots clipped | mask too tight | make masks ~25% taller above and below the line |
| Word jumps when weight animates | Arabic fonts lack a width axis | never animate `font-weight`; animate scale/opacity/clip |
| Caption hidden by platform buttons | outside the safe zone | 9:16: text between 12% and 80% of height, ~14% margin on the right |

## Reading pace
Arabic voice-over ≈ 2–2.5 words/second. Captions: at most 2–4 words on screen. A key word holds ≥ 0.6 s. Caption groups should follow the spoken phrases, not a fixed word count.

## Direction of motion
Reveals and entrances come from the right; "next/progress" moves left; timelines advance right-to-left; arrows and pointers follow the same logic. Progress bars fill from the right.

## Pitfalls seen
- AI-generated Arabic inside video is unreliable: cover it and overlay real text as a layer.
- PIL without raqm: some fonts lack presentation forms; test the rendered image before building.
- ASS glow on Arabic deforms letters; use plain outlines/shadows.
