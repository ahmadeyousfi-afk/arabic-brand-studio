# Arabic (RTL) web, store and dashboard design

Build from a short DESIGN.md in your project (nine fixed sections) and have the agent read it before touching any page.

## 1. Mood
Pick one warm, culturally grounded mood and refuse everything else: no neon, no purple gradients, no heavy glassmorphism, no emoji as decoration. Daily-work tools: clarity before ornament. Storefronts and brand documents: more air and luxury.

## 2. Color
Two layers, never mixed: **brand colors** (print, store, motion) and **UI tokens** (`--primary`, `--accent`, `--muted`, `--cream`, `--success`, `--danger`). No raw hex in components — only `var(--…)`. Muted text must keep 4.5:1 contrast on the background. States are conveyed by icon or text too, never color alone. Never white text on gold.

## 3. Type
Arabic UI: a clean sans (e.g. Tajawal). Display headings: a calligraphic face (e.g. Aref Ruqaa). Base 16 px, tables 14.5 px, line-height 1.6 for Arabic. Tabular numerals (`font-variant-numeric: tabular-nums`) in tables and amounts; amounts always with two decimals and the currency.

## 4. Components
Card (one section each, clear h2) · button (≥ 44 px, one primary action per card) · field (visible label above, never placeholder-only, visible focus ring) · table (sticky header, horizontal scroll on phones or card-per-row) · badge (color + text) · flash message (a full sentence saying what happened) · conditional fields (appear when needed and become required then) · multi-select (large checkboxes + one "apply to selected" bar).

## 5. Layout and depth
Max content width ≈ 1000 px, 16 px side margins, spacing scale 4·8·12·16·24. Admin pages: header + nav + cards. Public staff pages: one column, no side menu. Form order: amount/date → category → party → attachment → save. Three shadow levels only (none, soft, modal); tint shadows with the brand brown, not black.

## 6. Do / Don't
**Do:** full RTL (`dir=rtl`, logical properties like `margin-inline-start`); show who did an action; confirm before deleting; simple standard Arabic for staff; written empty states.
**Don't:** tiny tap targets; icons without text; tables without mobile scroll; colors outside the palette; amounts without decimals; leaking secret staff links in any reply.

## 7. Responsive
Mobile first — staff open it on phones. Test at 375 px. Breakpoints 640 and 1000. Respect `prefers-reduced-motion`. ≥ 8 px between touch targets.

## 8. Agent guide
1. Read DESIGN.md and the base template; use tokens.
2. Make it work at 375 px, then verify **in a real browser** after every deploy (a low-contrast stat card was once only visible to the owner).
3. Any data-changing action shows the actor and asks for confirmation.
4. Never deploy without the owner's explicit approval.

## 9. Store specifics
Only real content: no invented reviews or testimonials (keep that section hidden), no unverifiable claims, verify prices from the platform before publishing. Alt text on every image, buy button visible on mobile without scrolling. Never mention that content is AI-made in the public UI if the owner has asked you not to — follow the owner's wording rules.
