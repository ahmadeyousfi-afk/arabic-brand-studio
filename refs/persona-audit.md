# Persona walk-through audit (site or store)

When the owner says "check everything" or "walk it as each user". Read-only.

## Rules
- **Read-only**: never click save/delete/approve/send; create no accounts; type no passwords.
- New browser tab; don't navigate a tab that is running a job.
- Never repeat secret per-user links in the report.
- Report in the owner's language: priority table first, then one section per persona, then "needs the owner's decision". Log follow-ups.

## 1. Crawler
From the admin page, fetch internal `a[href]` links inside the page, up to ~260 pages, **max 3 examples per path pattern** (numbers → N). Skip anything matching `delete|remove|logout|reset|revoke|toggle|pdf|xlsx|download|export|backup|approve|settled|print` and secret-link prefixes. Before crawling, confirm no GET route writes data (grep the app for write calls inside routes without POST). Record: status ≥ 400, "Internal Server Error/Traceback" text, and responses slower than 4 s.

## 2. Personas
| Persona | Check |
|---|---|
| Manager | Dashboard alerts, P&L plausibility, open advances, expenses without a document, a huge "other" category |
| Employee (via their link) | Clarity of remaining balance, warnings, document types, can they delete after settlement? |
| Partner/investor | Capital, shares, partner current account |
| Tax accountant | Account exists, period approved, inputs/outputs, unread items |
| Company accountant | Trial balance, payroll, cost of goods in profit, tax-like levies |
| Government/regulator | Electronic invoicing per sale, record retention period, purchase invoices in the entity's name |
| Developer/security | Backup files in the deploy folder, unchecked floats/NaN, retention settings, giant files |
| Customer (storefront) | "Out of stock" states, legal registration visible, coupon behaviour, contact paths |
| Event customer | Public booking form works without login |

## 3. Storefront (read tools)
Setup status, dashboard (orders, low stock), product list (published, images, prices), legal pages (enabled **and** non-empty), FAQs, search visibility, coupons (minimum-order rule vs what is advertised). Some reports are unavailable on a plan — say so, don't treat it as an error.

## 4. Keep a baseline
Save the first run's numbers and compare every later run against them.
