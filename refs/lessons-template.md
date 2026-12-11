# Lessons log (situation → mistake → rule)

Keep it flat, one line each. Seed lessons from real use:

- Product photos → edited on top of a good generated result and spoiled it → use the owner's images first; never edit a good result; ask if the request is ambiguous.
- AI-generated Arabic text → mangled letters → don't trust it; overlay real text in code.
- Contract search → searched filenames, found nothing → search PDF content.
- Database queries in a web app → a `LIKE '...%'` pattern without parameters failed silently, lists came out empty → pass patterns as `?` parameters and assert the list is non-empty after deploy.
- Deploys → low-contrast stat cards seen only by the owner → check the live site in a real browser after every deploy.
- Waiting → long `sleep` is blocked → poll the deploy status instead.
- Bulk re-read of scanned receipts → results changed and "not an invoice" jumped → never run "re-read all" without permission; sample first.
- Bulk edits → set a source for many rows by one card number → verify the card-to-person match first.
- Numbers from several files (two different totals twice) → confusion → source, filter and date, then one approved figure.
- Handoff → said "done" with no progress table → every big task ends with n-of-N, done, remaining, why.
- Ambiguity → stopped to ask about everything → do all the linking yourself first, then ask a short list of the truly ambiguous.
- Agent cost → many agents for single numbers → see `agent-economy.md`.

Add yours below, newest last.
