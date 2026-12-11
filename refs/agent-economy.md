# Agent economy: spend tokens like money

A real incident: in a day and a half an owner burned 80% of their allowance; the last phase's agents alone used ≈ 2.1 M tokens (100–375 k each). One agent was spawned for a single number (115 k tokens); each re-read 5–6 reports and rebuilt a local database; a trial ran on fake data before the real data; four successive expense totals came before one was approved.

## Rules
- **Small things run directly**: a question, one read, one edit, a single number. Spawning costs by itself.
- **One agent per big task**, mid-tier model by default; the strongest model only for a hard financial or architectural decision.
- Cheapest sufficient model, escalate one step only when the result is weak, and say so in the report:
  - Small/fast: reading, summarising, collecting data, file inventory, formatting, short drafts.
  - Mid: writing, scripts, analysis, code, page design.
  - Strongest: planning something large, money-affecting reconciliations, nasty bugs, final sensitive review.
- Give an agent a **short brief**, not whole reports; name the files and what "done" looks like.
- **Inventory the volume before distributing** work (file counts, what is already read). No more than two agents at once.
- Use the free local tool first (reader/OCR program), then a small vision model for failures only.
- Test on one saved copy of the real data before synthetic data.
- Don't reload context: read only the files needed; grep, then offset/limit; never read large files whole.
- Batch browser steps, use half-scale screenshots, prefer `find`/JS over images, prefer API connectors over the browser.
- No scheduled jobs that burn tokens unattended.
- Verify once, by the cheapest method.
