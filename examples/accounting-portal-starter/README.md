# Accounting portal starter

A small, runnable skeleton of the portal described in `refs/web-portal-builder.md` and `refs/accounting-web-app.md`:
admin login + CSRF, capability links for cash-advance holders (`/c/<token>`), expenses with receipts, the **parent/child rule** (totals count only parent rows), activity log, backup download, numbered migrations, RTL layout with CSS tokens.

```
pip install flask
python test_app.py                     # smoke test on a temp DB
ADMIN_PASSWORD=change-me python app.py # http://localhost:5000
```
Production: switch to PostgreSQL, keep migrations append-only, put secrets in env vars, add every new table to the backup, and deploy only with the owner's approval.
