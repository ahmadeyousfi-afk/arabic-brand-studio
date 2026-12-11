# Building an internal web portal (Flask + PostgreSQL + a PaaS) for a small business

Lessons from running one in production for months: expenses, cash advances ("custody"), events, inventory, backups, role links. Starter code: `examples/accounting-portal-starter/`.

## Stack and shape
- **Flask + server-rendered templates + PostgreSQL** (Neon/managed) deployed on a PaaS (Railway). One `app.py`, one `db.py` with numbered **MIGRATIONS** (v1…vN, each idempotent), `backup.py`, templates with an RTL base layout and CSS tokens (`refs/rtl-ui-design.md`).
- Local test DB: an embedded/temporary Postgres on a spare port, never the production `DATABASE_URL`. When stopping it, kill by PID of the port, **never `taskkill node.exe`** wholesale.
- Secrets only in environment variables (`DATABASE_URL`, `SECRET_KEY`); never print connection strings; rotate any password that appeared in a chat.

## Roles without user accounts for everyone
- **Admin** = real login (session + CSRF). **Staff** = *capability links* with an unguessable token per person/purpose: `/c/<token>` (cash advance holder adds expenses + receipts), `/m/<token>` (warehouse counter), `/e/<token>` (event staff), `/k/<token>`+`/w/<token>` (stocktake supervisor / storekeeper). The link *is* the credential: don't log or repeat tokens in replies, show the owner's name on every action, allow delete only until settlement.
- Read-only **accountant** role: sees purchases/receipts, never edits.

## Data-model rules that prevented bugs
- One expense is recorded **once**. Use a parent link for breakdowns instead of a second row; totals queries must exclude children (see `bookkeeping-principles.md`).
- Cash advances carry `source_type` (bank / sales_cash / personal), `folder`/target (general, event, job), and each expense has a "pay source" for documentation only — it must not deduct twice.
- Moving an expense to another event changes its *label*, not the advance's statement and balance.
- Rent is stored as a contract amount **or** as payments, not both.
- Keep a **catalog table** for stocktake items (managed by Excel upload); a stocktake is a record, it never changes stock quantities by itself. Live warehouse = separate ledger with in/out/count/new item, 24-hour undo, row lock (`SELECT … FOR UPDATE`) during movements.
- Every user-visible change goes to an **activity log** (who, what, when).
- Protect: block deleting an event that has data; reject blurry receipts at upload with a clear message; store the original upload filename sanitised.

## Backups
- Admin button "create and download" (zip of all tables + files) + restore by uploading the zip and typing a confirmation word. **Add every new table to `TABLE_ORDER`** or it silently isn't backed up.
- Scheduled upload to cloud storage every 12 h keeping the last N (a `KEEP_LAST` constant). Use an OAuth refresh token run by the owner themselves (service accounts can't write to personal drives).
- Ephemeral PaaS disk: never rely on files kept on the server.

## Deploy checklist
1. Backup (`file.bak_reason`) and local test on a real-data copy.
2. Copy changed files into the **deploy folder** (the single source of what ships); run `railway up --service <name> --detach` (the dashboard Deploy button can fail).
3. Poll the deployment status until SUCCESS (no long `sleep`).
4. A `200` doesn't mean the new version: fetch the page with `cache: 'no-store'` and check for the new content; check contrast/layout in a real browser after each UI deploy.
5. Owner approval before every deploy.

## Fast data entry (when the owner asks you to enter many rows)
Use the logged-in browser session: `fetch` the form page, read `csrf_token`, then `POST` with `FormData` — no clicking, no screenshots. One form per `fetch`; **never click-submit two forms in a row** (the first navigates away and the second overwrites the wrong record). Before a batch: state exactly what will be written, check duplicates, back up, get approval; verify once afterwards from a summary page. For file uploads, the upload tool may accept only files inside the project folder — copy them in first. Don't return URLs with query strings from JS (they get blocked).

## Code-editing pitfalls
- Patching with `str.index()`: search for the end marker **after** the start or a block gets duplicated (this once duplicated a whole view function). After patching, run an AST pass to detect duplicate function names.
- In a form with an input named `document`, `document` is shadowed inside inline handlers: use `window.document` or `this.closest(...)`.
- Pass `LIKE` patterns as parameters (`?`/`%s`); an unparametrised `LIKE '…%'` failed silently and returned empty lists.
- Use the business time zone explicitly; Arabic output in Python needs `PYTHONIOENCODING=utf-8`.
- Keep a code map (graph/index) and query it before reading big files; update it after large changes.
- Don't build packaged executables inside the live install folder; build elsewhere and swap when the user closes the app.
