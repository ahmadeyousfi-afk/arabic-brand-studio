# Task routing: strong model thinks, cheap models type, real checks decide

## 0. Pick the mode
- **Answer** — a question: reply directly.
- **Small task** — one concern, ≤ ~3 files, clear result: quick path.
- **Project** — multi-module feature, new app, migration, anything vague or large: project path.
- **"Continue"** — read `.router/PROGRESS.md`, resume at the first unfinished task.

## Model tiers
| Tier | Typical work |
|---|---|
| Easy (small/fast model) | boilerplate, renames, formatting, data conversion, tests from a spec, copying an existing pattern, docs |
| Normal (mid) | standard features inside defined interfaces, UI components, scripts, endpoints following a pattern |
| Hard (strongest) | planning, core logic, contracts/schemas, unclear bugs, security, production data, final review |
Raise the tier for: vague spec, no way to check, irreversible actions, many unknown files, an earlier failure. Lower it for: clear examples, existing tests, repeated pattern, reversible change.

## Quick path
Spec (goal, files, exact output, constraints, done-check) → delegate to the tier (or just do it if spawning costs more) → **run the done-check yourself** → on failure re-run one tier up with the error → escalate at most twice → report in one line: `E → failed → N → passed`.

## Project path (state lives in `.router/`)
1. **Recon (cheap, read-only):** write `.router/CONTEXT.md` (≤150 lines): stack and exact run/build/test commands, folder map, conventions with an example file to copy, files likely touched, external services. The codebase is explored once.
2. **Plan (hard tier):** `.router/PLAN.md` with goal/non-goals/acceptance criteria, decisions, **contracts first** (signatures, API shapes, schema, env vars), and a task list (`id, tier, depends_on, files, spec, done_check`, ≤3 files per task). Show the summary and get approval — changing a plan is cheap, rebuilding is not.
3. **Build:** each agent gets only: the CONTEXT path, the relevant contracts, its task spec, file list, done-check, and the rule "edit only the listed files; report anything else". Non-overlapping tasks may run in parallel. One commit per passed task as a checkpoint.
4. **Integrate and review:** full build/tests/lint, run the main flow, a read-only reviewer checks the **diff** against the criteria; each finding becomes a task.
5. **Report:** what was built, how verified, tier mix (`12 tasks: 5 E, 5 N, 2 H, 1 escalation`), what's left for the user.

## Token rules
Pass paths, not contents · don't re-explore what CONTEXT covers · one concern per task · lean on `.router/` files in long chats · if escalations exceed ~30% of tasks, the specs are too thin — fix them · failing twice at the hard tier means the plan is wrong for that part: re-plan, don't brute-force.

## Safety
Ask before irreversible actions (deploys, production migrations, live data, deletes, sending). Secrets in env vars only, never in code or `.router/`.
