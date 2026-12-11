# Product photos and AI image generation

## Lessons (from a session where the owner got frustrated)
- **Start with the owner's own images** — catalog PDFs, earlier downloads. Offer at most two options before building anything.
- **Don't edit on top of a good generated result** (no stickers, no extra montage). If it is good, stop and show it.
- If a request is ambiguous ("replace your box with mine"), ask one line before replacing anything.
- Two reference images (the scene + the exact box) into the generator gives excellent results with no post-editing.
- Deliver on request as a zip: numbered images + text + CSV, and list what is missing (price, size, type).
- Admit mistakes in one line.

## Free-quota reality
Many API keys have **zero image quota** on the free tier (429) even when the same account's consumer chat app can generate images. If so, drive the chat app in a browser instead:
- Choose "create image" from the "+" menu; it switches off after each reply, so re-enable before every prompt.
- Upload: after opening "+", an `input[type=file]` appears — give it an aria-label via JS, then use the file-upload tool.
- Download the *full-size* image from the hover button. Canvas saving fails (tainted) and localhost is blocked by CSP.
- In the same conversation, write "based ONLY on the photos I just uploaded" in every prompt.

## Alternatives
Paid image MCPs (ask before spending), or a design tool for editable layouts.

## Rules
- Generated Arabic text is untrustworthy — add text as a real layer afterwards.
- Keep a `refs/` folder of approved reference photos with a short description file, so every later video/image uses the same source of truth.
