# Building and running an online store (Zid / Saudi platforms, applies to similar SaaS stores)

## Setup and operating rules
- Work through the platform's **MCP/API tools first** (products, categories, orders, coupons, reviews, legal pages); use the theme editor only for what the API can't do. Every change: preview → show the plan → apply only on approval.
- Use **relative links** (`/products`) and the store's custom domain; old platform subdomains may 404.
- Theme editor: sections live in the right rail; the pencil edits, the neighbouring icon often "copies to the other language" — don't press it. Edits auto-save as a draft; **Publish** is a separate button, normally pressed by the owner.
- Image galleries crop (e.g. 4 images 2×2 at ~4:3): keep titles in the top third.
- Header/footer logo as an SVG wrapping a PNG, because the CDN downsizes and blurs raw PNGs.
- Category images can't always be set through the API (403): upload from the category page — give the file input a file, fire `dragenter/dragover/drop` with a `DataTransfer` if the dropzone ignores `change`, press "use original image" then Save.

## Catalogue and pricing
- Verify prices from the platform before using them in any design or post.
- `update` with only `price` may do nothing: use `bulk_update` with id + sku + price.
- Multilingual fields: **an update wipes the language you don't send** — always send Arabic and English together (names, short description, description).
- Empty categories can stay published if the owner wants (don't hide or edit them unprompted).

## SEO on locked plans
If custom SEO title/description is locked behind a higher plan, use the free route: the page meta description comes from the product's *short description* (≤155 chars, both languages) and, for categories, from the category description; the title is the product name. Verify with `curl` on the `meta description` tag.

## Trust and compliance
- No invented reviews or testimonials; keep that section hidden until real ones exist.
- Legal pages (terms, returns, privacy, shipping, payment) must be enabled **and** non-empty; publish through the legal-page tool (first call returns a plan id, second applies).
- Show the commercial registration/VAT numbers only if the owner decides to.
- Add alt text to images; buy button visible on mobile without scrolling; coupon rules (minimum order) must match what you advertise.
- Paid promotion of third-party content needs the rights holder's permission.

## Operations
- Orders reach the books via a scheduled daily import job and/or a manual Excel upload (paying for a full API integration is optional).
- Event/booking page linked from the footer and the home banner.
- Email: a hosted mailbox per role (`info@`, `support@`) forwarded to your main inbox; DNS records are set in the platform's domain settings (the record-type dropdown may need two clicks — verify before saving). Prepare drafts; never send on the owner's behalf without approval.
- Design assets: use an editable design tool (brand kit, templates) so the owner can edit later; search/copy an existing template before generating from scratch; export PNG.

## Launch checklist
products published with images/prices · categories + images · legal pages · shipping and payment configured · coupons tested · SEO descriptions · contact + footer · mobile check at 375 px · stock levels intentional (zero stock may be deliberate while selling is paused — don't "fix" it) · analytics/pixels with consent · a read-only persona audit (`persona-audit.md`).
